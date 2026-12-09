"""Read-only public provider check and isolated upgrade of actual pilot bytes.

This script never pushes, invokes a provider mutation, executes adopter source,
or treats synthetic isolated approval as real host authorization.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage

TARGET="vixttha/RepoTracelith"
PROVIDER_ID=1488738581
PILOT_HEAD="8ba608d230be85cf0e61ae4c8738899898e5fa19"
PILOT_TREE="95df2ce73475f6eb01671dbdfd5c840c44dd8a4b"
URL="https://github.com/"+TARGET+".git"

def git(*args,cwd=None):
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0",GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull)
    return subprocess.check_output(["git",*args],cwd=cwd,env=env)

def emit(label,data):
    print(label+" "+json.dumps(data,sort_keys=True,separators=(",",":")),flush=True)

def attest(q):
    return {"request":q,"allowed":True,"reference":"synthetic isolated upgrade fixture only"}

def main():
    source=os.environ["GITHUB_SHA"]
    core.require(git("rev-parse","HEAD",cwd=ROOT).decode().strip()==source,"candidate checkout mismatch")
    package,blobs={},{}
    for p in sorted(core.PACKAGE_PATHS):
        path="LICENSE" if p=="LICENSE" else "distribution/"+p
        package[p]=git("show",source+":"+path,cwd=ROOT).decode("utf-8")
        blobs[p]=git("rev-parse",source+":"+path,cwd=ROOT).decode().strip()
    storage.verify_distribution(package,blobs,source)
    # Read-only GitHub REST evidence; no actual owner/user-token authentication.
    client=storage.GitHubReadClient(TARGET,PROVIDER_ID,token=os.environ.get("ARCH_READ_TOKEN") or None,max_pages=10)
    repo=client.identity()
    core.require(repo["private"] is False and repo["default_branch"]=="main","public pilot identity mismatch")
    observation=client.collect_observation(expected_head=PILOT_HEAD)
    core.require(observation["coverage"]=="complete","public REST inventory incomplete")
    main_tip=observation["refs"]["main"]
    pr=client.collect_open_prs(source_head=PILOT_HEAD,tip=main_tip,branch_name="main")
    scope=client.collect_scope_evidence({"id":"scope_"+"a"*32,"base":main_tip,"head":main_tip},
                 source_head=PILOT_HEAD,integration_targets={"main":main_tip})
    core.require(scope["integration"] and scope["integration"][0]["relation"]=="base_ancestor_or_equal",
                 "exact comparison not established")
    emit("ARCH_PROVIDER_READ",{"repository":TARGET,"head":PILOT_HEAD,"coverage":observation["coverage"],
          "visible_branches":len(observation["refs"]),"source":observation["source"],
          "pr_coverage":pr["coverage"],"open_prs":len(pr["items"]),"published_release_references":len(scope["releases"]),
          "scope_limitations":scope["limitations"],"comparison":scope["integration"][0]["relation"],
          "authenticated_user_authority_verified":False,"release_decision_inferred":False})
    # Inspect a prospective rename of one existing project ref. This is a
    # read-only risk probe, not authorization or a planned rename of that ref.
    name="checkpoint/v0.0.0.1"
    if name in observation["refs"]:
        tip=observation["refs"][name]
        commit,_=client._get("/git/commits/"+tip)
        core.require(commit["sha"]==tip,"preflight source commit mismatch")
        risk=client.inspect_rename_risk(expected_head=PILOT_HEAD,name=name,tip=tip,
                 tree=commit["tree"]["sha"],destination="arch-preflight-only/no-write-v0.0.0.9")
        core.require(risk["execution_authorized"] is False and risk["retirement_clearance"] is False,
                     "advisory preflight incorrectly grants authority")
        emit("ARCH_PROVIDER_RENAME_RISK",{"repository":TARGET,"source_ref":name,"coverage":risk["coverage"],
             "status":risk["status"],"blockers":risk["blockers"],"limitations":risk["limitations"],
             "protected":risk["source_protection"],"active_rules":risk["active_rules"],
             "pr_coverage":risk["pr_coverage"],"deployment_coverage":risk["deployment_coverage"],
             "remote_mutations_performed":False})
    else:
        emit("ARCH_PROVIDER_RENAME_RISK",{"status":"not_run","reason":"selected source ref unavailable",
             "remote_mutations_performed":False})
    with tempfile.TemporaryDirectory() as directory:
        dest=str(Path(directory)/"consumer.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        store=storage.BareGitStore(dest)
        before=storage.inventory_heads(store)
        core.require(before["refs"].get("A.R.C.H")==PILOT_HEAD and before["default_branch"]=="main","live pilot ref drift")
        core.require(store.git("rev-parse",PILOT_HEAD+"^{tree}").decode().strip()==PILOT_TREE,"pilot tree drift")
        original=store.tree(PILOT_HEAD)
        old={p:original[p] for p in core.PACKAGE_PATHS}
        core.require({p:core.git_blob_sha(v) for p,v in old.items()}==storage.PILOT_PREDECESSOR_BLOBS,"installed source package mismatch")
        state=storage._read_predecessor(original,old)
        receipt=storage.upgrade_consumer(store,provider_id=PROVIDER_ID,repository=TARGET,expected_head=PILOT_HEAD,
                expected_inventory=before,source_revision=source,package=package,blobs=blobs,old_package=old,
                actor="isolated fixture",authorization="synthetic isolated validation",
                rights_reference="owner-controlled pilot fixture; no distribution grant",
                recorded_at=core.now(),verifier=attest)
        head=receipt["candidate"]
        after=store.tree(head)
        core.require(store.tree(PILOT_HEAD)==original,"prior commit changed")
        for p,v in state.items():
            if p not in ("manifest.json","repository/repository.json"):
                core.require(after[p]==original[p],"canonical history bytes changed")
        verified=storage.verify_consumer(store,provider_id=PROVIDER_ID,repository=TARGET,expected_head=head,
                expected_inventory=storage.inventory_heads(store),source_revision=source,package=package,blobs=blobs,as_of=core.now())
        core.require(verified["status"]=="verified","upgraded package/view readback failed")
        snapshot=storage.collect_bare_observation(store,provider_id=PROVIDER_ID,repository=TARGET,expected_head=head,include_activity=True)
        refreshed=storage.refresh_observation(store,expected_head=head,provider_id=PROVIDER_ID,repository=TARGET,
                 snapshot=snapshot,recorded_at=core.now(),authorization="synthetic isolated observation",
                 actor="isolated fixture operator",verifier=lambda q:{"request":q,"allowed":q["operation"]=="manual_observation" and q["required_role"]=="Operator","reference":"synthetic isolated observation grant"})["candidate"]
        final_inventory=storage.inventory_heads(store)
        core.require({n:v for n,v in final_inventory["refs"].items() if n!="A.R.C.H"}==
                     {n:v for n,v in before["refs"].items() if n!="A.R.C.H"},"unrelated refs changed in fixture")
        final=storage.verify_consumer(store,provider_id=PROVIDER_ID,repository=TARGET,expected_head=refreshed,
                expected_inventory=final_inventory,source_revision=source,package=package,blobs=blobs,as_of=core.now())
        core.require(final["status"]=="verified" and not final["observation_required"],"refreshed clone readback failed")
        emit("ARCH_ISOLATED_UPGRADE",{"installed_source":storage.PILOT_PREDECESSOR,"candidate_source":source,
              "prior_head":PILOT_HEAD,"preserved_canonical_records":len(state)-2,
              "preserved_unrelated_refs":len(before["refs"])-1,"package_files":len(package),
              "library":final["library"],"workspace":final["workspace"],"live_upgrade_performed":False})
    live,_,limits=client._heads()
    core.require(not limits and live.get("A.R.C.H")==PILOT_HEAD,"live canonical ref changed externally")
    emit("ARCH_LIVE_READBACK",{"canonical_head":PILOT_HEAD,"remote_mutations_performed":False})

if __name__=="__main__":
    main()
