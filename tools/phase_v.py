"""Phase V: actual installed navigation, explicit one-shot evidence reconciliation.
No ongoing write grant. Read-only checks can be repeated on the pinned installation.
"""
import json, os, sys, tempfile, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage
from self_dogfood import git, remote_heads
P=json.loads((ROOT/"tools/phase_v_plan.json").read_text())
R="vixttha/A.R.C.H-Active-Retired-Continuous-History"; PID=1478127836; WORK="development/self-dogfood"
URL="https://github.com/"+R+".git"
SOURCE=P["source"]
def emit(kind, **fields):
    print("ARCH_PHASE_V "+json.dumps({"check":kind,**fields},sort_keys=True),flush=True)
def package(store):
    files={};blobs={}
    for p in sorted(core.PACKAGE_PATHS):
        source_path="LICENSE" if p=="LICENSE" else "distribution/"+p
        raw=(ROOT/source_path).read_bytes()
        assert raw==store.git("show",SOURCE+":"+source_path),p
        files[p]=raw.decode();blobs[p]=core.git_blob_sha(files[p])
    storage.verify_distribution(files,blobs,SOURCE)
    return files,blobs
def verify(store):
    files,blobs=package(store)
    v=storage.verify_consumer(store,provider_id=PID,repository=R,expected_head=store.head(),
        expected_inventory=storage.inventory_heads(store),source_revision=SOURCE,package=files,blobs=blobs,as_of=core.now())
    assert v["status"]=="verified",v["status"]
    return storage.load_tree(store.tree(store.head()))
def navigation(store, *, expected_tip, scope_count, label, count=25):
    state=verify(store);head=store.head();now=core.now()
    lib=core.repository_library(state,head,now)
    assert len(lib["branches"])==count
    rows={r["name"]:r for r in lib["branches"]}
    assert len(rows)==count and rows["A.R.C.H"]["system_branch"]
    assert sum(bool(r.get("context")) for r in lib["branches"])==count-1
    found=core.search_library(state,head,now,filters={"historical_role":"Snapshot"},limit=100)
    assert found["match_count"]==13
    pages=[];offset=0
    while offset is not None:
        page=core.search_library(state,head,now,offset=offset,limit=7)
        pages.extend(x["id"] for x in page["branches"]);offset=page["next_offset"]
    assert len(pages)==count and len(set(pages))==count
    history=core.historical_context(state,head,now,query="development/v0.0.1")
    assert any(x["id"]==rows["development/v0.0.1"]["id"] for x in history["branches"])
    version=storage.inspect_historical_source(store,source_head=head,branch_id=rows["development/v0.0.1"]["id"],
        revision=rows["development/v0.0.1"]["tip"],recorded_at=now,path="VERSION")
    assert version["file"]["status"]=="available" and version["file"]["content"].strip()=="v0.0.0.1"
    route=core.route_workspace(state,head,now,query="self-dogfood")
    assert route["advisory_only"] and route["match_count"]==1
    row=route["branches"][0];assert row["tip"]==expected_tip and row["name"]==WORK
    assert len(row["scopes"])==scope_count
    current=[s for s in row["scopes"] if s["scope_status"]=="current"]
    assert len(current)==1 and current[0]["head"]==expected_tip and current[0]["release_condition"]=="Unreleased"
    assert current[0]["blockers"] and current[0]["next_context"]
    graph=core.workspace_relationship_analysis(state,head,now)
    assert graph["advisory_only"] and graph["execution_authorized"] is False
    assert graph["integration_order"]=="not_established"
    assert any(e["from"]==row["branch_id"] and e["to"]==rows["main"]["id"] and e["status"]=="requires_reconciliation" for e in graph["edges"])
    assert not graph["possible_cycle_branch_ids"]
    assert core.route_workspace(state,head,now,query="nonexistent-phase-v-query")["match_count"]==0
    emit(label,status="PASS",canonical=head,inventory=count,snapshots=13,unique_paginated=count,
         actual_historical_version=version["file"]["content"].strip(),current_route=row["name"],scopes=scope_count,
         outstanding=sum(s["scope_status"]=="outstanding" for s in row["scopes"]),advisory_dependency=True)
    return state
