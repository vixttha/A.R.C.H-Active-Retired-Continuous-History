"""Ordinary consolidation verification; all publication is disconnected."""
import json
import os
import posixpath
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from verify_workspace_intelligence import (ROOT, R, PID, URL, CATALOG, core, storage,
    git, package_at, blobs, remote_refs, disconnected, runtime, installed_check, validate_catalog)
from verify_operational_reliability import links
from historical_replay_coordinator import (run_historical_replay_coordinator,
    verify_all_predecessors, verify_catalog_identity)

BASE = "bb83501c4519a69084a02c4f88edb57e5949c197"
CANONICAL = "6ea952716d6e43541179594082b04485fb0f7d31"
OBS = "observations/runs/obs_9d98f197499b422398cbb126855fb48a.json"
LANE = "development/v0.0.1.8"


def emit(stage, **fields):
    print("ARCH_CONSOLIDATION " + json.dumps({"stage": stage, **fields}, sort_keys=True), flush=True)


def candidate(parent, directory, sha, historical):
    store = disconnected(parent, directory / "candidate.git", {**historical, LANE: sha})
    original = store.tree(CANONICAL)
    old = package_at(store, BASE)
    prior = storage._read_predecessor(original, old)
    # The 461 count was the pre-.1.7 upgrade baseline. The current .1.7
    # production tree contains 478 canonical paths, including manifest and
    # repository binding; the other 476 paths are preserved byte-for-byte.
    assert len(prior) == 478
    assert prior["manifest.json"]["source_revision"] == BASE
    assert blobs(old) == storage.RELIABILITY_PREDECESSOR_BLOBS
    assert len(storage.SUPPORTED_PREDECESSOR_BLOBS) == 15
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
        allowed = (q["operation"] == "upgrade" and q["expected_head"] == CANONICAL
                   and q["source_revision"] == sha and q["previous_source"] == BASE and q["package_digest"] == digest)
        return {"request": q, "allowed": allowed, "reference": "isolated consolidation fixture only"}
    result = storage.upgrade_consumer(store, provider_id=PID, repository=R, expected_head=CANONICAL,
        expected_inventory=before, source_revision=sha, package=package, blobs=pins, old_package=old,
        actor="isolated fixture", authorization="ordinary consolidation rehearsal",
        rights_reference="same repository fixture", recorded_at=core.now(), verifier=grant)
    assert result["status"] == "upgrade_verified"
    head = store.head()
    after = store.tree(head)
    for p in prior:
        if p in ("manifest.json", "repository/repository.json"):
            assert json.loads(after[p]) == {**json.loads(original[p]), "source_revision": sha}, p
        else:
            assert after[p] == original[p], p
    assert store.tree(CANONICAL) == original
    requests = list(core.entries(prior, "operations/requests/"))
    receipt_records = list(core.entries(prior, "operations/receipts/"))
    receipts = [v["id"] for _, v in requests if v["kind"] in ("metadata", "canonical_migration")]
    assert len(requests) == 116
    assert len(receipt_records) == 117
    assert len(receipts) == 115
    for rid in receipts:
        assert storage.verify_metadata_receipt(store, expected_head=head, request_id=rid)["historical_commit_tree_verified"]
    verified = storage.verify_consumer(store, provider_id=PID, repository=R, expected_head=head,
        expected_inventory=storage.inventory_heads(store), source_revision=sha, package=package, blobs=pins, as_of=core.now())
    assert verified["status"] == "verified", verified
    assert prior["config/policy.json"]["observation_mode"] == "manual"
    emit("upgrade", status="PASS", preserved_canonical_files=len(prior), preserved_record_paths=len(prior)-2, requests=len(requests), receipt_records=len(receipt_records), metadata_receipts=len(receipts), schemas=9, package_blobs=15, predecessors=15)
    state = storage.load_tree(after)
    snapshot = core.deepcopy(state)
    saved = json.loads(after["views/branch-index.json"])
    view = json.loads(after["views/workspace-index.json"])
    assert saved["counts"]["total"] == 35 and not saved["investigation"]["pending"]
    assert saved["investigation"]["request_count"] == 116 and saved["investigation"]["receipt_count"] == 117
    assert view["installed_source_revision"] == sha
    assert core.generate_views(state,CANONICAL,saved["generated_at"]) == {p:after[p] for p in storage.VIEW_PATHS}
    for p in ("views/REPOSITORY-OVERVIEW.md","views/WORKSPACE.md"):
        links(after,p)
    stamp = core.now()
    ops = core.operation_history(state,head,stamp,limit=1000)
    assert ops["match_count"] == 116 and len(ops["operations"]) == 116
    assert sum(len(operation["receipts"]) for operation in ops["operations"]) == 117
    rename = next(operation for operation in ops["operations"] if operation["kind"] == "rename")
    assert rename["destination"] == "arch-validation/native-integrated-v0.0.0.9"
    assert rename["receipts"][-1]["record"]["new_tip"] == rename["expected_tip"]
    full = core.route_workspace(state,head,stamp,include_unresolved=True)
    compact = core.route_workspace(state,head,stamp,include_unresolved=True,compact=True,explain=True)
    assert [r["branch_id"] for r in full["branches"]] == [r["branch_id"] for r in compact["branches"]]
    assert [r["id"] for r in full["library_matches"]] == [r["id"] for r in compact["library_matches"]]
    assert all(not r["execution_authorized"] for r in compact["branches"])
    assert len(core.json_text(compact)) < len(core.json_text(full))
    paged = core.route_workspace(state,head,stamp,include_unresolved=True,compact=True,explain=True,offset=2,library_offset=1,limit=3)
    assert paged["branches"] == compact["branches"][2:5] and paged["library_matches"] == compact["library_matches"][1:4]
    timeline = core.historical_timeline(state,head,stamp,limit=1000)
    assert all(e["path"] in state and all(l["path"] in state for l in e["links"]) for e in timeline["events"])
    row = next(r for r in compact["branches"] if r["name"]=="development/v0.0.1.7")
    assert row["disposition"]=="Unknown" and row["effective_membership"]=="Unresolved"
    source = storage.inspect_historical_source(store,source_head=head,branch_id=row["branch_id"],revision=BASE,recorded_at=stamp,path="VERSION")
    assert source["file"]["content"].strip()=="v0.0.1.7" and not source["execution_authorized"]
    assert state == snapshot and store.head()==head and storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":head}
    emit("navigation",status="PASS", branches=35, history=timeline["match_count"], no_mutation=True, exact_links=True)
    preview=directory/"preview"
    store.git("worktree","add","--detach",str(preview),sha)
    assert git("rev-parse","HEAD",cwd=preview).decode().strip()==sha
    assert storage.inventory_heads(store)["refs"]["main"]==sha
    subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-v"],cwd=preview,check=True,timeout=300)
    emit("preview",status="PASS",commit=sha,tree=store.git("rev-parse",sha+"^{tree}").decode().strip(),isolated=True)


