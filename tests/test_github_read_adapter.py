"""Ordinary GitHub REST contract fixtures. Not live host authentication."""
from pathlib import Path
import sys
import unittest
from urllib.parse import urlsplit,parse_qs

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage
from test_workspace import args as membership_args

A,B,C,D="a"*40,"b"*40,"c"*40,"d"*40
T0,T1,T2=[f"2026-12-08T00:0{i}:00Z" for i in range(3)]
def snap(refs):
    return {"refs":refs,"pages":1,"coverage":"complete","limitations":[]}
def attest(q):
    return {"request":q,"allowed":True,"reference":"fixture grant"}

class Fixture:
    def __init__(self):
        self.refs={"main":A,"work":B,"other":C,"A.R.C.H":A}
        self.repo={"id":42,"full_name":"fixture/consumer","private":False,"default_branch":"main",
                   "permissions":{"pull":True,"push":True}}
        self.login="fixture"
        self.calls=[]
        self.release=True
        self.fail_branches=False
        self.protected=False
        self.rules=[]
        self.deployments=[]
        self.partial=False
    def __call__(self,path):
        self.calls.append(path)
        u=urlsplit(path);p=u.path
        if p=="/user":
            return {"login":self.login,"id":123},""
        if p=="/repos/fixture/consumer":
            return self.repo,""
        suffix=p.removeprefix("/repos/fixture/consumer")
        if suffix=="/branches":
            if self.fail_branches:
                raise ValueError("fixture unavailable")
            items=[{"name":n,"commit":{"sha":v}} for n,v in self.refs.items()]
            if self.partial:
                if parse_qs(u.query).get("page")==["1"]:
                    return items[:2],'<https://api.github.com/fixture?page=2>; rel="next"'
                raise ValueError("fixture page failed")
            return items,""
        if suffix.startswith("/branches/"):
            name=suffix.removeprefix("/branches/")
            return {"name":name,"commit":{"sha":self.refs[name]},"protected":self.protected},""
        if suffix.startswith("/rules/branches/"):
            return self.rules,""
        if suffix=="/deployments":
            return self.deployments,""
        if suffix.startswith("/git/commits/"):
            return {"sha":suffix.rsplit("/",1)[1],"committer":{"date":T0},"tree":{"sha":D}},""
        if suffix=="/pulls":
            return [{"number":7,"state":"open","base":{"ref":"work","repo":{"id":42}},
                     "head":{"ref":"work","repo":{"id":99}}}],""
        if suffix.startswith("/compare/"):
            base,head=suffix.rsplit("/",1)[1].split("...")
            return {"base_commit":{"sha":base},"merge_base_commit":{"sha":base},
                    "status":"identical" if base==head else "ahead","behind_by":0,
                    "ahead_by":0 if base==head else 1},""
        if suffix=="/releases":
            return ([{"id":3,"tag_name":"v1","draft":False,"prerelease":False,"published_at":T1},
                     {"id":4,"tag_name":"draft","draft":True,"prerelease":False,"published_at":None}]
                     if self.release else []),""
        if suffix=="/git/ref/tags/v1":
            return {"ref":"refs/tags/v1","object":{"type":"tag","sha":D}},""
        if suffix=="/git/tags/"+D:
            return {"sha":D,"object":{"type":"commit","sha":A}},""
        raise AssertionError("unexpected fixture GET: "+path)

