"""Read-only public GitHub pilot runner. No remote writes or credentials.

The owner-authorized connector performs publication, not this script.
The public pilot's exact ref snapshot and staged record bytes are emitted
for connector review; no source from consumer branches is executed.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "distribution/tools"))
import arch_core as core
import arch_storage as storage

TARGET = "vixttha/RepoTracelith"
PROVIDER_ID = 1488738581
URL = "https://github.com/" + TARGET + ".git"

def run(*args, cwd=None):
    env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return subprocess.check_output(["git", *args], cwd=cwd, env=env)

def remote_inventory():
    refs = {}
    default = None
    for line in run("ls-remote", "--symref", URL, "HEAD", "refs/heads/*").decode("utf-8").splitlines():
        value, name = line.split("\t")
        if name == "HEAD":
            if value.startswith("ref: refs/heads/"):
                default = value[len("ref: refs/heads/"):]
            continue
        core.require(name.startswith("refs/heads/") and core.sha(value), "invalid remote ref")
        name = core.branch_name(name[len("refs/heads/"):])
        core.require(name not in refs, "duplicate ref")
        refs[name] = value
    core.require(default == "main" and default in refs, "unexpected default")
    return {"default_branch":default,"refs":refs}

def snapshot(inventory):
    return {"refs":inventory["refs"],"coverage":"complete","pages":1,"limitations":[]}

def package_at(revision):
    core.require(core.sha(revision), "source revision required")
    package = {}
    blobs = {}
    for path in sorted(core.PACKAGE_PATHS):
        source = "LICENSE" if path == "LICENSE" else "distribution/" + path
        package[path] = run("show", revision + ":" + source, cwd=ROOT).decode("utf-8")
        blobs[path] = run("rev-parse", revision + ":" + source, cwd=ROOT).decode().strip()
    storage.verify_distribution(package, blobs, revision)
    return package, blobs

def emit(label, value):
    print(label + " " + json.dumps(value, ensure_ascii=True, separators=(",",":")), flush=True)

def stage_records(files):
    for path, value in sorted(files.items()):
        if path not in core.PACKAGE_PATHS:
            emit("ARCH_RECORD", [path,value])

def main():
    config = json.loads((ROOT / "pilot/input.json").read_text())
    phase = config["phase"]
    source = config.get("source_revision") or os.environ["GITHUB_SHA"]
    package, blobs = package_at(source)
    before = remote_inventory()
    # Capture the exact live inventory, not a stale list from a different lane.
    # Connector must recheck this entire snapshot before any publication.
    core.require(before["refs"]["main"] == config["expected_default_head"], "default drift")
    emit("ARCH_INVENTORY", before)
    at = core.now()
    if phase == "bootstrap":
        staged = core.prepare_installation(PROVIDER_ID,TARGET,before["default_branch"],
                      before["refs"]["main"],source,snapshot(before),package,blobs,at)
        storage.load_tree(staged["files"])
        stage_records(staged["files"])
        emit("ARCH_RESULT", {"phase":phase,"source_revision":source,"parent":staged["expected_parent"],
                            "recorded_at":at,"package_blobs":blobs})
    else:
        expected = config["expected_head"]
        core.require(before["refs"].get("A.R.C.H") == expected, "canonical drift")
        with tempfile.TemporaryDirectory() as directory:
            run("init","--bare", "--initial-branch=main", directory)
            # Fetch only public canonical data, never execute consumer code.
            run("--git-dir="+directory,"fetch","--no-tags",URL,"refs/heads/A.R.C.H:refs/heads/A.R.C.H")
            store = storage.BareGitStore(directory)
            core.require(store.head() == expected, "fetched canonical drift")
            original = store.tree(expected)
            state = storage.load_tree(original)
            m = state["manifest.json"]
            core.require(m["provider_id"] == PROVIDER_ID and m["repository"] == TARGET and m["source_revision"] == source and m["default_branch"] == "main", "installed identity mismatch")
            core.require(all(original[p] == package[p] for p in core.PACKAGE_PATHS), "installed package mismatch")
            parent = store.git("rev-list","--parents","-n","1",expected).decode().split()
            core.require(len(parent) == 2 and parent[0] == expected,"invalid parent")
            if phase == "observe":
                updated = core.prepare_observation(state,snapshot(before),PROVIDER_ID,expected,at)
                files = {**package,**core.prepare_files(updated,expected,at)}
                storage.load_tree(files)
                stage_records(files)
                emit("ARCH_RESULT",{"phase":phase,"source_revision":source,"parent":expected,"recorded_at":at,"package_blobs":blobs})
            elif phase == "verify":
                library = core.check_library_views(state,parent[1],at,core.strict_json(original["views/branch-index.json"]),original["views/REPOSITORY-OVERVIEW.md"])
                workspace = core.check_workspace_views(state,parent[1],at,core.strict_json(original["views/workspace-index.json"]),original["views/WORKSPACE.md"])
                core.require(library["integrity"] == workspace["integrity"] == "valid","invalid derived views")
                receipt = max((v for _,v in core.entries(state,"observations/runs/")),key=lambda x:core.instant(x["recorded_at"]))
                core.require(receipt["coverage"] == "complete" and receipt["refs"] == {**before["refs"],"A.R.C.H":parent[1]},"observation differs from verified project refs")
                core.require(not core.workspace_view(state,expected,at)["participating"],"inferred membership")
                emit("ARCH_RESULT",{"phase":phase,"source_revision":source,"head":expected,"parent":parent[1],
                     "library":library,"workspace":workspace,"branch_count":len(core.entries(state,"branches/records/")),
                     "observation_id":receipt["id"],"repository_id":m["id"],"package_blobs":blobs})
            else:
                raise ValueError("unknown phase")
    core.require(remote_inventory() == before,"remote refs changed during read-only pilot")

if __name__ == "__main__":
    main()
