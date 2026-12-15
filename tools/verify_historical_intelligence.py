"""Ordinary exact historical, current and successor verification in disconnected stores."""
import json
import os
from pathlib import Path
import shutil
import shlex
import subprocess
import sys
import tempfile

from verify_workspace_intelligence import (ROOT,R,PID,URL,CATALOG,core,storage,
    git,package_at,blobs,remote_refs,disconnected,runtime,installed_check,validate_catalog)

BASE = "65cc1633844b2ce98b6308d41a3623e4935e5893"
CANONICAL = "68bea83ec91424647d9ea1bbe6517d70676879d2"
OBS = "observations/runs/obs_347f5dc8b97c4dc2910a2a507607ca25.json"
LANE = "development/v0.0.1.4"
# The original accepted candidate was integrated but its main CI failed after
# the fixed-date test fixtures aged. Retain that exact ancestor, never reset main.
FAILED_MAIN = "aee3461c87016cbb3d70733f17ea4f6a40e06586"
PRIOR_LANE = "development/v0.0.1.3"

def emit(stage, **fields):
    print("ARCH_HISTORY "+json.dumps({"stage":stage,**fields},sort_keys=True),flush=True)

def pinned_refs(parent):
    pinned = parent.tree(CANONICAL)
    saved = json.loads(pinned["views/workspace-index.json"])
    assert saved["observation_path"] == OBS
    observed = json.loads(pinned[OBS])
    assert observed["coverage"] == "complete" and len(observed["refs"])==31
    assert observed["refs"]["main"]==BASE==observed["refs"][PRIOR_LANE]
    assert observed["refs"]["Provenistem"]==CATALOG
    return {**observed["refs"],"A.R.C.H":CANONICAL},saved["generated_at"]

def historical_replay(parent,directory,prior_runtime,refs,at):
    # Replay exact .1.3 verifier with its own pinned .1.2 historical fixture
    # and its complete .1.3 candidate rehearsal, never against live refs.
    fixture=disconnected(parent,directory/"prior.git",refs)
    wrapper_dir=directory/"prior-bin"
    wrapper_dir.mkdir()
    wrapper=wrapper_dir/"git"
    real=shutil.which("git")
    assert real
    wrapper.write_text("#!/bin/bash\nreal="+shlex.quote(real)+"\nurl="+shlex.quote(URL)
        +"\nfixture="+shlex.quote(str(fixture.directory))
        +'\nargs=()\nfor a in "$@"; do if [[ "$a" == "$url" ]]; then args+=("$fixture"); else args+=("$a"); fi; done\nexec "$real" "${args[@]}"\n')
    wrapper.chmod(0o755)
    original=prior_runtime.parent.parent/"tools/verify_workspace_intelligence.py"
    assert original.read_bytes()==parent.git("show",BASE+":tools/verify_workspace_intelligence.py")
    env={**os.environ,"PATH":str(wrapper_dir)+os.pathsep+os.environ["PATH"],
         "GITHUB_SHA":BASE,"GITHUB_REF":"refs/heads/main","GITHUB_REF_NAME":"main","GITHUB_REPOSITORY":R}
    # Advance fixture time monotonically from actual saved .1.3 production
    # time. Nested .1.2 replay establishes its own earlier pinned clock.
    bootstrap="""import datetime,runpy,sys,subprocess
sys.path.insert(0,sys.argv[1])
import arch_core as c
stamp=datetime.datetime.fromisoformat(sys.argv[2])
def fixture_now():
 global stamp
 stamp+=datetime.timedelta(seconds=1)
 return stamp.isoformat()
c.now=fixture_now
# The pinned .1.3 verifier starts a separate unittest process. Its original
# affected tests use fixed-date observations. Scope the historical clock to
# those two fixture classes only; cross-runtime adoption keeps its real clock.
# Run the complete unchanged original suite.
real_run=subprocess.run
historical_at=sys.argv[2]
def run_exact_historical_suite(args,*pos,**kw):
 if args==[sys.executable,"-m","unittest","discover","-s","tests","-v"]:
  child='''import datetime,runpy,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path.cwd()/"distribution/tools"))
import arch_core as c
anchor=datetime.datetime.fromisoformat(sys.argv[1])
original_run=unittest.TestCase.run
def scoped_run(case,*args,**kw):
 identity=(case.__class__.__module__,case.__class__.__name__)
 if identity in {("test_metadata_receipts","ReceiptTests"),("test_reporting","ReportingPersistenceTests")}:
  stamp=anchor
  def fixture_now():
   nonlocal stamp
   stamp+=datetime.timedelta(milliseconds=1)
   return stamp.isoformat()
  with patch.object(c,"now",fixture_now):
   return original_run(case,*args,**kw)
 return original_run(case,*args,**kw)
unittest.TestCase.run=scoped_run
sys.argv=["unittest","discover","-s","tests","-v"]
runpy.run_module("unittest",run_name="__main__")'''
  print("Historical exact preview suite: all tests; only ReceiptTests and ReportingPersistenceTests use the recorded fixture time "+historical_at,flush=True)
  return real_run([sys.executable,"-B","-c",child,historical_at],*pos,**kw)
 return real_run(args,*pos,**kw)
subprocess.run=run_exact_historical_suite
script=sys.argv[3]
sys.argv=[script]
runpy.run_path(script,run_name='__main__')"""
    subprocess.run([sys.executable,"-B","-c",bootstrap,str(prior_runtime),at,str(original)],
                   cwd=original.parent.parent,env=env,check=True,timeout=900)
    assert storage.inventory_heads(fixture)["refs"]==refs
    emit("historical_replay",status="PASS",source=BASE,canonical=CANONICAL,observation=OBS,
         evaluation_time=at,original_verifier_replayed=True,fixture_only=True)

