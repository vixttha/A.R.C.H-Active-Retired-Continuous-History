"""One-time owner-approved real GitHub native rename probe on a dedicated ref.

This tests the actual provider endpoint and effect readback, not a production
A.R.C.H installation or a general-purpose exclusive-write lease. No retry.
"""
import json,os,subprocess,sys,time
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage

def emit(label,data):
    print(label+" "+json.dumps(data,sort_keys=True,separators=(",",":")),flush=True)

def main():
    q=json.loads((ROOT/"pilot/native-rename-validation.json").read_text())
    event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    core.require(os.environ["GITHUB_REPOSITORY"]==q["repository"] and os.environ["GITHUB_REPOSITORY_ID"]==str(q["provider_id"]) and os.environ["GITHUB_REF"]=="refs/heads/development/v0.0.0.9" and os.environ["GITHUB_EVENT_NAME"]=="push" and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and event["before"]==q["expected_event_before"] and event["after"]==os.environ["GITHUB_SHA"],"one-time dispatch context mismatch")
    client=storage.GitHubNativeRenameClient(q["repository"],q["provider_id"],token=os.environ["ARCH_TOKEN"])
    repo=client.identity()
    core.require(str(repo["owner"]["id"])==os.environ["GITHUB_ACTOR_ID"] and repo["default_branch"]=="main","owner context mismatch")
    old,new,tip,tree=(q[k] for k in ("name","destination","tip","tree"))
    core.require(old.startswith("arch-validation/") and new.startswith("arch-validation/"),"dedicated ref required")
    def refs():
        values,_,limits=client._heads()
        core.require(not limits,"inventory unavailable")
        return values
    def get_branch(name):
        b,_=client._get("/branches/"+quote(name,safe=""))
        core.require(b["name"]==name and b["commit"]["sha"]==tip and b["protected"] is False,"branch protection or revision mismatch")
    def rules(name):
        data,link=client._get("/rules/branches/"+quote(name,safe=""))
        core.require(data==[] and not link,"active rules or incomplete coverage")
    def prs():
        def norm(x):
            return {"number":x["number"],"head":x["head"]["ref"],"base":x["base"]["ref"],
                    "head_repo":x["head"]["repo"]["id"],"base_repo":x["base"]["repo"]["id"]}
        rows,_,limits=client._page_items("/pulls",{"state":"open"},norm,lambda x:x["number"])
        core.require(not limits,"open PR coverage unavailable")
        core.require(not any((p["head_repo"]==q["provider_id"] and p["head"] in (old,new)) or (p["base_repo"]==q["provider_id"] and p["base"] in (old,new)) for p in rows),"test ref has PR dependency")
        return sorted(rows,key=lambda p:p["number"])
    def deployments(name):
        rows,_,limits=client._page_items("/deployments",{"ref":name},lambda x:x["id"],lambda x:x)
        core.require(not limits and not rows,"deployment reference or incomplete coverage")
    before=refs()
    core.require(before.get(old)==tip and before.get("main")==tip and new not in before and before.get("development/v0.0.0.9")==os.environ["GITHUB_SHA"],"dedicated source or host revision changed")
    core._rename_names({"default_branch":"main"},old,new,before)
    get_branch(old)
    for name in (old,new):
        rules(name);deployments(name)
    before_prs=prs()
    commit,_=client._get("/git/commits/"+tip)
    core.require(commit["sha"]==tip and commit["tree"]["sha"]==tree and client.compare_exact(tip,before["main"])["relation"]=="base_ancestor_or_equal","source tree/ancestry mismatch")
    # Bound literal reference scan over all visible refs. Only the intentional
    # validation request is allowed to name the old/new dedicated refs.
    core.require(len(before)<=100,"reference scan bound")
    for rev in set(before.values()):
        for name in (old,new):
            p=subprocess.run(["git","grep","-l","-F","-e",name,rev,"--"],cwd=ROOT,capture_output=True,text=True)
            core.require(p.returncode in (0,1),"literal source scan unavailable")
            core.require(all(line==rev+":pilot/native-rename-validation.json" for line in p.stdout.splitlines()),"unexpected source/config/docs reference")
    core.require(refs()==before and prs()==before_prs,"pre-dispatch drift")
    # The request is in Git at the checked-out candidate. This run can only
    # dispatch once; a rerun is rejected. The owner created the dedicated
    # ref solely for this test, with no other writer or consumer assigned.
    emit("ARCH_NATIVE_DISPATCH_INTENT",{"request":q,"run":os.environ["GITHUB_RUN_ID"],"inventory":before,
         "scope":"dedicated validation ref only","external_consumer_coverage":"not exhaustive"})
    outcome,reference=client._native_post(old,new,tip)
    expected={**before};expected[new]=expected.pop(old)
    actual=refs()
    for _ in range(15):
        if actual==expected:
            break
        if any(actual.get(k)!=v for k,v in before.items() if k!=old):
            break
        time.sleep(2)
        actual=refs()
    verified=False
    if outcome=="succeeded" and reference and actual==expected:
        get_branch(new);rules(new);deployments(old);deployments(new)
        after_commit,_=client._get("/git/commits/"+actual[new])
        verified=(after_commit["sha"]==tip and after_commit["tree"]["sha"]==tree and
                  prs()==before_prs and client.identity()["default_branch"]=="main" and refs()==expected)
    emit("ARCH_NATIVE_READBACK",{"provider_outcome":outcome,"native_reference":reference,
          "verified":verified,"old_absent":old not in actual,"new_tip":actual.get(new),
          "tree":tree if verified else None,"unrelated_refs_preserved":all(actual.get(k)==v for k,v in before.items() if k!=old),
          "default_preserved":actual.get("main")==before["main"],"provider_side_effect_scope":"visible PRs, active rules, protection, deployment refs and exact Git tree; external URLs not exhaustively verified"})
    core.require(verified,"native outcome unresolved; no retry")
if __name__=="__main__":
    main()
