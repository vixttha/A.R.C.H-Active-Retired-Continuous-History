"""One-shot, owner-authorized v0.0.1.2 production adoption and continuity.
No scheduler; no release; no external repository writes. Exact baseline only."""
import base64,json,os,subprocess,sys,tempfile
from pathlib import Path
R="vixttha/A.R.C.H-Active-Retired-Continuous-History"
PID=1478127836
URL="https://github.com/"+R+".git"
SOURCE="f8325416758a4b7e58fd7eb670bef5b997fd7285"
BASE="ab3a32080b1f15bcebc48cc90cd534299c04caf2"
OLD="873ed7f9c64162cd61c98f6e46b13ea47d7a0481"
PREVIOUS_SOURCE=BASE
WORK="development/self-dogfood"
WORK_BASE="aa1c4596dda3fecacfc582e1d7d534da577bcdfe"
LANE="development/v0.0.1.2"
CATALOG="389eb46c34a2705b4bef6e798796118291664611"
FROZEN="eb954e2879a525a0e94e3cdb99bdded6b3832aba"
MAIN_RUN=48297185253
WORKFLOW=".github/workflows/self-dogfood.yml"
ACTOR="github-actions:arch-v0012-production-adoption"
AUTH="Owner-approved exact v0.0.1.2 integration, live upgrade and on-demand Library reconciliation; no release or recurring scheduler"
RIGHTS="Owner-authorized same-repository use; no general redistribution permission"
PINS={
    "LICENSE": "90abd0e6c64a135f42451762337a397bf27f4862",
    "AGENTS.md": "ec9869471b30df882a687a2a9870ed42bee2ea9a",
    "README.md": "90d8b52b746a9832fccae7f533a673c4bfab8492",
    "schemas/v1/branch-record.schema.json": "956b392b3c42a06e3a904ae800a2da5938bcb6d5",
    "schemas/v1/event.schema.json": "8798bd0a32a3c3c3ff6e6e17bfaf3727a312c72f",
    "schemas/v1/observation.schema.json": "28c290c6d85c6c337ca86d24b2f1e3a834fa6d0f",
    "schemas/v1/operation.schema.json": "cf1ad6862d9898532ccfcd16a1eaa7d24a73b46a",
    "schemas/v1/policy.schema.json": "8112baf8a6212bd4d98bb998b1aa1916a63bec83",
    "schemas/v1/report.schema.json": "1fd4665f459398931804f3e13c856441f1d3f510",
    "schemas/v1/repository.schema.json": "bbf705691ffd89061c917273ef6c2bbdecb14c7c",
    "schemas/v1/work-scope.schema.json": "e067985b687a4a2965e23787d08d5e248feb35d3",
    "schemas/v1/workspace-membership.schema.json": "304d0fbc9802fc98eaea81f1582ab712857706f7",
    "tools/README.md": "1df1e042d4b7d57ee6895ac8bbd55f67c599ef16",
    "tools/arch_core.py": "3c65978823688db7416fd2103e45a8011a45340f",
    "tools/arch_storage.py": "b67fd437755719c2dae4ea00d78903db5924e3d0"
}
REFS={
    "A.R.C.H": "873ed7f9c64162cd61c98f6e46b13ea47d7a0481",
    "Instructions-HQ": "cecf7b1751e044a498661575334f11a48f32d67b",
    "Provenistem": "389eb46c34a2705b4bef6e798796118291664611",
    "arch-validation/native-integrated-v0.0.0.9": "c963f7633caa55d5dad068ba03fa05c1bb36e867",
    "architecture/r1": "c6f57e665445f9324ffa031ac5faef495fd64816",
    "development/self-dogfood": "aa1c4596dda3fecacfc582e1d7d534da577bcdfe",
    "development/v0.0.0.2": "947e9329887fcd5b89d624236673fadc7badb849",
    "development/v0.0.0.3": "08f104b5fe0f428e3fb04e2dc9643bf05fd22083",
    "development/v0.0.0.4": "c1d6adba445dbbb2058576206e1863087dd09028",
    "development/v0.0.0.5": "64061f471d69a25c8b459f49651731e4bf36e613",
    "development/v0.0.0.6": "53de42e9cd500641b024a597828ed4a26a4b6f02",
    "development/v0.0.0.7": "cacdf44008ed75d11c564972edf726e10f350793",
    "development/v0.0.0.8": "4b155694a14663a39cad67b149c3516bc6732f6c",
    "development/v0.0.0.9": "de29dfe4c21cfc5a37a2a7e878bd1aceddfc355f",
    "development/v0.0.0.10": "5d3061a4731a11e468e69d8708eb54df33f1a259",
    "development/v0.0.0.11": "e2e3e49a8d69d4194dbab64f1649d8aebdc3145e",
    "development/v0.0.0.12": "cae26f8d9a13ac7df3287bc9cb1b91c20277ea1d",
    "development/v0.0.1-first-release": "b56ebfbe5a4e7e6e727f0f6798f5632c904a82fa",
    "development/v0.0.1": "d6c2aa830ff46ab937b9555468aaaa2426950132",
    "development/v0.0.1.1": "ab3a32080b1f15bcebc48cc90cd534299c04caf2",
    "development/v0.0.1.2": "f8325416758a4b7e58fd7eb670bef5b997fd7285",
    "docs/readme-adoption": "74ecbd36b9cab8ed827de2168a3962c42643e21c",
    "main": "f8325416758a4b7e58fd7eb670bef5b997fd7285",
    "review/arch-provenistem-reconciliation": "a347a93f324465879b6986a1e4d3d00287d5fcb1",
    "review/provenistem-032-qualified": "72df2a8b8ee743925427494c65c5064d65310a3c",
    "review/provenistem-032-release-adoption": "49d1c0df0fd210eb8efe04ca2a716e7594af6d0d",
    "review/provenistem-catalog-reconciliation-v0.0.0.12": "79e5347bf0210d5c62616589ed316c5220a1d497",
    "review/provenistem-master-history-v0.0.0.12": "37016d04a0e29a1b51cc8f40232cab2f166f1e66",
    "review/provenistem-upgrade-v0.0.2.30": "1b45b06f37d15b80eb47fc351cf7326a9b433366",
    "review/provenistem-v0.0.2.31-upgrade": "7cd0316be26083d2442e88c20216f41dc91ff2d8"
}
def require(v,msg):
    if not v:raise ValueError(msg)
