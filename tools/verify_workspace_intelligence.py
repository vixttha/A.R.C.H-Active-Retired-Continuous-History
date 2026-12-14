"""Ordinary, disconnected historical and current Workspace verification.

Historical inputs are reconstructed from pinned observation evidence, not live
ref names or wall-clock freshness. Live readback and rehearsal are distinct.
No provider write, release, migration or independent authority claim.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import shutil
import shlex
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "distribution/tools"))
import arch_core as core
import arch_storage as storage

R = "vixttha/A.R.C.H-Active-Retired-Continuous-History"
PID = 1478127836
URL = "https://github.com/" + R + ".git"
BASE = "f8325416758a4b7e58fd7eb670bef5b997fd7285"
CANONICAL = "e30488bfe3094e871df4e3bb8ffe0d7d9d7f7cf6"
OLD_SOURCE = "ab3a32080b1f15bcebc48cc90cd534299c04caf2"
OLD_CANONICAL = "873ed7f9c64162cd61c98f6e46b13ea47d7a0481"
OLD_OBSERVATION = "observations/runs/obs_18c0f5e8a2e44ce48553fec2529032c1.json"
CATALOG = "389eb46c34a2705b4bef6e798796118291664611"
FROZEN = "eb954e2879a525a0e94e3cdb99bdded6b3832aba"
DOSSIER = "a347a93f324465879b6986a1e4d3d00287d5fcb1"
LANE = "development/v0.0.1.3"
OLD_LANE = "development/v0.0.1.2"

def git(*args, cwd=None):
    return subprocess.check_output(["git", *args], cwd=cwd, timeout=180)

def emit(stage, **fields):
    print("ARCH_WORKSPACE " + json.dumps({"stage": stage, **fields}, sort_keys=True), flush=True)

def package_at(store, revision):
    return {p: store.git("show", revision + ":" + (p if p == "LICENSE" else "distribution/" + p)).decode("utf-8")
            for p in core.PACKAGE_PATHS}

def blobs(package):
    return {p: core.git_blob_sha(v) for p, v in package.items()}

def remote_refs():
    return {name.removeprefix("refs/heads/"): sha for sha, name in
            (line.split() for line in git("ls-remote", "--heads", URL).decode().splitlines())}

def disconnected(parent, path, refs):
    """Create only fixture refs; never remove or modify any provider refs."""
    git("init", "--bare", "--initial-branch=main", str(path))
    store = storage.BareGitStore(path)
    store.git("fetch", "--no-tags", str(parent.directory), *sorted(set(refs.values())))
    for name, tip in sorted(refs.items()):
        store.git("update-ref", "refs/heads/" + name, tip, "0" * 40)
    assert not store.git("remote").strip()
    assert storage.inventory_heads(store)["refs"] == refs
    return store

def runtime(store, revision, path):
    store.git("worktree", "add", "--detach", str(path), revision)
    return path / "distribution/tools"

def installed_check(store, head, source, runtime_path, at):
    """Use exact historical running package, not the candidate's new renderer."""
    cmd = """import json,sys
sys.path.insert(0,sys.argv[1])
import arch_core as c, arch_storage as s
store=s.BareGitStore(sys.argv[2])
head,source,at=sys.argv[3:]
p={n:store.git('show',source+':'+(n if n=='LICENSE' else 'distribution/'+n)).decode() for n in c.PACKAGE_PATHS}
result=s.verify_consumer(store,provider_id=1478127836,repository='vixttha/A.R.C.H-Active-Retired-Continuous-History',
 expected_head=head,expected_inventory=s.inventory_heads(store),source_revision=source,package=p,
 blobs={n:c.git_blob_sha(v) for n,v in p.items()},as_of=at)
assert result['status']=='verified',result
print(json.dumps(result,sort_keys=True))"""
    return json.loads(subprocess.check_output([sys.executable, "-B", "-c", cmd, str(runtime_path),
                                               str(store.directory), head, source, at], timeout=180))

