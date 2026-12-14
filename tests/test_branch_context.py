"""Ordinary attributable context, relationships and preserved chronology."""
import copy
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core

A,B,C="a"*40,"b"*40,"c"*40
T0,T1,T2,T3,T4=[f"2026-12-08T00:0{i}:00Z" for i in range(5)]
def snap(refs):
    return {"refs":refs,"pages":1,"coverage":"complete","limitations":[]}
def grant(q):
    return {"request":q,"allowed":q["required_role"]=="Approver","reference":"synthetic attestation"}
def evidence(tip=B):
    return {"source":"fixture","reference":"fixture context","revision":tip,
            "kind":"owner_declaration","recorded_at":T1}

class ContextTests(unittest.TestCase):
    def setUp(self):
        self.state=core.prepare_observation(core.initial_state(42,"fixture/consumer","main",A,T0),
                    snap({"main":A,"work":B,"other":C,"A.R.C.H":A}),42,A,T1)
        self.bid=next(v["id"] for _,v in core.entries(self.state,"branches/records/") if v["name"]=="work")
        self.oid=next(v["id"] for _,v in core.entries(self.state,"branches/records/") if v["name"]=="other")
        self.path="branches/records/"+self.bid+".json"
        self.data={"description":"Parser experiment","what_happened":"Earlier parser rejected input",
                   "remaining":"Verify legacy compatibility","next_context":"Inspect parser fixture",
                   "source_references":[{"revision":B,"path":"app.py","reference":"fixture source"}],
                   "relationships":[{"branch_id":self.oid,"kind":"upstream","evidence":evidence()}],
                   "pull_requests":[{"provider_id":42,"number":17,"role":"head","evidence":evidence()}]}

    def decide(self,state=None,**kw):
        state=self.state if state is None else state
        return core.prepare_context_decision(state,**({"provider_id":42,"repository":"fixture/consumer",
            "expected_head":A,"branch_id":self.bid,"expected_tip":B,"expected_previous":None,
            "data":self.data,"actor":"fixture owner","authorization":"fixture approval","reason":"record context",
            "evidence":[evidence()],"recorded_at":T2,"verifier":grant} | kw))

    def test_context_search_and_typed_relationships(self):
        updated=self.decide()
        record=updated[self.path]
        self.assertEqual(record["context"]["data"],self.data)
        self.assertEqual({k:v for k,v in record.items() if k!="context"},self.state[self.path])
        row=core.search_library(updated,A,T2,query="parser experiment")["branches"][0]
        self.assertEqual(row["id"],self.bid)
        self.assertEqual(row["context_status"],"recorded_current_revision")
        self.assertEqual(row["relationship_status"],"recorded_claims")
        dep=core.dependency_analysis(updated,A,T2,self.bid)
        self.assertTrue(any("upstream" in x["fact"] for x in dep["checks"]["branch_relationships"]["findings"]))
        self.assertFalse(dep["retirement_clearance"])
        rendered=core.render_repository_library(core.repository_library(updated,A,T2))
        self.assertIn("Parser",rendered)
        self.assertIn("recorded_current_revision",rendered)
        moved=core.prepare_observation(updated,snap({"main":A,"work":C,"other":C,"A.R.C.H":A}),42,A,T3)
        self.assertIn("recorded_prior_revision",core.render_repository_library(core.repository_library(moved,A,T3)))
        self.assertIn("Prior-revision continuation (reconcile before use)",core.render_workspace(core.workspace_view(moved,A,T3)))

    def test_context_revision_and_supersession_preserve_history(self):
        first=self.decide(occurred_at=T0)
        eid=first[self.path]["context"]["event_id"]
        second=self.decide(first,expected_previous=eid,recorded_at=T3,
                           data={**self.data,"description":"New parser direction"})
        self.assertEqual(second["history/events/"+eid+".json"],first["history/events/"+eid+".json"])
        old=core.search_library(second,A,T3,query="parser experiment")["branches"][0]
        self.assertEqual(old["id"],self.bid)
        event=next(x for x in old["history"] if x["id"]==eid)
        self.assertEqual(event["occurred_at"],T0)
        self.assertEqual(event["recorded_at"],T2)
        self.assertEqual(event["chronology"],"occurrence_recorded_separately")
        history=core.historical_timeline(second,A,T3,branch_id=self.bid,kinds=["context"],query="fixture source",explain=True)
        self.assertEqual(history["match_count"],2)
        first_event=history["events"][0]
        self.assertEqual((first_event["occurred_at"],first_event["recorded_at"],first_event["observed_at"]),(T0,T2,T1))
        self.assertIn({"relation":"after_context.upstream","path":"branches/records/"+self.oid+".json"},first_event["links"])
        self.assertIn({"relation":"previous_context","path":"history/events/"+eid+".json"},history["events"][1]["links"])
        self.assertEqual(core.historical_timeline(second,A,T3,kinds=["context"],query="fixture source nonexistent")["match_count"],0)
        changed=core.prepare_observation(second,snap({"main":A,"work":C,"other":C,"A.R.C.H":A}),42,A,T4)
        self.assertEqual(core.inspect_library_record(changed,A,T4,self.bid)["context_status"],"recorded_prior_revision")

    def test_authority_relationship_and_history_tamper_rejected(self):
        for kw in ({"verifier":lambda q:False},{"expected_tip":C},{"occurred_at":T4},
                   {"data":{**self.data,"relationships":[{"branch_id":self.bid,"kind":"related","evidence":evidence()}]}}):
            with self.assertRaises(ValueError):
                self.decide(**kw)
        first=self.decide()
        bad=copy.deepcopy(first)
        bad[self.path]["context"]["data"]["description"]="tampered"
        with self.assertRaises(ValueError):
            core.validate(bad)
        with self.assertRaises(ValueError):
            self.decide(first,recorded_at=T3)

    def test_absent_identity_context_and_possible_supersession(self):
        absent=core.prepare_observation(self.state,snap({"main":A,"other":C,"A.R.C.H":A}),42,A,T2)
        updated=self.decide(absent,recorded_at=T3,data={**self.data,
             "relationships":[{"branch_id":self.oid,"kind":"superseded_by","evidence":evidence()}]})
        row=core.inspect_library_record(updated,A,T3,self.bid)
        self.assertEqual(row["current_presence"],"absent")
        self.assertIn("recorded_supersession",row["attention"])
        self.assertEqual(row["disposition"],"Unknown")

if __name__=="__main__":
    unittest.main()
