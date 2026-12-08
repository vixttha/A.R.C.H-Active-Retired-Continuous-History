"""Owner-approved self-adoption and one real product-native rename.

The fixed A.R.C.H ref must be absent at onboarding. The only other ref
mutation is one native rename of the existing dedicated validation branch.
No default branch, existing development ref, release or permission changes.
"""
import base64,json,os,subprocess,sys,tempfile,time,urllib.request
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage

def emit(label,data):
    print(label+" "+json.dumps(data,sort_keys=True,separators=(",",":")),flush=True)
def git(*args,extra=None):
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0",GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull)
    if extra: env.update(extra)
    return subprocess.check_output(["git",*args],env=env,cwd=ROOT,stderr=subprocess.PIPE)
def main():
    q=json.loads((ROOT/"pilot/integrated-native-validation.json").read_text())
    event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    head=os.environ["GITHUB_SHA"];run_id=int(os.environ["GITHUB_RUN_ID"])
    core.require(os.environ["GITHUB_REPOSITORY"]==q["repository"] and os.environ["GITHUB_REPOSITORY_ID"]==str(q["provider_id"]) and
                 os.environ["GITHUB_REF"]=="refs/heads/development/v0.0.0.9" and os.environ["GITHUB_EVENT_NAME"]=="push" and
                 os.environ["GITHUB_RUN_ATTEMPT"]=="1" and event["before"]==q["expected_event_before"] and event["after"]==head,
                 "one-time owner workflow context mismatch")
    token=os.environ["ARCH_TOKEN"]
    ACTOR="github-actions:arch-integrated-native-validation"
    auth=q["authorization"]
    target=q["repository"];provider=q["provider_id"];url="https://github.com/"+target+".git"
    old,new,tip,tree=(q[k] for k in ("name","destination","tip","tree"))
    bid=None
    class HostClient(storage.GitHubNativeRenameClient):
        def authority_verifier(self,approve):
            return storage.workflow_authority_verifier(self,workflow_path=".github/workflows/development-validation.yml",
                 head_sha=head,head_branch="development/v0.0.0.9",run_id=run_id,run_attempt=1,event="push",
                 actor=ACTOR,operations={"rename_request","rename_result","rename_execute"},approve=approve)
    client=HostClient(target,provider,token=token)
    def verify_host():
        repo=client.identity()
        run,_=client._get("/actions/runs/"+str(run_id))
        owner=repo["owner"]["id"]
        core.require(str(owner)==os.environ["GITHUB_ACTOR_ID"] and run["id"]==run_id and run["run_attempt"]==1 and
                     run["actor"]["id"]==owner and run["triggering_actor"]["id"]==owner and run["head_sha"]==head and
                     run["repository"]["id"]==provider and run["head_repository"]["id"]==provider and run["event"]=="push" and
                     run["head_branch"]=="development/v0.0.0.9" and run["path"].split("@",1)[0]==".github/workflows/development-validation.yml" and
                     run["status"]=="in_progress" and repo["default_branch"]=="main","real owner-triggered workflow not established")
    def refs():
        values,_,limits=client._heads()
        core.require(not limits,"complete host refs unavailable")
        return values
    def post(suffix,payload):
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self,req,fp,code,msg,headers,newurl): return None
        req=urllib.request.Request("https://api.github.com/repos/"+target+suffix,data=json.dumps(payload).encode(),
            headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","Content-Type":"application/json",
                     "User-Agent":"ARCH-integrated-validation","X-GitHub-Api-Version":"2022-11-28"},method="POST")
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=30) as response:
            raw=response.read(4*1024*1024+1)
            core.require(response.status==201 and len(raw)<=4*1024*1024,"provider creation result unavailable")
            return json.loads(raw)
    verify_host()
    before=refs()
    core.require("A.R.C.H" not in before and before.get(old)==tip and before.get("main")==tip and new not in before and
                 before.get("development/v0.0.0.9")==head,"installation or dedicated target drift")
    # Inspect actual source tree and literal references; controlled historical
    # validation evidence may name the test branch, application files may not.
    core.require(len(before)<=100,"reference scan bound")
    for rev in set(before.values()):
        for name in (old,new):
            p=subprocess.run(["git","grep","-l","-F","-e",name,rev,"--"],cwd=ROOT,capture_output=True,text=True)
            core.require(p.returncode in (0,1),"literal scan unavailable")
            allowed={"pilot/native-rename-validation.json","pilot/integrated-native-validation.json"}
            core.require(all(line.startswith(rev+":") and line[len(rev)+1:] in allowed for line in p.stdout.splitlines()),
                         "unexpected test ref dependency")
    package,blobs={},{}
    for p in core.PACKAGE_PATHS:
        path="LICENSE" if p=="LICENSE" else "distribution/"+p
        package[p]=git("show",q["source_revision"]+":"+path).decode()
        blobs[p]=git("rev-parse",q["source_revision"]+":"+path).decode().strip()
    digest=storage.verify_distribution(package,blobs,q["source_revision"])
    staged=core.prepare_installation(provider,target,"main",tip, q["source_revision"],
                 {"refs":before,"pages":1,"coverage":"complete","limitations":[]},package,blobs,core.now())
    # The owner delegated exactly this onboarding to the one-time workflow.
    def adoption_grant(request):
        verify_host()
        allowed=(request["operation"]=="install" and request["repository"]==target and request["provider_id"]==provider and
                 request["expected_head"]==tip and request["source_revision"]==q["source_revision"] and request["package_digest"]==digest and
                 request["inventory_digest"]==core.library_digest({"default_branch":"main","refs":before}) and refs()==before and
                 request["actor"]==ACTOR and request["authorization"]==auth)
        return {"request":request,"allowed":allowed,"reference":"owner-approved one-time self-install; actual run "+str(run_id)}
    storage.adoption_authority(adoption_grant,operation="install",repository=target,provider_id=provider,
        actor=ACTOR,authorization=auth,rights_reference="owner-controlled self-adoption; no public reuse grant",
        source_revision=q["source_revision"],package_digest=digest,expected_head=tip,
        inventory={"default_branch":"main","refs":before},recorded_at=core.now())
    files=staged["files"]
    storage.load_tree(files)
    entries=[{"path":p,"mode":"100644","type":"blob",**({"sha":blobs[p]} if p in blobs else {"content":v})} for p,v in sorted(files.items())]
    staged_tree=post("/git/trees",{"tree":entries})["sha"]
    got,_=client._get("/git/trees/"+staged_tree,{"recursive":"1"})
    core.require(not got["truncated"] and {x["path"]:x["sha"] for x in got["tree"] if x["type"]=="blob"}==
                 {p:core.git_blob_sha(v) for p,v in files.items()},"exact bootstrap tree mismatch")
    candidate=post("/git/commits",{"message":"Initialize owner-approved A.R.C.H self-adoption validation","tree":staged_tree,"parents":[tip]})["sha"]
    verify_host();core.require(refs()==before,"bootstrap host drift")
    post("/git/refs",{"ref":"refs/heads/A.R.C.H","sha":candidate})
    core.require(refs()=={**before,"A.R.C.H":candidate},"bootstrap publication outcome unresolved")
    emit("ARCH_SELF_INSTALL",{"head":candidate,"source_revision":q["source_revision"],"preserved_refs":len(before)})
    with tempfile.TemporaryDirectory() as d:
        def clone(name):
            dest=str(Path(d)/name)
            git("clone","--bare","--no-tags","--quiet",url,dest)
            return storage.BareGitStore(dest)
        store=clone("before.git")
        def publish(updated,expected):
            previous=storage.inventory_heads(store)
            core.require(store.head()==expected and refs()==previous["refs"],"publication preflight drift")
            state=storage.load_tree(store.tree(expected))
            local=storage._publish_operation_state(store,expected,previous,state,updated,core.now())
            verify_host();core.require(refs()==previous["refs"],"remote prepublication drift")
            header=base64.b64encode(("x-access-token:"+token).encode()).decode()
            git("--git-dir="+str(store.directory),"push","--porcelain",url,local+":refs/heads/A.R.C.H",
                extra={"GIT_CONFIG_COUNT":"1","GIT_CONFIG_KEY_0":"http.https://github.com/.extraheader",
                       "GIT_CONFIG_VALUE_0":"AUTHORIZATION: basic "+header})
            core.require(refs()=={**previous["refs"],"A.R.C.H":local},"remote canonical publication unresolved")
            return local
        core.require(store.head()==candidate and storage.inventory_heads(store)["refs"]==refs(),"bootstrap clone mismatch")
        state=storage.load_tree(store.tree(candidate))
        snapshot=client.collect_observation(expected_head=candidate)
        core.require(snapshot["coverage"]=="complete" and snapshot["refs"]==refs(),"initial inventory incomplete")
        updated=core.prepare_observation(state,snapshot,provider,candidate,core.now())
        current=publish(updated,candidate)
        state=storage.load_tree(store.tree(current))
        bid=next(v["id"] for _,v in core.entries(state,"branches/records/") if v["name"]==old)
        risk=client.inspect_rename_risk(expected_head=current,name=old,tip=tip,tree=tree,destination=new)
        core.require(not risk["blockers"] and risk["source_protection"]=={"protected":False,"tip":tip} and
                     risk["active_rules"]=={old:[],new:[]} and risk["pr_coverage"]=="complete" and risk["deployment_coverage"]=="complete" and
                     risk["default_comparison"]["relation"]=="base_ancestor_or_equal","dedicated provider risk unresolved")
        def approve(request):
            allowed=(request["operation"] in ("rename_request","rename_result","rename_execute") and request["required_role"]=="Operator" and
                     request["repository"]==target and request["provider_id"]==provider and request["actor"]==ACTOR and
                     request["authorization"]==auth and request["branch_id"]==bid and request["expected_tip"]==tip and
                     request["expected_head"]==refs().get("A.R.C.H"))
            return {"request":request,"allowed":allowed,"reference":"owner-approved exact dedicated validation operation"}
        checks={k:{"outcome":"clear","reference":"dedicated test ref; actual provider preflight and scoped literal scan; run "+str(run_id)+"; "+k}
                for k in core.DEPENDENCY_CHECKS}
        review={"tip":tip,"tree":tree,"recorded_at":core.now(),"coverage":"complete","checks":checks,"limitations":[]}
        requested=core.prepare_rename_request(state,provider_id=provider,repository=target,expected_head=current,
                 branch_id=bid,expected_tip=tip,expected_tree=tree,destination=new,actor=ACTOR,authorization=auth,
                 reason="dedicated owner-approved integration test; external consumer coverage not exhaustive",
                 review=review,preservation_plan="one native provider rename; preserve exact tip/tree and all other refs; no retry",
                 expected_side_effects=risk["possible_effects"],recorded_at=core.now(),verifier=client.authority_verifier(approve))
        rid=next(v["id"] for p,v in requested.items() if p not in state and p.startswith("operations/requests/"))
        current=publish(requested,current)
        prepared=client.prepare_attempt(expected_head=current,request_id=rid,approve=approve)
        current=publish(prepared["state"],current)
        marker=prepared["attempt_receipt_id"]
        pre=refs()
        claimed=False
        def claim(request):
            nonlocal claimed
            verify_host()
            allowed=(not claimed and request["repository"]==target and request["provider_id"]==provider and
                     request["expected_head"]==current and request["request_id"]==rid and request["attempt_receipt_id"]==marker and
                     refs()==pre)
            if allowed: claimed=True
            return {"request":request,"allowed":allowed,"reference":"exclusive dedicated test ref; one-use owner-triggered run "+str(run_id)+"/1"}
        emit("ARCH_INTEGRATED_INTENT",{"head":current,"request_id":rid,"attempt_receipt_id":marker,"branch_id":bid,"old":old,"new":new})
        result=client.dispatch_prepared(expected_head=current,request_id=rid,attempt_receipt_id=marker,
                    approve=approve,consume_exclusive_claim=claim)
        wanted={**pre};wanted[new]=wanted.pop(old)
        actual=refs()
        for _ in range(15):
            if actual==wanted: break
            if any(actual.get(k)!=v for k,v in pre.items() if k!=old): break
            time.sleep(2);actual=refs()
        effects=False;actual_tree=None
        if actual==wanted:
            branch,_=client._get("/branches/"+quote(new,safe=""))
            commit,_=client._get("/git/commits/"+tip)
            rules,link=client._get("/rules/branches/"+quote(new,safe=""))
            prs=client.collect_open_prs(source_head=current,tip=tip,branch_name=new)
            deployments=[]
            for name in (old,new):
                rows,_,limits=client._page_items("/deployments",{"ref":name},lambda x:x["id"],lambda x:x)
                core.require(not limits,"deployment readback unavailable");deployments.extend(rows)
            actual_tree=commit["tree"]["sha"]
            effects=(branch["name"]==new and branch["commit"]["sha"]==tip and branch["protected"] is False and actual_tree==tree and
                     rules==[] and not link and prs["coverage"]=="complete" and
                     not any((p["head_repository_id"]==provider and p["head"] in (old,new)) or
                             (p["base_repository_id"]==provider and p["base"] in (old,new)) for p in prs["items"]) and
                     not deployments and client.identity()["default_branch"]=="main" and refs()==wanted)
        # Fresh clone after native operation, never substitute local ref deletion.
        store=clone("after.git")
        core.require(store.head()==current and storage.inventory_heads(store)["refs"]==refs(),"post-operation clone drift")
        state=storage.load_tree(store.tree(current))
        snapshot=client.collect_observation(expected_head=current)
        updated=core.prepare_rename_result(state,provider_id=provider,repository=target,expected_head=current,
                 request_id=rid,recorded_at=core.now(),snapshot=snapshot,native_method=result["native_method"],
                 native_reference=result["native_reference"],provider_outcome=result["provider_outcome"],
                 new_tree=actual_tree,side_effects_verified=effects,
                 readback=[{"reference":"actual GitHub native response and visible provider effects; run "+str(run_id),"revision":tip}],
                 expected_previous_receipt=marker,verifier=client.authority_verifier(approve))
        receipt=core.latest_operation_receipts(updated)[rid]
        final=publish(updated,current)
        core.require(receipt["outcome"]=="verified","native outcome unresolved; no retry")
        installed=storage.load_tree(store.tree(final))
        record=installed["branches/records/"+bid+".json"]
        core.require(record["name"]==new and old in record["previous_names"] and record["tip"]==tip and record["id"]==bid,
                     "stable identity readback mismatch")
        verified=storage.verify_consumer(store,provider_id=provider,repository=target,expected_head=final,
            expected_inventory=storage.inventory_heads(store),source_revision=q["source_revision"],package=package,blobs=blobs,as_of=core.now())
        core.require(verified["status"]=="verified" and refs()=={**wanted,"A.R.C.H":final},"final product readback mismatch")
        emit("ARCH_INTEGRATED_NATIVE",{"head":final,"source_revision":q["source_revision"],"request_id":rid,"receipt_id":receipt["id"],
              "branch_id":bid,"previous_names":record["previous_names"],"name":new,"tip":tip,"tree":tree,
              "native_reference":receipt["native_reference"],"outcome":receipt["outcome"],"stable_identity_preserved":True,
              "unrelated_refs_preserved":len(before)-1,"library":verified["library"],"workspace":verified["workspace"],
              "external_consumer_coverage":"not exhaustive; dedicated validation only"})
if __name__=="__main__":
    main()