def historical_replay(parent, directory):
    """Pinned .1.1 -> .1.2 upgrade at its historical inventory and saved view time."""
    old = parent.tree(OLD_CANONICAL)
    obs = json.loads(old[OLD_OBSERVATION])
    assert obs["coverage"] == "complete"
    refs = {**obs["refs"], "A.R.C.H": OLD_CANONICAL, OLD_LANE: BASE, "Provenistem": CATALOG}
    assert len(refs) == 30 and refs["main"] == OLD_SOURCE
    # The catalog transition is the single recorded append-only evidence commit.
    assert parent.git("rev-parse", CATALOG+"^").decode().strip() == obs["refs"]["Provenistem"]
    hist = disconnected(parent, directory/"historical.git", refs)
    old_runtime = runtime(parent, OLD_SOURCE, directory/"old-runtime")
    baseline_runtime = runtime(parent, BASE, directory/"baseline-runtime")
    saved = json.loads(old["views/workspace-index.json"])
    assert saved["observation_path"] == OLD_OBSERVATION
    prior = installed_check(hist, OLD_CANONICAL, OLD_SOURCE, old_runtime, saved["generated_at"])
    assert prior["workspace"]["freshness"] == "fresh"
    # Run the complete, original .1.2 verifier unchanged from its pinned
    # worktree. All Git URL reads are mapped to this disconnected historical
    # store; the original verifier clones it again before any writes.
    # Retain the original run's exact evidence; this is a new fixture replay.
    wrapper_dir = directory/"historical-bin"
    wrapper_dir.mkdir()
    real_git = shutil.which("git")
    assert real_git
    wrapper = wrapper_dir/"git"
    wrapper.write_text("#!/bin/bash\nreal="+shlex.quote(real_git)+"\nurl="+shlex.quote(URL)
        +"\nfixture="+shlex.quote(str(hist.directory))
        +'\nargs=()\nfor a in "$@"; do if [[ "$a" == "$url" ]]; then args+=("$fixture"); else args+=("$a"); fi; done\nexec "$real" "\${args[@]}"\n'.replace("\\$", "$"))
    wrapper.chmod(0o755)
    env = {**os.environ, "PATH":str(wrapper_dir)+os.pathsep+os.environ["PATH"],
           "GITHUB_SHA":BASE, "GITHUB_REF":"refs/heads/"+OLD_LANE,
           "GITHUB_REF_NAME":OLD_LANE, "GITHUB_REPOSITORY":R}
    # Fixed observation-relative evaluation instead of today's wall clock.
    # Start after the exact integrated .1.2 source commit and saved view time;
    # monotonically advance synthetic recording times for the isolated writes.
    stamp = parent.git("show","-s","--format=%cI",BASE).decode().strip()
    at = max(core.instant(stamp),core.instant(saved["generated_at"])).isoformat()
    bootstrap = """import datetime,runpy,sys
sys.path.insert(0,sys.argv[1])
import arch_core as c
stamp=datetime.datetime.fromisoformat(sys.argv[2])
def fixture_now():
 global stamp
 stamp+=datetime.timedelta(seconds=1)
 return stamp.isoformat()
c.now=fixture_now
runpy.run_path(sys.argv[3],run_name='__main__')"""
    original_script = baseline_runtime.parent.parent/"tools/verify_library_intelligence.py"
    assert original_script.read_bytes() == parent.git("show",BASE+":tools/verify_library_intelligence.py")
    subprocess.run([sys.executable,"-B","-c",bootstrap,str(baseline_runtime),at,str(original_script)],
                   cwd=baseline_runtime.parent.parent,env=env,check=True,timeout=360)
    assert storage.inventory_heads(hist)["refs"] == refs
    emit("historical_replay", status="PASS", historical_source=BASE,input=OLD_CANONICAL,
         observation=OLD_OBSERVATION,evaluation_time=at,original_verifier_replayed=True,fixture_only=True)
    return baseline_runtime

