"""Owner-authorized, one-shot self-adoption. No other remote refs are writable."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "distribution/tools"))
import arch_core as core
import arch_storage as storage
from self_dogfood import git, remote_heads

P = json.loads((ROOT / "tools/self_adoption_plan.json").read_text())
R, PID, SOURCE, OLD, WORK = (P[k] for k in ("repository","provider_id","source","canonical_base","work_branch"))
URL = "https://github.com/" + R + ".git"
ACTOR = "github-actions:arch-self-adoption"
AUTH = "Owner-authorized self-dogfood phases II-IV; canonical metadata only"
WORKFLOW = ".github/workflows/self-dogfood.yml"
RUN = int(os.environ["GITHUB_RUN_ID"])
HEAD = os.environ["GITHUB_SHA"]
REF = "https://github.com/" + R + "/actions/runs/" + str(RUN)
TOKEN = os.environ["ARCH_TOKEN"]

def emit(phase, **data):
    print("ARCH_SELF_ADOPTION " + json.dumps({"phase":phase, **data}, sort_keys=True), flush=True)

def assert_owner(client):
    repo = client.identity()
    run,_ = client._get("/actions/runs/"+str(RUN))
    owner = repo["owner"]["id"]
    assert repo["default_branch"]=="main" and not repo["private"]
    assert run["id"]==RUN and run["run_attempt"]==1 and run["status"]=="in_progress"
    assert run["actor"]["id"]==owner==run["triggering_actor"]["id"]
    assert run["repository"]["id"]==PID==run["head_repository"]["id"]
    assert run["head_sha"]==HEAD and run["head_branch"]==WORK and run["event"]=="push"
    assert run["path"].split("@",1)[0]==WORKFLOW
    assert str(owner)==os.environ["GITHUB_ACTOR_ID"]

def publish(store, prior, wanted, phase, client, inventory):
    # Only a direct non-force fast-forward of the authorized canonical ref.
    assert_owner(client)
    assert remote_heads()=={**inventory,"A.R.C.H":prior}, "remote drift before publication"
    assert store.head()==wanted and store.git("merge-base","--is-ancestor",prior,wanted)==b""
    assert storage.inventory_heads(store)["refs"]=={**inventory,"A.R.C.H":wanted}
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0",GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
        GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+TOKEN).encode()).decode())
    # No token in command, no force, no retries, no token output.
    res=subprocess.run(["git","--git-dir="+str(store.directory),"-c","core.hooksPath="+os.devnull,
        "push","--porcelain",URL,wanted+":refs/heads/A.R.C.H"],env=env,capture_output=True,timeout=120)
    if res.returncode:
        emit("publication_rejected",attempted_phase=phase,previous=prior,candidate=wanted)
        raise RuntimeError("canonical fast-forward rejected; inspect actual remote, do not retry")
    assert remote_heads()=={**inventory,"A.R.C.H":wanted}, "remote publication readback unresolved"
    remote,_=client._get("/git/commits/"+wanted)
    assert remote["sha"]==wanted and remote["tree"]["sha"]==store.git("rev-parse",wanted+"^{tree}").decode().strip()
    emit(phase,status="PASS",previous=prior,head=wanted,remote_readback=True)

def evidence(tip, stamp, source="GitHub pinned repository evidence", kind="host_evidence", reference=None):
    return {"source":source,"reference":reference or ("https://github.com/"+R+"/commit/"+tip),
            "revision":tip,"kind":kind,"recorded_at":stamp}

def branch_plan(store, name, tip):
    subject=store.git("show","-s","--format=%s",tip).decode().strip()
    if name=="main":
        return {"disposition":"Active"}, "Authoritative integrated product source, v0.0.0.12 pre-release.", "Review ACCEPTANCE.md; first functional release remains pending.", "ACCEPTANCE.md"
    if name==WORK:
        return {"purpose":"Experiment","disposition":"Active","activity":"In Progress","completion":"Incomplete","integration":"Unintegrated"}, "Owner-authorized self-dogfooding and practical product maturation.", "Use the actual installation and reconcile remaining integration evidence before v0.0.1.", "README.md"
    if name=="Provenistem":
        return {"purpose":"Infrastructure","disposition":"Active"}, "Permanent product knowledge catalog; v0.0.2.31 with one master idea and twelve features.", "Preserve all 102 criteria; reconcile actual evidence after engineering changes.", "provenistem/README.md"
    if name=="Instructions-HQ":
        return {"purpose":"Infrastructure","disposition":"Active"}, "Permanent Instructions HQ package and A.R.C.H project profile.", "Consult the pinned project instructions; do not infer an engineering assignment.", "projects/a-r-c-h/v0.0.1/CHATGPT_PROJECT_INSTRUCTIONS.md"
    if name=="architecture/r1":
        return {"purpose":"Documentation","historical_role":"Snapshot"}, "Architecture Revision 1 and frozen requirement traceability.", "Use as design reference; do not infer implementation or release from architecture.", "architecture/TRACEABILITY-R1.md"
    if name.startswith("development/v"):
        version=store.git("show",tip+":VERSION").decode().strip()
        assert version.startswith("v0.0.0."), "unexpected development version"
        try:
            store.git("merge-base","--is-ancestor",tip,SOURCE)
            integrated=True
        except subprocess.CalledProcessError:
            integrated=False
        fields={"purpose":"Feature","historical_role":"Snapshot"}
        if integrated: fields["integration"]="Integrated"
        return fields, "Preserved development checkpoint "+version+"; branch label is not a release declaration.", "Inspect exact DEVELOPMENT.md and acceptance evidence; retain historical state. Current participation not inferred.", "DEVELOPMENT.md"
    if name=="docs/readme-adoption":
        return {"purpose":"Documentation","historical_role":"Previous Implementation"}, "README adoption and owner-selected license history.", "Use pinned documentation and license evidence; no current assignment established.", "README.md"
    if name.startswith("review/"):
        return {"purpose":"Audit","historical_role":"Audit Evidence"}, "Preserved review and validation evidence: "+subject, "Inspect the exact review commit and associated Actions evidence. No current work inferred.", None
    if name=="arch-validation/native-integrated-v0.0.0.9":
        return {"purpose":"Audit","historical_role":"Audit Evidence"}, "Dedicated native rename validation ref from .9, preserved for evidence.", "Use the prior-name history and native receipt; not a general authorization to rename.", None
    raise ValueError("unreviewed branch "+name)

def main():
    assert os.environ.get("GITHUB_ACTIONS")=="true" and os.environ["GITHUB_REPOSITORY"]==R
    assert os.environ["GITHUB_REF"]=="refs/heads/"+WORK and os.environ["GITHUB_EVENT_NAME"]=="push"
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD",cwd=ROOT).decode().strip()==HEAD
    client=storage.GitHubReadClient(R,PID,token=TOKEN)
    assert_owner(client)
    initial={**P["refs"],WORK:HEAD}
    assert remote_heads()==initial, "one-shot pinned baseline changed; no write"
    inventory={k:v for k,v in initial.items() if k!="A.R.C.H"}
    with tempfile.TemporaryDirectory() as directory:
        dest=str(Path(directory)/"adoption.git")
        git("clone","--bare","--no-tags","--quiet",URL,dest)
        git("remote","remove","origin",cwd=dest)
        assert not git("remote",cwd=dest).strip()
        store=storage.BareGitStore(dest)
        assert store.git("rev-parse",HEAD+"^").decode().strip()==P["work_base"]
        before=storage.inventory_heads(store)
        assert before["refs"]==initial
        package={};blobs={}
        for p in sorted(core.PACKAGE_PATHS):
            path="LICENSE" if p=="LICENSE" else "distribution/"+p
            raw=(ROOT/path).read_bytes()
            assert raw==store.git("show",SOURCE+":"+path),p
            package[p]=raw.decode();blobs[p]=core.git_blob_sha(package[p])
        digest=storage.verify_distribution(package,blobs,SOURCE)
        old_files=store.tree(OLD);old={p:old_files[p] for p in core.PACKAGE_PATHS}
        old_state=storage._read_predecessor(old_files,old)
        assert not core.pending_rename_requests(old_state) and not core.pending_metadata_requests(old_state)
        def upgrade_grant(q):
            assert_owner(client)
            allowed=(q["operation"]=="upgrade" and q["repository"]==R and q["provider_id"]==PID
                and q["actor"]==ACTOR and q["authorization"]==AUTH and q["source_revision"]==SOURCE
                and q["previous_source"]==old_state["manifest.json"]["source_revision"]
                and q["expected_head"]==OLD==store.head() and q["package_digest"]==digest
                and q["inventory_digest"]==core.library_digest(before) and remote_heads()==initial)
            return {"request":q,"allowed":allowed,"reference":REF+"; exact owner-triggered upgrade grant"}
        def verify():
            result=storage.verify_consumer(store,provider_id=PID,repository=R,expected_head=store.head(),
                expected_inventory=storage.inventory_heads(store),source_revision=SOURCE,package=package,blobs=blobs,as_of=core.now())
            assert result["status"]=="verified",result["status"]
            return result
        up=storage.upgrade_consumer(store,provider_id=PID,repository=R,expected_head=OLD,expected_inventory=before,
            source_revision=SOURCE,package=package,blobs=blobs,old_package=old,actor=ACTOR,authorization=AUTH,
            rights_reference="Owner-authorized same-repository private development use; no redistribution grant",
            recorded_at=core.now(),verifier=upgrade_grant)
        assert up["status"]=="upgrade_verified"; upgraded=store.head(); after=store.tree(upgraded)
        for p in old_state:
            if p in ("manifest.json","repository/repository.json"):
                assert json.loads(after[p])=={**json.loads(old_files[p]),"source_revision":SOURCE},p
            else: assert after[p]==old_files[p],p
        assert store.tree(OLD)==old_files
        verify()
        publish(store,OLD,upgraded,"II_upgrade",client,inventory)
        emit("II_preservation",records=len(old_state)-2,source=SOURCE)
        def state(): return storage.load_tree(store.tree(store.head()))
        def row_for(name):
            return next(v for _,v in core.entries(state(),"branches/records/") if v["name"]==name and v["presence"]=="present")
        def delegated(operation, name, expected_tip, decision=None):
            # Reviewed host grants one operation and one observed identity at a time.
            def approve(q):
                row=row_for(name)
                allowed=(q["operation"]==operation and q["repository_id"]==state()["manifest.json"]["id"]
                    and q["branch_id"]==row["id"] and q["expected_tip"]==expected_tip
                    and q["expected_head"]==store.head() and q["authorization"]==AUTH and q["actor"]==ACTOR)
                return {"request":q,"allowed":allowed,"reference":REF+"; bounded self-dogfood "+operation+" for "+name}
            return storage.workflow_authority_verifier(client,workflow_path=WORKFLOW,head_sha=HEAD,head_branch=WORK,
                run_id=RUN,run_attempt=1,event="push",actor=ACTOR,operations={operation},approve=approve)
        snap=client.collect_observation(expected_head=upgraded,include_activity=True)
        assert snap["coverage"]=="complete" and snap["refs"]=={**inventory,"A.R.C.H":upgraded}
        row=row_for("A.R.C.H")
        obs=storage.refresh_observation(store,provider_id=PID,repository=R,expected_head=upgraded,
            snapshot=snap,recorded_at=core.now(),authorization=AUTH,actor=ACTOR,
            verifier=delegated("manual_observation","A.R.C.H",upgraded))
        assert obs["status"]=="verified";observed=store.head();verify()
        publish(store,upgraded,observed,"III_observation",client,inventory)
        initial_rows={v["name"]:v for _,v in core.entries(state(),"branches/records/") if v["presence"]=="present"}
        assert set(initial_rows)==set(initial) and len(initial_rows)==len(initial)
        emit("III_inventory",visible=len(initial_rows),source="github:rest",activity_coverage=snap["provenance"]["metadata"]["activity"])
        requests=[]
        def metadata(op,name,**data):
            row=row_for(name)
            result=storage.publish_receipted_metadata(store,operation=op,
                verifier=delegated(op,name,row["tip"]),provider_id=PID,repository=R,branch_id=row["id"],
                expected_tip=row["tip"],expected_head=store.head(),actor=ACTOR,authorization=AUTH,**data)
            assert result["status"]=="verified", (op,name,result["status"])
            requests.append(result["request_id"])
            receipt=storage.verify_metadata_receipt(store,expected_head=store.head(),request_id=result["request_id"])
            assert receipt["historical_commit_tree_verified"],(op,name)
            emit("III_IV_metadata",operation=op,branch=name,request_id=result["request_id"])
        # Prepare classifications and contexts using only pinned sources. No retirement.
        for name in sorted(inventory):
            row=row_for(name);tip=row["tip"]
            assert tip==inventory[name] and row["identity_state"]=="observed"
            fields,description,next_context,path=branch_plan(store,name,tip)
            fields={k:v for k,v in fields.items() if row[k]!=v}
            if fields:
                stamp=core.now();hist=core.lifecycle_events(state(),row["id"])
                metadata("lifecycle_decision",name,expected_tree=store.git("rev-parse",tip+"^{tree}").decode().strip(),
                    expected_previous=hist[-1]["id"] if hist else None,kind="classification",changes=fields,
                    reason="Revision-bound practical branch classification; no retirement or release assertion",
                    evidence=[evidence(tip,stamp)],recorded_at=stamp)
            stamp=core.now();row=row_for(name)
            if path is not None: store.git("cat-file","-e",tip+":"+path)
            subject=store.git("show","-s","--format=%s",tip).decode().strip()
            rel=[]
            if name==WORK:
                rel=[{"branch_id":row_for("main")["id"],"kind":"upstream","evidence":evidence(tip,stamp,reference="https://github.com/"+R+"/commit/"+SOURCE)}]
            data={"description":description,"what_happened":subject,"remaining":None if name!=WORK else "Live product integration and evidence-based maturation remain in progress.",
                "next_context":next_context,"source_references":[{"revision":tip,"path":path,"reference":"https://github.com/"+R+"/commit/"+tip}],
                "relationships":rel,"pull_requests":[]}
            metadata("context_decision",name,expected_previous=row.get("context",{}).get("event_id"),data=data,
                reason="Record concise pinned branch purpose and continuation context",evidence=[evidence(tip,stamp)],recorded_at=stamp)
        verify();classified=store.head()
        assert len([v for _,v in core.entries(state(),"branches/records/") if v.get("context")])==len(inventory)
        publish(store,observed,classified,"III_classification",client,inventory)
        emit("III_context",context_records=len(inventory),system_branch_separate=True,metadata_operations=len(requests))
        # Only the expressly authorized work branch receives participation. Other work remains unresolved.
        row=row_for(WORK);stamp=core.now();tip=row["tip"]
        declaration=evidence(tip,stamp,source=ACTOR,kind="owner_declaration",reference=REF+"; owner-authorized phases II-IV")
        scope={"base":SOURCE,"head":tip,"description":"Self-dogfooding and practical product maturation (current unreleased assignment)",
            "release_condition":"Unreleased","integration":"Unintegrated","work_condition":"In Progress",
            "release_evidence":[declaration],"context_evidence":[evidence(tip,stamp),declaration],
            "blockers":["Genuine scheduled observation witness remains outstanding under .11 AC12; no activation in this assignment."],
            "next_context":"Review actual adoption evidence, continue remaining v0.0.1 integration work without speculative feature expansion.",
            "relationships":[{"branch_id":row_for("main")["id"],"kind":"depends_on","evidence":evidence(tip,stamp,reference="https://github.com/"+R+"/commit/"+SOURCE)}]}
        old_mem=core.latest_memberships(state()).get(row["id"])
        metadata("workspace_decision",WORK,expected_previous=old_mem["id"] if old_mem else None,
            membership="Participating",scopes=[scope],reason="Owner-directed current unreleased self-dogfood assignment",
            evidence=[evidence(store.head(),stamp,source=ACTOR,kind="owner_declaration",reference=REF)],recorded_at=stamp)
        final=store.head();final_check=verify()
        workspace=core.workspace_view(state(),final,core.now())
        assert len(workspace["participating"])==1 and workspace["participating"][0]["branch_id"]==row["id"]
        assert not core.pending_metadata_requests(state()) and not core.pending_rename_requests(state())
        publish(store,classified,final,"IV_workspace",client,inventory)
        # Read exact public ref into another disposable repository; recheck actual published bytes.
        readback=str(Path(directory)/"readback.git")
        git("clone","--bare","--no-tags","--quiet",URL,readback)
        actual=storage.BareGitStore(readback)
        assert actual.head()==final and actual.tree(final)==store.tree(final)
        assert storage.inventory_heads(actual)["refs"]=={**inventory,"A.R.C.H":final}
        check=storage.verify_consumer(actual,provider_id=PID,repository=R,expected_head=final,
            expected_inventory=storage.inventory_heads(actual),source_revision=SOURCE,package=package,blobs=blobs,as_of=core.now())
        assert check["status"]=="verified"
        for rid in requests:
            assert storage.verify_metadata_receipt(actual,expected_head=final,request_id=rid)["historical_commit_tree_verified"]
        emit("FINAL",status="PASS",source=SOURCE,canonical=final,visible=len(initial),context_records=len(inventory),
             participating=len(workspace["participating"]),unresolved=len(workspace["unresolved"]),
             metadata_receipts=len(requests),old_immutable_records=len(old_state)-2,
             unrelated_refs_preserved=True,manual_observation=True,live_schedule_not_run=True)
if __name__=="__main__":
    main()
