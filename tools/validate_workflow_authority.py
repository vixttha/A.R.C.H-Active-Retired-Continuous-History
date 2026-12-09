"""Real authenticated workflow delegation; isolated metadata publication only."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage
TARGET="vixttha/A.R.C.H-Active-Retired-Continuous-History"
PROVIDER_ID=1478127836
ACTOR="github-actions:arch-authority-validation"
def main():
    head=os.environ["GITHUB_SHA"]
    client=storage.GitHubReadClient(TARGET,PROVIDER_ID,token=os.environ["ARCH_TOKEN"])
    repo=client.identity()
    core.require(str(repo["owner"]["id"])==os.environ["GITHUB_ACTOR_ID"],"actual workflow owner mismatch")
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git","init","--bare","--initial-branch=main",d],check=True,capture_output=True)
        store=storage.BareGitStore(d)
        tree=store.git("mktree",data=b"").decode().strip()
        tip=store.git("commit-tree",tree,"-m","isolated authority fixture").decode().strip()
        store.git("update-ref","refs/heads/main",tip)
        store.git("update-ref","refs/heads/authority-fixture",tip)
        package={p:(ROOT/("LICENSE" if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
        staged=core.prepare_installation(PROVIDER_ID,TARGET,"main",tip,head,
                 {"refs":{"main":tip,"authority-fixture":tip},"pages":1,"coverage":"complete","limitations":[]},
                 package,{p:core.git_blob_sha(v) for p,v in package.items()},core.now())
        first=store.create(staged["files"],tip)
        store.git("update-ref",storage.REF,first,"0"*40)
        before=storage.inventory_heads(store)
        auth="owner-approved isolated observation validation"
        stamp=core.now()
        snapshot=core.observation_provenance(source="git:bare",refs=before["refs"],pages=1,coverage="complete",
                 limitations=[],started_at=stamp,completed_at=stamp,permission_scope="authorized_visible",reference="isolated actual Git heads")
        initial=storage.load_tree(store.tree(first))
        expected_digest=core.library_digest({"snapshot":snapshot,"inventory":before,"policy":initial["config/policy.json"]})
        def approve_observation(q):
            allowed=(q["operation"]=="manual_observation" and q["required_role"]=="Operator" and q["repository"]==TARGET
                and q["provider_id"]==PROVIDER_ID and q["repository_id"]==initial["manifest.json"]["id"]
                and q["expected_head"]==store.head()==first and q["expected_tip"]==first and q["actor"]==ACTOR
                and q["authorization"]==auth and q["payload_digest"]==expected_digest and core.ident(q["branch_id"],"br"))
            return {"request":q,"allowed":allowed,"reference":"owner-approved isolated observation grant",
                    "expires_at":__import__("datetime").datetime.fromtimestamp(__import__("time").time()+300,__import__("datetime").timezone.utc).isoformat(),
                    "revoked":False}
        observer=storage.workflow_authority_verifier(client,workflow_path=".github/workflows/development-validation.yml",
                head_sha=head,head_branch=os.environ["GITHUB_REF_NAME"],run_id=int(os.environ["GITHUB_RUN_ID"]),
                run_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),event=os.environ["GITHUB_EVENT_NAME"],
                actor=ACTOR,operations={"manual_observation"},approve=approve_observation)
        observation=storage.refresh_observation(store,expected_head=first,provider_id=PROVIDER_ID,repository=TARGET,
            snapshot=snapshot,recorded_at=stamp,authorization=auth,actor=ACTOR,verifier=observer)
        observed=observation["candidate"]
        core.require("verified owner-triggered GitHub Actions run" in observation["authority_reference"],"observation grant readback missing")
        state=storage.load_tree(store.tree(observed))
        bid=next(v["id"] for _,v in core.entries(state,"branches/records/") if v["name"]=="authority-fixture")
        def delegation(operation,role,authorization):
            def approve(q):
                allowed=(q["operation"]==operation and q["required_role"]==role and q["repository"]==TARGET and
                         q["provider_id"]==PROVIDER_ID and q["repository_id"]==state["manifest.json"]["id"] and
                         q["branch_id"]==bid and q["expected_tip"]==tip and q["expected_head"]==store.head() and
                         q["actor"]==ACTOR and q["authorization"]==authorization)
                return {"request":q,"allowed":allowed,"reference":"owner-approved isolated "+role+" validation"}
            return storage.workflow_authority_verifier(client,workflow_path=".github/workflows/development-validation.yml",
                head_sha=head,head_branch=os.environ["GITHUB_REF_NAME"],run_id=int(os.environ["GITHUB_RUN_ID"]),
                run_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),event=os.environ["GITHUB_EVENT_NAME"],
                actor=ACTOR,operations={operation},approve=approve)
        auth="owner-approved isolated Reporter validation"
        reporter=delegation("submit_report","Reporter",auth)
        common={"provider_id":PROVIDER_ID,"repository":TARGET,"branch_id":bid,"expected_tip":tip}
        result=storage.publish_receipted_metadata(store,operation="submit_report",verifier=reporter,
              **common,expected_head=observed,reporter=ACTOR,source="GitHub Actions authority validation",
              authorization=auth,proposed_field="activity",proposed_value="Unknown",reason="isolated role boundary validation",
              evidence=[],confidence="Unknown",limitations=["isolated fixture; no live project assertion"],recorded_at=core.now())
        core.require(result["status"]=="verified","delegated report failed")
        state=storage.load_tree(store.tree(result["candidate"]))
        # A genuine Reporter grant must not authorize approval or owner migration.
        for operation in ("review_report","lifecycle_decision","rename_execute","canonical_migration"):
            try:
                core.require_authority(reporter,operation=operation,manifest=state["manifest.json"],actor=ACTOR,
                     authorization=auth,expected_head=store.head(),branch_id=bid,expected_tip=tip,
                     recorded_at=core.now(),payload={"validation":"denial"})
            except ValueError:
                continue
            raise ValueError("Reporter exceeded role")
        rid=next(v["id"] for _,v in core.entries(state,"reports/proposals/") if v["record_type"]=="proposal")
        approval="owner-approved isolated Approver validation"
        reviewer=delegation("review_report","Approver",approval)
        review=storage.publish_receipted_metadata(store,operation="review_report",verifier=reviewer,
             **common,expected_head=store.head(),report_id=rid,expected_previous=None,reviewer=ACTOR,
             authorization=approval,reason="isolated role separation validation",review_status="rejected",recorded_at=core.now())
        core.require(review["status"]=="verified","separate delegated review failed")
        final=storage.load_tree(store.tree(review["candidate"]))
        core.require(final["branches/records/"+bid+".json"]["activity"]=="Unknown","report changed authoritative facts")
        core.require(storage.inventory_heads(store)["refs"]["main"]==tip and storage.inventory_heads(store)["refs"]["authority-fixture"]==tip,"fixture project refs changed")
        print("ARCH_WORKFLOW_AUTHORITY "+json.dumps({"owner_trigger_verified":True,"actual_workflow_run":int(os.environ["GITHUB_RUN_ID"]),
               "observation_operator_grant":"verified","reporter_grant":"verified","approver_grant":"verified_separately","reporter_escalation":"denied",
               "metadata_receipts":len(core.entries(final,"operations/receipts/")),"live_project_metadata_mutation":False},sort_keys=True))
if __name__=="__main__":
    main()
