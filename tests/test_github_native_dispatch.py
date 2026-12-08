"""Synthetic provider dispatch tests; no remote writes or host grants."""
import base64
from pathlib import Path
import sys
import unittest
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage
from test_github_read_adapter import Fixture, A, B, C, D, T0, T1, T2, snap, attest
from test_rename_protocol import request, review

E,F="e"*40,"f"*40

class NativeFixture(Fixture):
    def __init__(self):
        super().__init__()
        self.blobs={}
        self.files={}
        self.posts=[]
        self.unknown=False
        self.consumed=set()
    def publish(self,state,head):
        self.refs["A.R.C.H"]=head
        package={p:(ROOT/("LICENSE" if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
        self.files={**package,**core.prepare_files(state,head,core.now())}
        self.blobs={core.git_blob_sha(v):v for v in self.files.values()}
    def __call__(self,path):
        suffix=urlsplit(path).path.removeprefix("/repos/fixture/consumer")
        if suffix=="/pulls":
            return [],""
        if suffix=="/git/trees/"+D:
            return {"sha":D,"truncated":False,"tree":[{"path":p,"type":"blob","mode":"100644","sha":core.git_blob_sha(v)} for p,v in self.files.items()]},""
        if suffix.startswith("/git/blobs/"):
            digest=suffix.rsplit("/",1)[1]
            return {"sha":digest,"encoding":"base64","content":base64.b64encode(self.blobs[digest].encode()).decode()},""
        return super().__call__(path)
    def native_post(self,path,body):
        self.posts.append((path,body))
        if self.unknown:
            raise TimeoutError("fixture response unavailable")
        self.refs["retired/work"]=self.refs.pop("work")
        return {"name":"retired/work","commit":{"sha":B}},"fixture-request-1"
    def claim(self,q):
        marker=q["attempt_receipt_id"]
        allowed=marker not in self.consumed
        if allowed:
            self.consumed.add(marker)
        return {"request":q,"allowed":allowed,"reference":"fixture one-use claim"}

class NativeDispatchTests(unittest.TestCase):
    def setUp(self):
        self.fx=NativeFixture()
        self.client=storage.GitHubNativeRenameClient("fixture/consumer",42,token="fixture-token",
                       transport=self.fx,native_transport=self.fx.native_post)
        initial=core.prepare_observation(core.initial_state(42,"fixture/consumer","main",A,T0),
                    snap(self.fx.refs),42,A,T1)
        self.bid=next(v["id"] for _,v in core.entries(initial,"branches/records/") if v["name"]=="work")
        self.state=core.prepare_rename_request(initial,**request(initial,self.bid,expected_tree=D,review=review(tree=D),actor="fixture"))
        self.rid=next(v["id"] for _,v in core.entries(self.state,"operations/requests/"))
        self.fx.publish(self.state,E)
    def prepare(self):
        prepared=self.client.prepare_attempt(expected_head=E,request_id=self.rid,approve=attest)
        self.assertTrue(prepared["publication_required"])
        self.assertFalse(prepared["provider_execution_performed"])
        self.fx.publish(prepared["state"],F)
        return prepared
    def dispatch(self,attempt,**kw):
        return self.client.dispatch_prepared(**({"expected_head":F,"request_id":self.rid,
            "attempt_receipt_id":attempt,"approve":attest,"consume_exclusive_claim":self.fx.claim}|kw))
    def test_dispatch_and_separate_result_reconciliation(self):
        prepared=self.prepare()
        result=self.dispatch(prepared["attempt_receipt_id"])
        self.assertEqual(result["status"],"unresolved")
        self.assertTrue(result["readback_required"])
        self.assertEqual(result["provider_outcome"],"succeeded")
        self.assertEqual(self.fx.posts,[("/repos/fixture/consumer/branches/work/rename",{"new_name":"retired/work"})])
        snapshot=self.client.collect_observation(expected_head=F)
        state=core.prepare_rename_result(prepared["state"],provider_id=42,repository="fixture/consumer",
            expected_head=F,request_id=self.rid,recorded_at=core.now(),snapshot=snapshot,
            native_method=result["native_method"],native_reference=result["native_reference"],provider_outcome=result["provider_outcome"],
            new_tree=D,side_effects_verified=True,readback=[{"reference":"synthetic provider result","revision":B}],
            expected_previous_receipt=prepared["attempt_receipt_id"],verifier=self.client.authority_verifier(attest))
        self.assertEqual(core.latest_operation_receipts(state)[self.rid]["outcome"],"verified")
        self.assertEqual(state["branches/records/"+self.bid+".json"]["name"],"retired/work")
        self.assertEqual(state["branches/records/"+self.bid+".json"]["previous_names"],["work"])
    def test_missing_marker_denied_and_no_post(self):
        with self.assertRaises(ValueError):
            self.client.dispatch_prepared(expected_head=E,request_id=self.rid,attempt_receipt_id=self.rid,
                approve=attest,consume_exclusive_claim=self.fx.claim)
        self.assertEqual(self.fx.posts,[])
    def test_host_authority_and_exclusive_claim_denied(self):
        prepared=self.prepare()
        marker=prepared["attempt_receipt_id"]
        for kwargs in ({"approve":lambda q:False},{"consume_exclusive_claim":lambda q:False}):
            with self.assertRaises(ValueError):
                self.dispatch(marker,**kwargs)
        self.assertEqual(self.fx.posts,[])
        self.fx.repo["permissions"]["push"]=False
        with self.assertRaises(ValueError):
            self.dispatch(marker)
        self.assertEqual(self.fx.posts,[])
    def test_ambiguous_response_consumes_claim_without_automatic_retry(self):
        prepared=self.prepare()
        self.fx.unknown=True
        result=self.dispatch(prepared["attempt_receipt_id"])
        self.assertEqual(result["provider_outcome"],"unknown")
        self.assertIsNone(result["native_reference"])
        self.assertEqual(len(self.fx.posts),1)
        with self.assertRaises(ValueError):
            self.dispatch(prepared["attempt_receipt_id"])
        self.assertEqual(len(self.fx.posts),1)
    def test_protection_and_ref_drift_prevent_dispatch(self):
        prepared=self.prepare()
        self.fx.rules=[{"type":"update"}]
        with self.assertRaises(ValueError):
            self.dispatch(prepared["attempt_receipt_id"])
        self.fx.rules=[]
        self.fx.refs["other"]=D
        with self.assertRaises(ValueError):
            self.dispatch(prepared["attempt_receipt_id"])
        self.assertEqual(self.fx.posts,[])
    def test_corrupted_canonical_blob_denied(self):
        digest=core.git_blob_sha(self.fx.files["manifest.json"])
        self.fx.blobs[digest]+=" "
        with self.assertRaises(ValueError):
            self.client.prepare_attempt(expected_head=E,request_id=self.rid,approve=attest)
        self.assertEqual(self.fx.posts,[])

if __name__=="__main__":
    unittest.main()