def validate_catalog(parent, directory, revision):
    parent.git("fetch", "--no-tags", URL, FROZEN, CATALOG, DOSSIER)
    parent.git("merge-base", "--is-ancestor", CATALOG, revision)
    cat = directory/"catalog"
    parent.git("worktree", "add", "--detach", str(cat), revision)
    lib = cat/"provenistem"
    assert json.loads((lib/"DISTRIBUTION-MANIFEST.json").read_text())["version"] == "v0.0.2.32"
    features = sorted((lib/"features/records").glob("*.json"))
    assert len(features) == 12 and len(list((lib/"ideas/records").glob("*.json"))) == 1
    count = 0
    for file in features:
        name = "provenistem/features/records/" + file.name
        old = json.loads(parent.git("show", FROZEN+":"+name))
        current = json.loads(file.read_text())
        assert old["acceptance_criteria"] == current["acceptance_criteria"]
        assert current["release_membership"] == "NOT_ASSERTED"
        count += len(current["acceptance_criteria"])
    assert count == 102
    for command in ("check", "build", "check"):
        subprocess.run([sys.executable, "-B", "tools/library.py", command], cwd=lib, check=True, timeout=120)
    assert not git("status", "--porcelain", cwd=cat).strip()
    assert parent.git("cat-file", "-t", DOSSIER+":provenistem/context/ideas/IDEA-000001.md").strip() == b"blob"
    emit("catalog", status="PASS", ideas=1, features=12, criteria=count, frozen=FROZEN, catalog=revision, historical_dossier=DOSSIER)