def main():
    sha=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==R and os.environ["GITHUB_REF"] in ("refs/heads/"+LANE,"refs/heads/main")
    assert git("rev-parse","HEAD",cwd=ROOT).decode().strip()==sha
    with tempfile.TemporaryDirectory() as d:
        directory=Path(d)
        path=directory/"live.git"
        git("clone","--bare","--no-tags","--quiet",URL,str(path))
        git("--git-dir="+str(path),"remote","remove","origin")
        parent=storage.BareGitStore(path)
        refs=storage.inventory_heads(parent)["refs"]
        assert refs==remote_refs() and refs.get(LANE)==sha and refs["main"] in (BASE,sha)
        assert refs["Provenistem"]==CATALOG
        saved=parent.tree(CANONICAL)
        view=json.loads(saved["views/workspace-index.json"])
        assert view["observation_path"]==OBS
        observation=json.loads(saved[OBS])
        historical={**observation["refs"],"A.R.C.H":CANONICAL}
        assert observation["coverage"]=="complete" and len(historical)==35 and historical["main"]==BASE
        live_head=refs["A.R.C.H"]
        live_source=json.loads(parent.tree(live_head)["manifest.json"])["source_revision"]
        assert live_source in (BASE,sha)
        if os.environ["GITHUB_REF"]!="refs/heads/main" or live_source==BASE:
            assert live_head==CANONICAL and refs=={**historical,LANE:sha,"main":refs["main"]}
        prior=runtime(parent,BASE,directory/"current-predecessor-runtime")
        current=installed_check(parent,live_head,live_source,prior if live_source==BASE else ROOT/"distribution/tools",core.now())
        emit("current_readback",status="PASS",source=live_source,head=live_head,health=current["operational_health"])
        verify_all_predecessors(parent, emit)
        run_historical_replay_coordinator(parent,directory,historical,view["generated_at"],emit)
        candidate(parent,directory,sha,historical)
        validate_catalog(parent,directory,refs["Provenistem"])
        verify_catalog_identity(parent,refs["Provenistem"],emit)
        assert all("schedule:" not in p.read_text() for p in (ROOT/".github/workflows").glob("*.yml"))
        assert remote_refs()==refs, "live inventory changed; revalidate, never retry a write"
        emit("FINAL",status="PASS",candidate=sha,remote_write=False,release=False,
             predecessor_packages=15,historical_milestones=6,features=12,criteria=102)


if __name__=="__main__":
    main()
