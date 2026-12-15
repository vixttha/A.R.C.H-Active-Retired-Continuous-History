"""Ordinary lifecycle milestone rehearsal using only disconnected Git stores."""
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

from verify_workspace_intelligence import (ROOT, R, PID, URL, CATALOG, core, storage,
    git, package_at, blobs, remote_refs, disconnected, runtime, installed_check, validate_catalog)

BASE = "6bb1751735a116a28b05ff08e76f691974eb199a"
CANONICAL = "a3076c941ed1870fe3e09effeabc85328733d3f5"
OBS = "observations/runs/obs_4c77189144c143aba6343e9a79593ade.json"
LANE = "development/v0.0.1.5"


def emit(stage, **fields):
    print("ARCH_LIFECYCLE " + json.dumps({"stage": stage, **fields}, sort_keys=True), flush=True)


def prior_replay(parent, directory, refs, at):
    fixture = disconnected(parent, directory / "history.git", refs)
    prior = runtime(parent, BASE, directory / "prior-runtime")
    script = prior.parent.parent / "tools/verify_historical_intelligence.py"
    assert script.read_bytes() == parent.git("show", BASE + ":tools/verify_historical_intelligence.py")
    wrapper_dir = directory / "historical-bin"
    wrapper_dir.mkdir()
    wrapper = wrapper_dir / "git"
    real = shutil.which("git")
    assert real
    wrapper.write_text("#!/bin/bash\nreal=" + shlex.quote(real) + "\nurl=" + shlex.quote(URL)
        + "\nfixture=" + shlex.quote(str(fixture.directory))
        + '\nargs=()\nfor a in "$@"; do if [[ "$a" == "$url" ]]; then args+=("$fixture"); else args+=("$a"); fi; done\nexec "$real" "${args[@]}"\n')
    wrapper.chmod(0o755)
    env = {**os.environ, "PATH": str(wrapper_dir) + os.pathsep + os.environ["PATH"],
           "GITHUB_SHA": BASE, "GITHUB_REF": "refs/heads/main", "GITHUB_REF_NAME": "main", "GITHUB_REPOSITORY": R}
    # Pin the historical driver's clock only. The prior driver already scopes
    # older test clocks; its ordinary child suites retain their own fixture strategy.
    bootstrap = """import datetime, runpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[3]).parent))
sys.path.insert(0,sys.argv[1])
import arch_core as c
stamp=datetime.datetime.fromisoformat(sys.argv[2])
def fixture_now():
 global stamp
 stamp+=datetime.timedelta(seconds=1)
 return stamp.isoformat()
c.now=fixture_now
script=sys.argv[3]
sys.argv=[script]
runpy.run_path(script,run_name='__main__')"""
    subprocess.run([sys.executable, "-B", "-c", bootstrap, str(prior), at, str(script)],
                   cwd=script.parent.parent, env=env, check=True, timeout=1200)
    assert storage.inventory_heads(fixture)["refs"] == refs
    emit("historical_replay", status="PASS", source=BASE, canonical=CANONICAL, observation=OBS, evaluation_time=at)


