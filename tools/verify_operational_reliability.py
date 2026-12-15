"""Ordinary operational reliability milestone rehearsal using only disconnected Git stores."""
import json
import re
import posixpath
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

from verify_workspace_intelligence import (ROOT, R, PID, URL, CATALOG, core, storage,
    git, package_at, blobs, remote_refs, disconnected, runtime, installed_check, validate_catalog)

BASE = "d0db55309d899c062eabe78b4e20bd6f1c1d0b83"
CANONICAL = "7f66b154c5e0e434ca9479876187430de062bda3"
OBS = "observations/runs/obs_05d15d2deff04bc8b7ca1210b8052d2b.json"
LANE = "development/v0.0.1.7"


def emit(stage, **fields):
    print("ARCH_RELIABILITY " + json.dumps({"stage": stage, **fields}, sort_keys=True), flush=True)


def prior_replay(parent, directory, refs, at):
    fixture = disconnected(parent, directory / "history.git", refs)
    prior = runtime(parent, BASE, directory / "prior-runtime")
    script = prior.parent.parent / "tools/verify_usability.py"
    assert script.read_bytes() == parent.git("show", BASE + ":tools/verify_usability.py")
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
                   cwd=script.parent.parent, env=env, check=True, timeout=2000)
    assert storage.inventory_heads(fixture)["refs"] == refs
    emit("historical_replay", status="PASS", source=BASE, canonical=CANONICAL, observation=OBS, evaluation_time=at)


def links(files, path):
    for target in re.findall(r"\]\(([^)]+)\)", files[path]):
        if "://" in target or target.startswith("#"):
            continue
        target = target.split("#", 1)[0]
        if not target:
            continue
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
        assert resolved in files or any(p.startswith(resolved+"/") for p in files), (path,target,resolved)


