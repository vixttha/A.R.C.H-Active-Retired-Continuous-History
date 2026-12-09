"""Repository-local hourly observation shim; only the canonical ref is writable."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

REPOSITORY = "vixttha/A.R.C.H-Active-Retired-Continuous-History"
PROVIDER_ID = 1478127836
URL = "https://github.com/" + REPOSITORY + ".git"
SOURCE = "cae26f8d9a13ac7df3287bc9cb1b91c20277ea1d"
INITIAL_CANONICAL = "c1986b327035c10da8b34b15f8a1a197dd214fd3"
BLOBS = {
    "LICENSE": "90abd0e6c64a135f42451762337a397bf27f4862",
    "AGENTS.md": "cc72fd7534087b6e8749bd2ee9df9905fd2ead65",
    "README.md": "583d584cd21060734693a28f849ec27431512cc4",
    "schemas/v1/branch-record.schema.json": "956b392b3c42a06e3a904ae800a2da5938bcb6d5",
    "schemas/v1/event.schema.json": "8798bd0a32a3c3c3ff6e6e17bfaf3727a312c72f",
    "schemas/v1/observation.schema.json": "28c290c6d85c6c337ca86d24b2f1e3a834fa6d0f",
    "schemas/v1/operation.schema.json": "cf1ad6862d9898532ccfcd16a1eaa7d24a73b46a",
    "schemas/v1/policy.schema.json": "8112baf8a6212bd4d98bb998b1aa1916a63bec83",
    "schemas/v1/report.schema.json": "1fd4665f459398931804f3e13c856441f1d3f510",
    "schemas/v1/repository.schema.json": "bbf705691ffd89061c917273ef6c2bbdecb14c7c",
    "schemas/v1/work-scope.schema.json": "e067985b687a4a2965e23787d08d5e248feb35d3",
    "schemas/v1/workspace-membership.schema.json": "304d0fbc9802fc98eaea81f1582ab712857706f7",
    "tools/README.md": "d7f6a05f21d37e94ac0c98c2a25ba2ec992f7d3f",
    "tools/arch_core.py": "f777305924294e7f875cdc2cd4f99f0ea7ac110b",
    "tools/arch_storage.py": "f71635c403bec37df8312624df9dd57acbcb3206"
}
WORKFLOW = ".github/workflows/arch-observation.yml"
SCRIPT = "tools/arch_observation.py"
ACTOR = "github-actions:arch-observation"
AUTH = "Owner-approved repository-local hourly observation; exact .12 package; no other write authority"
INTERVAL = 3600
OFFSET = 1020
CRON = "17 * * * *"

def require(value, message):
    if not value:
        raise ValueError(message)

def clean_env():
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "ARCH_TOKEN"}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return env

def git(*args, cwd=None):
    return subprocess.check_output(["git", *args], cwd=cwd, env=clean_env(), stderr=subprocess.PIPE, timeout=120)

def inventory():
    refs = {}
    default = None
    for line in git("ls-remote", "--symref", URL, "HEAD", "refs/heads/*").decode().splitlines():
        value, name = line.split("\t")
        if name == "HEAD":
            if value.startswith("ref: refs/heads/"):
                default = value.removeprefix("ref: refs/heads/")
            continue
        require(name.startswith("refs/heads/"), "unexpected ref")
        name = name.removeprefix("refs/heads/")
        require(name not in refs, "duplicate ref")
        refs[name] = value
    require(default == "main" and default in refs and "A.R.C.H" in refs, "default/canonical unavailable")
    return {"default_branch": default, "refs": refs}

def emit(status, **fields):
    print("ARCH_OBSERVATION " + json.dumps({"status": status, **fields}, sort_keys=True), flush=True)

def load_package(dest, root):
    """Verify exact independently pinned source and installed bytes before import."""
    head = git("--git-dir="+dest, "rev-parse", "refs/heads/A.R.C.H").decode().strip()
    package = {}
    for path, blob in BLOBS.items():
        source_path = path if path == "LICENSE" else "distribution/" + path
        require(git("--git-dir="+dest, "rev-parse", SOURCE+":"+source_path).decode().strip()==blob,
                "source blob mismatch: "+path)
        require(git("--git-dir="+dest, "rev-parse", head+":"+path).decode().strip()==blob,
                "installed blob mismatch: "+path)
        raw=git("--git-dir="+dest, "show", SOURCE+":"+source_path)
        require(raw==git("--git-dir="+dest, "show", head+":"+path), "installed bytes mismatch")
        package[path]=raw.decode("utf-8")
        target=root/path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    sys.path.insert(0,str(root/"tools"))
    import arch_core as core
    import arch_storage as storage
    require(set(BLOBS)==core.PACKAGE_PATHS, "package roster mismatch")
    storage.verify_distribution(package,BLOBS,SOURCE)
    return core,storage,package

def verify(core,storage,store,package):
    head=store.head()
    actual=storage.verify_consumer(store,provider_id=PROVIDER_ID,repository=REPOSITORY,
        expected_head=head,expected_inventory=storage.inventory_heads(store),source_revision=SOURCE,
        package=package,blobs=BLOBS,as_of=core.now())
    require(actual["status"]=="verified","installed views invalid")
    pin=storage.verify_observation_workflow_pin(store,expected_head=head,source_revision=SOURCE,
        package=package,blobs=BLOBS,workflow_source_revision=SOURCE,workflow_blobs=BLOBS)
    require(pin["status"]=="matches","workflow repin required")
    return storage.load_tree(store.tree(head)),actual

def approved_policy(state):
    policy=state["config/policy.json"]
    conf=policy.get("configuration") or {}
    return (policy["observation_mode"]=="interval" and conf.get("interval_seconds")==INTERVAL
            and conf.get("actor")==ACTOR and conf.get("authorization")==AUTH)

def stage(core,storage,store,package,event,verifier):
    """Use existing supported storage APIs. No network or remote publication here."""
    state,_=verify(core,storage,store,package)
    head=store.head()
    require(not core.pending_metadata_requests(state) and not core.pending_rename_requests(state),
            "pending operation requires reconciliation")
    mode=state["config/policy.json"]["observation_mode"]
    if event=="push":
        if mode!="manual" or head!=INITIAL_CANONICAL:
            return {"status":"activation_not_applicable","candidate":None}
        result=storage.publish_observation_policy(store,provider_id=PROVIDER_ID,repository=REPOSITORY,
            expected_head=head,mode="interval",interval_seconds=INTERVAL,
            expected_policy_digest=core.library_digest(state["config/policy.json"]),actor=ACTOR,
            authorization=AUTH,recorded_at=core.now(),verifier=verifier)
        require(result["status"]=="verified","configuration result unresolved")
        configured,_=verify(core,storage,store,package)
        require(approved_policy(configured),"configuration readback mismatch")
        new_requests=[v for p,v in core.entries(configured,"operations/requests/") if p not in state]
        require(len(new_requests)==1 and new_requests[0]["operation"]=="configure_observation",
                "unexpected configuration receipt")
        rid=new_requests[0]["id"]
        require(storage.verify_metadata_receipt(store,expected_head=store.head(),request_id=rid)["historical_commit_tree_verified"],
                "configuration receipt invalid")
        return {"status":"configured","candidate":store.head(),"request_id":rid}
    require(event=="schedule","unsupported invocation")
    if mode=="manual":
        return {"status":"manual_mode","candidate":None}
    require(approved_policy(state),"interval policy not authorized for this shim")
    result=storage.refresh_configured_observation(store,provider_id=PROVIDER_ID,repository=REPOSITORY,
        expected_head=head,actor=ACTOR,authorization=AUTH,verifier=verifier,include_activity=True,
        window_offset_seconds=OFFSET)
    if result["status"]=="not_due":
        return result
    require(result["status"]=="verified","observation result unresolved")
    final,_=verify(core,storage,store,package)
    path=result["observation_path"]
    receipt=final[path]
    # Preserve honest failed attempts; only a complete observation counts as the witness.
    require(receipt["coverage"] in ("complete","failed"),"unexpected observation coverage")
    if receipt["coverage"]=="complete":
        require(receipt["refs"]=={**storage.inventory_heads(store)["refs"],"A.R.C.H":head},
                "complete observation inventory mismatch")
    return {"status":"observed" if receipt["coverage"]=="complete" else "failed_observation",
            "candidate":store.head(),"observation_path":path,"coverage":receipt["coverage"]}

def host_context(client, event, sha, run_id):
    repo=client.identity()
    run,_=client._get("/actions/runs/"+str(run_id))
    owner=repo["owner"]["id"]
    require(repo["id"]==PROVIDER_ID and repo["full_name"]==REPOSITORY and not repo["private"]
        and repo["default_branch"]=="main","repository identity mismatch")
    require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REPOSITORY")==REPOSITORY
        and os.environ.get("GITHUB_REPOSITORY_ID")==str(PROVIDER_ID)
        and os.environ.get("GITHUB_REF")=="refs/heads/main"
        and os.environ.get("GITHUB_WORKFLOW_REF")==REPOSITORY+"/"+WORKFLOW+"@refs/heads/main"
        and os.environ.get("GITHUB_ACTOR_ID")==str(owner)
        and os.environ.get("GITHUB_RUN_ATTEMPT")=="1","workflow context mismatch")
    require(run["id"]==run_id and run["run_attempt"]==1 and run["status"]=="in_progress"
        and run["event"]==event and run["head_sha"]==sha and run["head_branch"]=="main"
        and run["repository"]["id"]==PROVIDER_ID==run["head_repository"]["id"]
        and run["actor"]["id"]==owner==run["triggering_actor"]["id"]
        and run["path"].split("@",1)[0]==WORKFLOW,"actual workflow identity mismatch")
    if event=="schedule":
        payload=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        require(payload.get("schedule")==CRON,"unexpected cron expression")

def grant(core,storage,store,client,event,sha,run_id,before):
    """Host grant is bounded to the current invocation, canonical identity and exact request."""
    operation="configure_observation" if event=="push" else "automatic_observation"
    state=storage.load_tree(store.tree(store.head()))
    m=state["manifest.json"]
    row=next(v for _,v in core.entries(state,"branches/records/") if v["system_branch"] and v["presence"]=="present")
    original=store.head()
    def approve(q):
        host_context(client,event,sha,run_id)
        current=store.head()
        permitted=(q["operation"]==operation and q["repository_id"]==m["id"]
            and q["branch_id"]==row["id"] and q["expected_head"]==current
            and q["actor"]==ACTOR and q["authorization"]==AUTH
            and q["expected_tip"] in ({original,row["tip"]} if event=="push" else {original})
            and inventory()==before
            and storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":current})
        if event=="push":
            permitted=permitted and original==INITIAL_CANONICAL and state["config/policy.json"]["observation_mode"]=="manual"
        else:
            permitted=permitted and current==original and approved_policy(state)
        return {"request":q,"allowed":permitted,
                "reference":"reviewed repository-local "+event+" grant; https://github.com/"+REPOSITORY+"/actions/runs/"+str(run_id)}
    return storage.workflow_authority_verifier(client,workflow_path=WORKFLOW,head_sha=sha,head_branch="main",
        run_id=run_id,run_attempt=1,event=event,actor=ACTOR,operations={operation},approve=approve)

def publish(core,storage,store,package,before,result,client,event,sha,run_id,token,directory):
    final=store.head();old=before["refs"]["A.R.C.H"]
    require(final==result["candidate"] and final!=old,"invalid publication candidate")
    require(store.git("merge-base","--is-ancestor",old,final)==b"","non-descendant candidate")
    expected={**before["refs"],"A.R.C.H":final}
    require(storage.inventory_heads(store)["refs"]==expected,"isolated ref drift")
    previous=store.tree(old);after=store.tree(final)
    immutable=[p for p in previous if p.startswith(("history/","observations/","operations/","workspace/","reports/"))]
    require(all(after.get(p)==previous[p] for p in immutable),"prior history modified")
    require(set(previous)<=set(after),"old path removed")
    verify(core,storage,store,package)
    host_context(client,event,sha,run_id)
    require(inventory()==before,"remote drift before publication")
    env=clean_env()
    env.update(GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
        GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode())
    # No force, no automatic retry and no credential-bearing output.
    proc=subprocess.run(["git","--git-dir="+str(store.directory),"-c","core.hooksPath="+os.devnull,
        "push","--porcelain",URL,final+":refs/heads/A.R.C.H"],env=env,capture_output=True,timeout=120)
    require(proc.returncode==0,"publication rejected or uncertain; inspect exact refs, never retry")
    require(inventory()=={"default_branch":"main","refs":expected},"remote publication readback unresolved")
    dest=str(Path(directory)/"readback.git")
    git("clone","--bare","--no-tags","--quiet",URL,dest)
    actual=storage.BareGitStore(dest)
    require(storage.inventory_heads(actual)["refs"]==expected and actual.tree(final)==after,"fresh clone readback mismatch")
    state,verified=verify(core,storage,actual,package)
    if result["status"]=="configured":
        require(approved_policy(state),"published configuration mismatch")
        require(storage.verify_metadata_receipt(actual,expected_head=final,request_id=result["request_id"])["historical_commit_tree_verified"],
                "published configuration receipt invalid")
    else:
        receipt=state[result["observation_path"]]
        require(receipt["coverage"]==result["coverage"] and str(run_id) in receipt["provenance"]["reference"],
                "published observation provenance mismatch")
    require(inventory()=={"default_branch":"main","refs":expected},"remote drift after readback")
    emit(result["status"],event=event,run_id=run_id,workflow_revision=sha,source_revision=SOURCE,
         previous_head=old,head=final,coverage=result.get("coverage"),observation_path=result.get("observation_path"),
         request_id=result.get("request_id"),history_preserved=len(immutable),unrelated_refs_preserved=len(expected)-1,
         remote_readback=True,views_valid=verified["status"]=="verified")
    require(result["status"]!="failed_observation","failed observation recorded; no complete witness")

def main():
    event=os.environ["GITHUB_EVENT_NAME"];sha=os.environ["GITHUB_SHA"];run_id=int(os.environ["GITHUB_RUN_ID"])
    require(event in ("push","schedule") and os.environ.get("GITHUB_REPOSITORY")==REPOSITORY
        and os.environ.get("GITHUB_REF")=="refs/heads/main","wrong repository, event or branch")
    before=inventory()
    require(before["refs"]["main"]==sha,"default branch advanced")
    with tempfile.TemporaryDirectory() as directory:
        dest=str(Path(directory)/"consumer.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        git("--git-dir="+dest,"remote","remove","origin")
        require(not git("--git-dir="+dest,"remote").strip(),"isolated clone still connected")
        root=Path(__file__).resolve().parents[1]
        require(git("rev-parse","HEAD",cwd=root).decode().strip()==sha,"checkout revision mismatch")
        for path in (WORKFLOW,SCRIPT):
            require((root/path).read_bytes()==git("--git-dir="+dest,"show",sha+":"+path),"workflow payload mismatch")
        core,storage,package=load_package(dest,Path(directory)/"package")
        store=storage.BareGitStore(dest)
        require(storage.inventory_heads(store)==before,"clone inventory drift")
        token=os.environ["ARCH_TOKEN"]
        client=storage.GitHubReadClient(REPOSITORY,PROVIDER_ID,token=token)
        host_context(client,event,sha,run_id)
        result=stage(core,storage,store,package,event,grant(core,storage,store,client,event,sha,run_id,before))
        if result.get("candidate") is None:
            require(storage.inventory_heads(store)==before and inventory()==before,"no-op changed state")
            emit(result["status"],event=event,source_revision=SOURCE,head=store.head(),publication=False)
            return
        publish(core,storage,store,package,before,result,client,event,sha,run_id,token,directory)

if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,subprocess.SubprocessError,OSError) as error:
        # Do not print transport exceptions, command arguments, or credentials.
        emit("BLOCKED",error_type=type(error).__name__,reason=str(error) if isinstance(error,ValueError) else "inspect exact refs and run evidence")
        sys.exit(1)
