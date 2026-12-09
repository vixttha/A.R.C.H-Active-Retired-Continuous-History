"""Read-only first-release validation using the actual installed repository and frozen catalog."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage
R="vixttha/A.R.C.H-Active-Retired-Continuous-History"
BASE="0c9629037be9e15a74422804e0c9c7dce9fa163c"
OLD="cae26f8d9a13ac7df3287bc9cb1b91c20277ea1d"
ACTIVATED="e0f0f896d3a151a7c2d5e7efa5d389fa7bced276"
CATALOG="c1b5d4461afd900fb211413ce63cd336f233f761"
CATALOG_BASE="6c88c4d2ab2cd58047e6b2b8422463678ced8bbc"
MANUAL="905c3e593a3fa572beaf45103c1a0040a6320bef"
FROZEN="eb954e2879a525a0e94e3cdb99bdded6b3832aba"
URL="https://github.com/"+R+".git"
def git(*args,cwd=None):
    return subprocess.check_output(["git",*args],cwd=cwd,timeout=120)
def grant(q):
    return {"request":q,"allowed":True,"reference":"isolated first-release rehearsal only; no live grant"}
def main():
    assert os.environ["GITHUB_REPOSITORY"]==R
    ref=os.environ["GITHUB_REF"]
    branch="development/v0.0.1-first-release"
    assert ref in ("refs/heads/"+branch,"refs/heads/main")
    sha=os.environ["GITHUB_SHA"]
    assert git("rev-parse","HEAD",cwd=ROOT).decode().strip()==sha
    assert (ROOT/"VERSION").read_text().strip()=="v0.0.1"
    with tempfile.TemporaryDirectory() as td:
        dest=str(Path(td)/"repo.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        git("--git-dir="+dest,"remote","remove","origin")
        store=storage.BareGitStore(dest)
        assert not store.git("remote").strip()
        remote_before=storage.inventory_heads(store)
        if ref=="refs/heads/main" and remote_before["refs"].get(branch)!=sha:
            print("ARCH_FIRST_RELEASE_FINAL "+json.dumps({"status":"NOT RUN","reason":"main revision outside exact first-release lane"}))
            return
        assert remote_before["refs"][branch]==sha
        assert remote_before["refs"]["main"]==(BASE if ref=="refs/heads/"+branch else sha)
        assert store.git("merge-base","--is-ancestor",BASE,sha)==b""
        # Fast-forward preview is confined to the disconnected clone.
        if ref=="refs/heads/"+branch:
            store.git("update-ref","refs/heads/main",sha,BASE)
        before=storage.inventory_heads(store)
        assert before["refs"]=={**remote_before["refs"],"main":sha}
        assert before["refs"]["Provenistem"]==CATALOG
        assert before["refs"]["A.R.C.H"]==MANUAL
        store.git("fetch","--no-tags",URL,CATALOG,FROZEN)
        assert not store.git("remote").strip()
        assert not (ROOT/".github/workflows/arch-observation.yml").exists()
        assert not (ROOT/"tools/arch_observation.py").exists()
        assert not (ROOT/"tools/retire_observation_timer.py").exists()
        assert all("schedule:" not in p.read_text() for p in (ROOT/".github/workflows").glob("*.yml"))
        assert store.git("merge-base","--is-ancestor",ACTIVATED,store.head())==b""
        old_head=store.head()
        original=store.tree(old_head)
        old={p:original[p] for p in core.PACKAGE_PATHS}
        oldpins={p:core.git_blob_sha(v) for p,v in old.items()}
        assert oldpins==storage.CHECKPOINT_12_PREDECESSOR_BLOBS
        for p in old:
            src=p if p=="LICENSE" else "distribution/"+p
            assert old[p].encode()==store.git("show",OLD+":"+src)
        # The current runtime must not interpret an older installed runtime as
        # its own. Use the exact predecessor reader used by upgrade_consumer.
        old_state=storage._read_predecessor(original,old)
        assert old_state["manifest.json"]["source_revision"]==OLD
        assert old_state["config/policy.json"]["observation_mode"]=="manual"
        assert old_state["config/policy.json"]["configuration"]["interval_seconds"] is None
        package={p:(ROOT/(p if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
        blobs={p:core.git_blob_sha(v) for p,v in package.items()}
        for p in package:
            src=p if p=="LICENSE" else "distribution/"+p
            assert package[p].encode()==store.git("show",sha+":"+src)
        assert all(package[p]==old[p] for p in core.SCHEMA_PATHS)
        assert package["LICENSE"]==old["LICENSE"]
        up=storage.upgrade_consumer(store,provider_id=1478127836,repository=R,expected_head=old_head,expected_inventory=before,
            source_revision=sha,package=package,blobs=blobs,old_package=old,actor="isolated fixture owner",
            authorization="first-release ordinary rehearsal",rights_reference="same-repository isolated fixture",recorded_at=core.now(),verifier=grant)
        assert up["status"]=="upgrade_verified"
        head=up["candidate"];after=store.tree(head)
        assert store.tree(old_head)==original
        for p in old_state:
            if p in ("manifest.json","repository/repository.json"):
                assert json.loads(after[p])=={**json.loads(original[p]),"source_revision":sha}
            else:assert after[p]==original[p],p
        assert storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":head}
        v=storage.verify_consumer(store,provider_id=1478127836,repository=R,expected_head=head,expected_inventory=storage.inventory_heads(store),
            source_revision=sha,package=package,blobs=blobs,as_of=core.now())
        assert v["status"]=="verified"
        receipts=[v for _,v in core.entries(old_state,"operations/requests/") if v["kind"] in ("metadata","canonical_migration")]
        for q in receipts:assert storage.verify_metadata_receipt(store,expected_head=head,request_id=q["id"])["historical_commit_tree_verified"]
        assert len(receipts)>=58
        def pin(rev,pins):
            return storage.verify_observation_workflow_pin(store,expected_head=head,source_revision=sha,package=package,blobs=blobs,
                workflow_source_revision=rev,workflow_blobs=pins)
        assert pin(OLD,oldpins)["status"]=="repin_required"
        assert pin(sha,blobs)["status"]=="matches" and not pin(sha,blobs)["schedule_authorized"]
        print("ARCH_FIRST_RELEASE_UPGRADE "+json.dumps({"status":"PASS","candidate":sha,"live_input":old_head,"old_source":OLD,
            "canonical_records_preserved":len(old_state)-2,"metadata_receipts_verified":len(receipts),"package_blobs":len(blobs),
            "schemas":len(core.SCHEMA_PATHS),"old_shim":"repin_required","proposed_pin":"matches","live_upgrade":False},sort_keys=True))
        # External callers can invoke the existing authorized observation API
        # without enabling a timer. All writes remain in the isolated clone.
        auth="isolated externally invoked observation fixture"
        actor="isolated external caller"
        denied=lambda q:{"request":q,"allowed":False,"reference":"isolated denial fixture"}
        assert storage.refresh_configured_observation(store,provider_id=1478127836,repository=R,
            expected_head=head,actor=actor,authorization=auth,verifier=denied)["status"]=="manual_mode"
        assert store.head()==head
        snapshot=storage.collect_bare_observation(store,provider_id=1478127836,repository=R,
            expected_head=head,include_activity=True)
        assert snapshot["coverage"]=="complete" and snapshot["refs"]==storage.inventory_heads(store)["refs"]
        try:
            storage.refresh_observation(store,provider_id=1478127836,repository=R,expected_head=head,
                snapshot=snapshot,recorded_at=core.now(),actor=actor,authorization=auth,verifier=denied)
        except ValueError:pass
        else:raise AssertionError("denied external invocation wrote state")
        assert store.head()==head
        def operator(q):
            permitted=q["operation"]=="manual_observation" and q["required_role"]=="Operator" and q["expected_head"]==head and q["actor"]==actor and q["authorization"]==auth
            return {"request":q,"allowed":permitted,"reference":"isolated exact external invocation fixture"}
        observation=storage.refresh_observation(store,provider_id=1478127836,repository=R,expected_head=head,
            snapshot=snapshot,recorded_at=core.now(),actor=actor,authorization=auth,verifier=operator)
        assert observation["status"]=="verified"
        observed=observation["candidate"];actual=storage.load_tree(store.tree(observed))
        assert actual["config/policy.json"]==old_state["config/policy.json"]
        assert actual[observation["observation_path"]]["coverage"]=="complete"
        assert actual[observation["observation_path"]]["refs"]==snapshot["refs"]
        assert all(store.tree(observed)[p]==after[p] for p in after if p.startswith(("history/","observations/","operations/","workspace/","reports/")))
        assert storage.inventory_heads(store)["refs"]=={**before["refs"],"A.R.C.H":observed}
        assert storage.verify_consumer(store,provider_id=1478127836,repository=R,expected_head=observed,
            expected_inventory=storage.inventory_heads(store),source_revision=sha,package=package,blobs=blobs,as_of=core.now())["status"]=="verified"
        print("ARCH_EXTERNAL_OBSERVATION "+json.dumps({"status":"PASS","complete":True,"manual_mode":True,
            "denied_no_write":True,"configured_manual_no_write":True,"no_timer":True,"isolated":True,"observed_refs":len(snapshot["refs"])},sort_keys=True))
        lib=str(Path(td)/"catalog")
        store.git("worktree","add","--detach",lib,CATALOG)
        p=Path(lib)/"provenistem"
        assert json.loads((p/"DISTRIBUTION-MANIFEST.json").read_text())["version"]=="v0.0.2.32"
        assert len(list((p/"features/records").glob("*.json")))==12
        assert len(list((p/"ideas/records").glob("*.json")))==1
        assert "freeze the original twelve-feature catalog" in json.loads((p/"ideas/records/IDEA-000001.json").read_text())["decision"]["reason"]
        count=0
        for i in range(1,13):
            path=f"provenistem/features/records/FEAT-{i:06}.json"
            oldf=json.loads(store.git("show",FROZEN+":"+path))
            newf=json.loads(store.git("show",CATALOG+":"+path))
            assert oldf["acceptance_criteria"]==newf["acceptance_criteria"] and newf["release_membership"]=="NOT_ASSERTED"
            count+=len(newf["acceptance_criteria"])
        assert count==102
        changed=set(store.git("diff","--name-only",CATALOG_BASE,CATALOG).decode().splitlines())
        expected={"provenistem/ideas/records/IDEA-000001.json"}|{f"provenistem/features/records/FEAT-{n:06}.json" for n in (6,10,12)}
        assert changed==expected
        for path in changed:
            old_record=json.loads(store.git("show",CATALOG_BASE+":"+path))
            new_record=json.loads(store.git("show",CATALOG+":"+path))
            assert new_record["evidence"][:len(old_record["evidence"])]==old_record["evidence"]
            new_record["evidence"]=old_record["evidence"]
            if path.endswith("IDEA-000001.json"):
                assert new_record["summary"].startswith(old_record["summary"])
                assert new_record["decision"]["reason"].startswith(old_record["decision"]["reason"])
                assert "Owner-approved Option C" in new_record["decision"]["reason"]
                new_record["summary"]=old_record["summary"]
                new_record["decision"]["reason"]=old_record["decision"]["reason"]
            if path.endswith("FEAT-000006.json"):
                assert new_record["summary"].startswith(old_record["summary"])
                new_record["summary"]=old_record["summary"]
            assert new_record==old_record,path
        for command in ("check","build","check"):
            subprocess.run([sys.executable,"-B","tools/library.py",command],cwd=p,check=True)
        assert not git("status","--porcelain",cwd=lib).strip()
        assert len(changed)==4
        print("ARCH_FIRST_RELEASE_CATALOG "+json.dumps({"status":"PASS","features":12,"criteria":count,"catalog":CATALOG,"release_membership":"NOT_ASSERTED"},sort_keys=True))
        remote={name.removeprefix("refs/heads/"):sha for sha,name in (line.split() for line in git("ls-remote","--heads",URL).decode().splitlines())}
        assert remote==remote_before["refs"]
        print("ARCH_FIRST_RELEASE_FINAL "+json.dumps({"status":"PASS","scope":"ordinary isolated candidate validation","main_state":"isolated fast-forward preview" if ref!="refs/heads/main" else "actual integrated main","historical_cron_witness":"NOT RUN; owner-superseded","external_invocation":"PASS","release":False,"remote_write":False},sort_keys=True))
if __name__=="__main__":main()