def candidate(parent, directory, sha, refs):
    store = disconnected(parent, directory / "candidate.git", {**refs, LANE: sha})
    original = store.tree(CANONICAL)
    old = {p: original[p] for p in core.PACKAGE_PATHS}
    prior = storage._read_predecessor(original, old)
    assert prior["manifest.json"]["source_revision"] == BASE
    assert blobs(old) == storage.HISTORICAL_INTELLIGENCE_PREDECESSOR_BLOBS
    assert len(storage.SUPPORTED_PREDECESSOR_BLOBS) == 12
    assert not core.pending_metadata_requests(prior) and not core.pending_rename_requests(prior)
    store.git("merge-base", "--is-ancestor", BASE, sha)
    store.git("update-ref", "refs/heads/main", sha, BASE)
    before = storage.inventory_heads(store)
    package = package_at(store, sha)
    pins = blobs(package)
    assert len(pins) == 15 and len(core.SCHEMA_PATHS) == 9
    assert all(package[p] == old[p] for p in core.SCHEMA_PATHS | {"LICENSE"})
    digest = storage.verify_distribution(package, pins, sha)
    def grant(q):
        allowed = (q["operation"] == "upgrade" and q["expected_head"] == CANONICAL and
                   q["source_revision"] == sha and q["previous_source"] == BASE and q["package_digest"] == digest)
        return {"request": q, "allowed": allowed, "reference": "isolated candidate fixture only"}
    result = storage.upgrade_consumer(store, provider_id=PID, repository=R, expected_head=CANONICAL,
        expected_inventory=before, source_revision=sha, package=package, blobs=pins, old_package=old,
        actor="isolated fixture", authorization="ordinary lifecycle rehearsal", rights_reference="same repository fixture",
        recorded_at=core.now(), verifier=grant)
    assert result["status"] == "upgrade_verified"
    head = store.head()
    after = store.tree(head)
    for p in prior:
        expected = {**json.loads(original[p]), "source_revision": sha} if p in ("manifest.json", "repository/repository.json") else None
        if expected is not None:
            assert json.loads(after[p]) == expected, p
        else:
            assert after[p] == original[p], p
    assert store.tree(CANONICAL) == original
    receipts = [v["id"] for _, v in core.entries(prior, "operations/requests/") if v["kind"] in ("metadata", "canonical_migration")]
    assert len(receipts) == 106
    for rid in receipts:
        assert storage.verify_metadata_receipt(store, expected_head=head, request_id=rid)["historical_commit_tree_verified"]
    assert storage.verify_consumer(store, provider_id=PID, repository=R, expected_head=head,
        expected_inventory=storage.inventory_heads(store), source_revision=sha, package=package, blobs=pins,
        as_of=core.now())["status"] == "verified"
    emit("upgrade", status="PASS", preserved_records=len(prior)-2, receipts=len(receipts), schemas=9, package_blobs=15)
    state = storage.load_tree(after)
    stamp = core.now()
    snapshot = core.deepcopy(state)
    ops = core.operation_history(state, head, stamp, limit=1000)
    assert ops["match_count"] == 107
    assert sum(len(op["receipts"]) for op in ops["operations"]) == 108
    assert [op for i in range(0,107,17) for op in core.operation_history(state,head,stamp,offset=i,limit=17)["operations"]] == ops["operations"]
    assert all(op["outcome"] == "verified" and not op["execution_authorized"] for op in ops["operations"])
    assert not core.operation_history(state, head, stamp, outcomes=["pending","unresolved"])["operations"]
    rename = next(op for op in ops["operations"] if op["kind"] == "rename")
    assert rename["destination"] == "arch-validation/native-integrated-v0.0.0.9"
    assert rename["receipts"][-1]["record"]["new_tip"] == rename["expected_tip"]
    lane = next(v for _,v in core.entries(state,"branches/records/") if v["name"] == "development/v0.0.1.4")
    dep = core.dependency_review_context(state,head,stamp,lane["id"],tree=store.git("rev-parse",BASE+"^{tree}").decode().strip())
    assert set(dep["checks"]) == set(core.DEPENDENCY_CHECKS) and not dep["retirement_clearance"]
    assert not dep["execution_authorized"]
    # Use the existing isolated observation path to create a fresh, exact view
    # of the candidate fixture. No provider effects or real classifications.
    def observed_grant(q):
        return {"request": q, "allowed": q["required_role"] == "Operator", "reference": "isolated fixture only"}
    # Existing production state may be older than seven days: inspect history
    # first, then refresh only the disconnected copy for lifecycle simulation.
    observed = storage.refresh_observation(store, expected_head=head, provider_id=PID, repository=R,
        snapshot={"refs":storage.inventory_heads(store)["refs"],"pages":1,"coverage":"complete","limitations":[]},
        actor="isolated fixture",authorization="fixture only",recorded_at=core.now(),verifier=observed_grant)
    fixture_head = observed["candidate"]
    st = storage.load_tree(store.tree(fixture_head))
    at = core.now()
    row = core.inspect_library_record(st,fixture_head,at,lane["id"])
    tip = row["tip"]
    tree = store.git("rev-parse",tip+"^{tree}").decode().strip()
    previous = core.lifecycle_events(st,lane["id"])
    membership = core.latest_memberships(st).get(lane["id"])
    review = {"tip":tip,"tree":tree,"recorded_at":at,"coverage":"complete","limitations":[],
              "checks":{k:{"outcome":"clear","reference":"synthetic review for disconnected rehearsal only"} for k in core.DEPENDENCY_CHECKS}}
    evidence = [{"source":"fixture","reference":"isolated rehearsal","revision":tip,"kind":"owner_declaration","recorded_at":at}]
    proposal = dict(provider_id=PID,repository=R,expected_head=fixture_head,branch_id=lane["id"],
                    expected_tip=tip,expected_tree=tree,expected_previous=previous[-1]["id"] if previous else None,
                    changes={"disposition":"Retired"},actor="isolated fixture",authorization="fixture only",
                    reason="isolated rehearsal",evidence=evidence,recorded_at=at,dependency_review=review,
                    preservation_plan="retain exact ref and history",expected_membership=membership["id"] if membership else None)
    local_before=storage.inventory_heads(store)
    preflight=storage.inspect_lifecycle_preflight(store,operation="retirement",**proposal)
    assert preflight["status"]=="recorded_prerequisites_satisfied",preflight
    assert preflight["host_readback"]=="local_ref_and_tree_verified" and not preflight["execution_authorized"]
    blocked=storage.inspect_lifecycle_preflight(store,operation="retirement",**{**proposal,"expected_tree":"0"*40})
    assert blocked["status"]=="blocked"
    retired=core.prepare_lifecycle_decision(st,kind="retirement",**proposal)
    event=core.lifecycle_events(retired,lane["id"])[-1]
    assert retired[row["record_path"]]["tip"]==tip and core.latest_memberships(retired)[lane["id"]]["state"]=="Not Participating"
    timeline=core.historical_timeline(retired,fixture_head,at,branch_id=lane["id"],kinds=["retirement"])
    assert any(l["relation"]=="retirement_withdrawal" for e in timeline["events"] for l in e["links"])
    resumed=core.prepare_lifecycle_decision(retired,provider_id=PID,repository=R,expected_head=fixture_head,
        branch_id=lane["id"],expected_tip=tip,expected_tree=tree,expected_previous=event["id"],
        kind="reinstatement",changes={"disposition":"Active"},actor="isolated fixture",authorization="fixture only",
        reason="isolated rehearsal",evidence=evidence,recorded_at=core.now(),retirement_id=event["id"])
    assert core.latest_memberships(resumed)[lane["id"]]["state"]=="Not Participating"
    assert resumed["history/events/"+event["id"]+".json"]==event
    assert state==snapshot and store.head()==fixture_head and storage.inventory_heads(store)==local_before
    assert "## Lifecycle investigation" in after["views/REPOSITORY-OVERVIEW.md"] and "## Lifecycle investigation" in after["views/WORKSPACE.md"]
    emit("lifecycle",status="PASS",operation_requests=ops["match_count"],receipt_records=108,
         historical_native_rename=True,read_only_preflight=True,isolated_retirement_reinstatement=True,
         nine_dependency_categories=True,automatic_retry=False)
    preview=directory/"preview"
    store.git("worktree","add","--detach",str(preview),sha)
    assert git("rev-parse","HEAD",cwd=preview).decode().strip()==sha
    assert storage.inventory_heads(store)["refs"]["main"]==sha
    subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-v"],cwd=preview,check=True,timeout=300)
    emit("preview",status="PASS",commit=sha,tree=store.git("rev-parse",sha+"^{tree}").decode().strip(),isolated=True)


