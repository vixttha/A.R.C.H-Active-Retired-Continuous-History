"""Sequential, non-recursive replay of exact historical A.R.C.H milestones.

Each pinned verifier runs once against its observation-derived fixture. A
successor verifies the prior stage's exact receipt instead of re-running that
predecessor. All operations are isolated; no live provider writes or retries.
"""
import datetime
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

from verify_workspace_intelligence import R, URL, CATALOG, core, storage, package_at, blobs, disconnected, runtime, installed_check

FROZEN = "eb954e2879a525a0e94e3cdb99bdded6b3832aba"
DOSSIER = "a347a93f324465879b6986a1e4d3d00287d5fcb1"
IDEA_PATH = "provenistem/ideas/records/IDEA-000001.json"
FEATURE_PREFIX = "provenistem/features/records"
IDEA_PREFIX = "provenistem/ideas/records"

HISTORICAL_STAGES = (
    ("v0.0.1.2", "f8325416758a4b7e58fd7eb670bef5b997fd7285", "tools/verify_library_intelligence.py",
     "7f27f58eadd33cee35134b93973ed8cfaab78053", "873ed7f9c64162cd61c98f6e46b13ea47d7a0481",
     "observations/runs/obs_18c0f5e8a2e44ce48553fec2529032c1.json", "development/v0.0.1.2",
     "ab3a32080b1f15bcebc48cc90cd534299c04caf2", 30, "refs/heads/development/v0.0.1.2", "library", 900),
    ("v0.0.1.3", "65cc1633844b2ce98b6308d41a3623e4935e5893", "tools/verify_workspace_intelligence.py",
     "be6c9f03a9990123be0dde84161692ccbf41aa74", "68bea83ec91424647d9ea1bbe6517d70676879d2",
     "observations/runs/obs_347f5dc8b97c4dc2910a2a507607ca25.json", "development/v0.0.1.3",
     "65cc1633844b2ce98b6308d41a3623e4935e5893", 31, "refs/heads/main", "workspace", 600),
    ("v0.0.1.4", "6bb1751735a116a28b05ff08e76f691974eb199a", "tools/verify_historical_intelligence.py",
     "304d9a0802bb897a7672ae602da388f7620260f3", "a3076c941ed1870fe3e09effeabc85328733d3f5",
     "observations/runs/obs_4c77189144c143aba6343e9a79593ade.json", "development/v0.0.1.4",
     "6bb1751735a116a28b05ff08e76f691974eb199a", 32, "refs/heads/main", "observation", 600),
    ("v0.0.1.5", "078c1d74e4d9a4ca225a83d175fa3f725b57eaaf", "tools/verify_lifecycle_maturity.py",
     "2798d3f2c85cb50d4b34674526a5dd921d28a3df", "2c9b8d48a5cbf189f99d921d9418c703518cf1ef",
     "observations/runs/obs_cca9845f194c4b60a1eb5b5b081ed302.json", "development/v0.0.1.5",
     "078c1d74e4d9a4ca225a83d175fa3f725b57eaaf", 33, "refs/heads/main", "observation", 600),
    ("v0.0.1.6", "d0db55309d899c062eabe78b4e20bd6f1c1d0b83", "tools/verify_usability.py",
     "a7086e1db58d6109ef146afec38fcaf4b4553436", "7f66b154c5e0e434ca9479876187430de062bda3",
     "observations/runs/obs_05d15d2deff04bc8b7ca1210b8052d2b.json", "development/v0.0.1.6",
     "d0db55309d899c062eabe78b4e20bd6f1c1d0b83", 34, "refs/heads/main", "observation", 600),
    ("v0.0.1.7", "bb83501c4519a69084a02c4f88edb57e5949c197", "tools/verify_operational_reliability.py",
     "ff46f24b76a3f5276773b2df0eff585df6f62c6e", None,
     "observations/runs/obs_9d98f197499b422398cbb126855fb48a.json", "development/v0.0.1.7",
     "bb83501c4519a69084a02c4f88edb57e5949c197", 35, "refs/heads/main", "current", 600),
)