def candidate(parent,directory,sha,refs,at):
    store=disconnected(parent,directory/"candidate.git",{**refs,LANE:sha})
    original=store.tree(CANONICAL)
    old={p:original[p] for p in core.PACKAGE_PATHS}
    prior=storage._read_predecessor(original,old)
    assert prior["manifest.json"]["source_revision"]==BASE
    assert blobs(old)==storage.WORKSPACE_INTELLIGENCE_PREDECESSOR_BLOBS
    assert len(storage.SUPPORTED_PREDECESSOR_BLOBS)==11
    assert prior["config/policy.json"]["observation_mode"]=="manual"
    assert not core.pending_metadata_requests(prior) and not core.pending_rename_requests(prior)
    store.git("merge-base","--is-ancestor",BASE,sha)
    store.git("update-ref","refs/heads/main",sha,BASE)
    before=storage.inventory_heads(store)
    package=package_at(store,sha)
    pins=blobs(package)
    assert len(pins)==15 and len(core.SCHEMA_PATHS)==9
    assert all(package[p]==old[p] for p in core.SCHEMA_PATHS|{"LICENSE"})
    digest=storage.verify_distribution(package,pins,sha)
    def grant(q):
        allowed=(q["operation"]=="upgrade" and q["expected_head"]==CANONICAL and
                 q["source_revision"]==sha and q["previous_source"]==BASE and q["package_digest"]==digest)
        return {"request":q,"allowed":allowed,"reference":"isolated candidate fixture only"}
    result=storage.upgrade_consumer(store,provider_id=PID,repository=R,expected_head=CANONICAL,
        expected_inventory=before,source_revision=sha,package=package,blobs=pins,old_package=old,
        actor="isolated fixture",authorization="ordinary historical rehearsal",rights_reference="same repository fixture",
        recorded_at=core.now(),verifier=grant)
    assert result["status"]=="upgrade_verified"
    head=store.head()
    after=store.tree(head)
    for p in prior:
        if p in ("manifest.json","repository/repository.json"):
            assert json.loads(after[p])=={**json.loads(original[p]),"source_revision":sha},p
        else:
            assert after[p]==original[p],p
    assert store.tree(CANONICAL)==original
    receipts=[v["id"] for _,v in core.entries(prior,"operations/requests/") if v["kind"] in ("metadata","canonical_migration")]
    assert len(receipts)==101
    for rid in receipts:
        assert storage.verify_metadata_receipt(store,expected_head=head,request_id=rid)["historical_commit_tree_verified"]
    def verify():
        assert storage.verify_consumer(store,provider_id=PID,repository=R,expected_head=store.head(),
            expected_inventory=storage.inventory_heads(store),source_revision=sha,package=package,blobs=pins,
            as_of=core.now())["status"]=="verified"
    verify()
    emit("upgrade",status="PASS",preserved_records=len(prior)-2,receipts=len(receipts),schemas=9,package_blobs=15,
         predecessors=len(storage.SUPPORTED_PREDECESSOR_BLOBS))
    st=storage.load_tree(after)
    snapshot=core.deepcopy(st)
    stamp=core.now()
    timeline=core.historical_timeline(st,head,stamp,limit=1000)
    expected_paths={p for p in prior if p.startswith(("history/events/","observations/runs/","workspace/memberships/","workspace/scopes/","reports/proposals/","operations/requests/","operations/receipts/"))}
    assert {e["path"] for e in timeline["events"]}==expected_paths and timeline["match_count"]==len(expected_paths)
    pages=[core.historical_timeline(st,head,stamp,offset=i,limit=37) for i in range(0,len(expected_paths),37)]
    assert [e for p in pages for e in p["events"]]==timeline["events"]
    assert all(e["occurred_at"] is None for e in timeline["events"] if e["path"].startswith("history/events/"))
    assert all(not e["execution_authorized"] and all(l["path"] in st for l in e["links"]) for e in timeline["events"])
    def search(query,**kwargs):
        return core.historical_context(st,head,stamp,query=query,evidence=True,compact=True,explain=True,limit=1000,**kwargs)["events"]
    rows={v["name"]:v for _,v in core.entries(st,"branches/records/")}
    mismatch=rows["development/v0.0.1"]
    assert any(e["branch_id"]==mismatch["id"] for e in search("v0.0.0.1",kinds=["context"]))
    version=storage.inspect_historical_source(store,source_head=head,branch_id=mismatch["id"],revision=mismatch["tip"],recorded_at=stamp,path="VERSION")
    assert version["file"]["content"].strip()=="v0.0.0.1"
    rename=rows["arch-validation/native-integrated-v0.0.0.9"]
    renamed=search("arch-validation/native-after-v0.0.0.9",branch_id=rename["id"],kinds=["renamed"])
    assert len(renamed)==1 and any(l["relation"]=="rename_receipt" for l in renamed[0]["links"])
    assert renamed[0]["before"]["tip"]==renamed[0]["after"]["tip"]
    rename_receipt_path=next(l["path"] for l in renamed[0]["links"] if l["relation"]=="rename_receipt")
    receipt=next(e for e in timeline["events"] if e["path"]==rename_receipt_path)
    assert receipt["request_expected_tip"]==renamed[0]["after"]["tip"]
    assert receipt["observation_path"]==renamed[0]["observation_path"] and receipt["observed_at"]==renamed[0]["observed_at"]
    dog=rows["development/self-dogfood"]
    obligations=search("scheduled observation",branch_id=dog["id"],kinds=["scope"])
    assert len([e for e in obligations if e["scope_status"]=="outstanding"])==2
    explanation=search("48279212634",branch_id=dog["id"],kinds=["context"])
    assert explanation and any(e["path"]=="history/events/"+dog["context"]["event_id"]+".json" for e in explanation)
    assert search("49302740703",kinds=["scope","context"])
    assert any(e["branch_id"]==rows[PRIOR_LANE]["id"] for e in search("Workspace Coordination Intelligence",kinds=["context","scope"]))
    assert any(e["kind"]=="operation_receipt" for e in timeline["events"])
    assert any(l["relation"]=="recorded_effect_receipt" for e in timeline["events"] for l in e["links"])
    current=rows[PRIOR_LANE]
    old_lane=rows["development/v0.0.1.2"]
    discovered=core.historical_revisions(st,head,stamp,current["id"])
    assert BASE in {q["revision"] for q in discovered["revisions"]}
    assert all(p in st for q in discovered["revisions"] for p in q["evidence_paths"])
    inspected=storage.inspect_historical_source(store,source_head=head,branch_id=current["id"],revision=BASE,recorded_at=stamp,path="DEVELOPMENT.md")
    assert inspected["file"]["status"]=="available" and "Historical .11 AC12" in inspected["file"]["content"]
    assert "a347a93f324465879b6986a1e4d3d00287d5fcb1" in inspected["file"]["content"]
    compared=storage.compare_historical_sources(store,source_head=head,left_branch_id=old_lane["id"],left_revision=old_lane["tip"],
        right_branch_id=current["id"],right_revision=BASE,recorded_at=stamp)
    assert compared["coverage"]=="complete" and compared["root_cause"]=="not_established"
    assert "tools/verify_workspace_intelligence.py" in {e["path"] for e in compared["changes"]}
    assert not any(e["path"].startswith("distribution/schemas/") for e in compared["changes"])
    try:
        storage.inspect_historical_source(store,source_head=head,branch_id=current["id"],revision=old_lane["tip"],recorded_at=stamp,path="VERSION")
    except ValueError:
        pass
    else:
        raise AssertionError("unrecorded foreign revision accepted")
    assert st==snapshot and store.head()==head and storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":head}
    assert "## Historical investigation" in after["views/REPOSITORY-OVERVIEW.md"] and "## Historical investigation" in after["views/WORKSPACE.md"]
    assert st["config/policy.json"]==prior["config/policy.json"]
    emit("historical_navigation",status="PASS",canonical_records=len(expected_paths),branch_events=len([p for p in expected_paths if p.startswith("history/events/")]),
         pagination=True,stable_identity=True,rename=True,scope_explanation=True,source_comparison=True,read_only=True)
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
        assert refs==remote_refs() and refs[LANE]==sha and refs["main"] in (BASE,FAILED_MAIN,sha)
        parent.git("merge-base","--is-ancestor",FAILED_MAIN,sha)
        assert not parent.git("remote").strip()
        old_refs,at=pinned_refs(parent)
        prior_runtime=runtime(parent,BASE,directory/"prior-runtime")
        if os.environ["GITHUB_REF"]!="refs/heads/main":
            assert refs=={**old_refs,"main":FAILED_MAIN,LANE:sha}
        live_head=refs["A.R.C.H"]
        live_source=json.loads(parent.tree(live_head)["manifest.json"])["source_revision"]
        assert live_source in (BASE,sha)
        current=installed_check(parent,live_head,live_source,prior_runtime if live_source==BASE else ROOT/"distribution/tools",core.now())
        emit("current_readback",status="PASS",head=live_head,source=live_source,
             health=current["operational_health"],observation_required=current["observation_required"])
        historical_replay(parent,directory,prior_runtime,old_refs,at)
        candidate(parent,directory,sha,old_refs,at)
        validate_catalog(parent,directory,refs["Provenistem"])
        assert all("schedule:" not in p.read_text() for p in (ROOT/".github/workflows").glob("*.yml"))
        assert remote_refs()==refs
        emit("FINAL",status="PASS",candidate=sha,remote_write=False,release=False)

if __name__=="__main__":
    main()
