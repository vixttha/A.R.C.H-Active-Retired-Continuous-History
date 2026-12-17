"""One-shot, owner-authorized v0.0.1.8 production adoption and continuity.
No scheduler; no release; no external repository writes. Exact baseline only."""
import base64,json,os,posixpath,re,subprocess,sys,tempfile,traceback
from pathlib import Path
R="vixttha/A.R.C.H-Active-Retired-Continuous-History"
PID=1478127836
URL="https://github.com/"+R+".git"
SOURCE="f4f288ecbce7af4741ee250a18e3374c7f5b548e"
BASE="bb83501c4519a69084a02c4f88edb57e5949c197"
OLD="c93e076886611201471934889254d42761b54126"
INITIAL_OLD="6ea952716d6e43541179594082b04485fb0f7d31"
PREVIOUS_SOURCE=SOURCE
WORK="development/self-dogfood"
WORK_BASE="c0e1a8065e454f8e521c6b7678823fb3a3436996"
LANE="development/v0.0.1.8"
CATALOG="389eb46c34a2705b4bef6e798796118291664611"
FROZEN="eb954e2879a525a0e94e3cdb99bdded6b3832aba"
MAIN_RUN=49941034145
WORKFLOW=".github/workflows/self-dogfood.yml"
ACTOR="github-actions:arch-v0018-production-continuation"
AUTH="Owner-approved continuation of exact v0.0.1.8 production adoption after the package upgrade; on-demand manual observation and revision-bound descriptive context only; no repeated upgrade, classification, lifecycle operation, membership decision, release or recurring scheduler"
RIGHTS="Owner-authorized same-repository use; no general redistribution permission"
PINS={
    "LICENSE": "90abd0e6c64a135f42451762337a397bf27f4862",
    "AGENTS.md": "ec9869471b30df882a687a2a9870ed42bee2ea9a",
    "README.md": "32811fd709eb4249f56475beffa1d7760f1593f0",
    "schemas/v1/branch-record.schema.json": "956b392b3c42a06e3a904ae800a2da5938bcb6d5",
    "schemas/v1/event.schema.json": "8798bd0a32a3c3c3ff6e6e17bfaf3727a312c72f",
    "schemas/v1/observation.schema.json": "28c290c6d85c6c337ca86d24b2f1e3a834fa6d0f",
    "schemas/v1/operation.schema.json": "cf1ad6862d9898532ccfcd16a1eaa7d24a73b46a",
    "schemas/v1/policy.schema.json": "8112baf8a6212bd4d98bb998b1aa1916a63bec83",
    "schemas/v1/report.schema.json": "1fd4665f459398931804f3e13c856441f1d3f510",
    "schemas/v1/repository.schema.json": "bbf705691ffd89061c917273ef6c2bbdecb14c7c",
    "schemas/v1/work-scope.schema.json": "e067985b687a4a2965e23787d08d5e248feb35d3",
    "schemas/v1/workspace-membership.schema.json": "304d0fbc9802fc98eaea81f1582ab712857706f7",
    "tools/README.md": "c84faed15a1890eaa0682fabf4d142a145cfc8d5",
    "tools/arch_core.py": "730d14ce91476db8c1849848facba951c7da631a",
    "tools/arch_storage.py": "f67a0be4ac6724333ec130e8ce692a63ea040e61"
}
REFS={
    "A.R.C.H": "c93e076886611201471934889254d42761b54126",
    "Instructions-HQ": "cecf7b1751e044a498661575334f11a48f32d67b",
    "Provenistem": "389eb46c34a2705b4bef6e798796118291664611",
    "arch-validation/native-integrated-v0.0.0.9": "c963f7633caa55d5dad068ba03fa05c1bb36e867",
    "architecture/r1": "c6f57e665445f9324ffa031ac5faef495fd64816",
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
    "development/v0.0.1.3": "65cc1633844b2ce98b6308d41a3623e4935e5893",
    "development/v0.0.1.4": "6bb1751735a116a28b05ff08e76f691974eb199a",
    "development/v0.0.1.5": "078c1d74e4d9a4ca225a83d175fa3f725b57eaaf",
    "development/v0.0.1.6": "d0db55309d899c062eabe78b4e20bd6f1c1d0b83",
    "development/v0.0.1.7": "bb83501c4519a69084a02c4f88edb57e5949c197",
    "development/v0.0.1.8": "f4f288ecbce7af4741ee250a18e3374c7f5b548e",
    "docs/readme-adoption": "74ecbd36b9cab8ed827de2168a3962c42643e21c",
    "main": "f4f288ecbce7af4741ee250a18e3374c7f5b548e",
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
    print("ARCH_V0018_CONTINUATION "+json.dumps({"stage":stage,**fields},sort_keys=True),flush=True)
def main():
    head=os.environ["GITHUB_SHA"];run_id=int(os.environ["GITHUB_RUN_ID"]);token=os.environ["ARCH_TOKEN"]
    ref="https://github.com/"+R+"/actions/runs/"+str(run_id)
    require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ["GITHUB_REPOSITORY"]==R
        and os.environ["GITHUB_REF"]=="refs/heads/"+WORK and os.environ["GITHUB_EVENT_NAME"]=="push"
        and os.environ["GITHUB_RUN_ATTEMPT"]=="1","wrong invocation")
    expected={**REFS,WORK:head}
    require(len(expected)==36,"unexpected pinned branch inventory size")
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
            canonical_branch,_=client._get("/branches/A.R.C.H")
            require(canonical_branch["protected"] is False,"canonical branch protection changed")
            require(repo["id"]==PID and repo["default_branch"]=="main" and not repo["private"]
                and str(owner)==os.environ["GITHUB_ACTOR_ID"] and run["id"]==run_id
                and run["run_attempt"]==1 and run["status"]=="in_progress" and run["event"]=="push"
                and run["head_sha"]==head and run["head_branch"]==WORK and run["repository"]["id"]==PID==run["head_repository"]["id"]
                and run["actor"]["id"]==owner==run["triggering_actor"]["id"] and run["path"].split("@",1)[0]==WORKFLOW,
                "actual owner-triggered workflow mismatch")
            g5,_=client._get("/issues/comments/7790091826")
            g67,_=client._get("/issues/comments/7790738472")
            g8,_=client._get("/issues/comments/7790906689")
            issue_state,_=client._get("/issues/9")
            require(issue_state["state"]=="open" and g5["user"]["id"]==owner and g67["user"]["id"]==owner and g8["user"]["id"]==owner
                and "G5 acceptance" in g5["body"] and SOURCE in g5["body"] and BASE in g5["body"]
                and "G6/G7" in g67["body"] and SOURCE in g67["body"] and BASE in g67["body"] and str(MAIN_RUN) in g67["body"]
                and "G8 owner authorization" in g8["body"] and SOURCE in g8["body"] and INITIAL_OLD in g8["body"],
                "exact owner G5/G6/G7/G8 approval, main CI evidence or open issue readback mismatch")
            ci,_=client._get("/actions/runs/"+str(MAIN_RUN))
            require(ci["head_sha"]==SOURCE and ci["head_branch"]=="main" and ci["event"]=="push"
                and ci["status"]=="completed" and ci["conclusion"]=="success" and ci["run_attempt"]==1
                and ci["path"].split("@",1)[0]==".github/workflows/development-validation.yml","actual main CI not passing")
        host()
        for path in (".github/workflows/arch-observation.yml","tools/arch_observation.py"):
            require(path not in store.tree(SOURCE),"retired scheduler present")
        digest=storage.verify_distribution(package,PINS,SOURCE)
        emit("continuation_preflight_start",status="RUNNING",installed=OLD,source=SOURCE)
        original=store.tree(OLD)
        prior=storage.load_tree(original)
        manifest_record=core.strict_json(original["manifest.json"])
        identity_record=core.strict_json(original["repository/repository.json"])
        policy_record=core.strict_json(original["config/policy.json"])
        require(all(original[p]==package[p] for p in core.PACKAGE_PATHS),"installed package bytes mismatch")
        require(manifest_record["source_revision"]==SOURCE and identity_record["source_revision"]==SOURCE
            and policy_record["observation_mode"]=="manual"
            and policy_record["configuration"]["interval_seconds"] is None,"unexpected installed source/policy")
        emit("canonical_state_loaded",status="PASS",canonical_files=len(prior),installed=OLD)
        require(not core.pending_rename_requests(prior) and not core.pending_metadata_requests(prior),"pending operation")
        def verify(target):
            v=storage.verify_consumer(target,provider_id=PID,repository=R,expected_head=target.head(),
                expected_inventory=storage.inventory_heads(target),source_revision=SOURCE,package=package,blobs=PINS,as_of=core.now())
            require(v["status"]=="verified","installed verification failed")
            state=storage.load_tree(target.tree(target.head()))
            require(state["config/policy.json"]==policy_record,"manual policy changed")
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
        verified=verify(store)
        require(verified["status"]=="verified","current installed package/view verification failed")
        emit("installed_verification",status="PASS",head=OLD,source=SOURCE)
        require(manifest_record["source_revision"]==SOURCE and identity_record["source_revision"]==SOURCE
            and policy_record["observation_mode"]=="manual" and policy_record["configuration"]["interval_seconds"] is None,
            "unexpected installed source identity or manual policy")
        require(not core.pending_rename_requests(prior) and not core.pending_metadata_requests(prior),
            "pending operation blocks continuation")
        receipts=[v["id"] for _,v in core.entries(prior,"operations/requests/")
            if v["kind"] in ("metadata","canonical_migration")]
        require(len(receipts)==115,"unexpected prior receipt roster")
        for rid in receipts:
            require(storage.verify_metadata_receipt(store,expected_head=OLD,request_id=rid)["historical_commit_tree_verified"],
                "historical receipt mismatch")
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
        require(total==102 and len(list((cat/"features/records").glob("*.json")))==12
            and len(list((cat/"ideas/records").glob("*.json")))==1,"catalog count")
        for command in ("check","build","check"):
            subprocess.run([sys.executable,"-B","tools/library.py",command],cwd=cat,check=True,timeout=120)
        require(not git("status","--porcelain",cwd=libdir).strip(),"catalog changed in fixture")
        emit("catalog_verification",status="PASS",version="v0.0.2.32",features=12,criteria=102)
        require(len(prior)-2==476,"unexpected canonical record count")
        require(len(core.entries(prior,"branches/records/"))==35 and len(core.entries(prior,"history/events/"))==175
            and len(core.entries(prior,"operations/requests/"))==116 and len(core.entries(prior,"operations/receipts/"))==117
            and len(core.entries(prior,"workspace/scopes/"))==8 and len(core.entries(prior,"workspace/memberships/"))==11,
            "installed canonical roster mismatch")
        require(len(storage.SUPPORTED_PREDECESSOR_BLOBS)==15,"predecessor support roster mismatch")
        upgraded=OLD
        emit("continuation_preflight",status="PASS",installed=upgraded,source=SOURCE,package_blobs=len(PINS),
            preserved_records=len(prior)-2,prior_receipts=len(receipts),manual_mode=True,no_second_upgrade=True,
            main_run=MAIN_RUN,previous_run=49946612973)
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
        # No lifecycle classification, retirement, rename, reinstatement or
        # Workspace membership decision is authorized by this adoption.
        new_receipts=[]
        issue="https://github.com/"+R+"/issues/9"
        main_ci="https://github.com/"+R+"/actions/runs/"+str(MAIN_RUN)
        previous_ci,_=client._get("/actions/runs/49946612973")
        require(previous_ci["head_sha"]==WORK_BASE and previous_ci["head_branch"]==WORK and previous_ci["event"]=="push"
            and previous_ci["status"]=="completed" and previous_ci["conclusion"]=="failure"
            and previous_ci["run_attempt"]==1,
            "exact first v0.0.1.8 adoption checkpoint mismatch")
        def ev(tip,stamp,reference):
            return {"source":"GitHub pinned repository evidence","reference":reference,
                    "revision":tip,"kind":"host_evidence","recorded_at":stamp}
        # Only descriptive, revision-bound context is updated. No inferred
        # participation or lifecycle status; prior scope obligations survive.
        contexts={
            "main":("Authoritative integrated A.R.C.H v0.0.1.8 source; unreleased.",
                    "Exact v0.0.1.8 main CI passed and permanent package upgrade verified.",
                    "Read issue #9 production closure; retain manual observation and separate release authority.","ACCEPTANCE.md"),
            LANE:("Integrated v0.0.1.8 Product Consolidation checkpoint; unreleased.",
                  "Exact G5 engineering acceptance, G6/G7 integration and actual main CI, and permanent package upgrade verified. No lifecycle classification or Workspace membership decision authorized.",
                  "Read issue #9; no new assignment, classification, participation or release inferred.","DEVELOPMENT.md"),
            WORK:("One-time production adoption and bounded continuation evidence; not recurring development.",
                  "The v0.0.1.8 package upgrade was published at c93e076886611201471934889254d42761b54126. The first runner verified the upgrade and complete observation capture but stopped before publication on a stale .1.7 navigation query; this continuation corrects the query and completes manual observation and continuity publication.",
                  "Historical .11 scheduled witness NOT RUN, superseded by Option C; live canonical migration and generalized provider coverage unverified. Preserve all earlier scope obligations.","tools/complete_production_v0018.py")
        }
        for name,(description,happened,next_context,path) in contexts.items():
            rr=row(name);tip=rr["tip"];stamp=core.now()
            store.git("cat-file","-e",tip+":"+path)
            refs=[{"revision":tip,"path":path,"reference":"https://github.com/"+R+"/commit/"+tip},
                  {"revision":tip,"path":None,"reference":issue}]
            evidence=[ev(tip,stamp,issue)]
            if name in ("main",LANE):
                require(tip==SOURCE,"integrated source mismatch")
                refs.append({"revision":tip,"path":None,"reference":main_ci})
                evidence.append(ev(tip,stamp,main_ci))
            data={"description":description,"what_happened":happened,"remaining":next_context,
                  "next_context":next_context,"source_references":refs,"relationships":[],"pull_requests":[]}
            result=storage.publish_receipted_metadata(store,operation="context_decision",
                verifier=delegate("context_decision",name,tip),provider_id=PID,repository=R,
                branch_id=rr["id"],expected_tip=tip,expected_head=store.head(),actor=ACTOR,authorization=AUTH,
                expected_previous=(rr.get("context") or {}).get("event_id"),data=data,
                reason="Revision-bound descriptive context for exact owner-approved production closure only",
                evidence=evidence,recorded_at=stamp)
            require(result["status"]=="verified","context receipt unresolved")
            new_receipts.append(result["request_id"])
        require(len(new_receipts)==3,"expected exactly three descriptive context receipts")
        final=store.head();after=store.tree(final)
        immutable=[p for p in original if p.startswith(("history/","operations/","observations/","workspace/","reports/"))]
        require(set(original)<=set(after) and all(after[p]==original[p] for p in immutable),"prior immutable history changed")
        require(len(immutable)==440,"prior immutable history roster mismatch")
        old_events={p for p,_ in core.entries(prior,"history/events/")}
        def navigation(target):
            st=verify(target);stamp=core.now();h=target.head()
            require(not core.pending_metadata_requests(st) and not core.pending_rename_requests(st),"pending operation")
            for prefix in ("workspace/scopes/","workspace/memberships/"):
                require(dict(core.entries(st,prefix))==dict(core.entries(prior,prefix)),"scope or membership changed")
            new_events=[v for p,v in core.entries(st,"history/events/") if p not in old_events]
            require(all(v["kind"] not in ("classification","retirement","reinstatement","correction","rename") for v in new_events),"unauthorized lifecycle event")
            for p,v in core.entries(prior,"branches/records/"):
                # Compare existing lifecycle fields, not observed tip/activity metadata.
                require(core.lifecycle_events(st,v["id"])==core.lifecycle_events(prior,v["id"]),"classification or lifecycle history changed")
            lib=core.repository_library(st,h,stamp)
            require(len(lib["branches"])==len(expected),"branch identity count mismatch")
            ids={v["id"] for _,v in core.entries(prior,"branches/records/")}
            require(ids<={v["id"] for v in lib["branches"]},"prior identity lost")
            current=next(v for _,v in core.entries(st,"branches/records/") if v["name"]==LANE)
            require(current["tip"]==SOURCE and current["disposition"]=="Unknown" and not core.latest_memberships(st).get(current["id"]),"inferred lifecycle or membership")
            health=core.observation_health(st,stamp,current_refs=storage.inventory_heads(target)["refs"],current_default="main")
            require(health["mode"]=="manual" and health["inventory_drift"]["status"]=="matches_last_complete","manual health or inventory mismatch")
            workspace=core.workspace_view(st,h,stamp)
            require(any(x["branch_id"]==current["id"] for x in workspace["unresolved"]),"new lane not represented as unresolved")
            require({x["name"] for x in workspace["participating"]}=={"development/v0.0.1.1","development/v0.0.1.2","development/v0.0.1.3","development/v0.0.1.4"},"prior participation changed")
            require(workspace["counts"]=={"not_participating":0,"participating":4,"unresolved":32},"workspace membership projection changed")
            dog=next(x for x in workspace["unresolved"] if x["name"]==WORK)
            require(len([s for s in dog["scopes"] if s["scope_status"]=="outstanding"])==2,"prior obligations lost")
            ops=core.operation_history(st,h,stamp,limit=1000)
            require(ops["match_count"]==116+len(new_receipts),"operation roster mismatch")
            require(sum(len(op["receipts"]) for op in ops["operations"])==117+len(new_receipts),"receipt chain count mismatch")
            require(all(op["outcome"]=="verified" and not op["execution_authorized"] and not op["automatic_retry"] for op in ops["operations"]),"operation outcome or authority mismatch")
            pages=[core.operation_history(st,h,stamp,offset=i,limit=17) for i in range(0,ops["match_count"],17)]
            require([op for page in pages for op in page["operations"]]==ops["operations"],"operation pagination mismatch")
            rename=next(op for op in ops["operations"] if op["kind"]=="rename")
            require(rename["destination"]=="arch-validation/native-integrated-v0.0.0.9" and rename["receipts"][-1]["record"]["new_tip"]==rename["expected_tip"],"prior rename evidence mismatch")
            tree=target.git("rev-parse",SOURCE+"^{tree}").decode().strip()
            dep=core.dependency_review_context(st,h,stamp,current["id"],tree=tree)
            require(set(dep["checks"])==set(core.DEPENDENCY_CHECKS) and not dep["retirement_clearance"] and not dep["execution_authorized"],"dependency clearance inferred")
            # A read-only hypothetical classification preflight cannot grant authority.
            events=core.lifecycle_events(st,current["id"])
            pre=storage.inspect_lifecycle_preflight(target,operation="classification",provider_id=PID,
                repository=R,expected_head=h,branch_id=current["id"],expected_tip=SOURCE,expected_tree=tree,
                expected_previous=events[-1]["id"] if events else None,changes={"purpose":"Feature"},actor=ACTOR,
                authorization="read-only hypothetical, not a grant",reason="read-only production verification",
                evidence=[ev(SOURCE,stamp,main_ci)],recorded_at=stamp)
            require(pre["host_readback"]=="local_ref_and_tree_verified" and pre["advisory_only"] and not pre["execution_authorized"] and not pre["publication_performed"],"preflight authority or readback mismatch")
            files=target.tree(h)
            for path in ("views/REPOSITORY-OVERVIEW.md","views/WORKSPACE.md"):
                md=files[path]
                require("## Lifecycle investigation" in md and "## Start here" in md
                    and "Installed source revision: "+SOURCE in md and "Reading grants no write authority" in md,
                    "usability navigation missing")
                for link in re.findall(r"\]\(([^)]+)\)",md):
                    require(posixpath.normpath(posixpath.join("views",link)) in files,"unresolved evidence link")
            saved=json.loads(files["views/branch-index.json"])
            require(saved["source_head"]!=h and saved["installed_source_revision"]==SOURCE,"revision labels conflated")
            require(core.generate_views(st,saved["source_head"],saved["generated_at"])=={p:files[p] for p in storage.VIEW_PATHS},"stored views not reproducible")
            full=core.route_workspace(st,h,stamp,include_unresolved=True)
            compact=core.route_workspace(st,h,stamp,include_unresolved=True,compact=True,explain=True)
            require([r["branch_id"] for r in full["branches"]]==[r["branch_id"] for r in compact["branches"]]
                and [r["id"] for r in full["library_matches"]]==[r["id"] for r in compact["library_matches"]],"compact selection changed")
            require(all(not r["execution_authorized"] for r in compact["branches"]),"compact authority expansion")
            page=core.route_workspace(st,h,stamp,include_unresolved=True,compact=True,explain=True,offset=2,library_offset=1,limit=3)
            require(page["branches"]==compact["branches"][2:5] and page["library_matches"]==compact["library_matches"][1:4],"independent pagination changed")
            query=core.route_workspace(st,h,stamp,query=LANE,include_unresolved=True,compact=True,explain=True)
            require(any(r["branch_id"]==current["id"] for r in query["branches"]),"new checkpoint context not discoverable")
            require(all(hit["path"] in st for r in query["branches"]+query["library_matches"] for hit in r["match_explanation"]["evidence"]),"invalid explanation path")
            full_bytes=len(core.json_text(full).encode());compact_bytes=len(core.json_text(compact).encode())
            require(compact_bytes<full_bytes,"compact response not reduced")
            emit("compact_readback",status="PASS",canonical=h,full_route_bytes=full_bytes,compact_route_bytes=compact_bytes,
                 exact_links=True,independent_pagination=True,authority=False)
            for rid in receipts+new_receipts:
                require(storage.verify_metadata_receipt(target,expected_head=h,request_id=rid)["historical_commit_tree_verified"],"receipt readback invalid")
            require(target.head()==h,"read-only navigation changed canonical head")
            emit("usability_readback",status="PASS",canonical=h,requests=ops["match_count"],receipt_records=117+len(new_receipts),
                 dependency_categories=len(dep["checks"]),previous_native_rename=True,preflight_advisory=True,
                 lifecycle_operations=0,membership_decisions=0,prior_scopes_preserved=len(list(core.entries(prior,"workspace/scopes/"))))
            return workspace["counts"]
        counts=navigation(store)
        publish(upgraded,final)
        readback=str(root/"readback.git");git("clone","--bare","--no-tags","--quiet",URL,readback)
        actual=storage.BareGitStore(readback)
        require(actual.head()==final and actual.tree(final)==after and storage.inventory_heads(actual)["refs"]=={**expected,"A.R.C.H":final},"independent remote clone mismatch")
        require(navigation(actual)==counts,"Workspace remote projection mismatch")
        require(remote_heads()=={**expected,"A.R.C.H":final},"final ref drift")
        emit("FINAL",status="PASS",source=SOURCE,canonical=final,upgrade=upgraded,catalog=CATALOG,branches=len(expected),
            previous_history_files=len(immutable),prior_scopes_preserved=len(list(core.entries(prior,"workspace/scopes/"))),new_receipts=len(new_receipts),
            historical_receipts_verified=len(receipts)+len(new_receipts),manual_mode=True,recurring_scheduler=False,
            workspace_counts=counts,lifecycle_operations=0,membership_decisions=0,release="NOT_ASSERTED",
            criteria=total,unrelated_refs_preserved=len(expected)-1,remote_readback=True)
if __name__=="__main__":
    try:main()
    except Exception as error:
        frames=traceback.extract_tb(error.__traceback__)
        last=frames[-1] if frames else None
        emit("BLOCKED",error_type=type(error).__name__,
            error_key=repr(error.args[0]) if isinstance(error,KeyError) and error.args else None,
            location=(Path(last.filename).name+":"+str(last.lineno)+":"+last.name) if last else None,
            reason=str(error) if isinstance(error,ValueError) else "inspect exact remote state and run evidence; do not replay")
        raise SystemExit(1)
