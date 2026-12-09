"""Ordinary integration rehearsal against the actual installed .12 package; no remote write."""
import datetime
import json
import os
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch
import arch_observation as shim

ROOT=Path(__file__).resolve().parents[1]
CANDIDATE="0c9629037be9e15a74422804e0c9c7dce9fa163c"
BASE="cae26f8d9a13ac7df3287bc9cb1b91c20277ea1d"
WORK="development/self-dogfood"

def main():
    assert os.environ["GITHUB_REPOSITORY"]==shim.REPOSITORY
    assert os.environ["GITHUB_REF"]=="refs/heads/"+WORK
    assert not os.environ.get("ARCH_TOKEN"),"rehearsal must not receive write token"
    before=shim.inventory()
    assert before["refs"]["main"]==BASE and before["refs"]["A.R.C.H"]==shim.INITIAL_CANONICAL
    assert before["refs"][WORK]==os.environ["GITHUB_SHA"]
    with tempfile.TemporaryDirectory() as directory:
        dest=str(Path(directory)/"clone.git")
        shim.git("clone","--bare","--no-tags","--quiet",shim.URL,dest)
        shim.git("--git-dir="+dest,"remote","remove","origin")
        shim.git("--git-dir="+dest,"fetch","--no-tags",shim.URL,CANDIDATE)
        assert not shim.git("--git-dir="+dest,"remote").strip()
        core,storage,pkg=shim.load_package(dest,Path(directory)/"package")
        store=storage.BareGitStore(dest)
        assert storage.inventory_heads(store)==before
        assert store.git("rev-parse",CANDIDATE+"^").decode().strip()==BASE
        assert set(store.git("diff","--name-only",BASE,CANDIDATE).decode().splitlines())=={shim.WORKFLOW,shim.SCRIPT}
        for path in (shim.WORKFLOW,shim.SCRIPT):
            assert (ROOT/path).read_bytes()==store.git("show",CANDIDATE+":"+path)
        workflow=(ROOT/shim.WORKFLOW).read_text()
        assert "branches: [main]" in workflow and "cron: '17 * * * *'" in workflow
        assert "contents: write" in workflow and "actions: read" in workflow
        assert store.git("show",CANDIDATE+":VERSION")==store.git("show",BASE+":VERSION")
        # Proposed main integration is represented only in the disposable clone.
        store.git("update-ref","refs/heads/main",CANDIDATE,BASE)
        local_before=storage.inventory_heads(store)
        assert local_before["refs"]=={**before["refs"],"main":CANDIDATE}
        old=store.head()
        original,verified=shim.verify(core,storage,store,pkg)
        assert original["config/policy.json"]["observation_mode"]=="manual"
        def deny(q):return {"request":q,"allowed":False,"reference":"isolated denial fixture"}
        assert shim.stage(core,storage,store,pkg,"schedule",deny)["status"]=="manual_mode"
        assert store.head()==old
        try:shim.stage(core,storage,store,pkg,"push",deny)
        except ValueError:pass
        else:raise AssertionError("denied activation succeeded")
        assert store.head()==old
        # Exercise the exact host grant callback, replacing only external
        # authenticated run context and remote inventory with explicit fixtures.
        # This is not actual schedule or owner authentication evidence.
        def fixture_wrapper(client,**kw):
            assert kw["head_branch"]=="main" and kw["workflow_path"]==shim.WORKFLOW
            return kw["approve"]
        with patch.object(shim,"host_context"),patch.object(shim,"inventory",return_value=local_before),patch.object(storage,"workflow_authority_verifier",side_effect=fixture_wrapper):
            grant=shim.grant(core,storage,store,None,"push",CANDIDATE,1,local_before)
            result=shim.stage(core,storage,store,pkg,"push",grant)
            assert result["status"]=="configured"
            configured=store.head()
            state,_=shim.verify(core,storage,store,pkg)
            assert shim.approved_policy(state)
            assert storage.verify_metadata_receipt(store,expected_head=configured,request_id=result["request_id"])["historical_commit_tree_verified"]
            assert shim.stage(core,storage,store,pkg,"push",deny)["status"]=="activation_not_applicable"
        local_configured=storage.inventory_heads(store)
        assert local_configured["refs"]=={**local_before["refs"],"A.R.C.H":configured}
        # Deterministic next UTC window, only in the isolated store.
        now=core.instant(core.now())
        next_window=(int(now.timestamp())-shim.OFFSET)//shim.INTERVAL+1
        future=datetime.datetime.fromtimestamp(next_window*shim.INTERVAL+shim.OFFSET+1,datetime.timezone.utc).isoformat().replace("+00:00","Z")
        with patch.object(core,"now",return_value=future):
            try:shim.stage(core,storage,store,pkg,"schedule",deny)
            except ValueError:pass
            else:raise AssertionError("denied automatic observation succeeded")
            assert store.head()==configured
            with patch.object(shim,"host_context"),patch.object(shim,"inventory",return_value=local_configured),patch.object(storage,"workflow_authority_verifier",side_effect=fixture_wrapper):
                auto=shim.grant(core,storage,store,None,"schedule",CANDIDATE,2,local_configured)
                observed=shim.stage(core,storage,store,pkg,"schedule",auto)
            assert observed["status"]=="observed" and observed["coverage"]=="complete"
            final=store.head()
            after,check=shim.verify(core,storage,store,pkg)
            assert after[observed["observation_path"]]["refs"]==local_configured["refs"]
            assert shim.stage(core,storage,store,pkg,"schedule",deny)["status"]=="not_due"
            assert store.head()==final
            old_files=store.tree(old);new_files=store.tree(final)
            immutable=[p for p in old_files if p.startswith(("history/","observations/","operations/","workspace/","reports/"))]
            assert all(old_files[p]==new_files[p] for p in immutable)
            assert set(old_files)<=set(new_files)
            assert storage.inventory_heads(store)["refs"]=={**local_before["refs"],"A.R.C.H":final}
            assert not core.pending_metadata_requests(after) and not core.pending_rename_requests(after)
        assert shim.inventory()==before
        print("ARCH_SCHEDULE_REHEARSAL "+json.dumps({"status":"PASS","candidate":CANDIDATE,"base":BASE,
            "exact_integration_paths":2,"package_blobs":15,"configuration_receipt_verified":True,
            "manual_schedule_no_write":True,"denied_activation_no_write":True,"denied_observation_no_write":True,
            "complete_isolated_observation":True,"duplicate_window_no_write":True,"immutable_history":len(immutable),
            "remote_refs_unchanged":True,"actual_schedule_witness":"NOT RUN"},sort_keys=True))
if __name__=="__main__":main()