PREVIOUS = {
    "v0.0.1.3": ("v0.0.1.2", "tools/verify_library_intelligence.py"),
    "v0.0.1.4": ("v0.0.1.3", "tools/verify_workspace_intelligence.py"),
    "v0.0.1.5": ("v0.0.1.4", "tools/verify_historical_intelligence.py"),
    "v0.0.1.6": ("v0.0.1.5", "tools/verify_lifecycle_maturity.py"),
    "v0.0.1.7": ("v0.0.1.6", "tools/verify_usability.py"),
}


def fixture_refs_digest(refs):
    canonical = json.dumps(dict(sorted(refs.items())), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def validate_replay_receipt(receipt, expected):
    if type(receipt) is not dict:
        raise ValueError("historical stage receipt must be an object")
    for key, value in expected.items():
        if receipt.get(key) != value:
            raise ValueError(f"historical stage receipt mismatch: {key}")
    return True


def verify_predecessor_package(package, expected_blobs):
    core.require(type(package) is dict and type(expected_blobs) is dict, "predecessor package/pins must be mappings")
    core.require(set(package) == set(expected_blobs) == core.PACKAGE_PATHS, "predecessor package allowlist mismatch")
    actual = blobs(package)
    core.require(actual == expected_blobs, "predecessor package blob mismatch")
    core.require(expected_blobs.get("LICENSE") == core.LICENSE_BLOB, "predecessor license mismatch")
    core.require(core.SCHEMA_PATHS <= set(package) and len(core.SCHEMA_PATHS) == 9, "predecessor schema inventory mismatch")
    return actual


def verify_all_predecessors(parent, emit):
    registry = storage.SUPPORTED_PREDECESSOR_BLOBS
    core.require(len(registry) == 15 and len(set(registry)) == 15, "supported predecessor registry must contain fifteen unique revisions")
    core.require(len(core.PACKAGE_PATHS) == 15, "supported package allowlist must contain fifteen paths")
    total_blobs = 0
    for source, pins in registry.items():
        core.require(core.sha(source), "invalid predecessor source revision")
        parent.git("cat-file", "-e", source + "^{commit}")
        package = package_at(parent, source)
        verify_predecessor_package(package, pins)
        total_blobs += len(package)
        emit("predecessor_package", status="PASS", source=source, package_paths=len(package),
             schemas=len(core.SCHEMA_PATHS))
    result = {"status": "PASS", "predecessors": 15, "package_paths": len(core.PACKAGE_PATHS),
              "verified_blobs": total_blobs, "schemas": len(core.SCHEMA_PATHS)}
    emit("predecessors", **result)
    return result


def verify_master_idea_record(frozen, current):
    core.require(type(frozen) is dict and type(current) is dict, "master idea records must be objects")
    core.require(frozen.get("id") == current.get("id") == "IDEA-000001", "master idea identity changed")
    mutable = {"summary", "lifecycle_status", "implementation_status", "testing", "evidence"}
    core.require(set(current) == set(frozen) | {"decision"}, "unexpected master idea fields")
    for key in set(frozen) - mutable:
        core.require(current.get(key) == frozen[key], f"master idea core field changed: {key}")
    core.require(current["summary"].startswith(frozen["summary"]), "original master idea summary was not preserved")
    core.require(current["evidence"][:len(frozen["evidence"])] == frozen["evidence"], "master idea evidence is not append-only")
    core.require(current.get("lifecycle_status") == "adopted" and current.get("implementation_status") == "implemented",
                 "master idea adoption status is inconsistent with the pinned catalog")
    testing = current.get("testing", {})
    core.require(testing.get("status") == "tested" and testing.get("outcome") == "pass", "master idea testing evidence is missing")
    decision = current.get("decision", {})
    core.require(decision.get("decided_by") == "owner" and "Option C" in decision.get("reason", ""),
                 "master idea owner decision is missing")
    return True


def catalog_path_inventory(paths):
    """Separate JSON catalog records from tracked directory support files."""
    ordered = tuple(sorted(paths))
    return (
        tuple(path for path in ordered if path.endswith(".json")),
        tuple(path for path in ordered if not path.endswith(".json")),
    )


def verify_catalog_identity(parent, revision, emit):
    frozen_feature_records, frozen_feature_support = catalog_path_inventory(
        parent.git("ls-tree", "-r", "--name-only", FROZEN, "--", FEATURE_PREFIX).decode().splitlines())
    current_feature_records, current_feature_support = catalog_path_inventory(
        parent.git("ls-tree", "-r", "--name-only", revision, "--", FEATURE_PREFIX).decode().splitlines())
    frozen_idea_records, frozen_idea_support = catalog_path_inventory(
        parent.git("ls-tree", "-r", "--name-only", FROZEN, "--", IDEA_PREFIX).decode().splitlines())
    current_idea_records, current_idea_support = catalog_path_inventory(
        parent.git("ls-tree", "-r", "--name-only", revision, "--", IDEA_PREFIX).decode().splitlines())
    core.require(len(frozen_feature_records) == len(current_feature_records) == 12
                 and frozen_feature_records == current_feature_records
                 and frozen_feature_support == current_feature_support,
                 "feature identity inventory changed")
    core.require(frozen_idea_records == current_idea_records == (IDEA_PATH,)
                 and frozen_idea_support == current_idea_support,
                 "master idea inventory changed")
    verify_master_idea_record(json.loads(parent.git("show", FROZEN + ":" + IDEA_PATH)),
                              json.loads(parent.git("show", revision + ":" + IDEA_PATH)))
    count = 0
    for path in frozen_feature_records:
        old = json.loads(parent.git("show", FROZEN + ":" + path))
        current = json.loads(parent.git("show", revision + ":" + path))
        core.require(current.get("id") == old.get("id"), "feature identity changed")
        core.require(current.get("acceptance_criteria") == old.get("acceptance_criteria"), "frozen acceptance criteria changed")
        core.require(current.get("release_membership") == "NOT_ASSERTED", "release membership was inferred")
        count += len(current["acceptance_criteria"])
    core.require(count == 102, "frozen acceptance criteria count changed")
    result = {"status": "PASS", "ideas": 1, "master_idea": "IDEA-000001", "features": 12, "criteria": count,
              "original_summary_preserved": True, "evidence_append_only": True}
    emit("catalog_identity", **result)
    return result


def _stage_input(parent, spec, current_refs, current_at):
    version, source, verifier, verifier_pin, canonical, observation_path, lane, expected_main, expected_refs, ref, mode, timeout = spec
    if mode == "current":
        canonical = current_refs["A.R.C.H"]
    tree = parent.tree(canonical)
    saved = json.loads(tree["views/workspace-index.json"])
    core.require(saved.get("observation_path") == observation_path, "historical observation path mismatch")
    observation = json.loads(tree[observation_path])
    core.require(observation.get("coverage") == "complete" and observation.get("limitations") == [],
                 "historical observation is incomplete")
    if mode == "library":
        refs = {**observation["refs"], "A.R.C.H": canonical, lane: source, "Provenistem": CATALOG}
        source_date = parent.git("show", "-s", "--format=%cI", source).decode("ascii").strip()
        at = max(core.instant(source_date), core.instant(saved["generated_at"])).isoformat()
    elif mode == "current":
        refs, at = current_refs, current_at
    else:
        refs, at = {**observation["refs"], "A.R.C.H": canonical}, saved["generated_at"]
    core.require(len(refs) == expected_refs, "historical fixture reference count mismatch")
    core.require(refs.get("main") == expected_main and refs.get(lane) == source, "historical milestone ref pins mismatch")
    core.require(refs.get("Provenistem") == CATALOG and refs.get("A.R.C.H") == canonical,
                 "historical canonical/catalog pin mismatch")
    observation_blob = parent.git("rev-parse", canonical + ":" + observation_path).decode("ascii").strip()
    actual_verifier = parent.git("rev-parse", source + ":" + verifier).decode("ascii").strip()
    core.require(actual_verifier == verifier_pin, "historical verifier source blob mismatch")
    return refs, at, canonical, observation_blob, actual_verifier


_BOOTSTRAP = r'''import datetime,hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
script=Path(sys.argv[1]).resolve()
previous_path=Path(sys.argv[2]) if sys.argv[2] else None
version=sys.argv[3]
historical_at=sys.argv[4]
root=script.parent.parent
sys.path.insert(0,str(script.parent))
sys.path.insert(0,str(root/"distribution/tools"))
import arch_core as core
import arch_storage as storage
stamp=datetime.datetime.fromisoformat(historical_at)
def fixture_now():
 global stamp
 stamp+=datetime.timedelta(seconds=1)
 return stamp.isoformat()
core.now=fixture_now

def refs_digest(refs):
 canonical=json.dumps(dict(sorted(refs.items())),sort_keys=True,separators=(",",":"))
 return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def validate_replay_receipt(receipt,expected):
 if type(receipt) is not dict: raise ValueError("historical stage receipt must be an object")
 for key,value in expected.items():
  if receipt.get(key)!=value: raise ValueError("historical predecessor receipt mismatch: "+key)
 return True

def check_previous(parent,refs,at,previous_version,source,verifier,canonical,observation):
 if previous_path is None or not previous_path.is_file():
  raise AssertionError("required prior historical stage receipt missing")
 receipt=json.loads(previous_path.read_text(encoding="utf-8"))
 verifier_blob=parent.git("rev-parse",source+":"+verifier).decode("ascii").strip()
 observation_blob=parent.git("rev-parse",canonical+":"+observation).decode("ascii").strip()
 expected={"version":previous_version,"status":"PASS","exit_status":0,"source_revision":source,
  "verifier_blob_sha":verifier_blob,"fixture_refs_sha256":refs_digest(refs),"fixture_ref_count":len(refs),
  "canonical_head":canonical,"observation_path":observation,"observation_blob_sha":observation_blob,
  "evaluation_time":at}
 validate_replay_receipt(receipt,expected)
 return receipt

spec=importlib.util.spec_from_file_location("arch_pinned_historical_stage",script)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
sys.argv=[str(script)]

if version=="v0.0.1.3":
 real_run=subprocess.run
 def run_exact_historical_suite(args,*pos,**kw):
  if args==[sys.executable,"-m","unittest","discover","-s","tests","-v"]:
   child="""import datetime,runpy,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path.cwd()/"distribution/tools"))
import arch_core as c
anchor=datetime.datetime.fromisoformat(sys.argv[1])
original_run=unittest.TestCase.run
def scoped_run(case,*args,**kw):
 identity=(case.__class__.__module__,case.__class__.__name__)
 if identity in {("test_metadata_receipts","ReceiptTests"),("test_reporting","ReportingPersistenceTests")}:
  stamp=anchor
  def fixture_now():
   nonlocal stamp
   stamp+=datetime.timedelta(milliseconds=1)
   return stamp.isoformat()
  with patch.object(c,"now",fixture_now): return original_run(case,*args,**kw)
 return original_run(case,*args,**kw)
unittest.TestCase.run=scoped_run
sys.argv=["unittest","discover","-s","tests","-v"]
runpy.run_module("unittest",run_name="__main__")"""
   print("Historical exact preview suite: all tests; only ReceiptTests and ReportingPersistenceTests use the recorded fixture time "+historical_at,flush=True)
   return real_run([sys.executable,"-B","-c",child,historical_at],*pos,**kw)
  return real_run(args,*pos,**kw)
 subprocess.run=run_exact_historical_suite

if version=="v0.0.1.3":
 def reuse_workspace_historical(parent,directory):
  old=parent.tree(module.OLD_CANONICAL)
  obs=json.loads(old[module.OLD_OBSERVATION])
  if obs.get("coverage")!="complete" or obs.get("limitations")!=[]: raise AssertionError(".1.2 observation incomplete")
  refs={**obs["refs"],"A.R.C.H":module.OLD_CANONICAL,module.OLD_LANE:module.BASE,"Provenistem":module.CATALOG}
  if len(refs)!=30 or refs["main"]!=module.OLD_SOURCE: raise AssertionError(".1.2 historical refs changed")
  if parent.git("rev-parse",module.CATALOG+"^").decode().strip()!=obs["refs"]["Provenistem"]:
   raise AssertionError(".1.2 Provenistem predecessor pin changed")
  historical=module.disconnected(parent,directory/"historical.git",refs)
  old_runtime=module.runtime(parent,module.OLD_SOURCE,directory/"old-runtime")
  baseline_runtime=module.runtime(parent,module.BASE,directory/"baseline-runtime")
  saved=json.loads(old["views/workspace-index.json"])
  if saved.get("observation_path")!=module.OLD_OBSERVATION: raise AssertionError(".1.2 observation path changed")
  prior=module.installed_check(historical,module.OLD_CANONICAL,module.OLD_SOURCE,old_runtime,saved["generated_at"])
  if prior["workspace"]["freshness"]!="fresh": raise AssertionError(".1.2 historical workspace view not fresh")
  source_date=parent.git("show","-s","--format=%cI",module.BASE).decode().strip()
  at=max(core.instant(source_date),core.instant(saved["generated_at"])).isoformat()
  check_previous(parent,refs,at,"v0.0.1.2",module.BASE,"tools/verify_library_intelligence.py",module.OLD_CANONICAL,module.OLD_OBSERVATION)
  original=baseline_runtime.parent.parent/"tools/verify_library_intelligence.py"
  if original.read_bytes()!=parent.git("show",module.BASE+":tools/verify_library_intelligence.py"):
   raise AssertionError(".1.2 verifier source changed")
  if storage.inventory_heads(historical)["refs"]!=refs: raise AssertionError(".1.2 historical fixture changed")
  module.emit("historical_replay",status="PASS",source=module.BASE,canonical=module.OLD_CANONICAL,
              observation=module.OLD_OBSERVATION,evaluation_time=at,previous_stage_reused=True,fixture_only=True)
  return baseline_runtime
 module.historical_replay=reuse_workspace_historical

elif version in {"v0.0.1.4","v0.0.1.5","v0.0.1.6","v0.0.1.7"}:
 previous_version,previous_verifier={
  "v0.0.1.4":("v0.0.1.3","tools/verify_workspace_intelligence.py"),
  "v0.0.1.5":("v0.0.1.4","tools/verify_historical_intelligence.py"),
  "v0.0.1.6":("v0.0.1.5","tools/verify_lifecycle_maturity.py"),
  "v0.0.1.7":("v0.0.1.6","tools/verify_usability.py"),
 }[version]
 def reuse_previous(parent,directory,*args):
  if version=="v0.0.1.4":
   prior_runtime,refs,at=args
  else:
   refs,at=args
   prior_runtime=module.runtime(parent,module.BASE,directory/"prior-runtime")
  original=prior_runtime.parent.parent/previous_verifier
  if original.read_bytes()!=parent.git("show",module.BASE+":"+previous_verifier):
   raise AssertionError("historical predecessor verifier source changed")
  fixture=module.disconnected(parent,directory/"prior.git",refs)
  check_previous(parent,refs,at,previous_version,module.BASE,previous_verifier,refs["A.R.C.H"],module.OBS)
  if storage.inventory_heads(fixture)["refs"]!=refs: raise AssertionError("historical predecessor fixture changed")
  module.emit("historical_replay",status="PASS",source=module.BASE,canonical=refs["A.R.C.H"],
              observation=module.OBS,evaluation_time=at,previous_stage_reused=True,fixture_only=True)
 if version=="v0.0.1.4": module.historical_replay=reuse_previous
 else: module.prior_replay=reuse_previous

module.main()
print("ARCH_HISTORICAL_STAGE_EXECUTED "+json.dumps({"version":version,"status":"PASS"},sort_keys=True),flush=True)
'''


def run_historical_replay_coordinator(parent, directory, current_refs, current_at, emit):
    started = time.monotonic()
    deadline = started + 28 * 60
    receipt_dir = directory / "historical-replay-receipts"
    receipt_dir.mkdir()
    completed = []
    previous_receipt = None
    real_git = shutil.which("git")
    core.require(real_git is not None, "Git executable unavailable")
    bootstrap_sha = hashlib.sha256(_BOOTSTRAP.encode("utf-8")).hexdigest()

    for index, raw in enumerate(HISTORICAL_STAGES):
        (version, source, verifier, verifier_pin, canonical, observation_path, lane,
         expected_main, expected_refs, ref, mode, timeout) = raw
        refs, at, canonical, observation_blob, verifier_blob = _stage_input(parent, raw, current_refs, current_at)
        fixture = disconnected(parent, directory / ("historical-" + version + ".git"), refs)
        fixture.git("fetch", "--no-tags", str(parent.directory), DOSSIER)
        fixture.git("config", "uploadpack.allowAnySHA1InWant", "true")
        core.require(storage.inventory_heads(fixture)["refs"] == refs, "historical fixture inventory mismatch")

        runtime_tools = runtime(parent, source, directory / ("runtime-" + version))
        root = runtime_tools.parent.parent
        script = root / verifier
        exact_script = parent.git("show", source + ":" + verifier)
        core.require(script.read_bytes() == exact_script, "historical verifier worktree source mismatch")
        core.require(core.git_blob_sha(script.read_text(encoding="utf-8")) == verifier_pin, "historical verifier file blob mismatch")

        wrapper_dir = directory / ("git-bin-" + version)
        wrapper_dir.mkdir()
        wrapper = wrapper_dir / "git"
        wrapper.write_text(
            "#!/bin/bash\nreal=" + shlex.quote(real_git) + "\nurl=" + shlex.quote(URL)
            + "\nfixture=" + shlex.quote(str(fixture.directory))
            + '\nargs=()\nfor a in "$@"; do if [[ "$a" == "$url" ]]; then args+=("$fixture"); else args+=("$a"); fi; done\nexec "$real" "${args[@]}"\n',
            encoding="utf-8",
        )
        wrapper.chmod(0o755)
        env = {**os.environ, "PATH": str(wrapper_dir) + os.pathsep + os.environ["PATH"],
               "GITHUB_SHA": source, "GITHUB_REF": ref, "GITHUB_REF_NAME": ref.removeprefix("refs/heads/"),
               "GITHUB_REPOSITORY": R}
        remaining = int(deadline - time.monotonic())
        core.require(remaining >= 60, "historical replay coordinator exhausted its bounded execution budget")
        receipt_path = receipt_dir / (version + ".json")
        core.require(not receipt_path.exists(), "historical stage receipt already exists; automatic replay is prohibited")
        previous_path = str(previous_receipt) if previous_receipt else ""
        command = [sys.executable, "-B", "-c", "<bootstrap sha256=" + bootstrap_sha + ">",
                   str(script), previous_path or "none", version, at]
        emit("historical_stage_start", version=version, source=source, verifier_blob=verifier_blob,
             refs=len(refs), refs_digest=fixture_refs_digest(refs), canonical=canonical,
             observation=observation_path, evaluation_time=at, timeout_seconds=min(timeout, remaining),
             sequential_index=index + 1, total_stages=len(HISTORICAL_STAGES),
             bootstrap_sha256=bootstrap_sha, command=command)
        subprocess.run([sys.executable, "-B", "-c", _BOOTSTRAP, str(script), previous_path, version, at],
                       cwd=root, env=env, check=True, timeout=min(timeout, remaining))
        receipt = {"version": version, "status": "PASS", "exit_status": 0, "source_revision": source,
                   "verifier_blob_sha": verifier_blob, "fixture_refs_sha256": fixture_refs_digest(refs),
                   "fixture_ref_count": len(refs), "canonical_head": canonical,
                   "observation_path": observation_path, "observation_blob_sha": observation_blob,
                   "evaluation_time": at, "predecessor_receipt": PREVIOUS.get(version, (None,))[0],
                   "runner": {"os": os.environ.get("RUNNER_OS"), "arch": os.environ.get("RUNNER_ARCH"),
                              "job": os.environ.get("GITHUB_JOB"), "run_id": os.environ.get("GITHUB_RUN_ID"),
                              "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT")},
                   "command": "python3 -B -c <bootstrap sha256=" + bootstrap_sha + "> " + verifier}
        receipt_path.write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        completed.append(receipt)
        previous_receipt = receipt_path
        emit("historical_stage_pass", **receipt)

    core.require(len(completed) == 6 and len({item["version"] for item in completed}) == 6,
                 "historical milestone sequence incomplete or duplicated")
    result = {"status": "PASS", "stages": [item["version"] for item in completed],
              "stage_count": 6, "nested_predecessor_executions": 0,
              "historical_verifiers_executed_once": True, "automatic_retries": False,
              "elapsed_seconds": round(time.monotonic() - started, 3)}
    emit("historical_replay_coordinator", **result)
    return completed
