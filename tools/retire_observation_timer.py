"""One-shot owner-authorized retirement of the repository-local observation timer."""
import base64, importlib.util, json, os, subprocess, tempfile, urllib.request
from pathlib import Path
R="vixttha/A.R.C.H-Active-Retired-Continuous-History"
MAIN="0c9629037be9e15a74422804e0c9c7dce9fa163c"
OLD="e0f0f896d3a151a7c2d5e7efa5d389fa7bced276"
BRANCH="development/v0.0.1-first-release"
WORKFLOW=".github/workflows/development-validation.yml"
ACTOR="github-actions:arch-observation-retirement"
AUTH="Owner-approved Option C: no A.R.C.H-owned recurring scheduling; restore manual configuration only"
def require(v,msg):
    if not v:raise ValueError(msg)
def main():
    require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ["GITHUB_REPOSITORY"]==R
        and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH and os.environ["GITHUB_EVENT_NAME"]=="push"
        and os.environ["GITHUB_RUN_ATTEMPT"]=="1","wrong invocation")
    sha=os.environ["GITHUB_SHA"];run_id=int(os.environ["GITHUB_RUN_ID"]);token=os.environ["ARCH_TOKEN"]
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory)
        path=root/"prior_shim.py"
        path.write_bytes(subprocess.check_output(["git","show",MAIN+":tools/arch_observation.py"]))
        spec=importlib.util.spec_from_file_location("prior_shim",path)
        shim=importlib.util.module_from_spec(spec);spec.loader.exec_module(shim)
        before=shim.inventory()
        require(before["refs"]["main"]==MAIN and before["refs"]["A.R.C.H"]==OLD
            and before["refs"][BRANCH]==sha,"stale authorized baseline")
        dest=str(root/"consumer.git")
        shim.git("clone","--bare","--no-tags","--quiet",shim.URL,dest)
        shim.git("--git-dir="+dest,"remote","remove","origin")
        core,storage,package=shim.load_package(dest,root/"package")
        store=storage.BareGitStore(dest)
        require(storage.inventory_heads(store)==before and not store.git("remote").strip(),"clone drift")
        state,_=shim.verify(core,storage,store,package)
        require(shim.approved_policy(state),"unexpected prior policy")
        require(not core.pending_metadata_requests(state) and not core.pending_rename_requests(state),"pending operation")
        client=storage.GitHubReadClient(R,shim.PROVIDER_ID,token=token)
        def host():
            repo=client.identity();run,_=client._get("/actions/runs/"+str(run_id));owner=repo["owner"]["id"]
            require(repo["default_branch"]=="main" and not repo["private"] and os.environ["GITHUB_ACTOR_ID"]==str(owner)
              and run["id"]==run_id and run["run_attempt"]==1 and run["status"]=="in_progress"
              and run["event"]=="push" and run["head_sha"]==sha and run["head_branch"]==BRANCH
              and run["repository"]["id"]==shim.PROVIDER_ID==run["head_repository"]["id"]
              and run["actor"]["id"]==owner==run["triggering_actor"]["id"]
              and run["path"].split("@",1)[0]==WORKFLOW,"actual owner workflow mismatch")
        host()
        row=next(v for _,v in core.entries(state,"branches/records/") if v["system_branch"] and v["presence"]=="present")
        def approve(q):
            host();current=store.head()
            permitted=(q["operation"]=="configure_observation" and q["repository_id"]==state["manifest.json"]["id"]
                and q["branch_id"]==row["id"] and q["expected_head"]==current
                and q["expected_tip"] in (OLD,row["tip"]) and q["actor"]==ACTOR and q["authorization"]==AUTH
                and shim.inventory()==before and storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":current})
            return {"request":q,"allowed":permitted,"reference":"owner-approved Option C; https://github.com/"+R+"/actions/runs/"+str(run_id)}
        verifier=storage.workflow_authority_verifier(client,workflow_path=WORKFLOW,head_sha=sha,head_branch=BRANCH,
          run_id=run_id,run_attempt=1,event="push",actor=ACTOR,operations={"configure_observation"},approve=approve)
        result=storage.publish_observation_policy(store,provider_id=shim.PROVIDER_ID,repository=R,expected_head=OLD,
            mode="manual",interval_seconds=None,expected_policy_digest=core.library_digest(state["config/policy.json"]),
            actor=ACTOR,authorization=AUTH,recorded_at=core.now(),verifier=verifier)
        require(result["status"]=="verified","manual configuration unresolved")
        final=store.head();after=store.tree(final);previous=store.tree(OLD)
        updated,_=shim.verify(core,storage,store,package)
        require(updated["config/policy.json"]["observation_mode"]=="manual","manual mode readback mismatch")
        rid=result["request_id"]
        require(storage.verify_metadata_receipt(store,expected_head=final,request_id=rid)["historical_commit_tree_verified"],"receipt invalid")
        immutable=[p for p in previous if p.startswith(("history/","observations/","operations/","workspace/","reports/"))]
        require(all(previous[p]==after[p] for p in immutable) and set(previous)<=set(after),"history changed")
        expected={**before["refs"],"A.R.C.H":final}
        require(storage.inventory_heads(store)["refs"]==expected and shim.inventory()==before,"ref drift")
        host()
        env=shim.clean_env()
        env.update(GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
            GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode())
        proc=subprocess.run(["git","--git-dir="+dest,"-c","core.hooksPath="+os.devnull,"push","--porcelain",shim.URL,
            final+":refs/heads/A.R.C.H"],env=env,capture_output=True,timeout=120)
        require(proc.returncode==0,"publication rejected or uncertain; inspect refs")
        require(shim.inventory()=={"default_branch":"main","refs":expected},"remote readback mismatch")
        readback=str(root/"readback.git");shim.git("clone","--bare","--no-tags","--quiet",shim.URL,readback)
        actual=storage.BareGitStore(readback)
        require(actual.tree(final)==after and storage.inventory_heads(actual)["refs"]==expected,"fresh clone mismatch")
        checked,_=shim.verify(core,storage,actual,package)
        require(checked["config/policy.json"]["observation_mode"]=="manual" and storage.verify_metadata_receipt(actual,
            expected_head=final,request_id=rid)["historical_commit_tree_verified"],"remote manual mode verification failed")
        require(storage.refresh_configured_observation(actual,provider_id=shim.PROVIDER_ID,repository=R,
            expected_head=final,actor=ACTOR,authorization=AUTH,verifier=lambda q:None)["status"]=="manual_mode","manual mode did not suppress automatic observation")
        print("ARCH_TIMER_RETIREMENT "+json.dumps({"status":"manual_policy_verified","previous":OLD,"head":final,"request_id":rid,
            "history_preserved":len(immutable),"unrelated_refs_preserved":len(expected)-1,"run":run_id},sort_keys=True),flush=True)
        # Only disable the single exact historical workflow. The same
        # concurrency group serializes this with any active old invocation.
        host()
        workflow,_=client._get("/actions/workflows/arch-observation.yml")
        require(workflow["id"]==446732331 and workflow["path"]==shim.WORKFLOW,"workflow identity mismatch")
        if workflow["state"]=="active":
            req=urllib.request.Request("https://api.github.com/repos/"+R+"/actions/workflows/446732331/disable",method="PUT",
                headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
            with urllib.request.urlopen(req,timeout=30) as response:
                require(response.status==204,"workflow disable failed")
        workflow,_=client._get("/actions/workflows/arch-observation.yml")
        require(workflow["state"]=="disabled_manually","workflow disable not verified")
        require(shim.inventory()=={"default_branch":"main","refs":expected},"remote drift")
        print("ARCH_TIMER_RETIREMENT "+json.dumps({"status":"PASS","workflow_id":workflow["id"],"workflow_state":workflow["state"],
            "canonical":final,"manual_mode":True,"remote_readback":True,"schedule_witness":"not asserted"},sort_keys=True),flush=True)
if __name__=="__main__":
    try:main()
    except Exception as error:
        print("ARCH_TIMER_RETIREMENT "+json.dumps({"status":"BLOCKED","error_type":type(error).__name__,
            "reason":str(error) if isinstance(error,ValueError) else "inspect actual workflow and canonical refs; no automatic replay"}))
        raise SystemExit(1)
