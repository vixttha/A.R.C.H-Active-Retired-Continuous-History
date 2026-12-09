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
CATALOG="6c88c4d2ab2cd58047e6b2b8422463678ced8bbc"
FROZEN="eb954e2879a525a0e94e3cdb99bdded6b3832aba"
URL="https://github.com/"+R+".git"
def git(*args,cwd=None):
    return subprocess.check_output(["git",*args],cwd=cwd,timeout=120)
def grant(q):
    return {"request":q,"allowed":True,"reference":"isolated first-release rehearsal only; no live grant"}
def main():
    assert os.environ["GITHUB_REPOSITORY"]==R
    assert os.environ["GITHUB_REF"]=="refs/heads/development/v0.0.1-first-release"
    sha=os.environ["GITHUB_SHA"]
    assert git("rev-parse","HEAD",cwd=ROOT).decode().strip()==sha
    assert (ROOT/"VERSION").read_text().strip()=="v0.0.1"
    with tempfile.TemporaryDirectory() as td:
        dest=str(Path(td)/"repo.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        git("--git-dir="+dest,"remote","remove","origin")
        store=storage.BareGitStore(dest)
        assert not store.git("remote").strip()
        before=storage.inventory_heads(store)
        assert before["refs"]["main"]==BASE and before["refs"]["development/v0.0.1-first-release"]==sha
        assert before["refs"]["Provenistem"]==CATALOG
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
        assert old_state["config/policy.json"]["observation_mode"]=="interval"
        assert old_state["config/policy.json"]["configuration"]["interval_seconds"]==3600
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
        assert len(receipts)>=57
        def pin(rev,pins):
            return storage.verify_observation_workflow_pin(store,expected_head=head,source_revision=sha,package=package,blobs=blobs,
                workflow_source_revision=rev,workflow_blobs=pins)
        assert pin(OLD,oldpins)["status"]=="repin_required"
        assert pin(sha,blobs)["status"]=="matches" and not pin(sha,blobs)["schedule_authorized"]
        print("ARCH_FIRST_RELEASE_UPGRADE "+json.dumps({"status":"PASS","candidate":sha,"live_input":old_head,"old_source":OLD,
            "canonical_records_preserved":len(old_state)-2,"metadata_receipts_verified":len(receipts),"package_blobs":len(blobs),
            "schemas":len(core.SCHEMA_PATHS),"old_shim":"repin_required","proposed_pin":"matches","live_upgrade":False},sort_keys=True))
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
        subprocess.run([sys.executable,"-B","tools/library.py","check"],cwd=p,check=True)
        print("ARCH_FIRST_RELEASE_CATALOG "+json.dumps({"status":"PASS","features":12,"criteria":count,"catalog":CATALOG,"release_membership":"NOT_ASSERTED"},sort_keys=True))
        assert git("ls-remote","--heads",URL,"main").decode().split()[0]==BASE
        print("ARCH_FIRST_RELEASE_FINAL "+json.dumps({"status":"PASS","scope":"ordinary isolated candidate validation","actual_schedule_witness":"separate evidence required","release":False,"remote_write":False},sort_keys=True))
if __name__=="__main__":main()