def candidate(parent, directory, sha, refs):
    store = disconnected(parent, directory / "candidate.git", {**refs, LANE: sha})
    original = store.tree(CANONICAL)
    old = {p: original[p] for p in core.PACKAGE_PATHS}
    prior = storage._read_predecessor(original, old)
    assert prior["manifest.json"]["source_revision"] == BASE
    assert blobs(old) == storage.USABILITY_PREDECESSOR_BLOBS
    assert len(storage.SUPPORTED_PREDECESSOR_BLOBS) == 14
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
        return {"request": q, "allowed": allowed, "reference": "isolated usability fixture only"}
    diagnostic_args=dict(provider_id=PID,repository=R,previous_head=CANONICAL,
        expected_inventory=before,source_revision=sha,package=package,blobs=pins)
    assert storage.inspect_adoption_progress(store,expected_head=CANONICAL,as_of=core.now(),**diagnostic_args)["status"]=="previous_package"
    result = storage.upgrade_consumer(store, provider_id=PID, repository=R, expected_head=CANONICAL,
        expected_inventory=before, source_revision=sha, package=package, blobs=pins, old_package=old,
        actor="isolated fixture", authorization="ordinary usability rehearsal", rights_reference="same repository fixture",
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
    assert len(receipts) == 112
    for rid in receipts:
        assert storage.verify_metadata_receipt(store, expected_head=head, request_id=rid)["historical_commit_tree_verified"]
    verified = storage.verify_consumer(store, provider_id=PID, repository=R, expected_head=head,
        expected_inventory=storage.inventory_heads(store), source_revision=sha, package=package, blobs=pins,
        as_of=core.now())
    assert verified["status"] == "verified", verified
    assert after["config/policy.json"] == original["config/policy.json"]
    emit("upgrade", status="PASS", preserved_records=len(prior)-2, receipts=len(receipts), schemas=9, package_blobs=15, predecessors=14)
    diagnostic=storage.inspect_adoption_progress(store,expected_head=head,as_of=core.now(),**diagnostic_args)
    assert diagnostic["status"]=="package_installed_observation_required" and not diagnostic["closure_verified"], diagnostic
    state = storage.load_tree(after)
    snapshot = core.deepcopy(state)
    stamp = core.now()
    # Read saved evidence at its own generation time; no inferred live facts.
    saved = json.loads(after["views/branch-index.json"])
    at = saved["generated_at"]
    view = json.loads(after["views/workspace-index.json"])
    assert saved["installed_source_revision"] == sha == view["installed_source_revision"]
    assert saved["source_head"] == CANONICAL == view["source_head"] and head != CANONICAL
    assert saved["counts"]["total"] == 34 and saved["investigation"]["request_count"] == 113
    assert saved["investigation"]["receipt_count"] == 114 and not saved["investigation"]["pending"]
    assert view["counts"] == {"participating":4,"not_participating":0,"unresolved":30} or view["freshness"] == "stale"
    assert core.generate_views(state,CANONICAL,at) == {p:after[p] for p in storage.VIEW_PATHS}
    for p in ("views/REPOSITORY-OVERVIEW.md","views/WORKSPACE.md"):
        links(after,p)
        assert "Projection input head: "+CANONICAL in after[p]
        assert "Installed source revision: "+sha in after[p]
        assert "Reading grants no write authority" in after[p]
        assert "Live inventory: unverified by saved view" in after[p]
        assert "Operation receipts" in after[p]
    # Entry point only depends on repository-native links, not Python.
    for p in ("README.md","AGENTS.md","tools/README.md"):
        # Existing historical source docs can mention optional files; verify the actual
        # quickstart paths separately, without treating uninitialized paths as absent.
        assert p in after
    for p in ("manifest.json","config/policy.json","views/REPOSITORY-OVERVIEW.md","views/WORKSPACE.md",
              "views/branch-index.json","views/workspace-index.json"):
        assert p in after and p in after["README.md"] + after["AGENTS.md"] + after["views/REPOSITORY-OVERVIEW.md"] + after["views/WORKSPACE.md"]
    discover = storage.discover_installation({"coverage":"complete","refs":storage.inventory_heads(store)["refs"],"pages":1,"limitations":[]},
        lambda rev:json.loads(store.tree(rev)["manifest.json"]),provider_id=PID,repository=R)
    assert discover.get("head")==head and discover.get("status") not in ("unavailable","not_found","collision"), discover
    assert storage.discover_installation({"coverage":"partial","refs":{"main":sha},"pages":1,"limitations":["not visible"]},provider_id=PID,repository=R)["status"]=="unavailable"
    # Freshness is independent of historic replay: use saved .1.5 input for the
    # equivalent query and compare current output without refreshing the host.
    full = core.route_workspace(state,head,stamp,query="",include_unresolved=True)
    compact = core.route_workspace(state,head,stamp,query="",include_unresolved=True,compact=True,explain=True)
    assert [r["branch_id"] for r in full["branches"]] == [r["branch_id"] for r in compact["branches"]]
    assert [r["id"] for r in full["library_matches"]] == [r["id"] for r in compact["library_matches"]]
    assert len(core.json_text(compact)) < len(core.json_text(full))
    assert all(not r["execution_authorized"] for r in compact["branches"])
    exact = core.route_workspace(state,head,stamp,query="Human & Agent Usability",include_unresolved=True,compact=True,explain=True)
    lane = next(r for r in compact["branches"] if r["name"]=="development/v0.0.1.6")
    assert lane["disposition"]=="Unknown" and lane["effective_membership"]=="Unresolved"
    assert any(r["branch_id"]==lane["branch_id"] for r in exact["branches"])
    for r in exact["branches"]+exact["library_matches"]:
        assert all(hit["path"] in state for hit in r["match_explanation"]["evidence"])
    paged = core.route_workspace(state,head,stamp,include_unresolved=True,compact=True,explain=True,offset=2,library_offset=1,limit=3)
    assert paged["branches"]==compact["branches"][2:5] and paged["library_matches"]==compact["library_matches"][1:4]
    dog = next(r for r in compact["branches"] if r["name"]=="development/self-dogfood")
    assert len([s for s in dog["scopes"] if s["scope_status"]=="outstanding"])==2
    assert all(e["status"]!="recorded_continuation" for e in dog["continuation"])
    ops = core.operation_history(state,head,stamp,limit=1000)
    assert ops["match_count"]==113 and sum(len(o["receipts"]) for o in ops["operations"])==114
    rename=next(o for o in ops["operations"] if o["kind"]=="rename")
    assert rename["destination"]=="arch-validation/native-integrated-v0.0.0.9"
    assert rename["receipts"][-1]["record"]["new_tip"]==rename["expected_tip"]
    timeline=core.historical_timeline(state,head,stamp,limit=1000)
    assert timeline["match_count"]==sum(len(list(core.entries(state,p))) for p in ("history/events/","observations/runs/","workspace/memberships/","workspace/scopes/","reports/proposals/","operations/requests/","operations/receipts/"))
    assert all(e["path"] in state and all(l["path"] in state for l in e["links"]) for e in timeline["events"])
    source=storage.inspect_historical_source(store,source_head=head,branch_id=lane["branch_id"],revision=BASE,recorded_at=stamp,path="VERSION")
    assert source["file"]["content"].strip()=="v0.0.1.6" and not source["execution_authorized"]
    assert state==snapshot and store.head()==head and storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":head}
    emit("usability",status="PASS",branches=34,history=timeline["match_count"],requests=113,receipt_records=114,
         full_route_bytes=len(core.json_text(full).encode()),compact_route_bytes=len(core.json_text(compact).encode()),
         exact_links=True,independent_pagination=True,authority=False,prior_scopes=2,no_mutation=True)
    assert storage.inspect_observation_health(store,provider_id=PID,repository=R,expected_head=head,as_of=stamp)["pending_operation_paths"]==[]
    last=next(r["id"] for _,r in core.entries(state,"operations/requests/") if r["kind"]=="metadata" and core.latest_operation_receipts(state)[r["id"]]["outcome"]=="verified")
    terminal=storage.inspect_metadata_reconciliation(store,request_id=last,expected_head=head)
    assert terminal["status"]=="terminal" and terminal["recorded_outcome"]=="verified" and not terminal["automatic_retry"]
    assert storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":head}
    emit("diagnostics",status="PASS",adoption_stage=diagnostic["status"],terminal_receipt=last,no_mutation=True)
    preview=directory/"preview"
    store.git("worktree","add","--detach",str(preview),sha)
    assert git("rev-parse","HEAD",cwd=preview).decode().strip()==sha
    assert storage.inventory_heads(store)["refs"]["main"]==sha
    subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-v"],cwd=preview,check=True,timeout=300)
    emit("preview",status="PASS",commit=sha,tree=store.git("rev-parse",sha+"^{tree}").decode().strip(),isolated=True)


def reproduce_prior_gap(parent,directory,refs,at):
    fixture=disconnected(parent,directory/"pending-reproduction.git",refs)
    prior=runtime(parent,BASE,directory/"pending-reproduction-runtime")
    script="""import sys,json,datetime
sys.path.insert(0,sys.argv[1])
import arch_core as c,arch_storage as s
store=s.BareGitStore(sys.argv[2])
head=store.head()
at=datetime.datetime.fromisoformat(sys.argv[3])
def stamp(n):return (at+datetime.timedelta(seconds=n)).isoformat()
c.now=lambda:stamp(10)
state=s.load_tree(store.tree(head))
row=next(v for _,v in c.entries(state,'branches/records/') if v['name']=='development/v0.0.1.6')
tip=row['tip'];tree=store.git('rev-parse',tip+'^{tree}').decode().strip()
def grant(q):return {'request':q,'allowed':True,'reference':'isolated reproduction only'}
review={'tip':tip,'tree':tree,'recorded_at':stamp(1),'coverage':'complete','limitations':[],
 'checks':{k:{'outcome':'clear','reference':'isolated fixture '+k} for k in c.DEPENDENCY_CHECKS}}
q=s.publish_rename_record(store,provider_id=1478127836,repository='vixttha/A.R.C.H-Active-Retired-Continuous-History',
 expected_head=head,branch_id=row['id'],expected_tip=tip,expected_tree=tree,destination='reliability-fixture/rename',
 actor='fixture operator',authorization='isolated reproduction only',reason='pending rename reproduction',
 review=review,preservation_plan='preserve tip/tree',expected_side_effects=[],recorded_at=stamp(2),verifier=grant)
pending=q['candidate']
package={p:store.tree(pending)[p] for p in c.PACKAGE_PATHS}
before=s.inventory_heads(store)
result=s.recover_views(store,provider_id=1478127836,repository='vixttha/A.R.C.H-Active-Retired-Continuous-History',
 expected_head=pending,expected_inventory=before,package=package,blobs={p:c.git_blob_sha(v) for p,v in package.items()},
 actor='fixture owner',authorization='isolated reproduction only',rights_reference='fixture',
 recorded_at=stamp(3),verifier=grant)
assert result['status']=='views_recovered' and c.pending_rename_requests(s.load_tree(store.tree(store.head())))
assert s.inventory_heads(store)['refs']=={**before['refs'],'A.R.C.H':result['candidate']}
print('Prior runtime allowed view recovery over pending native rename; reproduced in isolated store',flush=True)
"""
    subprocess.run([sys.executable,"-B","-c",script,str(prior),str(fixture.directory),at],check=True,timeout=180)
    emit("prior_gap",status="PASS",source=BASE,isolated=True,provider_dispatch=False)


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
        assert refs==remote_refs() and refs.get(LANE)==sha and refs["main"] in (BASE,sha), "candidate or inventory drift; never accept a different revision"
        assert refs["Provenistem"]==CATALOG
        live_head=refs["A.R.C.H"]
        live_source=json.loads(parent.tree(live_head)["manifest.json"])["source_revision"]
        assert live_source in (BASE,sha)
        saved=parent.tree(CANONICAL)
        old_view=json.loads(saved["views/workspace-index.json"])
        assert old_view["observation_path"]==OBS
        observation=json.loads(saved[OBS])
        historical={**observation["refs"],"A.R.C.H":CANONICAL}
        assert len(historical)==34 and historical["main"]==BASE
        if os.environ["GITHUB_REF"]!="refs/heads/main" or live_source==BASE:
            assert live_head==CANONICAL and refs=={**historical,LANE:sha,"main":refs["main"]}
        prior=runtime(parent,BASE,directory/"current-predecessor-runtime")
        current=installed_check(parent,live_head,live_source,prior if live_source==BASE else ROOT/"distribution/tools",core.now())
        emit("current_readback",status="PASS",source=live_source,head=live_head,health=current["operational_health"])
        reproduce_prior_gap(parent,directory,historical,old_view["generated_at"])
        prior_replay(parent,directory,historical,old_view["generated_at"])
        candidate(parent,directory,sha,historical)
        validate_catalog(parent,directory,refs["Provenistem"])
        assert all("schedule:" not in p.read_text() for p in (ROOT/".github/workflows").glob("*.yml"))
        assert remote_refs()==refs, "live inventory changed during exact candidate rehearsal; revalidate rather than retry a write"
        emit("FINAL",status="PASS",candidate=sha,remote_write=False,release=False)


if __name__=="__main__":
    main()
