"""Phase VI readiness: read-only actual installation and ordinary regression review."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage
from self_dogfood import git, remote_heads
P=json.loads((ROOT/"tools/phase_vi_plan.json").read_text())
R="vixttha/A.R.C.H-Active-Retired-Continuous-History"; PID=1478127836; WORK="development/self-dogfood"
URL="https://github.com/"+R+".git"
SOURCE=P["source"]; CANONICAL=P["canonical"]; CATALOG=P["catalog"]
def emit(check,**fields):
    print("ARCH_PHASE_VI "+json.dumps({"check":check,**fields},sort_keys=True),flush=True)
def read_json(store,revision,path):
    return json.loads(store.git("show",revision+":"+path))
def main():
    assert os.environ["GITHUB_ACTIONS"]=="true" and os.environ["GITHUB_REPOSITORY"]==R
    assert os.environ["GITHUB_REF"]=="refs/heads/"+WORK
    sha=os.environ["GITHUB_SHA"]
    initial={**P["refs"],WORK:sha}
    assert remote_heads()==initial,"pinned repository changed"
    with tempfile.TemporaryDirectory() as directory:
        dest=str(Path(directory)/"review.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        git("remote","remove","origin",cwd=dest)
        store=storage.BareGitStore(dest)
        assert not store.git("remote").strip()
        assert store.git("rev-parse",sha+"^").decode().strip()==P["base"]
        assert storage.inventory_heads(store)["refs"]==initial
        package={};blobs={}
        for path in sorted(core.PACKAGE_PATHS):
            src=path if path=="LICENSE" else "distribution/"+path
            raw=(ROOT/src).read_bytes()
            assert raw==store.git("show",SOURCE+":"+src),path
            package[path]=raw.decode();blobs[path]=core.git_blob_sha(package[path])
        assert blobs==P["scheduled_observation_design"]["package_blobs"] and len(blobs)==15
        assert store.git("show",SOURCE+":VERSION").decode().strip()=="v0.0.0.12"
        storage.verify_distribution(package,blobs,SOURCE)
        state=storage.load_tree(store.tree(CANONICAL))
        v=storage.verify_consumer(store,provider_id=PID,repository=R,expected_head=CANONICAL,
            expected_inventory=storage.inventory_heads(store),source_revision=SOURCE,package=package,blobs=blobs,as_of=core.now())
        assert v["status"]=="verified"
        assert v["operational_health"]["inventory_drift"]["changed"]==[WORK]
        assert v["observation_required"]
        assert state["config/policy.json"]["observation_mode"]=="manual"
        emit("installed_integrity",status="PASS",package_files=15,canonical=CANONICAL,
             drift=v["operational_health"]["inventory_drift"],observation_required=True)
        ids=[];now=core.now()
        lib=core.repository_library(state,CANONICAL,now)
        assert len(lib["branches"])==27
        rows={r["name"]:r for r in lib["branches"]}
        assert sum(bool(r.get("context")) for r in lib["branches"])==26
        snaps=core.search_library(state,CANONICAL,now,filters={"historical_role":"Snapshot"})
        assert snaps["match_count"]==13
        offset=0
        while offset is not None:
            page=core.search_library(state,CANONICAL,now,offset=offset,limit=7)
            ids.extend(r["id"] for r in page["branches"]);offset=page["next_offset"]
        assert len(ids)==len(set(ids))==27
        h=rows["development/v0.0.1"]
        historic=storage.inspect_historical_source(store,source_head=CANONICAL,branch_id=h["id"],revision=h["tip"],recorded_at=now,path="VERSION")
        assert historic["file"]["status"]=="available" and historic["file"]["content"].strip()=="v0.0.0.1"
        route=core.route_workspace(state,CANONICAL,now,query="self-dogfood")
        assert route["advisory_only"] and route["match_count"]==1
        work=route["branches"][0]
        assert work["tip"]==P["base"] and len(work["scopes"])==2
        assert {s["scope_status"] for s in work["scopes"]}=={"current","outstanding"}
        assert not core.pending_metadata_requests(state) and not core.pending_rename_requests(state)
        emit("saved_navigation",status="PASS",identities=27,contextualized=26,snapshots=13,
             historical_version=historic["file"]["content"].strip(),saved_work_tip=work["tip"],actual_work_tip=sha,
             current_route_requires_refresh=True)
        requests=[v for _,v in core.entries(state,"operations/requests/") if v["kind"] in ("metadata","canonical_migration")]
        for req in requests:
            receipt=storage.verify_metadata_receipt(store,expected_head=CANONICAL,request_id=req["id"])
            assert receipt["historical_commit_tree_verified"],req["id"]
        assert len(requests)==56
        emit("receipt_readback",status="PASS",metadata_receipts=len(requests))
        matches=storage.verify_observation_workflow_pin(store,expected_head=CANONICAL,source_revision=SOURCE,
             package=package,blobs=blobs,workflow_source_revision=SOURCE,workflow_blobs=blobs)
        stale=storage.verify_observation_workflow_pin(store,expected_head=CANONICAL,source_revision=SOURCE,
             package=package,blobs=blobs,workflow_source_revision="9f16a06ec4b844f97b8b95fde442df78db03c632",workflow_blobs=blobs)
        assert matches["status"]=="matches" and stale["status"]=="repin_required"
        assert matches["schedule_authorized"] is False and stale["schedule_authorized"] is False
        manual=storage.refresh_configured_observation(store,provider_id=PID,repository=R,expected_head=CANONICAL,
            actor="read-only readiness fixture",authorization="not live authority",verifier=lambda q:{"request":q,"allowed":False,"reference":"denied"})
        assert manual["status"]=="manual_mode" and store.head()==CANONICAL
        emit("schedule_preflight",status="PASS",matching_pin=matches["status"],stale_pin=stale["status"],manual_mode=manual["status"],
             activation="NOT AUTHORIZED",actual_schedule_witness="NOT RUN")
        catalog_path=str(Path(directory)/"catalog")
        store.git("worktree","add","--detach",catalog_path,CATALOG)
        cwd=str(Path(catalog_path)/"provenistem")
        expected=[]
        for i in range(1,13):
            fid=f"FEAT-{i:06}";path=f"provenistem/features/records/{fid}.json"
            old=read_json(store,P["frozen"],path);new=read_json(store,CATALOG,path)
            assert new["id"]==old["id"]==fid and new["acceptance_criteria"]==old["acceptance_criteria"]
            assert new["release_membership"]=="NOT_ASSERTED"
            expected.extend((fid,str(j+1)) for j in range(len(new["acceptance_criteria"])))
        acceptance=store.git("show",SOURCE+":ACCEPTANCE.md").decode()
        actual=re.findall(r"^\| (FEAT-\d{6}) / (\d+) \| (?:PASS|BLOCKED|NOT RUN) \|",acceptance,re.M)
        assert actual==expected and len(actual)==102
        records=list((Path(cwd)/"ideas/records").glob("*.json"))+list((Path(cwd)/"features/records").glob("*.json"))
        assert len(records)==13
        for action in ("check","build","check"):
            subprocess.run([sys.executable,"-B","tools/library.py",action],cwd=cwd,check=True)
        assert not git("status","--porcelain",cwd=catalog_path).strip()
        emit("catalog_traceability",status="PASS",records=13,criteria=102,index_parity=True)
        source_path=str(Path(directory)/"source")
        store.git("worktree","add","--detach",source_path,SOURCE)
        env=dict(os.environ,GITHUB_SHA=SOURCE,PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([sys.executable,"-B","-m","unittest","discover","-s","tests","-v"],cwd=source_path,env=env,check=True)
        assert not git("status","--porcelain",cwd=source_path).strip()
        emit("ordinary_source_regressions",status="PASS",source=SOURCE)
        assert storage.inventory_heads(store)["refs"]==initial and remote_heads()==initial
        emit("FINAL",status="PASS",scope="readiness checks only",release_ready=False,source=SOURCE,canonical=CANONICAL,catalog=CATALOG,
             mandatory_witness="BLOCKED: corrected genuine schedule publication",remote_refs_unchanged=True)
if __name__=="__main__":main()
