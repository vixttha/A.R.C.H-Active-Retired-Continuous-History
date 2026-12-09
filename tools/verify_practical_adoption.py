"""Ordinary practical adoption rehearsal against actual self-installation; no remote writes."""
import json,os,sys,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage
R="vixttha/A.R.C.H-Active-Retired-Continuous-History"
PID=1478127836
URL="https://github.com/"+R+".git"
BASE="b56ebfbe5a4e7e6e727f0f6798f5632c904a82fa"
CANONICAL="cb3d3a05eb6f2e6b567ae492ec07378cbe89b255"
CATALOG_BASE="c1b5d4461afd900fb211413ce63cd336f233f761"
CATALOG="7a00c625386f68b79ae0f4fa4d63cd34b19ca741"
FROZEN="eb954e2879a525a0e94e3cdb99bdded6b3832aba"
LANE="development/v0.0.1.1"
def git(*args,cwd=None):
    return subprocess.check_output(["git",*args],cwd=cwd,timeout=120)
def emit(stage,**fields):
    print("ARCH_PRACTICAL_ADOPTION "+json.dumps({"stage":stage,**fields},sort_keys=True),flush=True)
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
        assert len(original_lib["branches"])==28 and len(original_ws["participating"])==1
        assert original_ws["participating"][0]["name"]=="development/v0.0.1-first-release"
        old_scopes=[v for _,v in core.entries(prior,"workspace/scopes/")]
        assert len(old_scopes)==3
        assert len(original_ws["unresolved"])==27
        health=core.observation_health(prior,core.now(),current_refs=remote_before["refs"],current_default="main")
        assert health["inventory_drift"]["added"]==[LANE]
        emit("entry",status="PASS",source=BASE,installed=CANONICAL,known=28,actual=len(remote_before["refs"]),
            prior_scopes=len(old_scopes),unresolved_membership=27,drift_detected=True)
        # Proposed fast-forward only in the disconnected store.
        if ref!="refs/heads/main":store.git("update-ref","refs/heads/main",sha,BASE)
        before=storage.inventory_heads(store)
        assert before["refs"]=={**remote_before["refs"],"main":sha}
        package={p:(ROOT/(p if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
        blobs={p:core.git_blob_sha(v) for p,v in package.items()}
        assert all(package[p]==old[p] for p in core.SCHEMA_PATHS|{"LICENSE"})
        assert {p:core.git_blob_sha(v) for p,v in old.items()}==storage.FIRST_FUNCTIONAL_PREDECESSOR_BLOBS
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
        assert len(receipts)==65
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
            return {"source":"isolated candidate fixture","reference":"https://github.com/"+R+"/issues/2","revision":tip,"kind":kind,"recorded_at":stamp}
        new=[]
        def meta(op,name,**kw):
            rr=row(name)
            result=storage.publish_receipted_metadata(store,operation=op,verifier=grant(op,name,rr["tip"]),
                provider_id=PID,repository=R,branch_id=rr["id"],expected_head=store.head(),expected_tip=rr["tip"],actor=actor,authorization=auth,**kw)
            assert result["status"]=="verified"
            new.append(result["request_id"])
        rr=row(LANE);stamp=core.now()
        meta("context_decision",LANE,expected_previous=None,data={
            "description":"Practical adoption baseline candidate",
            "what_happened":"Entered actual installed v0.0.1; recovered branch and work context; revised navigation",
            "remaining":"Candidate review; production integration requires owner approval",
            "next_context":"Inspect exact adoption evidence and continue merge review",
            "source_references":[{"revision":sha,"path":"DEVELOPMENT.md","reference":"https://github.com/"+R+"/commit/"+sha}],
            "relationships":[],"pull_requests":[]},reason="ordinary isolated development session continuation",evidence=[ev(sha,stamp)],recorded_at=stamp)
        stamp=core.now()
        scope={"base":BASE,"head":sha,"description":"Practical adoption baseline candidate awaiting review","release_condition":"Unreleased","integration":"Unintegrated" if ref!="refs/heads/main" else "Integrated","work_condition":"Awaiting Review",
            "release_evidence":[ev(sha,stamp,"owner_declaration")],"context_evidence":[ev(sha,stamp)],
            "blockers":["Separate owner approval and actual production verification"],"next_context":"Inspect exact adoption evidence and continue merge review","relationships":[]}
        meta("workspace_decision",LANE,expected_previous=None,membership="Participating",scopes=[scope],reason="ordinary isolated candidate scope",
            evidence=[ev(store.head(),stamp,"owner_declaration")],recorded_at=stamp)
        verified();final=store.head();st=state();files=store.tree(final)
        route=core.route_workspace(st,final,core.now(),query="practical adoption baseline")
        assert any(x["name"]==LANE and x["tip"]==sha for x in route["branches"])
        current=next(x for x in route["branches"] if x["name"]==LANE)
        assert current["context_status"]=="recorded_current_revision"
        assert any(x["scope_status"]=="current" for x in current["scopes"])
        for p,v in core.entries(prior,"workspace/scopes/"):assert st[p]==v
        assert "Earlier or unresolved scope recorded blocker (reconcile)" in files["views/WORKSPACE.md"]
        assert "Former cron blocker is superseded" in files["views/WORKSPACE.md"]
        assert "## Resume work" in files["views/WORKSPACE.md"] and "recorded_current_revision" in files["views/REPOSITORY-OVERVIEW.md"]
        assert all(files[p]==original[p] for p in original if p.startswith(("history/","operations/","observations/","workspace/","reports/")))
        assert not core.pending_metadata_requests(st) and not core.pending_rename_requests(st)
        for rid in new:assert storage.verify_metadata_receipt(store,expected_head=final,request_id=rid)["historical_commit_tree_verified"]
        assert storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":final}
        emit("continuity",status="PASS",refs=len(snapshot["refs"]),prior_scopes_preserved=len(old_scopes),new_receipts=len(new),new_lane_routable=True,
            no_inferred_membership=True,denied_no_write=True,manual_no_write=True,history_preserved=True,isolated=True)
        store.git("fetch","--no-tags",URL,FROZEN,CATALOG)
        # Validate exact append-only evidence candidate before publishing it.
        assert store.git("rev-parse",CATALOG+"^").decode().strip()==CATALOG_BASE
        changed=set(store.git("diff","--name-only",CATALOG_BASE,CATALOG).decode().splitlines())
        expected={"provenistem/ideas/records/IDEA-000001.json"}|{f"provenistem/features/records/FEAT-{i:06}.json" for i in (1,2,6,7,9,12)}
        assert changed==expected
        for p in changed:
            old_record=json.loads(store.git("show",CATALOG_BASE+":"+p))
            new_record=json.loads(store.git("show",CATALOG+":"+p))
            assert len(new_record["evidence"])==len(old_record["evidence"])+1
            assert new_record["evidence"][:-1]==old_record["evidence"]
            new_record["evidence"].pop()
            assert old_record==new_record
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
