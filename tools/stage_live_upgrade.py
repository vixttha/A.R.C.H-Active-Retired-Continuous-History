"""Stage a controlled live upgrade for connector publication; no remote writes."""
import json,os,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"distribution/tools"))
import arch_core as core
import arch_storage as storage
from acceptance_pilot import git,emit,TARGET,PROVIDER_ID,PILOT_HEAD,URL,ROOT

SOURCE="9f16a06ec4b844f97b8b95fde442df78db03c632"
def main():
    package,blobs={},{}
    for p in sorted(core.PACKAGE_PATHS):
        path="LICENSE" if p=="LICENSE" else "distribution/"+p
        package[p]=git("show",SOURCE+":"+path,cwd=ROOT).decode("utf-8")
        blobs[p]=git("rev-parse",SOURCE+":"+path,cwd=ROOT).decode().strip()
    storage.verify_distribution(package,blobs,SOURCE)
    with tempfile.TemporaryDirectory() as d:
        dest=str(Path(d)/"consumer.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        store=storage.BareGitStore(dest)
        before=storage.inventory_heads(store)
        core.require(before["refs"].get("A.R.C.H")==PILOT_HEAD,"pilot changed")
        original=store.tree(PILOT_HEAD)
        prior={p:original[p] for p in core.PACKAGE_PATHS}
        state=storage._read_predecessor(original,prior)
        def stage_only(q):
            # The runner cannot authenticate the user. Actual grant verification
            # and exact publication are performed by the connected owner session.
            return {"request":q,"allowed":True,"reference":"isolated staging only; connected owner publication required"}
        result=storage.upgrade_consumer(store,provider_id=PROVIDER_ID,repository=TARGET,
            expected_head=PILOT_HEAD,expected_inventory=before,source_revision=SOURCE,
            package=package,blobs=blobs,old_package=prior,actor="staging fixture",
            authorization="isolated staging only",rights_reference="owner-controlled candidate; no distribution grant",
            recorded_at=core.now(),verifier=stage_only)
        head=result["candidate"]
        files=store.tree(head)
        for p in state:
            if p not in ("manifest.json","repository/repository.json"):
                core.require(files[p]==original[p],"canonical bytes changed")
        verified=storage.verify_consumer(store,provider_id=PROVIDER_ID,repository=TARGET,expected_head=head,
             expected_inventory=storage.inventory_heads(store),source_revision=SOURCE,package=package,blobs=blobs,as_of=core.now())
        core.require(verified["status"]=="verified","staged upgrade invalid")
        for p in sorted(files):
            if p not in core.PACKAGE_PATHS and files[p]!=original.get(p):
                emit("ARCH_UPGRADE_RECORD",[p,files[p]])
        emit("ARCH_UPGRADE_PLAN",{"source":SOURCE,"parent":PILOT_HEAD,"inventory":before,
             "blobs":{p:core.git_blob_sha(v) for p,v in files.items()},
             "package_blobs":blobs,"preserved_records":len(state)-2,"stage_only":True,
             "live_publication_performed":False})
if __name__=="__main__":
    main()