def candidate_rehearsal(parent, directory, sha):
    # Replay always uses the pinned pre-.1.3 installation, even if the live
    # canonical ref later advances through a separately authorized adoption.
    pinned = parent.tree(CANONICAL)
    observation_path = json.loads(pinned["views/workspace-index.json"])["observation_path"]
    assert observation_path == "observations/runs/obs_dd90e778541c46aba0c7aa4b23546f14.json"
    observed = json.loads(pinned[observation_path])
    assert observed["coverage"] == "complete" and len(observed["refs"]) == 30
    assert observed["refs"]["main"] == BASE and observed["refs"]["Provenistem"] == CATALOG
    fixture_refs = {**observed["refs"], "main": BASE, "A.R.C.H": CANONICAL, LANE: sha}
    store = disconnected(parent, directory/"candidate.git", fixture_refs)
    old_tree = store.tree(CANONICAL)
    old = {p:old_tree[p] for p in core.PACKAGE_PATHS}
    prior = storage._read_predecessor(old_tree, old)
    assert prior["manifest.json"]["source_revision"] == BASE
    assert blobs(old) == storage.LIBRARY_INTELLIGENCE_PREDECESSOR_BLOBS
    assert prior["config/policy.json"]["observation_mode"] == "manual"
    assert not core.pending_metadata_requests(prior) and not core.pending_rename_requests(prior)
    store.git("merge-base", "--is-ancestor", BASE, sha)
    store.git("update-ref", "refs/heads/main", sha, BASE)
    before = storage.inventory_heads(store)
    package = package_at(store, sha)
    pins = blobs(package)
    assert all(package[p] == old[p] for p in core.SCHEMA_PATHS | {"LICENSE"})
    digest = storage.verify_distribution(package, pins, sha)
    def adoption(q):
        allowed = (q["operation"] == "upgrade" and q["expected_head"] == CANONICAL and
                   q["source_revision"] == sha and q["previous_source"] == BASE and q["package_digest"] == digest)
        return {"request":q,"allowed":allowed,"reference":"isolated exact candidate adoption fixture; no live grant"}
    result = storage.upgrade_consumer(store,provider_id=PID,repository=R,expected_head=CANONICAL,
            expected_inventory=before,source_revision=sha,package=package,blobs=pins,old_package=old,
            actor="isolated fixture",authorization="ordinary candidate rehearsal",rights_reference="same repository fixture",
            recorded_at=core.now(),verifier=adoption)
    assert result["status"] == "upgrade_verified"
    upgraded = store.head()
    after = store.tree(upgraded)
    assert store.tree(CANONICAL) == old_tree
    for p in prior:
        if p in ("manifest.json","repository/repository.json"):
            assert json.loads(after[p]) == {**json.loads(old_tree[p]),"source_revision":sha},p
        else:
            assert after[p] == old_tree[p],p
    receipts = [v["id"] for _,v in core.entries(prior,"operations/requests/") if v["kind"] in ("metadata","canonical_migration")]
    assert len(receipts) == 96
    for rid in receipts:
        assert storage.verify_metadata_receipt(store,expected_head=upgraded,request_id=rid)["historical_commit_tree_verified"]
    def state():
        return storage.load_tree(store.tree(store.head()))
    def verified():
        assert storage.verify_consumer(store,provider_id=PID,repository=R,expected_head=store.head(),
            expected_inventory=storage.inventory_heads(store),source_revision=sha,package=package,blobs=pins,
            as_of=core.now())["status"] == "verified"
    verified()
    emit("upgrade",status="PASS",preserved_records=len(prior)-2,receipts=len(receipts),schemas=len(core.SCHEMA_PATHS),package_blobs=len(pins),main_preview=sha)
    actor = "isolated Workspace fixture"
    auth = "ordinary isolated Workspace rehearsal"
    denied = lambda q: {"request":q,"allowed":False,"reference":"isolated denial"}
    assert storage.refresh_configured_observation(store,provider_id=PID,repository=R,expected_head=upgraded,
        actor=actor,authorization=auth,verifier=denied)["status"] == "manual_mode"
    snapshot = storage.collect_bare_observation(store,provider_id=PID,repository=R,expected_head=upgraded,include_activity=True)
    assert snapshot["coverage"] == "complete" and snapshot["refs"] == storage.inventory_heads(store)["refs"]
    def row(name):
        return next(v for _,v in core.entries(state(),"branches/records/") if v["name"]==name)
    def grant(op,name,tip):
        def verify(q):
            return {"request":q,"allowed":q["operation"]==op and q["expected_head"]==store.head() and
                    q["expected_tip"]==tip and q["branch_id"]==row(name)["id"] and
                    q["actor"]==actor and q["authorization"]==auth,"reference":"isolated fixture only"}
        return verify
    try:
        storage.refresh_observation(store,provider_id=PID,repository=R,expected_head=upgraded,snapshot=snapshot,
            recorded_at=core.now(),actor=actor,authorization=auth,verifier=denied)
    except ValueError:
        pass
    else:
        raise AssertionError("denied observation unexpectedly succeeded")
    assert store.head() == upgraded
    observation = storage.refresh_observation(store,provider_id=PID,repository=R,expected_head=upgraded,snapshot=snapshot,
        recorded_at=core.now(),actor=actor,authorization=auth,verifier=grant("manual_observation","A.R.C.H",upgraded))
    assert observation["status"] == "verified"
    # Reconcile only the explanation of the historical scheduling obligation
    # via an existing context event in the disconnected fixture. No scope
    # release, withdrawal or real host decision is made.
    dog = row("development/self-dogfood")
    assert dog["tip"] == "344f0155e290d8eae54c36fdf1139ac206bfff5e"
    old_context = dog["context"]
    data = core.deepcopy(old_context["data"])
    data["remaining"] = ("Historical .11 AC12 scheduled witness NOT RUN and superseded by owner-approved Option C; "
                         "see run 48279212634 and the pinned manual policy. Live canonical migration and generalized "
                         "provider-side coverage remain unverified. Prior scope obligations remain recorded; "
                         "no whole-scope withdrawal, release or new assignment.")
    data["next_context"] = "Read the preserved scope records and actual issue #3 closure; no recurring task is assigned."
    data["source_references"].append({"revision":dog["tip"],"path":None,
        "reference":"https://github.com/"+R+"/actions/runs/48279212634"})
    stamp = core.now()
    ev = {"source":"Pinned owner-approved Option C policy and historical scope evidence",
          "reference":"https://github.com/"+R+"/blob/"+CANONICAL+"/config/policy.json",
          "revision":dog["tip"],"kind":"host_evidence","recorded_at":stamp}
    context = storage.publish_receipted_metadata(store,operation="context_decision",provider_id=PID,repository=R,
        branch_id=dog["id"],expected_head=store.head(),expected_tip=dog["tip"],actor=actor,authorization=auth,
        verifier=grant("context_decision","development/self-dogfood",dog["tip"]),
        expected_previous=old_context["event_id"],data=data,reason="Isolated revision-bound explanation; no blocker disposition",evidence=[ev],recorded_at=stamp)
    assert context["status"] == "verified"
    final = store.head()
    st = state()
    view = core.workspace_view(st,final,core.now())
    assert any(x["name"] == LANE for x in view["unresolved"])
    assert not any(x["name"] == LANE for x in view["participating"])
    assert all(e["status"] == "completed_checkpoint" for x in view["participating"] for e in x["continuation"] if e["scope_path"] in {s["path"] for s in x["scopes"] if s["scope_status"]=="current"})
    assert {x["name"] for x in view["participating"]} == {"development/v0.0.1.1","development/v0.0.1.2"}
    old_row = next(x for x in view["unresolved"] if x["branch_id"]==dog["id"])
    assert len([s for s in old_row["scopes"] if s["scope_status"]=="outstanding"]) == 2
    final_tree = store.tree(final)
    markdown = final_tree["views/WORKSPACE.md"]
    assert "No actionable implementation continuation" in markdown
    assert "superseded by owner" in markdown
    assert "generalized" in markdown
    assert "## Recorded relationships" in markdown
    assert all(st[p] == v for p,v in core.entries(prior,"workspace/"))
    assert all(final_tree[p] == old_tree[p] for p in old_tree if p.startswith(("history/","operations/","observations/","workspace/","reports/")))
    assert storage.verify_metadata_receipt(store,expected_head=final,request_id=context["request_id"])["historical_commit_tree_verified"]
    assert storage.inventory_heads(store)["refs"] == {**before["refs"],"A.R.C.H":final}
    assert st["config/policy.json"] == prior["config/policy.json"]
    verified()
    emit("workspace",status="PASS",participants=len(view["participating"]),unresolved=len(view["unresolved"]),
         historical_obligations_preserved=True,completed_not_assigned=True,manual_no_write=True,denied_no_write=True,
         context_fixture_receipt=context["request_id"],live_context_changed=False)
    # The proposed integration is exactly the same fast-forward commit/tree,
    # not a new merge commit. Run the suite again at that isolated preview.
    preview = directory/"preview"
    store.git("worktree","add","--detach",str(preview),sha)
    assert git("rev-parse","HEAD",cwd=preview).decode().strip() == sha
    assert storage.inventory_heads(store)["refs"]["main"] == sha
    subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-v"],cwd=preview,check=True,timeout=240)
    emit("preview",status="PASS",commit=sha,tree=store.git("rev-parse",sha+"^{tree}").decode().strip(),isolated=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--historical-only",action="store_true")
    args = parser.parse_args()
    sha = os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"] == R
    assert git("rev-parse","HEAD",cwd=ROOT).decode().strip() == sha
    with tempfile.TemporaryDirectory() as d:
        directory = Path(d)
        path = directory/"live.git"
        git("clone","--bare","--no-tags","--quiet",URL,str(path))
        git("--git-dir="+str(path),"remote","remove","origin")
        parent = storage.BareGitStore(path)
        refs = storage.inventory_heads(parent)["refs"]
        assert not parent.git("remote").strip()
        assert refs == remote_refs(), "initial inventory changed"
        baseline_runtime = historical_replay(parent,directory)
        if not args.historical_only:
            assert os.environ["GITHUB_REF"] in ("refs/heads/"+LANE,"refs/heads/main")
            assert refs[LANE] == sha and refs["main"] in (BASE,sha)
            if os.environ["GITHUB_REF"] != "refs/heads/main":
                assert refs["Provenistem"] == CATALOG and refs["A.R.C.H"] == CANONICAL
            parent.git("merge-base", "--is-ancestor", CATALOG, refs["Provenistem"])
            live_head = refs["A.R.C.H"]
            live_source = json.loads(parent.tree(live_head)["manifest.json"])["source_revision"]
            assert live_source in (BASE,sha), "unsupported current installed source; reconcile"
            current_runtime = baseline_runtime if live_source==BASE else ROOT/"distribution/tools"
            current = installed_check(parent,live_head,live_source,current_runtime,core.now())
            emit("current_readback",status="PASS",head=live_head,source=live_source,
                 health=current["operational_health"],observation_required=current["observation_required"])
            candidate_rehearsal(parent,directory,sha)
            validate_catalog(parent,directory,refs["Provenistem"])
            assert all("schedule:" not in p.read_text() for p in (ROOT/".github/workflows").glob("*.yml"))
        assert remote_refs() == refs, "provider inventory changed during verification"
        emit("FINAL",status="PASS",candidate=sha,remote_write=False,release=False,historical_only=args.historical_only)

if __name__ == "__main__":
    main()
