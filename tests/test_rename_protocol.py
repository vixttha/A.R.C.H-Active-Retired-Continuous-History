"""Native Git rename evidence, not live GitHub rename execution."""
import copy
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage


def fixture_refresh(store, **kwargs):
    return storage.refresh_observation(store,actor="fixture operator",verifier=lambda q:{"request":q,"allowed":q["required_role"]=="Operator","reference":"synthetic fixture grant"},**kwargs)


A,B,C="a"*40,"b"*40,"c"*40
T0,T1,T2,T3,T4,T5=[f"2026-12-08T00:0{i}:00Z" for i in range(6)]
def snap(refs):
    return {"refs":refs,"pages":1,"coverage":"complete","limitations":[]}
def observed(refs,when=T3):
    return core.observation_provenance(source="git:bare",refs=refs,pages=1,coverage="complete",limitations=[],
        started_at=when,completed_at=when,permission_scope="authorized_visible",reference="fixture native Git readback")
def grant(request):
    return {"request":request,"allowed":request["required_role"]=="Operator","reference":"synthetic approval"}
def review(tip=B,tree=C):
    return {"tip":tip,"tree":tree,"recorded_at":T1,"coverage":"complete",
        "checks":{k:{"outcome":"clear","reference":"fixture "+k} for k in core.DEPENDENCY_CHECKS},"limitations":[]}

def request(state,bid,**kw):
    return {"provider_id":42,"repository":"fixture/consumer","expected_head":A,"branch_id":bid,
        "expected_tip":B,"expected_tree":C,"destination":"retired/work","actor":"fixture operator",
        "authorization":"fixture owner approval","reason":"fixture rename","review":review(),
        "preservation_plan":"native ref rename; preserve tip/tree","expected_side_effects":[],
        "recorded_at":T2,"verifier":grant} | kw

def result(rid,refs,**kw):
    return {"provider_id":42,"repository":"fixture/consumer","expected_head":A,"request_id":rid,
        "recorded_at":T3,"snapshot":observed(refs),"native_method":"git:branch-m",
        "native_reference":"fixture native result","provider_outcome":"succeeded","new_tree":C,
        "side_effects_verified":True,"readback":[{"reference":"fixture actual ref readback","revision":B}],
        "verifier":grant} | kw

