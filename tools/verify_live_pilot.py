"""Read-only live upgrade/observation readback at pinned installed package."""
import os,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"distribution/tools"))
import arch_core as core
import arch_storage as storage
from acceptance_pilot import git,emit,TARGET,PROVIDER_ID,URL,ROOT
SOURCE="9f16a06ec4b844f97b8b95fde442df78db03c632"
def main():
    package,blobs={},{}
    for p in core.PACKAGE_PATHS:
        path="LICENSE" if p=="LICENSE" else "distribution/"+p
        package[p]=git("show",SOURCE+":"+path,cwd=ROOT).decode()
        blobs[p]=git("rev-parse",SOURCE+":"+path,cwd=ROOT).decode().strip()
    with tempfile.TemporaryDirectory() as d:
        dest=str(Path(d)/"consumer.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        store=storage.BareGitStore(dest)
        before=storage.inventory_heads(store)
        head=before["refs"]["A.R.C.H"]
        result=storage.verify_consumer(store,provider_id=PROVIDER_ID,repository=TARGET,expected_head=head,expected_inventory=before,
             source_revision=SOURCE,package=package,blobs=blobs,as_of=core.now())
        core.require(result["status"]=="verified","live package/view integrity unavailable")
        state=storage.load_tree(store.tree(head))
        latest=max((v for _,v in core.entries(state,"observations/runs/")),key=lambda v:core.instant(v["recorded_at"]))
        current=all(latest["refs"].get(n)==v for n,v in before["refs"].items() if n!="A.R.C.H") and set(latest["refs"])==set(before["refs"])
        live=git("ls-remote",URL,"refs/heads/A.R.C.H").decode().split()
        core.require(live and live[0]==head,"live canonical head drift")
        emit("ARCH_LIVE_UPGRADED_READBACK",{"head":head,"source":SOURCE,"library":result["library"],"workspace":result["workspace"],
              "visible_refs":len(before["refs"]),"recorded_inventory_matches_current_unrelated_refs":current,
              "observation_mode":state["config/policy.json"]["observation_mode"],"remote_mutation_performed":False})
if __name__=="__main__":
    main()