def main():
    sha = os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"] == R and os.environ["GITHUB_REF"] in ("refs/heads/"+LANE,"refs/heads/main")
    assert git("rev-parse","HEAD",cwd=ROOT).decode().strip()==sha
    with tempfile.TemporaryDirectory() as d:
        directory=Path(d)
        path=directory/"live.git"
        git("clone","--bare","--no-tags","--quiet",URL,str(path))
        git("--git-dir="+str(path),"remote","remove","origin")
        parent=storage.BareGitStore(path)
        refs=storage.inventory_heads(parent)["refs"]
        assert refs==remote_refs() and refs[LANE]==sha and refs["main"] in (BASE,sha)
        assert refs["Provenistem"]==CATALOG
        live_head=refs["A.R.C.H"]
        live_source=json.loads(parent.tree(live_head)["manifest.json"])["source_revision"]
        assert live_source in (BASE,sha)
        saved=parent.tree(CANONICAL)
        old_view=json.loads(saved["views/workspace-index.json"])
        assert old_view["observation_path"]==OBS
        observation=json.loads(saved[OBS])
        historical={**observation["refs"],"A.R.C.H":CANONICAL}
        assert len(historical)==32 and historical["main"]==BASE
        if os.environ["GITHUB_REF"]!="refs/heads/main" or live_source==BASE:
            assert live_head==CANONICAL and refs=={**historical,LANE:sha,"main":refs["main"]}
        prior=runtime(parent,BASE,directory/"current-predecessor-runtime")
        current=installed_check(parent,live_head,live_source,prior if live_source==BASE else ROOT/"distribution/tools",core.now())
        emit("current_readback",status="PASS",source=live_source,head=live_head,health=current["operational_health"])
        prior_replay(parent,directory,historical,old_view["generated_at"])
        candidate(parent,directory,sha,historical)
        validate_catalog(parent,directory,refs["Provenistem"])
        assert all("schedule:" not in p.read_text() for p in (ROOT/".github/workflows").glob("*.yml"))
        assert remote_refs()==refs
        emit("FINAL",status="PASS",candidate=sha,remote_write=False,release=False)


if __name__=="__main__":
    main()