class RenameProtocolTests(unittest.TestCase):
    def setUp(self):
        self.refs={"main":A,"work":B,"A.R.C.H":A}
        self.state=core.prepare_observation(core.initial_state(42,"fixture/consumer","main",A,T0),snap(self.refs),42,A,T1)
        self.bid=next(v["id"] for p,v in self.state.items() if p.startswith("branches/") and v["name"]=="work")
        self.path="branches/records/"+self.bid+".json"
        self.requested=core.prepare_rename_request(self.state,**request(self.state,self.bid))
        self.rid=next(v["id"] for p,v in self.requested.items() if p.startswith("operations/requests/"))
        self.after={"main":A,"retired/work":B,"A.R.C.H":A}

    def test_verified_rename_retains_identity_history_and_previous_name(self):
        pending=core.operation_history(self.requested,A,T2,request_id=self.rid)["operations"][0]
        self.assertEqual(pending["outcome"],"pending")
        self.assertTrue(pending["reconciliation_required"])
        updated=core.prepare_rename_result(self.requested,**result(self.rid,self.after))
        verified=core.operation_history(updated,A,T3,request_id=self.rid)["operations"][0]
        self.assertEqual(verified["outcome"],"verified")
        self.assertFalse(verified["execution_authorized"])
        self.assertEqual(updated[self.path]["name"],"retired/work")
        self.assertEqual(updated[self.path]["previous_names"],["work"])
        self.assertEqual(updated[self.path]["id"],self.bid)
        self.assertEqual(updated[self.path]["tip"],B)
        self.assertEqual(len(core.entries(updated,"branches/records/")),3)
        for p,v in self.requested.items():
            if p==self.path:
                continue
            if p.startswith("branches/records/"):
                self.assertEqual({k:x for k,x in updated[p].items() if k not in ("last_seen","last_observation")},
                                 {k:x for k,x in v.items() if k not in ("last_seen","last_observation")})
            else:
                self.assertEqual(updated[p],v)
        view=core.search_library(updated,A,T3,query="work")
        self.assertEqual(view["branches"][0]["id"],self.bid)
        # The old name reappears as a new lineage, not a replacement.
        reused=core.prepare_observation(updated,snap({**self.after,"work":C}),42,A,T4)
        other=next(v for _,v in core.entries(reused,"branches/records/") if v["name"]=="work")
        self.assertNotEqual(other["id"],self.bid)
        self.assertIn(self.bid,other["possible_predecessors"])

    def test_missing_native_evidence_or_unrelated_drift_never_renames(self):
        for kw in ({"native_reference":None},{"side_effects_verified":False},
                   {"new_tree":A},{"snapshot":observed({**self.after,"main":C})}):
            updated=core.prepare_rename_result(self.requested,**result(self.rid,self.after,**kw))
            self.assertEqual(updated[self.path],self.requested[self.path])
            receipt=next(v for _,v in core.entries(updated,"operations/receipts/"))
            self.assertEqual(receipt["outcome"],"unresolved")
            with self.assertRaises(ValueError):
                core.prepare_rename_request(updated,**request(updated,self.bid,recorded_at=T4))

    def test_unresolved_receipt_can_be_reconciled_without_reexecution(self):
        first=core.prepare_rename_result(self.requested,**result(self.rid,self.after,side_effects_verified=False))
        previous=core.latest_operation_receipts(first)[self.rid]
        self.assertEqual(previous["outcome"],"unresolved")
        second=core.prepare_rename_result(first,**result(self.rid,self.after,
              recorded_at=T4,snapshot=observed(self.after,T4),expected_previous_receipt=previous["id"]))
        self.assertEqual(core.latest_operation_receipts(second)[self.rid]["outcome"],"verified")
        self.assertEqual(second["operations/receipts/"+previous["id"]+".json"],previous)
        self.assertEqual(second[self.path]["previous_names"],["work"])

    def test_pending_rename_blocks_observation_and_exposes_unresolved_presence(self):
        for refs in (self.refs,self.after):
            with self.assertRaisesRegex(ValueError,"pending native rename"):
                core.prepare_observation(self.requested,snap(refs),42,A,T3)
        row=core.inspect_library_record(self.requested,A,T2,self.bid)
        self.assertEqual(row["current_presence"],"unresolved")
        self.assertIn("native_rename_reconciliation_required",row["attention"])
        self.assertEqual(row["pending_operation_path"],"operations/requests/"+self.rid+".json")
        failed=core.prepare_rename_result(self.requested,**result(self.rid,self.refs,provider_outcome="failed"))
        self.assertEqual(core.pending_rename_requests(failed),[])
        core.validate(core.prepare_observation(failed,snap(self.refs),42,A,T4))

    def test_failed_receipt_preserves_identity_and_no_replay(self):
        updated=core.prepare_rename_result(self.requested,**result(self.rid,self.refs,provider_outcome="failed"))
        receipt=next(v for _,v in core.entries(updated,"operations/receipts/"))
        self.assertEqual(receipt["outcome"],"failed")
        self.assertEqual(updated[self.path],self.requested[self.path])
        with self.assertRaises(ValueError):
            core.prepare_rename_result(updated,**result(self.rid,self.after,recorded_at=T4))

    def test_collision_protected_target_and_denial(self):
        for kw in ({"destination":"main"},{"destination":"A.R.C.H"},{"destination":"MAIN/x"},
                   {"destination":"work"},{"destination":"work/old"},{"verifier":lambda q:False}):
            with self.assertRaises(ValueError):
                core.prepare_rename_request(self.state,**request(self.state,self.bid,**kw))
        with self.assertRaises(ValueError):
            core.prepare_rename_result(self.requested,**result(self.rid,self.after,native_method="github:branch-rename"))

    def test_tampering_receipt_and_history_rejected(self):
        updated=core.prepare_rename_result(self.requested,**result(self.rid,self.after))
        path=next(p for p in updated if p.startswith("operations/receipts/"))
        for field,value in (("new_tree",A),("new_tip",A),("native_reference",None),("side_effects_verified",False)):
            bad=copy.deepcopy(updated);bad[path][field]=value
            with self.assertRaises(ValueError):
                core.validate(bad)
        bad=copy.deepcopy(updated);del bad[path]
        with self.assertRaises(ValueError):
            core.validate(bad)

    def test_classification_before_and_after_rename_keeps_prior_name(self):
        decision={"provider_id":42,"repository":"fixture/consumer","expected_head":A,"branch_id":self.bid,
            "expected_tip":B,"expected_tree":C,"expected_previous":None,"kind":"classification",
            "changes":{"purpose":"Feature"},"actor":"fixture owner","authorization":"fixture",
            "reason":"fixture","evidence":[{"source":"fixture","reference":"fixture","revision":B,
            "kind":"owner_declaration","recorded_at":T1}],"recorded_at":T1}
        classified=core.prepare_lifecycle_decision(self.state,**decision)
        prepared=core.prepare_rename_request(classified,**request(classified,self.bid))
        rid=next(v["id"] for _,v in core.entries(prepared,"operations/requests/"))
        renamed=core.prepare_rename_result(prepared,**result(rid,self.after))
        self.assertEqual(renamed[self.path]["purpose"],"Feature")
        self.assertEqual(core.lifecycle_events(renamed,self.bid)[0]["before"]["name"],"work")
        prior=core.lifecycle_events(renamed,self.bid)[0]["id"]
        later=core.prepare_lifecycle_decision(renamed,**(decision | {"expected_previous":prior,
                "changes":{"activity":"Paused"},"recorded_at":T4}))
        self.assertEqual(later[self.path]["activity"],"Paused")

