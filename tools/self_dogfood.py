"""Read-only remote, disposable local-bare-store self-dogfood rehearsal."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "distribution" / "tools"))
import arch_core as core
import arch_storage as storage

REPOSITORY = "vixttha/A.R.C.H-Active-Retired-Continuous-History"
URL = "https://github.com/" + REPOSITORY + ".git"
SOURCE = "cae26f8d9a13ac7df3287bc9cb1b91c20277ea1d"
PROVIDER_ID = 1478127836
INITIAL_CANONICAL = "f81cc5eaf2b9688291c41b909ef3abb23e98029e"

def git(*args, cwd=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return subprocess.check_output(["git", *args], cwd=cwd, env=env, timeout=120)

def remote_heads():
    return dict((ref.removeprefix("refs/heads/"), sha)
                for sha, ref in (line.split() for line in git("ls-remote", "--heads", URL).decode().splitlines()))

def rehearsal_attestation(request):
    return {"request": request, "allowed": True,
            "reference": "disposable self-dogfood rehearsal only; no live authority"}

def main():
    assert os.environ.get("GITHUB_ACTIONS") == "true", "use the authorized public runner"
    assert os.environ.get("GITHUB_REPOSITORY") == REPOSITORY, "wrong repository"
    assert os.environ.get("GITHUB_REF") == "refs/heads/development/self-dogfood", "wrong branch"
    before_remote = remote_heads()
    assert before_remote["main"] == SOURCE, "source moved; review new baseline"
    assert before_remote["A.R.C.H"] == INITIAL_CANONICAL, "canonical moved; review new baseline"
    assert before_remote["development/self-dogfood"] == os.environ["GITHUB_SHA"], "self-dogfood head moved"
    with tempfile.TemporaryDirectory() as directory:
        dest = str(Path(directory) / "rehearsal.git")
        git("clone", "--bare", "--no-tags", "--quiet", URL, dest)
        # Remove the remote before running the write-capable isolated store helpers.
        # git remote remove can delete tracking refs, but this clone has only local heads.
        git("remote", "remove", "origin", cwd=dest)
        assert not git("remote", cwd=dest).strip()
        store = storage.BareGitStore(dest)
        before = storage.inventory_heads(store)
        assert before["refs"] == before_remote, "clone inventory drift"
        package, blobs = {}, {}
        for p in sorted(core.PACKAGE_PATHS):
            source_path = "LICENSE" if p == "LICENSE" else "distribution/" + p
            raw = (ROOT / source_path).read_bytes()
            assert raw == git("show", SOURCE + ":" + source_path, cwd=dest), p
            package[p] = raw.decode("utf-8")
            blobs[p] = git("rev-parse", SOURCE + ":" + source_path, cwd=dest).decode().strip()
        storage.verify_distribution(package, blobs, SOURCE)
        original = store.tree(INITIAL_CANONICAL)
        old = {p: original[p] for p in core.PACKAGE_PATHS}
        old_state = storage._read_predecessor(original, old)
        assert old_state["manifest.json"]["source_revision"] == "0af1359131119b16bd2ddfc1a486fdf48efb2f41"
        up = storage.upgrade_consumer(store, provider_id=PROVIDER_ID, repository=REPOSITORY,
            expected_head=INITIAL_CANONICAL, expected_inventory=before, source_revision=SOURCE,
            package=package, blobs=blobs, old_package=old, actor="isolated rehearsal fixture",
            authorization="self-dogfood rehearsal only", rights_reference="owner-directed same-repository rehearsal",
            recorded_at=core.now(), verifier=rehearsal_attestation)
        assert up["status"] == "upgrade_verified", up["status"]
        head = up["candidate"]
        upgraded = store.tree(head)
        assert store.tree(INITIAL_CANONICAL) == original
        for p in old_state:
            if p in ("manifest.json", "repository/repository.json"):
                assert json.loads(upgraded[p]) == {**json.loads(original[p]), "source_revision": SOURCE}, p
            else:
                assert upgraded[p] == original[p], p
        assert storage.inventory_heads(store)["refs"] == {**before["refs"], "A.R.C.H": head}
        result = storage.verify_consumer(store, provider_id=PROVIDER_ID, repository=REPOSITORY,
            expected_head=head, expected_inventory=storage.inventory_heads(store), source_revision=SOURCE,
            package=package, blobs=blobs, as_of=core.now())
        assert result["status"] == "verified", result["status"]
        assert json.loads(upgraded["views/workspace-index.json"])["view_version"] == 2
        snapshot = storage.collect_bare_observation(store, provider_id=PROVIDER_ID, repository=REPOSITORY,
            expected_head=head, include_activity=True)
        assert snapshot["coverage"] == "complete"
        refresh = storage.refresh_observation(store, provider_id=PROVIDER_ID, repository=REPOSITORY,
            expected_head=head, snapshot=snapshot, recorded_at=core.now(),
            authorization="isolated rehearsal only", actor="isolated rehearsal fixture", verifier=rehearsal_attestation)
        assert refresh["status"] == "verified", refresh["status"]
        final = refresh["candidate"]
        final_files = store.tree(final)
        final_state = storage.load_tree(final_files)
        assert storage.inventory_heads(store)["refs"] == {**before["refs"], "A.R.C.H": final}
        final_check = storage.verify_consumer(store, provider_id=PROVIDER_ID, repository=REPOSITORY,
            expected_head=final, expected_inventory=storage.inventory_heads(store), source_revision=SOURCE,
            package=package, blobs=blobs, as_of=core.now())
        assert final_check["status"] == "verified", final_check["status"]
        library = core.repository_library(final_state, final, core.now())
        workspace = core.workspace_view(final_state, final, core.now())
        assert len(workspace["participating"]) == 0, "do not infer membership"
        assert remote_heads() == before_remote, "remote changed during rehearsal; reconcile before interpreting results"
        print(json.dumps({"status":"PASS", "scope":"isolated rehearsal; no live authority or publication",
            "source":SOURCE, "live_input":INITIAL_CANONICAL, "rehearsal_upgrade":head,
            "rehearsal_refresh":final, "preserved_canonical_records":len(old_state)-2,
            "visible_heads":len(before_remote), "participating":len(workspace["participating"]),
            "unresolved":len(workspace["unresolved"]), "remote_refs_unchanged":True}, sort_keys=True))

if __name__ == "__main__":
    main()
