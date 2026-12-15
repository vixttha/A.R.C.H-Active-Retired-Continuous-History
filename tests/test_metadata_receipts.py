"""Ordinary receipt/migration tests in isolated Git. No live canonical migration."""
import copy,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from datetime import timedelta
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage


def fixture_refresh(store, **kwargs):
    return storage.refresh_observation(store,actor="fixture operator",verifier=lambda q:{"request":q,"allowed":q["required_role"]=="Operator","reference":"synthetic fixture grant"},**kwargs)

A="a"*40
def snap(refs):
    return {"refs":refs,"pages":1,"coverage":"complete","limitations":[]}
def grant(role):
    return lambda q:{"request":q,"allowed":q["required_role"]==role,"reference":"synthetic "+role+" fixture"}
class ReceiptTests(unittest.TestCase):
    def setUp(self):
        # Freshness is measured against actual recording time, not a calendar deadline.
        anchor=core.instant(core.now())
        self.t0=(anchor-timedelta(minutes=2)).isoformat()
        self.t1=(anchor-timedelta(minutes=1)).isoformat()
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        subprocess.run(["git","init","--bare","--initial-branch=main",self.tmp.name],check=True,capture_output=True)
        self.store=storage.BareGitStore(self.tmp.name)
        self.tree=self.store.git("mktree",data=b"").decode().strip()
        self.tip=self.store.git("commit-tree",self.tree,"-m","fixture").decode().strip()
        self.store.git("update-ref","refs/heads/main",self.tip)
        self.store.git("update-ref","refs/heads/work",self.tip)
        package={p:(ROOT/("LICENSE" if p=="LICENSE" else "distribution/"+p)).read_text() for p in core.PACKAGE_PATHS}
        staged=core.prepare_installation(42,"fixture/consumer","main",self.tip,os.environ.get("GITHUB_SHA",A),
                   snap({"main":self.tip,"work":self.tip}),package,{p:core.git_blob_sha(v) for p,v in package.items()},self.t0)
        h=self.store.create(staged["files"],self.tip)
        self.store.git("update-ref",storage.REF,h,"0"*40)
        self.head=fixture_refresh(self.store,expected_head=h,provider_id=42,repository="fixture/consumer",
                 snapshot=snap({"main":self.tip,"work":self.tip,"A.R.C.H":h}),recorded_at=self.t1,authorization="fixture")["candidate"]
        self.state=storage.load_tree(self.store.tree(self.head))
        self.bid=next(v["id"] for _,v in core.entries(self.state,"branches/records/") if v["name"]=="work")
    def decision(self,head=None,**kw):
        return {"provider_id":42,"repository":"fixture/consumer","expected_head":head or self.head,"branch_id":self.bid,
                "expected_tip":self.tip,"expected_tree":self.tree,"expected_previous":None,"kind":"classification",
                "changes":{"activity":"Paused"},"actor":"fixture owner","authorization":"fixture",
                "reason":"fixture metadata","evidence":[{"source":"fixture","reference":"fixture","revision":self.tip,
                   "kind":"owner_declaration","recorded_at":self.t1}],"recorded_at":core.now()} | kw
    def publish(self,**kw):
        return storage.publish_receipted_metadata(self.store,operation="lifecycle_decision",verifier=grant("Approver"),**self.decision(**kw))
    def migrate(self,head=None,**kw):
        h=head or self.head
        return storage.migrate_canonical_generation(self.store,**({"provider_id":42,"repository":"fixture/consumer",
           "expected_head":h,"expected_inventory":storage.inventory_heads(self.store),"preservation_ref":"arch-preserved/generation-1",
           "actor":"fixture owner","authorization":"fixture owner migration","reason":"fixture replacement",
           "recorded_at":core.now(),"verifier":grant("Owner")} | kw))
    def assert_project_refs(self):
        refs=storage.inventory_heads(self.store)["refs"]
        self.assertEqual(refs["main"],self.tip)
        self.assertEqual(refs["work"],self.tip)
    def test_lifecycle_request_result_and_actual_commit_readback(self):
        result=self.publish()
        self.assertEqual(result["status"],"verified")
        state=storage.load_tree(self.store.tree(result["candidate"]))
        self.assertEqual(state["branches/records/"+self.bid+".json"]["activity"],"Paused")
        self.assertEqual(core.pending_metadata_requests(state),[])
        self.assertTrue(storage.verify_metadata_receipt(self.store,expected_head=result["candidate"],request_id=result["request_id"])["historical_commit_tree_verified"])
        self.assert_project_refs()
        bad=copy.deepcopy(state);bad[result["receipt_path"]]["changed_records"]=[]
        with self.assertRaises(ValueError):
            core.validate(bad)
    def test_denied_after_durable_intent_records_failed_without_effect(self):
        def verifier(q):
            return {"request":q,"allowed":q["expected_head"]==self.head,"reference":"fixture initial grant"}
        result=storage.publish_receipted_metadata(self.store,operation="lifecycle_decision",verifier=verifier,**self.decision())
        self.assertEqual(result["status"],"failed")
        self.assertEqual(result["operation_head"],result["intent_head"])
        state=storage.load_tree(self.store.tree(result["candidate"]))
        self.assertEqual(state["branches/records/"+self.bid+".json"],self.state["branches/records/"+self.bid+".json"])
        self.assertEqual(core.pending_metadata_requests(state),[])
        self.assert_project_refs()
    def test_fresh_fixture_and_seven_day_staleness_boundary(self):
        fresh=core.inspect_library_record(self.state,self.head,core.now(),self.bid)
        boundary=(core.instant(self.t1)+timedelta(days=7)).isoformat()
        stale=core.inspect_library_record(self.state,self.head,boundary,self.bid)
        self.assertEqual(fresh["freshness"],"fresh")
        self.assertEqual(stale["freshness"],"stale")
        # A stale observation must not authorize a lifecycle effect.
        with self.assertRaisesRegex(ValueError,"lifecycle target unresolved or stale"):
            core.prepare_lifecycle_decision(self.state,**self.decision(recorded_at=boundary))
        self.assertEqual(self.store.head(),self.head)

    def test_initial_denial_and_ref_mismatch_write_nothing(self):
        with self.assertRaises(ValueError):
            storage.publish_receipted_metadata(self.store,operation="lifecycle_decision",verifier=grant("Reader"),**self.decision())
        with self.assertRaises(ValueError):
            self.publish(expected_tree=A)
        self.assertEqual(self.store.head(),self.head)
    def test_pending_intent_can_be_reconciled_without_dispatch(self):
        original=storage._execute_metadata_plan
        def stop(*args,**kw):
            raise RuntimeError("fixture interrupted after intent")
        storage._execute_metadata_plan=stop
        try:
            with self.assertRaises(RuntimeError):
                self.publish()
        finally:
            storage._execute_metadata_plan=original
        ih=self.store.head()
        state=storage.load_tree(self.store.tree(ih))
        q=core.pending_metadata_requests(state)[0]
        with self.assertRaises(ValueError):
            core.prepare_observation(state,snap(storage.inventory_heads(self.store)["refs"]),42,ih,core.now())
        before=storage.inventory_heads(self.store)
        inspection=storage.inspect_metadata_reconciliation(self.store,request_id=q["id"],expected_head=ih)
        self.assertEqual((inspection["status"],inspection["intent_head"],inspection["effect_state"]),("intent_verified",ih,"intent_only"))
        self.assertFalse(inspection["execution_authorized"])
        self.assertEqual(storage.inventory_heads(self.store),before)
        result=storage.reconcile_metadata_operation(self.store,request_id=q["id"],intent_head=inspection["intent_head"],expected_head=ih)
        self.assertEqual(result["status"],"failed")
        terminal=storage.inspect_metadata_reconciliation(self.store,request_id=q["id"],expected_head=result["candidate"])
        self.assertEqual((terminal["status"],terminal["recorded_outcome"]),("terminal","failed"))
        self.assert_project_refs()
    def test_existing_unresolved_receipt_reconciles_without_reexecution(self):
        original=storage._execute_metadata_plan
        def stop(*args,**kw):
            raise RuntimeError("fixture interrupted")
        storage._execute_metadata_plan=stop
        try:
            with self.assertRaises(RuntimeError):
                self.publish()
        finally:
            storage._execute_metadata_plan=original
        ih=self.store.head()
        q=core.pending_metadata_requests(storage.load_tree(self.store.tree(ih)))[0]
        changed=self.store.create({"fixture.txt":"changed"},self.tip)
        self.store.git("update-ref","refs/heads/work",changed,self.tip)
        first=storage.reconcile_metadata_operation(self.store,request_id=q["id"],intent_head=ih,expected_head=ih)
        self.assertEqual(first["status"],"unresolved")
        first_bytes=self.store.tree(first["candidate"])[first["receipt_path"]]
        pending_state=storage.load_tree(self.store.tree(first["candidate"]))
        pending=core.operation_history(pending_state,first["candidate"],core.now(),request_id=q["id"],outcomes=["unresolved"])
        self.assertEqual(pending["match_count"],1)
        self.assertTrue(pending["operations"][0]["reconciliation_required"])
        self.assertFalse(pending["operations"][0]["automatic_retry"])
        self.store.git("update-ref","refs/heads/work",self.tip,changed)
        last=storage.reconcile_metadata_operation(self.store,request_id=q["id"],intent_head=ih,expected_head=first["candidate"])
        self.assertEqual(last["status"],"failed")
        self.assertEqual(last["record"]["previous_receipt_id"],first["record"]["id"])
        terminal=core.operation_history(storage.load_tree(self.store.tree(last["candidate"])),last["candidate"],core.now(),request_id=q["id"])
        self.assertEqual(terminal["operations"][0]["outcome"],"failed")
        self.assertFalse(terminal["operations"][0]["reconciliation_required"])
        self.assertEqual([r["record"]["id"] for r in terminal["operations"][0]["receipts"]],[first["record"]["id"],last["record"]["id"]])
        self.assertEqual(self.store.tree(last["candidate"])[first["receipt_path"]],first_bytes)
        self.assertEqual(core.pending_metadata_requests(storage.load_tree(self.store.tree(last["candidate"]))),[])
        self.assertTrue(storage.verify_metadata_receipt(self.store,expected_head=last["candidate"],request_id=q["id"])["historical_commit_tree_verified"])
        with self.assertRaises(ValueError):
            storage.reconcile_metadata_operation(self.store,request_id=q["id"],intent_head=ih,expected_head=last["candidate"])
        self.assert_project_refs()

    def test_unresolved_effect_can_be_verified_without_reexecution(self):
        original=storage.reconcile_metadata_operation
        changed=self.store.create({"fixture.txt":"changed"},self.tip)
        def drift(store,**kw):
            store.git("update-ref","refs/heads/work",changed,self.tip)
            return original(store,**kw)
        storage.reconcile_metadata_operation=drift
        try:
            first=self.publish()
        finally:
            storage.reconcile_metadata_operation=original
        self.assertEqual(first["status"],"unresolved")
        self.store.git("update-ref","refs/heads/work",self.tip,changed)
        inspected=storage.inspect_metadata_reconciliation(self.store,request_id=first["request_id"],expected_head=first["candidate"])
        self.assertEqual(inspected["effect_state"],"planned_effect")
        self.assertEqual(inspected["intent_head"],first["intent_head"])
        self.assertTrue(inspected["current_refs_match"])
        last=original(self.store,request_id=first["request_id"],intent_head=inspected["intent_head"],expected_head=first["candidate"])
        self.assertEqual(last["status"],"verified")
        self.assertEqual(last["operation_head"],first["operation_head"])
        self.assertEqual(last["record"]["previous_receipt_id"],first["record"]["id"])
        self.assertEqual(storage.load_tree(self.store.tree(last["candidate"]))["branches/records/"+self.bid+".json"]["activity"],"Paused")
        self.assertTrue(storage.verify_metadata_receipt(self.store,expected_head=last["candidate"],request_id=first["request_id"])["historical_commit_tree_verified"])
        self.assert_project_refs()

    def test_interrupted_effect_before_receipt_is_located_without_dispatch(self):
        original=storage.reconcile_metadata_operation
        def stop(*args,**kwargs):
            raise RuntimeError("fixture interrupted before receipt")
        storage.reconcile_metadata_operation=stop
        try:
            with self.assertRaises(RuntimeError):
                self.publish()
        finally:
            storage.reconcile_metadata_operation=original
        h=self.store.head()
        q=core.pending_metadata_requests(storage.load_tree(self.store.tree(h)))[0]
        info=storage.inspect_metadata_reconciliation(self.store,request_id=q["id"],expected_head=h)
        self.assertEqual(info["effect_state"],"planned_effect")
        self.assertEqual(info["effect_head"],h)
        self.assertEqual(info["changed_records"],q["planned_changes"])
        self.assertFalse(info["automatic_retry"])
        self.assertEqual(self.store.head(),h)
        # A further unrelated descendant is not a supported effect.
        extra=self.store.create(self.store.tree(h),h)
        self.store.compare_and_swap(h,extra)
        bad=storage.inspect_metadata_reconciliation(self.store,request_id=q["id"],expected_head=extra)
        self.assertEqual(bad["status"],"unresolved")
        self.assertIsNone(bad["intent_head"])
        self.assertEqual(self.store.head(),extra)

    def test_historical_nonaccepting_review_uses_current_transaction_tip(self):
        proposal=storage.publish_report_record(self.store,provider_id=42,repository="fixture/consumer",
             expected_head=self.head,branch_id=self.bid,expected_tip=self.tip,reporter="fixture reporter",
             source="fixture",authorization="fixture",proposed_field="activity",proposed_value="Paused",
             reason="fixture report",evidence=[],confidence="Unknown",limitations=["fixture"],recorded_at=core.now(),verifier=grant("Reporter"))
        rid=storage.load_tree(self.store.tree(proposal["candidate"]))[proposal["report_path"]]["id"]
        advanced=self.store.create({"fixture.txt":"changed"},self.tip)
        self.store.git("update-ref","refs/heads/work",advanced,self.tip)
        head=fixture_refresh(self.store,expected_head=proposal["candidate"],provider_id=42,
             repository="fixture/consumer",snapshot=snap(storage.inventory_heads(self.store)["refs"]),
             recorded_at=core.now(),authorization="fixture")["candidate"]
        common={"provider_id":42,"repository":"fixture/consumer","expected_head":head,"branch_id":self.bid,
                "expected_tip":self.tip,"report_id":rid,"expected_previous":None,"reviewer":"fixture reviewer",
                "authorization":"fixture","reason":"historical review","recorded_at":core.now()}
        with self.assertRaises(ValueError):
            storage.publish_report_record(self.store,review=True,review_status="accepted",verifier=grant("Approver"),**common)
        self.assertEqual(self.store.head(),head)
        review=storage.publish_report_record(self.store,review=True,review_status="rejected",verifier=grant("Approver"),**common)
        self.assertEqual(review["status"],"verified")
        state=storage.load_tree(self.store.tree(review["candidate"]))
        self.assertEqual(state[review["report_path"]]["expected_tip"],self.tip)
        self.assertEqual(state["operations/requests/"+review["request_id"]+".json"]["expected_tip"],advanced)

    def test_supersede_historical_report_after_tip_advances(self):
        common={"provider_id":42,"repository":"fixture/consumer","branch_id":self.bid,
                "reporter":"fixture reporter","source":"fixture","authorization":"fixture",
                "proposed_field":"activity","proposed_value":"Paused","reason":"fixture report",
                "evidence":[],"confidence":"Unknown","limitations":["fixture"]}
        first=storage.publish_report_record(self.store,expected_head=self.head,expected_tip=self.tip,
              recorded_at=core.now(),verifier=grant("Reporter"),**common)
        old=storage.load_tree(self.store.tree(first["candidate"]))[first["report_path"]]["id"]
        advanced=self.store.create({"fixture.txt":"advanced"},self.tip)
        self.store.git("update-ref","refs/heads/work",advanced,self.tip)
        head=fixture_refresh(self.store,expected_head=first["candidate"],provider_id=42,
             repository="fixture/consumer",snapshot=snap(storage.inventory_heads(self.store)["refs"]),
             recorded_at=core.now(),authorization="fixture")["candidate"]
        new=storage.publish_report_record(self.store,expected_head=head,expected_tip=advanced,
              recorded_at=core.now(),verifier=grant("Reporter"),**common)
        before=storage.load_tree(self.store.tree(new["candidate"]))
        replacement=before[new["report_path"]]["id"]
        review=storage.publish_report_record(self.store,review=True,verifier=grant("Approver"),
               provider_id=42,repository="fixture/consumer",expected_head=new["candidate"],branch_id=self.bid,
               expected_tip=self.tip,report_id=old,expected_previous=None,reviewer="fixture reviewer",
               authorization="fixture",reason="superseded by current revision",review_status="superseded",
               superseded_by=replacement,recorded_at=core.now())
        self.assertEqual(review["status"],"verified")
        after=storage.load_tree(self.store.tree(review["candidate"]))
        self.assertEqual(after[review["report_path"]]["superseded_by"],replacement)
        self.assertEqual(after[first["report_path"]],before[first["report_path"]])
        self.assertEqual(after[new["report_path"]],before[new["report_path"]])

    def test_compatibility_wrappers_have_uniform_receipts(self):
        # A supported host publisher may not fall back to receipt-free writes.
        with self.assertRaises(ValueError):
            storage.publish_lifecycle_decision(self.store,**self.decision())
        with self.assertRaises(ValueError):
            storage.publish_workspace_decision(self.store,**self.decision())
        self.assertEqual(self.store.head(),self.head)
        result=storage.publish_lifecycle_decision(self.store,verifier=grant("Approver"),**self.decision())
        self.assertEqual(result["status"],"verified")
        self.assertIn("event_path",result)
        state=storage.load_tree(self.store.tree(result["candidate"]))
        self.assertEqual(len(core.entries(state,"operations/receipts/")),1)
        self.assertEqual(state[result["event_path"]]["kind"],"classification")
        configured=storage.publish_observation_policy(self.store,verifier=grant("Approver"),
             provider_id=42,repository="fixture/consumer",expected_head=result["candidate"],
             mode="interval",interval_seconds=3600,expected_policy_digest=core.library_digest(state["config/policy.json"]),
             actor="fixture owner",authorization="fixture",recorded_at=core.now())
        self.assertEqual(configured["status"],"verified")
        self.assertFalse(configured["schedule_activated"])
        final=storage.load_tree(self.store.tree(configured["candidate"]))
        self.assertEqual(len(core.entries(final,"operations/receipts/")),2)

    def test_interrupted_migration_reconciliation_preserves_generation(self):
        original=storage.reconcile_metadata_operation
        changed=self.store.create({"fixture.txt":"changed"},self.tip)
        def drift(store,**kw):
            store.git("update-ref","refs/heads/work",changed,self.tip)
            return original(store,**kw)
        storage.reconcile_metadata_operation=drift
        try:
            first=self.migrate()
        finally:
            storage.reconcile_metadata_operation=original
        self.assertEqual(first["status"],"unresolved")
        self.assertEqual(storage.inventory_heads(self.store)["refs"]["arch-preserved/generation-1"],self.head)
        preserved=self.store.tree(self.head)
        self.store.git("update-ref","refs/heads/work",self.tip,changed)
        last=original(self.store,request_id=first["request_id"],intent_head=first["intent_head"],expected_head=first["candidate"])
        self.assertEqual(last["status"],"verified")
        self.assertEqual(self.store.tree(self.head),preserved)
        self.assertEqual(storage.inventory_heads(self.store)["refs"]["arch-preserved/generation-1"],self.head)
        self.assertTrue(storage.verify_metadata_receipt(self.store,expected_head=last["candidate"],request_id=first["request_id"])["historical_commit_tree_verified"])
        self.assert_project_refs()

    def test_unplanned_actual_bytes_do_not_verify(self):
        original=storage._execute_metadata_plan
        def unexpected(store,q,ih,intent,staged,verifier,decision):
            files={**store.tree(ih),**core.prepare_files(staged,ih,core.now())}
            # Unchanged JSON value but changed actual bytes.
            files["config/policy.json"]=files["config/policy.json"].rstrip()+"  \n"
            candidate=store.create(files,ih)
            store.compare_and_swap(ih,candidate)
            return storage.reconcile_metadata_operation(store,request_id=q["id"],intent_head=ih,expected_head=candidate)
        storage._execute_metadata_plan=unexpected
        try:
            result=self.publish()
        finally:
            storage._execute_metadata_plan=original
        self.assertEqual(result["status"],"unresolved")
        self.assertIn("config/policy.json",[c["path"] for c in result["record"]["changed_records"]])
        self.assert_project_refs()

    def test_future_observation_cannot_poison_recording_chronology(self):
        with self.assertRaises(ValueError):
            fixture_refresh(self.store,expected_head=self.head,provider_id=42,
                 repository="fixture/consumer",snapshot=snap(storage.inventory_heads(self.store)["refs"]),
                 recorded_at="2099-01-01T00:00:00Z",authorization="fixture")
        self.assertEqual(self.store.head(),self.head)

    def test_future_recording_time_rejected_before_intent(self):
        with self.assertRaises(ValueError):
            self.publish(recorded_at="2099-01-01T00:00:00Z")
        self.assertEqual(self.store.head(),self.head)

    def test_actual_delta_includes_formatting_and_unexpected_paths(self):
        before={"config/policy.json":"{}"}
        after={"config/policy.json":"{ }","repository/repository.json":"{}"}
        changes=storage._actual_metadata_delta(before,after)
        self.assertEqual([x["path"] for x in changes],sorted(after))
        with self.assertRaises(ValueError):
            storage._actual_metadata_delta(before,{})

    def test_owner_only_canonical_generation_migration(self):
        with self.assertRaises(ValueError):
            self.migrate(verifier=grant("Approver"))
        self.assertEqual(self.store.head(),self.head)
        prior=self.store.tree(self.head)
        result=self.migrate()
        self.assertEqual(result["status"],"verified")
        refs=storage.inventory_heads(self.store)["refs"]
        self.assertEqual(refs["arch-preserved/generation-1"],self.head)
        self.assertEqual(self.store.tree(refs["arch-preserved/generation-1"]),prior)
        state=storage.load_tree(self.store.tree(result["candidate"]))
        m=state["manifest.json"]
        self.assertEqual(m["canonical_branch"],"A.R.C.H")
        self.assertEqual(m["id"],self.state["manifest.json"]["id"])
        self.assertEqual(m["canonical_generation"]["number"],2)
        self.assertTrue(storage.verify_metadata_receipt(self.store,expected_head=result["candidate"],request_id=result["request_id"])["historical_commit_tree_verified"])
        for p,v in self.state.items():
            if p not in ("manifest.json","repository/repository.json"):
                self.assertEqual(self.store.tree(result["candidate"])[p],prior[p])
        self.assert_project_refs()
        with self.assertRaises(ValueError):
            self.migrate(head=result["candidate"])
        second=self.migrate(head=result["candidate"],preservation_ref="arch-preserved/generation-2")
        self.assertEqual(second["status"],"verified")
        final=storage.load_tree(self.store.tree(second["candidate"]))
        self.assertEqual(final["manifest.json"]["canonical_generation"]["number"],3)
        self.assertEqual(storage.inventory_heads(self.store)["refs"]["arch-preserved/generation-1"],self.head)
    def test_migration_failed_recheck_preserves_existing_ref_and_no_archive(self):
        def verifier(q):
            return {"request":q,"allowed":q["expected_head"]==self.head and q["required_role"]=="Owner","reference":"fixture grant"}
        result=self.migrate(verifier=verifier)
        self.assertEqual(result["status"],"failed")
        self.assertNotIn("arch-preserved/generation-1",storage.inventory_heads(self.store)["refs"])
        self.assertNotIn("canonical_generation",storage.load_tree(self.store.tree(result["candidate"]))["manifest.json"])
        self.assert_project_refs()
    def test_workspace_context_and_report_review_have_uniform_receipts(self):
        ev={"source":"fixture","reference":"fixture","revision":self.tip,"kind":"owner_declaration","recorded_at":self.t1}
        scope={"base":self.tip,"head":self.tip,"description":"fixture work","release_condition":"Unreleased",
               "integration":"Unknown","work_condition":"In Progress","release_evidence":[ev],"context_evidence":[ev],
               "blockers":[],"next_context":None,"relationships":[]}
        common={"provider_id":42,"repository":"fixture/consumer","branch_id":self.bid,"expected_tip":self.tip,
                "authorization":"fixture","reason":"fixture"}
        w=storage.publish_workspace_decision(self.store,verifier=grant("Approver"),
                 **common,expected_head=self.head,expected_previous=None,membership="Participating",scopes=[scope],
                 actor="fixture owner",evidence=[{**ev,"revision":self.head}],recorded_at=core.now())
        self.assertEqual(w["status"],"verified")
        self.assertIn("membership_path",w)
        data={"description":"fixture context","what_happened":None,"remaining":None,"next_context":"fixture next",
              "source_references":[],"relationships":[],"pull_requests":[]}
        ctx=storage.publish_context_decision(self.store,verifier=grant("Approver"),
                 **common,expected_head=w["candidate"],expected_previous=None,data=data,
                 actor="fixture owner",evidence=[ev],recorded_at=core.now())
        self.assertEqual(ctx["status"],"verified")
        self.assertIn("context_path",ctx)
        prop=storage.publish_receipted_metadata(self.store,operation="submit_report",verifier=grant("Reporter"),
                 **common,expected_head=ctx["candidate"],reporter="fixture reporter",source="fixture",proposed_field="activity",
                 proposed_value="Paused",evidence=[],confidence="Unknown",limitations=["fixture"],recorded_at=core.now())
        state=storage.load_tree(self.store.tree(prop["candidate"]))
        rid=next(v["id"] for _,v in core.entries(state,"reports/proposals/") if v["record_type"]=="proposal")
        review=storage.publish_receipted_metadata(self.store,operation="review_report",verifier=grant("Approver"),
                 **common,expected_head=prop["candidate"],report_id=rid,expected_previous=None,reviewer="fixture reviewer",
                 review_status="rejected",recorded_at=core.now())
        self.assertEqual(review["status"],"verified")
        final=storage.load_tree(self.store.tree(review["candidate"]))
        self.assertEqual(len(core.entries(final,"operations/requests/")),4)
        self.assertEqual(len(core.entries(final,"operations/receipts/")),4)
        self.assert_project_refs()

    def test_configured_metadata_and_report_have_uniform_receipts(self):
        result=storage.publish_receipted_metadata(self.store,operation="configure_observation",verifier=grant("Approver"),
             provider_id=42,repository="fixture/consumer",expected_head=self.head,mode="interval",interval_seconds=3600,
             expected_policy_digest=core.library_digest(self.state["config/policy.json"]),actor="fixture owner",
             authorization="fixture",recorded_at=core.now())
        self.assertEqual(result["status"],"verified")
        h=result["candidate"]
        proposal=storage.publish_receipted_metadata(self.store,operation="submit_report",verifier=grant("Reporter"),
             provider_id=42,repository="fixture/consumer",expected_head=h,branch_id=self.bid,expected_tip=self.tip,
             reporter="fixture reporter",source="fixture",authorization="fixture",proposed_field="activity",proposed_value="Paused",
             reason="fixture report",evidence=[],confidence="Unknown",limitations=["fixture only"],recorded_at=core.now())
        self.assertEqual(proposal["status"],"verified")
        final=storage.load_tree(self.store.tree(proposal["candidate"]))
        self.assertEqual(final["branches/records/"+self.bid+".json"]["activity"],"Unknown")
        self.assertEqual(len(core.entries(final,"operations/requests/")),2)
        self.assertEqual(len(core.entries(final,"operations/receipts/")),2)
        self.assert_project_refs()
if __name__=="__main__":
    unittest.main()