class NativeGitPersistenceTests(unittest.TestCase):
    def test_native_git_branch_m_and_durable_request_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git","init","--bare","--initial-branch=main",d],check=True,capture_output=True)
            store=storage.BareGitStore(d)
            tree=store.git("mktree",data=b"").decode().strip()
            main=store.git("commit-tree",tree,"-m","fixture").decode().strip()
            store.git("update-ref","refs/heads/main",main)
            store.git("update-ref","refs/heads/work",main)
            package={p:(ROOT/("LICENSE" if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
            staged=core.prepare_installation(42,"fixture/consumer","main",main,os.environ.get("GITHUB_SHA",A),
                snap({"main":main,"work":main}),package,{p:core.git_blob_sha(v) for p,v in package.items()},T0)
            first=store.create(staged["files"],main)
            store.git("update-ref",storage.REF,first,"0"*40)
            head=fixture_refresh(store,expected_head=first,provider_id=42,repository="fixture/consumer",
                snapshot=snap({"main":main,"work":main,"A.R.C.H":first}),recorded_at=T1,authorization="fixture")["candidate"]
            state=storage.load_tree(store.tree(head))
            bid=next(v["id"] for _,v in core.entries(state,"branches/records/") if v["name"]=="work")
            q=storage.publish_rename_record(store,**request(state,bid,expected_head=head,expected_tip=main,expected_tree=tree,review=review(main,tree)))
            self.assertEqual(store.git("show-ref","--hash","refs/heads/work").decode().strip(),main)
            self.assertFalse(q["provider_execution_performed"])
            # Execute through the product's guarded operator. First simulate an
            # unauthorized invocation; then validate the actual native dispatch.
            with self.assertRaises(ValueError):
                storage.execute_isolated_rename(store,expected_head=q["candidate"],request_id=q["record"]["id"],verifier=lambda _:False)
            self.assertEqual(store.head(),q["candidate"])
            p=storage.execute_isolated_rename(store,expected_head=q["candidate"],request_id=q["record"]["id"],verifier=grant)
            self.assertTrue(p["provider_execution_performed"])
            self.assertEqual(p["native_dispatch_outcome"],"succeeded")
            with self.assertRaises(ValueError):
                storage.execute_isolated_rename(store,expected_head=p["candidate"],request_id=q["record"]["id"],verifier=grant)
            self.assertEqual(p["record"]["outcome"],"verified")
            final=storage.load_tree(store.tree(p["candidate"]))
            self.assertEqual(final["branches/records/"+bid+".json"]["previous_names"],["work"])
            receipts=sorted((v for _,v in core.entries(final,"operations/receipts/")),key=lambda v:core.instant(v["recorded_at"]))
            self.assertEqual([v["outcome"] for v in receipts],["unresolved","verified"])
            self.assertEqual(receipts[1]["previous_receipt_id"],receipts[0]["id"])
            self.assertEqual(storage.inventory_heads(store)["refs"],{"main":main,"retired/work":main,"A.R.C.H":p["candidate"]})
            self.assertEqual(store.default_ref(),"refs/heads/main")

if __name__=="__main__":
    unittest.main()
