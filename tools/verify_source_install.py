"""Read-only verification using the exact installed package, not newer candidate code."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TARGET="vixttha/A.R.C.H-Active-Retired-Continuous-History"
PROVIDER_ID=1478127836
SOURCE="0af1359131119b16bd2ddfc1a486fdf48efb2f41"
URL="https://github.com/"+TARGET+".git"
BLOBS={"AGENTS.md":"cc72fd7534087b6e8749bd2ee9df9905fd2ead65","LICENSE":"90abd0e6c64a135f42451762337a397bf27f4862","README.md":"162df9fb59ebb0609598d69f7a4eb9ff8e407ff6","schemas/v1/branch-record.schema.json":"956b392b3c42a06e3a904ae800a2da5938bcb6d5","schemas/v1/event.schema.json":"8798bd0a32a3c3c3ff6e6e17bfaf3727a312c72f","schemas/v1/observation.schema.json":"28c290c6d85c6c337ca86d24b2f1e3a834fa6d0f","schemas/v1/operation.schema.json":"cf1ad6862d9898532ccfcd16a1eaa7d24a73b46a","schemas/v1/policy.schema.json":"8112baf8a6212bd4d98bb998b1aa1916a63bec83","schemas/v1/report.schema.json":"1fd4665f459398931804f3e13c856441f1d3f510","schemas/v1/repository.schema.json":"bbf705691ffd89061c917273ef6c2bbdecb14c7c","schemas/v1/work-scope.schema.json":"e067985b687a4a2965e23787d08d5e248feb35d3","schemas/v1/workspace-membership.schema.json":"304d0fbc9802fc98eaea81f1582ab712857706f7","tools/README.md":"d9994321df97d2ec6755ec281ca24758db01ca24","tools/arch_core.py":"19d03dc1037023b6449878d11fa7ed654d4dda27","tools/arch_storage.py":"2dbd718a377c2532dfa9c860401ea60e74964db6"}
def git(*args,cwd=None):
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0",GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull)
    return subprocess.check_output(["git",*args],cwd=cwd,env=env)
def main():
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        dest=str(root/"consumer.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        head=git("--git-dir="+dest,"rev-parse","refs/heads/A.R.C.H").decode().strip()
        package={}
        for p,blob in BLOBS.items():
            if git("--git-dir="+dest,"rev-parse",head+":"+p).decode().strip()!=blob:
                raise ValueError("live package pin changed")
            path=root/"package"/p
            path.parent.mkdir(parents=True,exist_ok=True)
            raw=git("--git-dir="+dest,"show",head+":"+p)
            path.write_bytes(raw)
            package[p]=raw.decode()
        sys.path.insert(0,str(root/"package/tools"))
        import arch_core as core
        import arch_storage as storage
        store=storage.BareGitStore(dest)
        before=storage.inventory_heads(store)
        result=storage.verify_consumer(store,provider_id=PROVIDER_ID,repository=TARGET,expected_head=head,expected_inventory=before,
                 source_revision=SOURCE,package=package,blobs=BLOBS,as_of=core.now())
        core.require(result["status"]=="verified","live package/view integrity unavailable")
        state=storage.load_tree(store.tree(head))
        receipt=state["operations/receipts/op_d71149b32d23459195bca62a7b31c372.json"]
        record=state["branches/records/br_d92c45d7496f45cbbffd9e5382b7bdd2.json"]
        core.require(receipt["outcome"]=="verified" and receipt["side_effects_verified"] is True and record["name"]=="arch-validation/native-integrated-v0.0.0.9" and "arch-validation/native-after-v0.0.0.9" in record["previous_names"] and before["refs"].get(record["name"])==record["tip"] and "arch-validation/native-after-v0.0.0.9" not in before["refs"],"native receipt or stable identity mismatch")
        latest=max((v for _,v in core.entries(state,"observations/runs/")),key=lambda v:core.instant(v["recorded_at"]))
        current=all(latest["refs"].get(n)==v for n,v in before["refs"].items() if n!="A.R.C.H") and set(latest["refs"])==set(before["refs"])
        live=git("ls-remote",URL,"refs/heads/A.R.C.H").decode().split()
        core.require(live and live[0]==head,"live canonical head drift")
        print("ARCH_SOURCE_NATIVE_READBACK "+json.dumps({"head":head,"source":SOURCE,"library":result["library"],"workspace":result["workspace"],
              "visible_refs":len(before["refs"]),"recorded_inventory_matches_current_unrelated_refs":current,
              "observation_mode":state["config/policy.json"]["observation_mode"],"remote_mutation_performed":False},sort_keys=True))
if __name__=="__main__":
    main()