def check_catalog(store, directory):
    old=P["catalog"];new=P["catalog_candidate"]
    # Fetch the exact staged candidate, without creating another host branch.
    git("fetch","--no-tags",URL,new,cwd=str(store.directory))
    assert store.git("rev-parse",new+"^").decode().strip()==old
    expected={"provenistem/ideas/records/IDEA-000001.json"}|{f"provenistem/features/records/FEAT-{i:06}.json" for i in range(1,13)}
    changed=set(store.git("diff","--name-only",old,new).decode().splitlines());assert changed==expected
    count=0
    for p in sorted(expected):
        a=json.loads(store.git("show",old+":"+p));b=json.loads(store.git("show",new+":"+p))
        prior=b.pop("evidence");before=a.pop("evidence")
        assert a==b and prior[:-1]==before and len(prior)==len(before)+1,p
        count+=len(a.get("acceptance_criteria",[]))
    assert count==102
    # Check the exact candidate's installed native validator in a disposable worktree.
    target=str(Path(directory)/"catalog")
    store.git("worktree","add","--detach",target,new)
    cwd=str(Path(target)/"provenistem")
    for action in ("check","build","check"):
        subprocess.run([sys.executable,"-B","tools/library.py",action],cwd=cwd,check=True)
    assert not git("status","--porcelain",cwd=target).strip(),"derived index drift"
    emit("catalog_validation",status="PASS",candidate=new,records=13,criteria=count,prior_evidence_preserved=True)