def env():
    result={k:v for k,v in os.environ.items() if not k.startswith("GIT_") and k!="ARCH_TOKEN"}
    result.update(GIT_TERMINAL_PROMPT="0",GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull)
    return result
def git(*args,cwd=None):
    return subprocess.check_output(["git",*args],cwd=cwd,env=env(),stderr=subprocess.PIPE,timeout=120)
def remote_heads():
    return dict((name.removeprefix("refs/heads/"),sha) for sha,name in
        (line.split() for line in git("ls-remote","--heads",URL).decode().splitlines()))
def emit(stage,**fields):
    print("ARCH_V0012_PRODUCTION "+json.dumps({"stage":stage,**fields},sort_keys=True),flush=True)
def main():
    head=os.environ["GITHUB_SHA"];run_id=int(os.environ["GITHUB_RUN_ID"]);token=os.environ["ARCH_TOKEN"]
    ref="https://github.com/"+R+"/actions/runs/"+str(run_id)
    require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ["GITHUB_REPOSITORY"]==R
        and os.environ["GITHUB_REF"]=="refs/heads/"+WORK and os.environ["GITHUB_EVENT_NAME"]=="push"
        and os.environ["GITHUB_RUN_ATTEMPT"]=="1","wrong invocation")
    expected={**REFS,WORK:head}
    require(remote_heads()==expected,"one-shot baseline drift")
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory);dest=str(root/"consumer.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        git("--git-dir="+dest,"remote","remove","origin")
        require(not git("--git-dir="+dest,"remote").strip(),"clone not disconnected")
        require(git("--git-dir="+dest,"rev-parse",head+"^").decode().strip()==WORK_BASE,"unexpected work ancestry")
        package={};pkg=root/"package"
        for p,blob in PINS.items():
            src=p if p=="LICENSE" else "distribution/"+p
            require(git("--git-dir="+dest,"rev-parse",SOURCE+":"+src).decode().strip()==blob,"source blob mismatch")
            raw=git("--git-dir="+dest,"show",SOURCE+":"+src)
            package[p]=raw.decode("utf-8")
            path=pkg/p;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        sys.path.insert(0,str(pkg/"tools"))
        import arch_core as core
        import arch_storage as storage
        require(set(package)==core.PACKAGE_PATHS,"package mismatch")
        store=storage.BareGitStore(dest)
        before=storage.inventory_heads(store)
        require(before=={"default_branch":"main","refs":expected},"isolated clone inventory drift")
        client=storage.GitHubReadClient(R,PID,token=token)
        def host():
            repo=client.identity();run,_=client._get("/actions/runs/"+str(run_id));owner=repo["owner"]["id"]
            require(repo["id"]==PID and repo["default_branch"]=="main" and not repo["private"]
                and str(owner)==os.environ["GITHUB_ACTOR_ID"] and run["id"]==run_id
                and run["run_attempt"]==1 and run["status"]=="in_progress" and run["event"]=="push"
                and run["head_sha"]==head and run["head_branch"]==WORK and run["repository"]["id"]==PID==run["head_repository"]["id"]
                and run["actor"]["id"]==owner==run["triggering_actor"]["id"] and run["path"].split("@",1)[0]==WORKFLOW,
                "actual owner-triggered workflow mismatch")
            ci,_=client._get("/actions/runs/"+str(MAIN_RUN))
            require(ci["head_sha"]==SOURCE and ci["head_branch"]=="main" and ci["event"]=="push"
                and ci["status"]=="completed" and ci["conclusion"]=="success","actual main CI not passing")
        host()
        for path in (".github/workflows/arch-observation.yml","tools/arch_observation.py"):
            require(path not in store.tree(SOURCE),"retired scheduler present")
        digest=storage.verify_distribution(package,PINS,SOURCE)
        original=store.tree(OLD);old_package={p:original[p] for p in package}
        prior=storage._read_predecessor(original,old_package)
        require(prior["manifest.json"]["source_revision"]==PREVIOUS_SOURCE and prior["config/policy.json"]["observation_mode"]=="manual"
            and prior["config/policy.json"]["configuration"]["interval_seconds"] is None,"unexpected prior package/policy")
        require(not core.pending_rename_requests(prior) and not core.pending_metadata_requests(prior),"pending operation")
        def verify(target):
            v=storage.verify_consumer(target,provider_id=PID,repository=R,expected_head=target.head(),
                expected_inventory=storage.inventory_heads(target),source_revision=SOURCE,package=package,blobs=PINS,as_of=core.now())
            require(v["status"]=="verified","installed verification failed")
            state=storage.load_tree(target.tree(target.head()))
            require(state["config/policy.json"]==prior["config/policy.json"],"manual policy changed")
            return state
        def publish(previous,wanted):
            host()
            require(remote_heads()=={**expected,"A.R.C.H":previous},"remote drift before publish")
            require(store.head()==wanted and store.git("merge-base","--is-ancestor",previous,wanted)==b"","non-fast-forward candidate")
            require(storage.inventory_heads(store)["refs"]=={**expected,"A.R.C.H":wanted},"isolated refs changed")
            e=env();e.update(GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
                GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode())
            result=subprocess.run(["git","--git-dir="+dest,"-c","core.hooksPath="+os.devnull,"push","--porcelain",
                URL,wanted+":refs/heads/A.R.C.H"],env=e,capture_output=True,timeout=120)
            require(result.returncode==0,"publication rejected or uncertain; inspect actual refs, never replay")
            require(remote_heads()=={**expected,"A.R.C.H":wanted},"remote readback mismatch")
            commit,_=client._get("/git/commits/"+wanted)
            require(commit["sha"]==wanted and commit["tree"]["sha"]==store.git("rev-parse",wanted+"^{tree}").decode().strip(),"remote tree mismatch")
        def upgrade_grant(q):
            host()
            allowed=(q["operation"]=="upgrade" and q["repository"]==R and q["provider_id"]==PID
                and q["actor"]==ACTOR and q["authorization"]==AUTH and q["rights_reference"]==RIGHTS
                and q["source_revision"]==SOURCE and q["previous_source"]==PREVIOUS_SOURCE
                and q["expected_head"]==OLD==store.head() and q["package_digest"]==digest
                and q["inventory_digest"]==core.library_digest(before) and remote_heads()==expected)
            return {"request":q,"allowed":allowed,"reference":ref+"; exact owner-approved v0.0.1.2 upgrade"}
        result=storage.upgrade_consumer(store,provider_id=PID,repository=R,expected_head=OLD,expected_inventory=before,
            source_revision=SOURCE,package=package,blobs=PINS,old_package=old_package,actor=ACTOR,authorization=AUTH,
            rights_reference=RIGHTS,recorded_at=core.now(),verifier=upgrade_grant)
        require(result["status"]=="upgrade_verified","upgrade failed")
        upgraded=store.head();up_files=store.tree(upgraded)
        require(store.tree(OLD)==original,"old commit changed")
        for p in prior:
            if p in ("manifest.json","repository/repository.json"):
                require(json.loads(up_files[p])=={**json.loads(original[p]),"source_revision":SOURCE},"identity changed")
            else:require(up_files[p]==original[p],"canonical bytes changed: "+p)
        state=verify(store)
        receipts=[v["id"] for _,v in core.entries(prior,"operations/requests/") if v["kind"] in ("metadata","canonical_migration")]
        require(len(receipts)==77,"unexpected prior receipt roster")
        for rid in receipts:require(storage.verify_metadata_receipt(store,expected_head=upgraded,request_id=rid)["historical_commit_tree_verified"],"historical receipt mismatch")
        publish(OLD,upgraded)
        emit("upgrade",status="PASS",previous=OLD,head=upgraded,source=SOURCE,package_blobs=len(PINS),
            preserved_records=len(prior)-2,prior_receipts=len(receipts),manual_mode=True,main_run=MAIN_RUN)
        def state():return storage.load_tree(store.tree(store.head()))
        def row(name):return next(v for _,v in core.entries(state(),"branches/records/") if v["name"]==name and v["presence"]=="present")
        def delegate(op,name,tip):
            def approve(q):
                host()
                allowed=(q["operation"]==op and q["repository_id"]==state()["manifest.json"]["id"]
                    and q["branch_id"]==row(name)["id"] and q["expected_tip"]==tip and q["expected_head"]==store.head()
                    and q["actor"]==ACTOR and q["authorization"]==AUTH
                    and remote_heads()=={**expected,"A.R.C.H":upgraded}
                    and storage.inventory_heads(store)["refs"]=={**expected,"A.R.C.H":store.head()})
                return {"request":q,"allowed":allowed,"reference":ref+"; bounded "+op+" for "+name}
            return storage.workflow_authority_verifier(client,workflow_path=WORKFLOW,head_sha=head,head_branch=WORK,
                run_id=run_id,run_attempt=1,event="push",actor=ACTOR,operations={op},approve=approve)
        snap=client.collect_observation(expected_head=upgraded,include_activity=True)
        require(snap["coverage"]=="complete" and snap["refs"]=={**expected,"A.R.C.H":upgraded},"actual REST observation incomplete or drifted")
        observation=storage.refresh_observation(store,provider_id=PID,repository=R,expected_head=upgraded,snapshot=snap,
            recorded_at=core.now(),authorization=AUTH,actor=ACTOR,verifier=delegate("manual_observation","A.R.C.H",upgraded))
        require(observation["status"]=="verified","observation failed")
        observed_path=observation["observation_path"]
        require(state()[observed_path]["refs"]==snap["refs"],"observation readback mismatch")
        require(set(v["name"] for _,v in core.entries(state(),"branches/records/") if v["presence"]=="present")==set(expected),"inventory coverage mismatch")
        emit("observation",status="PASS",event="on-demand",refs=len(expected),coverage=snap["coverage"],
            activity=snap["provenance"]["metadata"]["activity"],path=observed_path)
        new_receipts=[]
        def ev(tip,stamp,kind="host_evidence",reference=None):
            return {"source":ACTOR if kind=="owner_declaration" else "GitHub pinned repository evidence",
                "reference":reference or "https://github.com/"+R+"/commit/"+tip,"revision":tip,"kind":kind,"recorded_at":stamp}
        def metadata(op,name,**kw):
            current=row(name)
            result=storage.publish_receipted_metadata(store,operation=op,verifier=delegate(op,name,current["tip"]),
                provider_id=PID,repository=R,branch_id=current["id"],expected_tip=current["tip"],expected_head=store.head(),
                actor=ACTOR,authorization=AUTH,**kw)
            require(result["status"]=="verified",op+" "+name+" unresolved")
            rid=result["request_id"];new_receipts.append(rid)
            require(storage.verify_metadata_receipt(store,expected_head=store.head(),request_id=rid)["historical_commit_tree_verified"],"new receipt invalid")
        # Exact historical checkpoint corrections, proven by the candidate rehearsal.
        # Pinned historical VERSION and commit-subject evidence, not branch-name inference.
        checkpoints=["development/v0.0.1"]+["development/v0.0.0."+str(i) for i in range(2,13)]
        objectives=["A.R.C.H development checkpoint","canonical record foundation","Repository Branch Library","Workspace Branch Coordination","Lifecycle Management & Historical Intelligence","Reporting, Authority & Dependency Analysis","Installation & Upgrade System","Real-Project Adoption & Bug Fixes","Final acceptance reconciliation","Core Reliability & Recovery","Authority & Operational Reliability","Product & Governance Consolidation"]
        previous=None
        for i,name in enumerate(checkpoints,1):
            rr=row(name);tip=rr["tip"]
            version=store.git("show",tip+":VERSION").decode().strip()
            assert version=="v0.0.0."+str(i)
            subject=store.git("show","-s","--format=%s",tip).decode().strip()
            stamp=core.now()
            links=[]
            if previous:
                # Record only actual ancestry between inspected version checkpoints.
                store.git("merge-base","--is-ancestor",previous["tip"],tip)
                links=[{"branch_id":previous["id"],"kind":"related","evidence":ev(tip,stamp)}]
            objective=objectives[i-1]
            plan=store.git("show",tip+":DEVELOPMENT.md").decode()
            heading=("# A.R.C.H development checkpoint — "+version if i==1 else "## "+version+" — "+objective)
            assert heading in plan.splitlines(), "pinned objective heading mismatch"
            desc="Source version "+version+" — "+objective+"; pinned checkpoint commit: "+subject
            if i==1:desc+=". Branch name is development/v0.0.1; VERSION is v0.0.0.1, not the first functional release."
            old_context=(rr.get("context") or {}).get("event_id")
            metadata("context_decision",name,expected_previous=old_context,data={
                "description":desc,
                "what_happened":"Documented objective: "+objective+". Pinned Git commit subject: "+subject+". This is a recorded source checkpoint, not release evidence.",
                "remaining":"Inspect exact source and acceptance evidence when needed; no current assignment or release inferred.",
                "next_context":"Use the pinned VERSION, commit and previous checkpoint relationship to locate relevant implementation.",
                "source_references":[{"revision":tip,"path":"VERSION","reference":"https://github.com/"+R+"/commit/"+tip},
                    {"revision":tip,"path":"DEVELOPMENT.md","reference":"https://github.com/"+R+"/commit/"+tip}],
                "relationships":links,"pull_requests":[]},
                reason="Revision-bound historical checkpoint context reconciliation",evidence=[ev(tip,stamp)],recorded_at=stamp)
            previous=rr
        current=row(WORK);tip=current["tip"];stamp=core.now()
        require(tip==head,"operational lane mismatch")
        # Prior closure proves the old self-dogfood activity claim is stale; this is a one-time operation.
        prior_run,_=client._get("/actions/runs/48287997518")
        require(prior_run["head_sha"]==WORK_BASE and prior_run["conclusion"]=="success","prior closure not verified")
        events=core.lifecycle_events(state(),current["id"])
        metadata("lifecycle_decision",WORK,expected_previous=events[-1]["id"],
            expected_tree=store.git("rev-parse",tip+"^{tree}").decode().strip(),kind="classification",
            changes={"activity":"Idle","completion":"Unknown","historical_role":"Audit Evidence"},
            reason="Previous operational closure verified; this one-time operation records no recurring work; earlier scopes remain outstanding",
            evidence=[ev(tip,stamp,reference=ref+"; exact successor of prior closure https://github.com/"+R+"/actions/runs/48287997518")],recorded_at=stamp)
        current=row(LANE);stamp=core.now()
        require(current["tip"]==SOURCE==row("main")["tip"],"integrated source mismatch")
        events=core.lifecycle_events(state(),current["id"])
        metadata("lifecycle_decision",LANE,expected_tree=store.git("rev-parse",SOURCE+"^{tree}").decode().strip(),
            expected_previous=events[-1]["id"] if events else None,kind="classification",
            changes={"purpose":"Feature","disposition":"Active","historical_role":"Snapshot","activity":"Idle","completion":"Complete","integration":"Integrated"},
            reason="Exact owner-approved integrated engineering checkpoint, not a release",
            evidence=[ev(SOURCE,stamp,reference="https://github.com/"+R+"/actions/runs/"+str(MAIN_RUN))],recorded_at=stamp)
        contexts={
            "main":("Authoritative integrated A.R.C.H v0.0.1.2 source; unreleased.","Exact main CI passed and the permanent package upgrade was verified.","Retain manual observation and frozen catalog; separate release authority required.","ACCEPTANCE.md"),
            LANE:("Integrated v0.0.1.2 Repository Library Intelligence checkpoint; unreleased.","Ordinary engineering acceptance and main integration passed; permanent package upgrade verified.","Use this exact source and read actual operational closure evidence in issue #3. No publication asserted.","DEVELOPMENT.md"),
            "Provenistem":("Permanent Provenistem .32 catalog; twelve features and 102 frozen criteria.","Six existing records received verified append-only evidence; no original criterion or decision changed.","Retain frozen requirements and reconcile demonstrated future adoption findings only.","provenistem/ideas/records/IDEA-000001.json"),
            WORK:("Historical one-time self-adoption evidence; not a recurring development task.","Prior .1.1 closure verified; this one-time operation reconciles .1.2 Library intelligence.","Earlier scopes remain historical obligations unless explicitly reconciled. See actual workflow result for completion.","tools/production_v0012.py")
        }
        for name,(description,happened,next_context,path) in contexts.items():
            current=row(name);tip=current["tip"];stamp=core.now()
            store.git("cat-file","-e",tip+":"+path)
            data={"description":description,"what_happened":happened,"remaining":next_context,"next_context":next_context,
                "source_references":[{"revision":tip,"path":path,"reference":"https://github.com/"+R+"/commit/"+tip}],
                "relationships":[],"pull_requests":[]}
            if name==LANE:data["relationships"]=[{"branch_id":row("main")["id"],"kind":"related","evidence":ev(tip,stamp)}]
            metadata("context_decision",name,expected_previous=(current.get("context") or {}).get("event_id"),data=data,
                reason="Revision-bound production Library reconciliation after owner-approved integration",
                evidence=[ev(tip,stamp)],recorded_at=stamp)
        # Keep all prior membership decisions and scope records unchanged; record only the explicitly assigned lane.
        old_scopes=[(p,v) for p,v in core.entries(prior,"workspace/scopes/")]
        current=row(LANE);stamp=core.now();previous=core.latest_memberships(state()).get(current["id"])
        scope={"base":BASE,"head":SOURCE,"description":"Integrated v0.0.1.2 Library Intelligence engineering checkpoint; unreleased",
            "release_condition":"Unreleased","integration":"Integrated","work_condition":"Complete",
            "release_evidence":[ev(SOURCE,stamp,"owner_declaration",ref+"; no release authorized")],
            "context_evidence":[ev(SOURCE,stamp,reference="https://github.com/"+R+"/actions/runs/"+str(MAIN_RUN)),ev(SOURCE,stamp,"owner_declaration",ref)],
            "blockers":["Separate release authorization remains pending."],
            "next_context":"Check actual one-time operational closure result and issue #3; preserve history and manual mode.",
            "relationships":[]}
        metadata("workspace_decision",LANE,expected_previous=previous["id"] if previous else None,
            membership="Participating",scopes=[scope],reason="Explicit owner-authorized v0.0.1.2 assignment; no inferred membership or changes to prior scopes",
            evidence=[ev(store.head(),stamp,"owner_declaration",ref)],recorded_at=stamp)
        final=store.head();after=store.tree(final);final_state=verify(store)
        immutable=[p for p in original if p.startswith(("history/","operations/","observations/","workspace/","reports/"))]
        require(set(original)<=set(after) and all(after[p]==original[p] for p in immutable),"prior immutable history changed")
        require(not core.pending_metadata_requests(final_state) and not core.pending_rename_requests(final_state),"pending operation")
        def navigation(target):
            st=verify(target);v=core.workspace_view(st,target.head(),core.now())
            current=next((x for x in v["participating"] if x["name"]==LANE),None)
            require(current is not None,"current Workspace mismatch")
            require(current["tip"]==SOURCE and any(x["scope_status"]=="current" and x["integration"]=="Integrated"
                and x["release_condition"]=="Unreleased" for x in current["scopes"]),"current release scope mismatch")
            require(all(st[p]==value for p,value in old_scopes),"prior scopes lost")
            require(all(st[p]==value for p,value in core.entries(prior,"workspace/memberships/")),"prior memberships lost")
            require("## Resume work" in target.tree(target.head())["views/WORKSPACE.md"],"resume navigation missing")
            require("Earlier or unresolved scope recorded blocker (reconcile)" in target.tree(target.head())["views/WORKSPACE.md"],"scope distinction missing")
            health=core.observation_health(st,core.now(),current_refs=storage.inventory_heads(target)["refs"],current_default="main")
            require(health["mode"]=="manual" and health["inventory_drift"]["status"]=="matches_last_complete","inventory/policy mismatch")
            lib=core.repository_library(st,target.head(),core.now())
            require(len(lib["branches"])==len(expected),"branch identity count mismatch")
            require(all(x.get("context") for x in lib["branches"] if not x["system_branch"]),"missing branch context")
            byname={x["name"]:x for x in lib["branches"]}
            require(byname["development/v0.0.1"]["context"]["data"]["description"].startswith("Source version v0.0.0.1"),"version reconciliation missing")
            for name in checkpoints:
                require(byname[name]["context_status"]=="recorded_current_revision","checkpoint context stale")
            require(byname[WORK]["completion"]=="Unknown" and byname[WORK]["disposition"]=="Active","self-dogfood classification mismatch")
            require("## Find branches" in target.tree(target.head())["views/REPOSITORY-OVERVIEW.md"],"Library navigation missing")
            for query in ("v0.0.0.1","record contracts","scope obligations","native rename","observation","provenistem"):
                full=core.search_library(st,target.head(),core.now(),query=query)
                short=core.search_library(st,target.head(),core.now(),query=query,compact=True,explain=True)
                require(full["match_count"]>0 and [x["id"] for x in full["branches"]]==[x["id"] for x in short["branches"]],"Library search mismatch")
                require(all(x["match_explanation"]["evidence_count"]>0 for x in short["branches"]),"explanations missing")
            for rid in receipts+new_receipts:
                require(storage.verify_metadata_receipt(target,expected_head=target.head(),request_id=rid)["historical_commit_tree_verified"],"receipt readback invalid")
            return len(lib["branches"]),len(old_scopes)
        navigation(store)
        # Catalog is read-only; verify exact current package and unchanged original criteria.
        libdir=str(root/"catalog");store.git("fetch","--no-tags",URL,FROZEN)
        store.git("worktree","add","--detach",libdir,CATALOG)
        cat=Path(libdir)/"provenistem"
        require(json.loads((cat/"DISTRIBUTION-MANIFEST.json").read_text())["version"]=="v0.0.2.32","catalog version")
        total=0
        for n in range(1,13):
            path=f"provenistem/features/records/FEAT-{n:06}.json"
            a=json.loads(store.git("show",FROZEN+":"+path));b=json.loads(store.git("show",CATALOG+":"+path))
            require(a["acceptance_criteria"]==b["acceptance_criteria"] and b["release_membership"]=="NOT_ASSERTED","catalog drift")
            total+=len(b["acceptance_criteria"])
        require(total==102 and len(list((cat/"features/records").glob("*.json")))==12,"catalog count")
        subprocess.run([sys.executable,"-B","tools/library.py","check"],cwd=cat,check=True)
        publish(upgraded,final)
        readback=str(root/"readback.git");git("clone","--bare","--no-tags","--quiet",URL,readback)
        actual=storage.BareGitStore(readback)
        require(actual.head()==final and actual.tree(final)==after and storage.inventory_heads(actual)["refs"]=={**expected,"A.R.C.H":final},"independent remote clone mismatch")
        count,old_count=navigation(actual)
        require(remote_heads()=={**expected,"A.R.C.H":final},"final ref drift")
        emit("FINAL",status="PASS",source=SOURCE,canonical=final,upgrade=upgraded,catalog=CATALOG,branches=count,
            previous_history_files=len(immutable),prior_scopes_preserved=old_count,new_receipts=len(new_receipts),
            historical_receipts_verified=len(receipts)+len(new_receipts),manual_mode=True,recurring_scheduler=False,
            current_workspace=LANE,release="NOT_ASSERTED",criteria=total,unrelated_refs_preserved=len(expected)-1,remote_readback=True)
if __name__=="__main__":
    try:main()
    except Exception as error:
        emit("BLOCKED",error_type=type(error).__name__,reason=str(error) if isinstance(error,ValueError) else "inspect exact remote state and run evidence; do not replay")
        raise SystemExit(1)