class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.fx=Fixture()
        self.client=storage.GitHubReadClient("fixture/consumer",42,transport=self.fx)
        self.state=core.prepare_observation(core.initial_state(42,"fixture/consumer","main",A,T0),
                    snap(self.fx.refs),42,A,T1)
        self.bid=next(v["id"] for _,v in core.entries(self.state,"branches/records/") if v["name"]=="work")

    def test_complete_actual_transport_shape_and_partial_failure(self):
        snap1=self.client.collect_observation(expected_head=A,include_activity=True)
        self.assertEqual(snap1["refs"],self.fx.refs)
        self.assertEqual(snap1["provenance"]["metadata"]["activity"],"complete")
        self.assertEqual(snap1["provenance"]["permission_scope"],"public")
        self.fx.partial=True
        snap2=self.client.collect_observation(expected_head=A)
        self.assertEqual(snap2["coverage"],"partial")
        self.fx.fail_branches=True
        snap3=self.client.collect_observation(expected_head=A)
        self.assertEqual(snap3["coverage"],"failed")
        self.assertEqual(snap3["refs"],{})

    def test_repository_and_canonical_drift_denied(self):
        self.fx.repo["id"]=99
        with self.assertRaises(ValueError):
            self.client.collect_observation(expected_head=A)
        self.fx.repo["id"]=42
        self.fx.refs["A.R.C.H"]=B
        with self.assertRaises(ValueError):
            self.client.collect_observation(expected_head=A)

    def test_open_pr_identity_and_exact_comparison(self):
        result=self.client.collect_open_prs(source_head=A,tip=B,branch_name="work")
        self.assertEqual(result["items"][0]["head_repository_id"],99)
        cmp=self.client.compare_exact(B,A)
        self.assertEqual(cmp["relation"],"base_ancestor_or_equal")
        with self.assertRaises(ValueError):
            self.client.collect_open_prs(source_head=A,tip=C,branch_name="work")

    def test_provider_release_evidence_preserves_membership_decision(self):
        state=core.prepare_workspace_decision(self.state,**membership_args(self.state,self.bid,recorded_at=T2))
        decision=core.latest_memberships(state)[self.bid]
        sid=decision["scope_ids"][0]
        snapshot=self.client.collect_observation_with_scopes(state,expected_head=A,scope_ids=[sid],
                        integration_names=["main"])
        data=snapshot["provenance"]["work_scopes"][0]
        self.assertEqual(data["integration"][0]["relation"],"base_ancestor_or_equal")
        self.assertEqual(data["releases"][0]["commit"],A)
        self.assertEqual(len(data["releases"]),1)
        now=core.now()
        refreshed=core.prepare_observation(state,snapshot,42,A,now)
        self.assertEqual(core.latest_memberships(refreshed)[self.bid],decision)
        row=next(x for x in core.workspace_view(refreshed,A,now)["unresolved"] if x["branch_id"]==self.bid)
        self.assertEqual(row["recorded_membership"],"Participating")
        self.assertIn("release_evidence_requires_reconciliation",row["uncertainty"])
        self.assertEqual(row["scopes"][0]["release_condition"],"Unreleased")
        self.assertEqual(row["scopes"][0]["provider_evidence_status"],"current_attempt")
        # Missing releases are not proof of unreleased work.
        self.fx.release=False
        empty=self.client.collect_observation_with_scopes(state,expected_head=A,scope_ids=[sid],integration_names=["main"])
        self.assertEqual(empty["provenance"]["work_scopes"][0]["releases"],[])
        self.assertEqual(empty["provenance"]["work_scopes"][0]["interpretation"],"current_provider_evidence_not_release_decision")

    def test_provider_release_evidence_for_omitted_outstanding_scope(self):
        from datetime import timedelta
        first = core.prepare_workspace_decision(self.state,**membership_args(self.state,self.bid,recorded_at=T2))
        decision = core.latest_memberships(first)[self.bid]
        sid = decision["scope_ids"][0]
        old_scope = first["workspace/scopes/"+sid+".json"]
        replacement = {k:v for k,v in old_scope.items() if k not in ("id","schema_version","repository_id","branch_id","recorded_at")}
        replacement["base"] = C if old_scope["base"] != C else A
        replacement["description"] = "new separate work scope"
        at = (core.instant(T2)+timedelta(seconds=1)).isoformat()
        updated = core.prepare_workspace_decision(first,**membership_args(first,self.bid,recorded_at=at,
                    expected_previous=decision["id"],scopes=[replacement]))
        snapshot=self.client.collect_observation_with_scopes(updated,expected_head=A,scope_ids=[sid],integration_names=["main"])
        now=core.now()
        refreshed=core.prepare_observation(updated,snapshot,42,A,now)
        row=next(x for x in core.workspace_view(refreshed,A,now)["unresolved"] if x["branch_id"]==self.bid)
        self.assertIn("release_evidence_requires_reconciliation",row["uncertainty"])
        retained=next(s for s in row["scopes"] if s["id"]==sid)
        self.assertEqual(retained["scope_status"],"outstanding")
        self.assertFalse(retained["selected"])
        self.assertEqual(core.latest_memberships(refreshed)[self.bid],core.latest_memberships(updated)[self.bid])

    def test_provider_rename_preflight_discloses_pr_and_rules_effects(self):
        risk=self.client.inspect_rename_risk(expected_head=A,name="work",tip=B,tree=D,destination="retired/work")
        self.assertFalse(risk["execution_authorized"])
        self.assertEqual(risk["coverage"],"partial")
        self.assertEqual(risk["affected_open_prs"],[{"number":7,"role":"base","expected_effect":"base ref may update"}])
        self.assertIn("open pull request references source",risk["blockers"])
        self.fx.protected=True
        self.fx.rules=[{"type":"update"}]
        self.fx.deployments=[{"id":8,"ref":"work","sha":B}]
        risk=self.client.inspect_rename_risk(expected_head=A,name="work",tip=B,tree=D,destination="retired/work")
        self.assertIn("source branch protected",risk["blockers"])
        self.assertIn("active rules apply to destination",risk["blockers"])
        self.assertIn("deployment references source",risk["blockers"])
        self.assertFalse(risk["retirement_clearance"])

    def test_provider_rename_preflight_rejects_protected_names_collision_and_drift(self):
        for destination in ("main","A.R.C.H","other","work"):
            with self.assertRaises(ValueError):
                self.client.inspect_rename_risk(expected_head=A,name="work",tip=B,tree=D,destination=destination)
        risk=self.client.inspect_rename_risk(expected_head=A,name="work",tip=B,tree=C,destination="retired/work")
        self.assertIn("exact source tree not established",risk["blockers"])
        with self.assertRaises(ValueError):
            self.client.inspect_rename_risk(expected_head=A,name="work",tip=C,tree=D,destination="retired/work")

    def test_authenticated_verifier_intersects_host_and_owner_grant(self):
        with self.assertRaises(ValueError):
            self.client.authority_verifier(attest)
        client=storage.GitHubReadClient("fixture/consumer",42,token="fixture-token",transport=self.fx)
        m=self.state["manifest.json"]
        def check(verifier,actor="fixture"):
            return core.require_authority(verifier,operation="submit_report",manifest=m,actor=actor,
                        authorization="fixture",expected_head=A,branch_id=self.bid,expected_tip=B,
                        recorded_at=T2,payload={"value":"fixture"})
        self.assertIn("authenticated GitHub repository access",check(client.authority_verifier(attest)))
        for actor in ("different",):
            with self.assertRaises(ValueError):
                check(client.authority_verifier(attest),actor=actor)
        self.fx.repo["permissions"]["push"]=False
        with self.assertRaises(ValueError):
            check(client.authority_verifier(attest))
        self.fx.repo["permissions"]["push"]=True
        with self.assertRaises(ValueError):
            check(client.authority_verifier(lambda q:False))
        def timed(q,expires,revoked):
            return {"request":q,"allowed":True,"reference":"fixture grant","expires_at":expires,"revoked":revoked}
        self.assertIn("authenticated GitHub repository access",check(client.authority_verifier(
            lambda q:timed(q,"2099-01-01T00:00:00Z",False))))
        for expires,revoked in ((T2,False),("2099-01-01T00:00:00Z",True)):
            with self.assertRaises(ValueError):
                check(client.authority_verifier(lambda q:timed(q,expires,revoked)))

if __name__=="__main__":
    unittest.main()