def main():
    import live_self_adoption as host
    assert os.environ.get("GITHUB_ACTIONS")=="true" and os.environ["GITHUB_REPOSITORY"]==R
    assert os.environ["GITHUB_REF"]=="refs/heads/"+WORK and os.environ["GITHUB_EVENT_NAME"]=="push"
    HEAD=os.environ["GITHUB_SHA"];RUN=int(os.environ["GITHUB_RUN_ID"])
    client=storage.GitHubReadClient(R,PID,token=os.environ["ARCH_TOKEN"])
    host.assert_owner(client)
    initial={**P["refs"],WORK:HEAD}
    assert remote_heads()==initial, "one-shot baseline changed; no replay or publication"
    ref=host.REF
    actor="github-actions:arch-phase-v";auth="Owner-authorized Phase V exact catalog reconciliation and canonical continuation"
    with tempfile.TemporaryDirectory() as directory:
        dest=str(Path(directory)/"phase-v.git");git("clone","--bare","--no-tags","--quiet",URL,dest)
        git("remote","remove","origin",cwd=dest)
        store=storage.BareGitStore(dest)
        assert store.git("rev-parse",HEAD+"^").decode().strip()==P["base"]
        assert storage.inventory_heads(store)["refs"]==initial
        original=navigation(store,expected_tip=P["observed_tip"],scope_count=1,label="recover_existing_assignment")
        health=core.observation_health(original,core.now(),current_refs=initial,current_default="main")
        assert set(health["inventory_drift"]["changed"])=={WORK,"Provenistem"}
        assert set(health["inventory_drift"]["added"])==set(P["new_reviews"])
        emit("drift_detected",status="PASS",changed=health["inventory_drift"]["changed"],added=health["inventory_drift"]["added"])
        check_catalog(store,directory)
        # Separate explicit owner-requested catalog operation; not automatic product coupling.
        host.assert_owner(client);assert remote_heads()==initial
        import base64
        token=os.environ["ARCH_TOKEN"]
        env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_TERMINAL_PROMPT="0",GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,
          GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
          GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode())
        assert store.git("merge-base","--is-ancestor",P["catalog"],P["catalog_candidate"])==b""
        proc=subprocess.run(["git","--git-dir="+dest,"-c","core.hooksPath="+os.devnull,"push","--porcelain",
             URL,P["catalog_candidate"]+":refs/heads/Provenistem"],env=env,capture_output=True,timeout=120)
        assert proc.returncode==0,"catalog publication rejected; inspect actual ref before retry"
        expected={**initial,"Provenistem":P["catalog_candidate"]}
        assert remote_heads()==expected
        store.git("update-ref","refs/heads/Provenistem",P["catalog_candidate"],P["catalog"])
        emit("catalog_publication",status="PASS",head=P["catalog_candidate"])
        inventory={k:v for k,v in expected.items() if k!="A.R.C.H"}
        def state():return storage.load_tree(store.tree(store.head()))
        def row(name):return next(v for _,v in core.entries(state(),"branches/records/") if v["name"]==name and v["presence"]=="present")
        def delegate(op,name,tip):
            def approve(q):
                allowed=(q["operation"]==op and q["repository_id"]==state()["manifest.json"]["id"]
                  and q["branch_id"]==row(name)["id"] and q["expected_tip"]==tip and q["expected_head"]==store.head()
                  and q["actor"]==actor and q["authorization"]==auth)
                return {"request":q,"allowed":allowed,"reference":ref+"; scoped Phase V "+op+" for "+name}
            return storage.workflow_authority_verifier(client,workflow_path=host.WORKFLOW,head_sha=HEAD,head_branch=WORK,
                run_id=RUN,run_attempt=1,event="push",actor=actor,operations={op},approve=approve)
        head=store.head()
        snap=client.collect_observation(expected_head=head,include_activity=True)
        assert snap["coverage"]=="complete" and snap["refs"]==expected
        observation=storage.refresh_observation(store,provider_id=PID,repository=R,expected_head=head,
            snapshot=snap,recorded_at=core.now(),authorization=auth,actor=actor,verifier=delegate("manual_observation","A.R.C.H",head))
        assert observation["status"]=="verified"
        # Old membership must not silently authorize the changed branch tip.
        interim=core.workspace_view(state(),store.head(),core.now())
        assert not interim["participating"]
        stale=next(x for x in interim["unresolved"] if x["name"]==WORK)
        assert "decision_tip_changed" in stale["uncertainty"]
        emit("stale_membership_boundary",status="PASS",reason="decision_tip_changed")
        receipts=[]
        def meta(op,name,**kw):
            r=row(name)
            res=storage.publish_receipted_metadata(store,operation=op,verifier=delegate(op,name,r["tip"]),
                provider_id=PID,repository=R,branch_id=r["id"],expected_head=store.head(),expected_tip=r["tip"],
                actor=actor,authorization=auth,**kw)
            assert res["status"]=="verified",(op,name,res["status"])
            receipts.append(res["request_id"])
        for name in (WORK,"Provenistem"):
            r=row(name);tip=r["tip"];stamp=core.now()
            data=core.deepcopy(r["context"]["data"])
            data["what_happened"]=store.git("show","-s","--format=%s",tip).decode().strip()
            data["source_references"]=[{"revision":tip,"path":"README.md" if name==WORK else "provenistem/README.md",
               "reference":"https://github.com/"+R+"/commit/"+tip}]
            for relationship in data["relationships"]:
                relationship["evidence"]=host.evidence(tip,stamp,reference="https://github.com/"+R+"/commit/"+SOURCE)
            if name==WORK:
                data["remaining"]="Current practical maturation; genuine cron witness and separately scoped release obligations remain."
                data["next_context"]="Use the verified read-only navigation cycle; reconcile tip drift before relying on current assignment. Review remaining integration obligations."
            else:
                data["description"]="Permanent Provenistem v0.0.2.32 catalog; existing master idea and twelve features."
                data["next_context"]="Preserve 102 criteria; live self-adoption evidence reconciled. Update only from verified evidence."
            meta("context_decision",name,expected_previous=r["context"]["event_id"],data=data,
                 reason="Phase V continuation after exact branch tip advance",evidence=[host.evidence(tip,stamp)],recorded_at=stamp)
        for name in P["new_reviews"]:
            r=row(name);tip=r["tip"];stamp=core.now()
            meta("lifecycle_decision",name,expected_tree=store.git("rev-parse",tip+"^{tree}").decode().strip(),
                expected_previous=None,kind="classification",changes={"purpose":"Audit","historical_role":"Audit Evidence"},
                reason="Newly observed Provenistem .32 adoption review; no inferred retirement or membership",
                evidence=[host.evidence(tip,stamp)],recorded_at=stamp)
            stamp=core.now()
            data={"description":"Preserved Provenistem .32 adoption review evidence.",
                "what_happened":store.git("show","-s","--format=%s",tip).decode().strip(),
                "remaining":None,"next_context":"Inspect pinned review and Actions evidence; no current work inferred.",
                "source_references":[{"revision":tip,"path":None,"reference":"https://github.com/"+R+"/commit/"+tip}],
                "relationships":[],"pull_requests":[]}
            meta("context_decision",name,expected_previous=None,data=data,reason="Revision-bound review evidence context",
                evidence=[host.evidence(tip,stamp)],recorded_at=stamp)
        r=row(WORK);stamp=core.now();old=core.latest_memberships(state())[r["id"]]
        declaration=host.evidence(HEAD,stamp,source=actor,kind="owner_declaration",reference=ref+"; Phase V owner-authorized current work")
        scope={"base":SOURCE,"head":HEAD,"description":"Continuous self-dogfooding and product intelligence (current unreleased work)",
            "release_condition":"Unreleased","integration":"Unintegrated","work_condition":"In Progress",
            "release_evidence":[declaration],"context_evidence":[host.evidence(HEAD,stamp),declaration],
            "blockers":["Genuine scheduled observation .11 AC12 NOT RUN; requires separate default-branch workflow activation.",
                        "Live canonical migration and generalized provider-side coverage remain unverified."],
            "next_context":"Continue practical agent use and reconcile new evidence; do not promote to release or create new features without demonstrated need.",
            "relationships":[{"branch_id":row("main")["id"],"kind":"depends_on","evidence":host.evidence(HEAD,stamp,reference="https://github.com/"+R+"/commit/"+SOURCE)}]}
        meta("workspace_decision",WORK,expected_previous=old["id"],membership="Participating",scopes=[scope],
             reason="Rebind actual current unreleased Phase V assignment; preserve prior outstanding scope",
             evidence=[host.evidence(store.head(),stamp,source=actor,kind="owner_declaration",reference=ref)],recorded_at=stamp)
        final=store.head();final_state=navigation(store,expected_tip=HEAD,scope_count=2,label="continued_assignment",count=len(initial))
        assert not core.pending_metadata_requests(final_state) and not core.pending_rename_requests(final_state)
        assert core.observation_health(final_state,core.now(),current_refs=storage.inventory_heads(store)["refs"],current_default="main")["inventory_drift"]["status"]=="matches_last_complete"
        for rid in receipts:assert storage.verify_metadata_receipt(store,expected_head=final,request_id=rid)["historical_commit_tree_verified"]
        # Preserve all old immutable history exactly, including original work scope and receipts.
        before_files=store.tree(P["canonical"]);after=store.tree(final)
        immutable=[p for p in before_files if p.startswith(("history/","operations/","observations/","workspace/","reports/"))]
        assert all(after[p]==before_files[p] for p in immutable)
        host.publish(store,P["canonical"],final,"phase_v_canonical",client,inventory)
        readback=str(Path(directory)/"readback.git");git("clone","--bare","--no-tags","--quiet",URL,readback)
        actual=storage.BareGitStore(readback)
        assert actual.head()==final and actual.tree(final)==after
        assert storage.inventory_heads(actual)["refs"]=={**inventory,"A.R.C.H":final}
        navigation(actual,expected_tip=HEAD,scope_count=2,label="remote_readback",count=len(initial))
        for rid in receipts:assert storage.verify_metadata_receipt(actual,expected_head=final,request_id=rid)["historical_commit_tree_verified"]
        emit("FINAL",status="PASS",canonical=final,catalog=P["catalog_candidate"],new_receipts=len(receipts),
             immutable_history=len(immutable),criteria=102,old_scope_preserved=True,unrelated_refs_preserved=True,
             scheduled_witness="NOT RUN",release="NOT ASSERTED")
if __name__=="__main__":main()
