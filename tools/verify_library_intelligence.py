"""Ordinary Library intelligence rehearsal against actual self-installation; no remote writes."""
import json,os,sys,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage
R="vixttha/A.R.C.H-Active-Retired-Continuous-History"
PID=1478127836
URL="https://github.com/"+R+".git"
BASE="ab3a32080b1f15bcebc48cc90cd534299c04caf2"
CANONICAL="873ed7f9c64162cd61c98f6e46b13ea47d7a0481"
CATALOG_BASE="7a00c625386f68b79ae0f4fa4d63cd34b19ca741"
CATALOG="389eb46c34a2705b4bef6e798796118291664611"
FROZEN="eb954e2879a525a0e94e3cdb99bdded6b3832aba"
LANE="development/v0.0.1.2"
def git(*args,cwd=None):
    return subprocess.check_output(["git",*args],cwd=cwd,timeout=120)
def emit(stage,**fields):
    print("ARCH_LIBRARY_INTELLIGENCE "+json.dumps({"stage":stage,**fields},sort_keys=True),flush=True)
def main():
    sha=os.environ["GITHUB_SHA"];ref=os.environ["GITHUB_REF"]
    assert os.environ["GITHUB_REPOSITORY"]==R and ref in ("refs/heads/"+LANE,"refs/heads/main")
    assert git("rev-parse","HEAD",cwd=ROOT).decode().strip()==sha
    with tempfile.TemporaryDirectory() as directory:
        dest=str(Path(directory)/"repo.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        git("--git-dir="+dest,"remote","remove","origin")
        store=storage.BareGitStore(dest)
        remote_before=storage.inventory_heads(store)
        assert remote_before["refs"][LANE]==sha and remote_before["refs"]["main"]==(BASE if ref!="refs/heads/main" else sha)
        assert remote_before["refs"]["A.R.C.H"]==CANONICAL and remote_before["refs"]["Provenistem"] in (CATALOG_BASE,CATALOG)
        assert not store.git("remote").strip()
        original=store.tree(CANONICAL);old={p:original[p] for p in core.PACKAGE_PATHS}
        prior=storage._read_predecessor(original,old)
        assert prior["manifest.json"]["source_revision"]==BASE
        assert prior["config/policy.json"]["observation_mode"]=="manual"
        discovery=storage.discover_installation({"coverage":"complete","refs":remote_before["refs"],"pages":1,"limitations":[]},
            lambda head:json.loads(store.tree(head)["manifest.json"]),provider_id=PID,repository=R)
        assert discovery["status"]=="manifest_found" and discovery["source_revision"]==BASE and not discovery["full_installation_verified"]
        original_lib=core.repository_library(prior,CANONICAL,core.now())
        original_ws=core.workspace_view(prior,CANONICAL,core.now())
        assert len(original_lib["branches"])==29 and len(original_ws["participating"])==1
        assert original_ws["participating"][0]["name"]=="development/v0.0.1.1"
        old_scopes=[v for _,v in core.entries(prior,"workspace/scopes/")]
        assert len(old_scopes)==5
        assert len(original_ws["unresolved"])==28
        health=core.observation_health(prior,core.now(),current_refs=remote_before["refs"],current_default="main")
        assert health["inventory_drift"]["added"]==[LANE]
        emit("entry",status="PASS",source=BASE,installed=CANONICAL,known=29,actual=len(remote_before["refs"]),
            prior_scopes=len(old_scopes),unresolved_membership=28,drift_detected=True)
        # Proposed fast-forward only in the disconnected store.
        if ref!="refs/heads/main":store.git("update-ref","refs/heads/main",sha,BASE)
        before=storage.inventory_heads(store)
        assert before["refs"]=={**remote_before["refs"],"main":sha}
        package={p:(ROOT/(p if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
        blobs={p:core.git_blob_sha(v) for p,v in package.items()}
        assert all(package[p]==old[p] for p in core.SCHEMA_PATHS|{"LICENSE"})
        assert {p:core.git_blob_sha(v) for p,v in old.items()}==storage.PRACTICAL_ADOPTION_PREDECESSOR_BLOBS
        assert all(package[p].encode()==store.git("show",sha+":"+(p if p=="LICENSE" else "distribution/"+p)) for p in package)
        digest=storage.verify_distribution(package,blobs,sha)
        def adoption(q):
            allowed=q["operation"]=="upgrade" and q["expected_head"]==CANONICAL and q["source_revision"]==sha and q["previous_source"]==BASE and q["package_digest"]==digest
            return {"request":q,"allowed":allowed,"reference":"isolated ordinary adoption fixture; no live grant"}
        result=storage.upgrade_consumer(store,provider_id=PID,repository=R,expected_head=CANONICAL,expected_inventory=before,
            source_revision=sha,package=package,blobs=blobs,old_package=old,actor="isolated fixture owner",
            authorization="ordinary candidate adoption rehearsal",rights_reference="same-repository isolated fixture",
            recorded_at=core.now(),verifier=adoption)
        assert result["status"]=="upgrade_verified"
        upgraded=store.head();after=store.tree(upgraded)
        assert store.tree(CANONICAL)==original
        for p in prior:
            if p in ("manifest.json","repository/repository.json"):
                assert json.loads(after[p])=={**json.loads(original[p]),"source_revision":sha}
            else:assert after[p]==original[p],p
        receipts=[v["id"] for _,v in core.entries(prior,"operations/requests/") if v["kind"] in ("metadata","canonical_migration")]
        assert len(receipts)==77
        for rid in receipts:assert storage.verify_metadata_receipt(store,expected_head=upgraded,request_id=rid)["historical_commit_tree_verified"]
        def state():return storage.load_tree(store.tree(store.head()))
        def verified():
            assert storage.verify_consumer(store,provider_id=PID,repository=R,expected_head=store.head(),
                expected_inventory=storage.inventory_heads(store),source_revision=sha,package=package,blobs=blobs,as_of=core.now())["status"]=="verified"
            assert state()["config/policy.json"]==prior["config/policy.json"]
        verified()
        emit("upgrade",status="PASS",preserved_records=len(prior)-2,receipt_count=len(receipts),package_blobs=len(blobs),schemas=len(core.SCHEMA_PATHS),manual=True)
        actor="isolated adoption caller";auth="ordinary isolated development continuity"
        def row(name):return next(v for _,v in core.entries(state(),"branches/records/") if v["name"]==name)
        def grant(op,name,tip):
            def verify(q):
                return {"request":q,"allowed":q["operation"]==op and q["expected_head"]==store.head() and q["expected_tip"]==tip and q["branch_id"]==row(name)["id"] and q["actor"]==actor and q["authorization"]==auth,
                    "reference":"isolated exact request, not live authority"}
            return verify
        denied=lambda q:{"request":q,"allowed":False,"reference":"isolated denial"}
        assert storage.refresh_configured_observation(store,provider_id=PID,repository=R,expected_head=upgraded,actor=actor,authorization=auth,verifier=denied)["status"]=="manual_mode"
        snapshot=storage.collect_bare_observation(store,provider_id=PID,repository=R,expected_head=upgraded,include_activity=True)
        assert snapshot["coverage"]=="complete" and snapshot["refs"]==storage.inventory_heads(store)["refs"]
        try:storage.refresh_observation(store,provider_id=PID,repository=R,expected_head=upgraded,snapshot=snapshot,recorded_at=core.now(),actor=actor,authorization=auth,verifier=denied)
        except ValueError:pass
        else:raise AssertionError("denied observation")
        assert store.head()==upgraded
        observation=storage.refresh_observation(store,provider_id=PID,repository=R,expected_head=upgraded,snapshot=snapshot,recorded_at=core.now(),actor=actor,authorization=auth,
            verifier=grant("manual_observation","A.R.C.H",upgraded))
        assert observation["status"]=="verified"
        view=core.workspace_view(state(),store.head(),core.now())
        assert any(x["name"]==LANE for x in view["unresolved"])
        assert not any(x["name"]==LANE for x in view["participating"])
        def ev(tip,stamp,kind="host_evidence"):
            return {"source":"pinned Git source in isolated candidate fixture","reference":"https://github.com/"+R+"/commit/"+tip,"revision":tip,"kind":kind,"recorded_at":stamp}
        new=[]
        def meta(op,name,**kw):
            rr=row(name)
            result=storage.publish_receipted_metadata(store,operation=op,verifier=grant(op,name,rr["tip"]),
                provider_id=PID,repository=R,branch_id=rr["id"],expected_head=store.head(),expected_tip=rr["tip"],actor=actor,authorization=auth,**kw)
            assert result["status"]=="verified"
            new.append(result["request_id"])
        # Audit every previously recorded identity against pinned source objects.
        inspected=[]
        for item in original_lib["branches"]:
            tip=item["tip"]
            assert store.git("cat-file","-t",tip).decode().strip()=="commit"
            tree=store.git("rev-parse",tip+"^{tree}").decode().strip()
            subject=store.git("show","-s","--format=%s",tip).decode().strip()
            assert core.sha(tree) and subject
            # Permit only the exact pre-authorized source and catalog transitions.
            # The canonical branch advances itself; its last observed source is not the live head.
            actual=remote_before["refs"][item["name"]]
            main_transition=ref=="refs/heads/main" and item["name"]=="main" and tip==BASE and actual==sha
            catalog_transition=item["name"]=="Provenistem" and tip==CATALOG_BASE and actual==CATALOG
            if catalog_transition:
                assert store.git("rev-parse",actual+"^").decode().strip()==tip
                assert row(item["name"])["id"]==item["id"] and row(item["name"])["tip"]==actual
                emit("catalog_transition",status="PASS",recorded=tip,observed=actual,identity_preserved=True)
            assert item["system_branch"] or actual==tip or main_transition or catalog_transition, (item["name"],tip,actual)
            for pointer in (item.get("context") or {}).get("data",{}).get("source_references",[]):
                assert store.git("cat-file","-t",pointer["revision"]).decode().strip()=="commit"
                if pointer["path"] is not None:
                    store.git("cat-file","-e",pointer["revision"]+":"+pointer["path"])
            inspected.append(item["id"])
        assert len(set(inspected))==29
        emit("audit",status="PASS",identities=len(inspected),source_objects=True,context_pointers_checked=True)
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
            meta("context_decision",name,expected_previous=old_context,data={
                "description":desc,
                "what_happened":"Documented objective: "+objective+". Pinned Git commit subject: "+subject+". This is a recorded source checkpoint, not release evidence.",
                "remaining":"Inspect exact source and acceptance evidence when needed; no current assignment or release inferred.",
                "next_context":"Use the pinned VERSION, commit and previous checkpoint relationship to locate relevant implementation.",
                "source_references":[{"revision":tip,"path":"VERSION","reference":"https://github.com/"+R+"/commit/"+tip},
                    {"revision":tip,"path":"DEVELOPMENT.md","reference":"https://github.com/"+R+"/commit/"+tip}],
                "relationships":links,"pull_requests":[]},
                reason="Isolated revision-bound historical checkpoint context reconciliation",evidence=[ev(tip,stamp)],recorded_at=stamp)
            previous=rr
        rr=row("development/self-dogfood");tip=rr["tip"];stamp=core.now()
        # Actual run and issue evidence pinned by the previous G8 operation.
        assert tip=="aa1c4596dda3fecacfc582e1d7d534da577bcdfe"
        assert rr["activity"]=="In Progress" and rr["completion"]=="Incomplete"
        events=core.lifecycle_events(state(),rr["id"])
        meta("lifecycle_decision","development/self-dogfood",expected_previous=events[-1]["id"],
            expected_tree=store.git("rev-parse",tip+"^{tree}").decode().strip(),kind="classification",
            changes={"activity":"Idle","completion":"Unknown","historical_role":"Audit Evidence"},
            reason="Isolated reconciliation: actual .1.1 closure completed, no recurring work; earlier scopes remain outstanding",
            evidence=[{"source":"GitHub production closure evidence","reference":"https://github.com/"+R+"/actions/runs/48287997518",
                "revision":tip,"kind":"host_evidence","recorded_at":stamp}],recorded_at=stamp)
        # Preserve membership decisions and scope records verbatim; no auto-participation.
        final=store.head();st=state();lib=core.repository_library(st,final,core.now())
        byname={x["name"]:x for x in lib["branches"]}
        assert byname["development/self-dogfood"]["activity"]=="Idle" and byname["development/self-dogfood"]["completion"]=="Unknown"
        assert byname["development/self-dogfood"]["disposition"]=="Active"
        assert byname["development/v0.0.1"]["context"]["data"]["description"].startswith("Source version v0.0.0.1")
        for name in checkpoints:
            assert byname[name]["context_status"]=="recorded_current_revision"
            assert byname[name]["id"]==next(x["id"] for x in original_lib["branches"] if x["name"]==name)
        for query in ("v0.0.0.1","record contracts","scope obligations","native rename","observation","provenistem"):
            full=core.search_library(st,final,core.now(),query=query)
            short=core.search_library(st,final,core.now(),query=query,compact=True,explain=True)
            assert full["match_count"]==short["match_count"] and full["match_count"]>0
            assert [x["id"] for x in full["branches"]]==[x["id"] for x in short["branches"]]
            assert all(x["match_explanation"]["evidence_count"]>0 and "history" not in x for x in short["branches"])
        assert all(st[p]==v for p,v in core.entries(prior,"workspace/"))
        emit("library",status="PASS",checkpoint_contexts=len(checkpoints),relationships=len(checkpoints)-1,
            lifecycle_reconciled=1,prior_memberships_preserved=True,version_mismatch_corrected=True,compact_explained_search=True)
        verified();final=store.head();st=state();files=store.tree(final)
        assert "## Find branches" in files["views/REPOSITORY-OVERVIEW.md"]
        assert "recorded_current_revision" in files["views/REPOSITORY-OVERVIEW.md"]
        assert len(core.repository_library(st,final,core.now())["branches"])==30
        assert len(new)==13
        for p,v in core.entries(prior,"workspace/scopes/"):assert st[p]==v
        assert all(files[p]==original[p] for p in original if p.startswith(("history/","operations/","observations/","workspace/","reports/")))
        assert not core.pending_metadata_requests(st) and not core.pending_rename_requests(st)
        for rid in new:assert storage.verify_metadata_receipt(store,expected_head=final,request_id=rid)["historical_commit_tree_verified"]
        assert storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":final}
        emit("continuity",status="PASS",refs=len(snapshot["refs"]),prior_scopes_preserved=len(old_scopes),new_receipts=len(new),
            no_inferred_membership=True,denied_no_write=True,manual_no_write=True,history_preserved=True,isolated=True)
        store.git("fetch","--no-tags",URL,FROZEN,CATALOG)
        assert store.git("rev-parse",CATALOG+"^").decode().strip()==CATALOG_BASE
        changed=set(store.git("diff","--name-only",CATALOG_BASE,CATALOG).decode().splitlines())
        expected={"provenistem/ideas/records/IDEA-000001.json"}|{f"provenistem/features/records/FEAT-{i:06}.json" for i in (1,3,4,8,9)}
        assert changed==expected
        for path in changed:
            old_record=json.loads(store.git("show",CATALOG_BASE+":"+path))
            new_record=json.loads(store.git("show",CATALOG+":"+path))
            assert len(new_record["evidence"])==len(old_record["evidence"])+1 and new_record["evidence"][:-1]==old_record["evidence"]
            new_record["evidence"].pop()
            assert new_record==old_record
        emit("catalog_delta",status="PASS",records=len(changed),append_only=True,catalog=CATALOG)
        catdir=str(Path(directory)/"catalog");store.git("worktree","add","--detach",catdir,CATALOG)
        cat=Path(catdir)/"provenistem"
        assert json.loads((cat/"DISTRIBUTION-MANIFEST.json").read_text())["version"]=="v0.0.2.32"
        count=0
        for i in range(1,13):
            p=f"provenistem/features/records/FEAT-{i:06}.json"
            a=json.loads(store.git("show",FROZEN+":"+p));b=json.loads(store.git("show",CATALOG+":"+p))
            assert a["acceptance_criteria"]==b["acceptance_criteria"] and b["release_membership"]=="NOT_ASSERTED"
            count+=len(b["acceptance_criteria"])
        assert count==102 and len(list((cat/"features/records").glob("*.json")))==12
        for cmd in ("check","build","check"):subprocess.run([sys.executable,"-B","tools/library.py",cmd],cwd=cat,check=True)
        assert not git("status","--porcelain",cwd=catdir).strip()
        remote={name.removeprefix("refs/heads/"):sha for sha,name in (line.split() for line in git("ls-remote","--heads",URL).decode().splitlines())}
        assert remote==remote_before["refs"]
        assert all("schedule:" not in p.read_text() for p in (ROOT/".github/workflows").glob("*.yml"))
        emit("FINAL",status="PASS",candidate=sha,criteria=count,features=12,catalog=CATALOG,remote_write=False,release=False,
            main_state="actual integrated main" if ref=="refs/heads/main" else "isolated fast-forward preview")
if __name__=="__main__":main()
