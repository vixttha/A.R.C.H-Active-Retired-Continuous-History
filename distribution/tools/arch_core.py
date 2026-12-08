"""A.R.C.H candidate core: prepare repository-local records, never mutate Git refs.

The caller is responsible for verified repository identity, authenticated authority,
complete provider coverage and an atomic expected-head publication.
"""
from copy import deepcopy
from datetime import datetime, timezone
import json
import hashlib
import re
from uuid import uuid4
from pathlib import Path

SHA = re.compile(r"[0-9a-f]{40}")
ID = re.compile(r"(br|obs|evt|repo|ws|mem|scope)_[0-9a-f]{32}")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(value):
    return isinstance(value, str) and SHA.fullmatch(value) is not None

def ident(value, prefix):
    return isinstance(value, str) and ID.fullmatch(value) is not None and value.startswith(prefix + "_")

def allocate(prefix, state):
    used = {v.get("id") for v in state.values() if isinstance(v, dict)}
    value = prefix + "_" + uuid4().hex
    require(value not in used, "identity collision")
    return value

def instant(value):
    require(isinstance(value, str), "timestamp required")
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(t.tzinfo is not None, "timezone required")
    return t

def now():
    return datetime.now(timezone.utc).isoformat()

def branch_name(name):
    require(isinstance(name, str) and name and name != "@" and not name.startswith("-"), "invalid branch")
    require(not any(c in name for c in "~^:?*[\\") and not any(ord(c) < 33 or ord(c) == 127 for c in name), "invalid ref characters")
    require(".." not in name and "@{" not in name and not name.endswith(".") and all(p and not p.startswith(".") and not p.endswith(".lock") for p in name.split("/")), "invalid ref components")
    return name

def json_text(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, indent=2) + "\n"


# Bounded Draft 2020-12 keyword subset used by these shipped contracts only.
SCHEMA_NAMES = ("repository", "policy", "branch-record", "observation", "event",
                "workspace-membership", "work-scope", "report", "operation")
SCHEMA_PATHS = frozenset("schemas/v1/" + name + ".schema.json" for name in SCHEMA_NAMES)
SCHEMA_ROOT = Path(__file__).resolve().parents[1]

def strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def bad_constant(value):
        raise ValueError("nonfinite JSON number")
    return json.loads(text, object_pairs_hook=pairs, parse_constant=bad_constant, parse_float=bad_constant)

def check_schema(value, rule, label="$"):
    supported = {"$schema", "title", "description", "type", "properties", "required",
                 "additionalProperties", "pattern", "enum", "const", "minLength",
                 "minimum", "items", "uniqueItems", "anyOf", "format", "not"}
    require(isinstance(rule, dict) and set(rule) <= supported, "unsupported schema keyword")
    def matches(candidate, subrule):
        try:
            check_schema(candidate, subrule, label)
            return True
        except ValueError:
            return False
    if "not" in rule:
        require(not matches(value, rule["not"]), label + ": prohibited")
    if "anyOf" in rule:
        require(any(matches(value, r) for r in rule["anyOf"]), label + ": no matching schema")
    if "const" in rule:
        require(type(value) is type(rule["const"]) and value == rule["const"], label + ": wrong constant")
    if "enum" in rule:
        require(any(type(value) is type(v) and value == v for v in rule["enum"]), label + ": invalid enum")
    types = {"object": dict, "array": list, "string": str, "integer": int,
             "boolean": bool, "null": type(None)}
    if "type" in rule:
        require(rule["type"] in types and type(value) is types[rule["type"]], label + ": invalid type")
    if isinstance(value, dict):
        props = rule.get("properties", {})
        require(set(rule.get("required", ())) <= set(value), label + ": missing field")
        for key, item in value.items():
            require(isinstance(key, str), label + ": nonstring key")
            if key in props:
                check_schema(item, props[key], label + "." + key)
            else:
                extra = rule.get("additionalProperties", True)
                require(extra is not False, label + ": unknown field")
                if isinstance(extra, dict):
                    check_schema(item, extra, label + "." + key)
    if isinstance(value, list):
        if "items" in rule:
            for item in value:
                check_schema(item, rule["items"], label)
        if rule.get("uniqueItems"):
            require(len({json_text(item) for item in value}) == len(value), label + ": duplicate item")
    if isinstance(value, str):
        require(len(value) >= rule.get("minLength", 0), label + ": empty string")
        if "pattern" in rule:
            require(re.fullmatch(rule["pattern"], value) is not None, label + ": pattern mismatch")
        if "format" in rule:
            require(rule["format"] == "date-time", "unsupported format")
            require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})", value) is not None, label + ": invalid date-time")
            instant(value)
    if type(value) is int and "minimum" in rule:
        require(value >= rule["minimum"], label + ": below minimum")

def schema_name(path):
    if path in ("manifest.json", "repository/repository.json"):
        return "repository"
    if path == "config/policy.json":
        return "policy"
    for prefix, name in (("branches/records/", "branch-record"), ("observations/runs/", "observation"),
                         ("history/events/", "event"), ("workspace/memberships/", "workspace-membership"),
                         ("workspace/scopes/", "work-scope"), ("reports/proposals/", "report"),
                         ("operations/requests/", "operation"), ("operations/receipts/", "operation")):
        if path.startswith(prefix) and path.endswith(".json"):
            return name
    raise ValueError("unsupported canonical path")

def schema_documents():
    return {path: (SCHEMA_ROOT / path).read_text(encoding="utf-8") for path in sorted(SCHEMA_PATHS)}

def validate_shapes(state):
    schemas = {name: strict_json((SCHEMA_ROOT / ("schemas/v1/" + name + ".schema.json")).read_text(encoding="utf-8"))
               for name in SCHEMA_NAMES}
    for path, value in state.items():
        require(isinstance(path, str), "invalid canonical path")
        name = schema_name(path)
        require(name not in ("report", "operation"), "record workflow is not enabled")
        check_schema(value, schemas[name], path)

def initial_state(provider_id, repository, default_branch, source_revision, recorded_at):
    require(isinstance(provider_id, int) and not isinstance(provider_id, bool) and provider_id > 0, "positive provider repository ID required")
    require(isinstance(repository, str) and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository), "owner/repository required")
    branch_name(default_branch)
    require(default_branch.casefold() != "a.r.c.h", "canonical branch conflicts with default")
    require(sha(source_revision), "source revision required")
    instant(recorded_at)
    rid = allocate("repo", {})
    wid = allocate("ws", {})
    manifest = {"schema_version": 1, "id": rid, "provider": "github", "provider_id": provider_id,
                "repository": repository, "default_branch": default_branch, "canonical_branch": "A.R.C.H",
                "source_revision": source_revision, "installed_at": recorded_at, "workspace_id": wid}
    state = {"manifest.json": manifest, "repository/repository.json": deepcopy(manifest),
             "config/policy.json": {"schema_version": 1, "observation_mode": "manual", "branch_deletion": False,
                                    "provider_writes": False, "automatic_membership": False}}
    return state

def entries(state, prefix):
    return sorted((p, v) for p, v in state.items() if p.startswith(prefix) and p.endswith(".json"))

def validate(state):
    require(isinstance(state, dict), "state must be a record mapping")
    validate_shapes(state)
    m = state.get("manifest.json", {})
    require(isinstance(m, dict) and m.get("schema_version") == 1 and ident(m.get("id"), "repo")
            and ident(m.get("workspace_id"), "ws") and m.get("provider") == "github"
            and isinstance(m.get("provider_id"), int) and not isinstance(m.get("provider_id"), bool)
            and m["provider_id"] > 0 and isinstance(m.get("repository"), str)
            and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", m["repository"])
            and m.get("canonical_branch") == "A.R.C.H" and sha(m.get("source_revision")), "invalid manifest")
    require(state.get("repository/repository.json") == m, "repository identity mismatch")
    require(branch_name(m.get("default_branch")).casefold() != "a.r.c.h", "canonical default conflict")
    instant(m.get("installed_at"))
    require(state.get("config/policy.json") == {"schema_version": 1, "observation_mode": "manual",
            "branch_deletion": False, "provider_writes": False, "automatic_membership": False}, "unsupported policy")
    known_prefixes = {"branches/records/": "br", "observations/runs/": "obs",
                      "history/events/": "evt", "workspace/memberships/": "mem", "workspace/scopes/": "scope"}
    seen = set()
    live_names = set()
    for path, record in state.items():
        if path in ("manifest.json", "repository/repository.json", "config/policy.json"):
            continue
        prefix = next((p for p in known_prefixes if path.startswith(p)), None)
        require(prefix is not None and isinstance(record, dict), "unsupported canonical record: " + path)
        rid = record.get("id")
        require(ident(rid, known_prefixes[prefix]) and path == prefix + rid + ".json" and rid not in seen
                and record.get("schema_version") == 1 and record.get("repository_id") == m["id"], "invalid record identity")
        seen.add(rid)
        if prefix == "branches/records/":
            name = branch_name(record.get("name"))
            require(sha(record.get("tip")) and record.get("presence") in ("present", "absent"), "invalid branch observation")
            require(record.get("identity_state") in ("observed", "unresolved"), "invalid continuity")
            require(record.get("system_branch") is (name == "A.R.C.H"), "canonical branch identification mismatch")
            require(isinstance(record.get("previous_names"), list) and all(isinstance(n, str) for n in record["previous_names"]), "invalid previous names")
            require(isinstance(record.get("possible_predecessors"), list) and all(ident(i, "br") for i in record["possible_predecessors"]), "invalid candidates")
            require(ident(record.get("last_observation"), "obs"), "observation reference required")
            instant(record.get("first_seen")); instant(record.get("last_seen"))
            for field in ("purpose", "disposition", "historical_role", "activity", "completion", "integration", "restrictions"):
                require(isinstance(record.get(field), str) and bool(record[field]), "missing classification")
            if record["presence"] == "present":
                require(name not in live_names, "duplicate present branch")
                live_names.add(name)
        elif prefix == "observations/runs/":
            require(record.get("coverage") in ("complete", "partial") and isinstance(record.get("refs"), dict)
                    and isinstance(record.get("pages"), int) and not isinstance(record.get("pages"), bool)
                    and record["pages"] >= 0 and isinstance(record.get("limitations"), list)
                    and all(isinstance(x, str) for x in record["limitations"])
                    and record.get("source") == "github:branches" and sha(record.get("expected_head")), "invalid observation")
            require(record["coverage"] != "complete" or (record["pages"] > 0 and not record["limitations"]), "false complete coverage")
            require(record["coverage"] != "complete" or ("A.R.C.H" in record["refs"] and m["default_branch"] in record["refs"]), "complete inventory lacks canonical or default ref")
            require(record["coverage"] != "partial" or bool(record["limitations"]), "partial inventory lacks limitation")
            require(record["pages"] > 0 or not record["refs"], "refs without completed pages")
            require("A.R.C.H" not in record["refs"] or record["refs"]["A.R.C.H"] == record["expected_head"], "canonical head disagrees with observation")
            for name, tip in record["refs"].items():
                branch_name(name); require(sha(tip), "invalid observed tip")
            instant(record.get("recorded_at"))
        elif prefix == "history/events/":
            require(ident(record.get("branch_id"), "br") and ident(record.get("observation_id"), "obs")
                    and record.get("kind") in ("discovered", "tip_changed", "absent"), "invalid event")
            instant(record.get("recorded_at"))
        elif prefix == "workspace/memberships/":
            require(record.get("workspace_id") == m["workspace_id"] and ident(record.get("branch_id"), "br")
                    and record.get("state") in ("Participating", "Not Participating", "Unresolved")
                    and record.get("decision_status") == "accepted"
                    and isinstance(record.get("authorization"), str) and bool(record["authorization"].strip())
                    and isinstance(record.get("scope_ids"), list) and all(ident(i, "scope") for i in record["scope_ids"]), "invalid membership")
            instant(record.get("recorded_at"))
        elif prefix == "workspace/scopes/":
            require(ident(record.get("branch_id"), "br") and sha(record.get("base")) and sha(record.get("head"))
                    and record.get("release_condition") in ("Unreleased", "Released", "Mixed", "Unknown")
                    and isinstance(record.get("description"), str) and bool(record["description"].strip()), "invalid scope")
    records = {r["id"]: r for _, r in entries(state, "branches/records/")}
    obs = {r["id"]: r for _, r in entries(state, "observations/runs/")}
    scopes = {r["id"]: r for _, r in entries(state, "workspace/scopes/")}
    for r in records.values():
        require(r["last_observation"] in obs and all(i in records and i != r["id"] for i in r["possible_predecessors"]), "dangling branch evidence")
        evidence = obs[r["last_observation"]]
        if r["presence"] == "present":
            require(evidence["refs"].get(r["name"]) == r["tip"] and evidence["recorded_at"] == r["last_seen"], "branch facts contradict receipt")
        else:
            require(evidence["coverage"] == "complete" and r["name"] not in evidence["refs"], "absence lacks complete receipt")
    for _, r in entries(state, "history/events/"):
        require(r["branch_id"] in records and r["observation_id"] in obs, "dangling event")
    for r in scopes.values():
        require(r["branch_id"] in records, "dangling scope")
    for _, r in entries(state, "workspace/memberships/"):
        require(r["branch_id"] in records and all(i in scopes and scopes[i]["branch_id"] == r["branch_id"] for i in r["scope_ids"]), "dangling membership")
        if r["state"] == "Participating":
            require(bool(r["scope_ids"]), "participation requires work scope")
    validate_history(state, records, obs)
    return True


def validate_history(state, records, observations):
    """Replay observation-only history, not accepted lifecycle or rename events."""
    installed = instant(state["manifest.json"]["installed_at"])
    ordered = sorted(observations.values(), key=lambda o: instant(o["recorded_at"]))
    seen_times = set()
    by_obs = {}
    for _, event in entries(state, "history/events/"):
        by_obs.setdefault(event["observation_id"], []).append(event)
    replay = {}
    for observation in ordered:
        when = instant(observation["recorded_at"])
        require(when >= installed and when not in seen_times, "invalid observation chronology")
        seen_times.add(when)
        pending = {}
        for event in by_obs.get(observation["id"], []):
            bid = event["branch_id"]
            require(bid not in pending and event["recorded_at"] == observation["recorded_at"], "ambiguous event receipt")
            pending[bid] = event
        prior = {bid: dict(r) for bid, r in replay.items()}
        live = {r["name"]: bid for bid, r in prior.items() if r["presence"] == "present"}
        refs = observation["refs"]
        stamp = observation["recorded_at"]
        for name, tip in refs.items():
            bid = live.get(name)
            after = {"name": name, "tip": tip, "presence": "present"}
            if bid is None:
                matches = [(i, e) for i, e in pending.items() if e["kind"] == "discovered" and e["after"] == after]
                require(len(matches) == 1, "missing or duplicate discovery event")
                bid, event = matches[0]
                require(bid not in replay and event["before"] is None, "discovery reuses identity")
                del pending[bid]
                candidates = sorted(i for i, r in prior.items() if ((r["name"] == name or r["tip"] == tip) and r["name"] not in refs) or (r["name"] == name and r["presence"] == "absent"))
                replay[bid] = {**after, "first_seen": stamp, "last_seen": stamp, "last_observation": observation["id"],
                               "possible_predecessors": candidates, "identity_state": "unresolved" if candidates else "observed"}
            else:
                previous = replay[bid]
                before = {k: previous[k] for k in ("name", "tip", "presence")}
                if previous["tip"] != tip:
                    event = pending.pop(bid, None)
                    require(event is not None and event["kind"] == "tip_changed" and event["before"] == before and event["after"] == after, "invalid tip transition")
                previous.update(after, last_seen=stamp, last_observation=observation["id"])
        if observation["coverage"] == "complete":
            for name, bid in live.items():
                if name in refs:
                    continue
                previous = replay[bid]
                before = {k: previous[k] for k in ("name", "tip", "presence")}
                after = {**before, "presence": "absent"}
                event = pending.pop(bid, None)
                require(event is not None and event["kind"] == "absent" and event["before"] == before and event["after"] == after, "invalid absence transition")
                previous.update(after, last_observation=observation["id"])
        require(not pending, "unexpected observation events")
    require(set(replay) == set(records), "missing branch history or record")
    for bid, expected in replay.items():
        require(all(records[bid][k] == v for k, v in expected.items()), "canonical branch contradicts replay")
        require(not records[bid]["previous_names"], "rename history unsupported in this checkpoint")

def collect_pages(fetch_page, max_pages=100):
    """Read-only adapter boundary. Callback returns (list of GitHub branch objects, has_next).
    Caller must verify repository ID and supply authenticated GET requests for that repository.
    Failures are partial; no host writes are exposed.
    """
    require(type(max_pages) is int and 0 < max_pages <= 10000, "invalid page limit")
    refs, pages, limitations = {}, 0, []
    for n in range(1, max_pages + 1):
        try:
            items, more = fetch_page(n)
            require(isinstance(items, list) and isinstance(more, bool), "malformed page")
            batch = {}
            for item in items:
                name = branch_name(item["name"])
                tip = item["commit"]["sha"]
                require(sha(tip) and name not in refs and name not in batch, "duplicate or malformed ref")
                batch[name] = tip
            require(not more or bool(batch), "empty nonterminal page")
            refs.update(batch); pages += 1
            if not more:
                return {"refs": refs, "pages": pages, "coverage": "complete", "limitations": []}
        except Exception:
            limitations.append("page unavailable or invalid: " + str(n))
            break
    if not limitations:
        limitations.append("page bound reached")
    return {"refs": refs, "pages": pages, "coverage": "partial", "limitations": limitations}

def prepare_observation(state, snapshot, provider_id, expected_head, recorded_at):
    """Return a complete candidate mapping; input and host are unchanged."""
    validate(state)
    require(sha(expected_head), "expected canonical head required")
    require(type(provider_id) is int and provider_id == state["manifest.json"]["provider_id"], "wrong repository")
    require(instant(recorded_at) >= instant(state["manifest.json"]["installed_at"]), "observation predates installation")
    for _, previous in entries(state, "observations/runs/"):
        require(instant(recorded_at) > instant(previous["recorded_at"]), "observation must advance time")
    require(type(snapshot) is dict and set(snapshot) == {"refs", "pages", "coverage", "limitations"}, "malformed observation snapshot")
    result = deepcopy(state)
    rid = result["manifest.json"]["id"]
    oid = allocate("obs", result)
    obs = {"schema_version": 1, "id": oid, "repository_id": rid, "source": "github:branches",
           "recorded_at": recorded_at, "expected_head": expected_head,
           **{key: deepcopy(snapshot[key]) for key in ("refs", "pages", "coverage", "limitations")}}
    check_schema(obs, strict_json((SCHEMA_ROOT / "schemas/v1/observation.schema.json").read_text(encoding="utf-8")))
    result["observations/runs/" + oid + ".json"] = obs
    prior = entries(result, "branches/records/")
    by_name = {r["name"]: (p, r) for p, r in prior if r["presence"] == "present"}
    def event(kind, record, before):
        eid = allocate("evt", result)
        result["history/events/" + eid + ".json"] = {"schema_version": 1, "id": eid, "repository_id": rid,
            "branch_id": record["id"], "observation_id": oid, "kind": kind, "recorded_at": recorded_at,
            "before": before, "after": {"name": record["name"], "tip": record["tip"], "presence": record["presence"]}}
    for name, tip in sorted(obs["refs"].items()):
        branch_name(name); require(sha(tip), "invalid observed tip")
        if name in by_name:
            path, record = by_name[name]
            before = {"name": name, "tip": record["tip"], "presence": record["presence"]}
            record["tip"], record["last_seen"], record["last_observation"] = tip, recorded_at, oid
            if before["tip"] != tip:
                event("tip_changed", record, before)
        else:
            bid = allocate("br", result)
            candidates = [r["id"] for _, r in prior if (r["name"] == name or r["tip"] == tip) and r["name"] not in obs["refs"]]
            # Reused names are never silently reattached, even if the tip is unchanged.
            candidates += [r["id"] for _, r in prior if r["name"] == name and r["presence"] == "absent"]
            record = {"schema_version": 1, "id": bid, "repository_id": rid, "name": name, "tip": tip,
                      "presence": "present", "system_branch": name == "A.R.C.H", "identity_state": "unresolved" if candidates else "observed",
                      "possible_predecessors": sorted(set(candidates)), "previous_names": [],
                      "first_seen": recorded_at, "last_seen": recorded_at, "last_observation": oid,
                      **{f: "Unknown" for f in ("purpose", "disposition", "historical_role", "activity",
                                                  "completion", "integration", "restrictions")}}
            result["branches/records/" + bid + ".json"] = record
            event("discovered", record, None)
    if obs["coverage"] == "complete":
        for name, (_, record) in by_name.items():
            if name not in obs["refs"]:
                before = {"name": name, "tip": record["tip"], "presence": "present"}
                record["presence"], record["last_observation"] = "absent", oid
                event("absent", record, before)
    validate(result)
    return result

def markdown_literal(s):
    # Encode untrusted text as HTML entities, not markup or a link.
    return "".join(c if c.isalnum() or c == " " else "&#" + str(ord(c)) + ";" for c in str(s))


# Repository Branch Library: derived, read-only projections over validated records.
LIBRARY_DIMENSIONS = ("purpose", "disposition", "historical_role", "activity",
                      "completion", "integration", "restrictions", "identity_state",
                      "presence", "current_presence", "freshness", "system_branch",
                      "default_branch", "attention")

def library_digest(state):
    return hashlib.sha256(json_text(state).encode("utf-8")).hexdigest()

def _library_projection(state, source_head, generated_at, stale_after_seconds):
    require(sha(source_head), "source head required")
    at = instant(generated_at)
    require(type(stale_after_seconds) is int and stale_after_seconds > 0, "positive freshness threshold required")
    manifest = state["manifest.json"]
    observations = {r["id"]: r for _, r in entries(state, "observations/runs/")}
    latest = max(observations.values(), key=lambda r: instant(r["recorded_at"]), default=None)
    require(latest is None or at >= instant(latest["recorded_at"]), "view predates observation")
    require(at >= instant(manifest["installed_at"]), "view predates installation")
    by_branch = {}
    for path, event in entries(state, "history/events/"):
        by_branch.setdefault(event["branch_id"], []).append((path, event))
    rows = []
    for path, record in entries(state, "branches/records/"):
        row = deepcopy(record)
        receipt = observations[record["last_observation"]]
        observed_at = instant(receipt["recorded_at"])
        history = sorted(by_branch.get(record["id"], []),
                         key=lambda p: (instant(p[1]["recorded_at"]), p[1]["id"]))
        # A partial scan never confirms an omitted ref is still present or absent.
        current = record["presence"] if latest and receipt["id"] == latest["id"] else "unresolved"
        # A complete later inventory confirms an already absent lineage remains
        # absent unless its name has been reused; do not conflate that new lineage.
        if latest and latest["coverage"] == "complete" and record["presence"] == "absent":
            current = "absent"
        fresh = "stale" if (at - observed_at).total_seconds() >= stale_after_seconds else "fresh"
        attention = []
        if fresh == "stale":
            attention.append("stale_observation")
        if current == "unresolved":
            attention.append("presence_unresolved")
        if record["identity_state"] == "unresolved":
            attention.append("identity_unresolved")
        if record["activity"] == "Blocked":
            attention.append("recorded_blocked")
        if record["completion"] == "Incomplete":
            attention.append("recorded_incomplete")
        row.update({
            "record_path": path,
            "current_presence": current,
            "freshness": fresh,
            "default_branch": record["name"] == manifest["default_branch"] and current == "present",
            "bound_default_name": record["name"] == manifest["default_branch"],
            "attention": attention,
            "observation_path": "observations/runs/" + receipt["id"] + ".json",
            "observation_source": receipt["source"],
            "observation_recorded_at": receipt["recorded_at"],
            "observation_coverage": receipt["coverage"],
            "observation_limitations": deepcopy(receipt["limitations"]),
            "history": [{"path": p, "id": e["id"], "kind": e["kind"], "recorded_at": e["recorded_at"],
                         "before": deepcopy(e["before"]), "after": deepcopy(e["after"]),
                         "observation_path": "observations/runs/" + e["observation_id"] + ".json"}
                        for p, e in history],
            "source_reference": {"repository": manifest["repository"], "commit": record["tip"],
                                 "reachability": "unverified"},
            "classification_provenance": "recorded_not_authenticated",
            "relationship_status": "not_evaluated",
            "context_status": "not_recorded"
        })
        rows.append(row)
    rows.sort(key=lambda row: (row["name"].casefold(), row["name"], row["id"]))
    coverage = latest["coverage"] if latest else "unavailable"
    freshness = ("unavailable" if latest is None else
                 "stale" if (at - instant(latest["recorded_at"])).total_seconds() >= stale_after_seconds else "fresh")
    return {"view_version": 1, "repository": manifest["repository"], "repository_id": manifest["id"],
            "source_head": source_head, "generated_at": generated_at, "canonical_digest": library_digest(state),
            "coverage": coverage, "freshness": freshness, "stale_after_seconds": stale_after_seconds,
            "observation_id": latest["id"] if latest else None,
            "last_observed_at": latest["recorded_at"] if latest else None,
            "observation_source": latest["source"] if latest else None,
            "observation_path": "observations/runs/" + latest["id"] + ".json" if latest else None,
            "limitations": deepcopy(latest["limitations"]) if latest else ["no observation recorded"],
            "counts": {"total": len(rows),
                       **{key: sum(r["current_presence"] == key for r in rows)
                          for key in ("present", "absent", "unresolved")}},
            "branches": rows}

def repository_library(state, source_head, generated_at, stale_after_seconds=604800):
    """Read-only inventory at explicit evaluation time; seven-day default is advisory."""
    validate(state)
    return _library_projection(state, source_head, generated_at, stale_after_seconds)

def search_library(state, source_head, generated_at, *, query="", filters=None,
                   offset=0, limit=100, stale_after_seconds=604800):
    """Search canonical records, not a user-edited or stale index. AND filters."""
    require(isinstance(query, str), "query must be text")
    require(type(offset) is int and offset >= 0 and type(limit) is int and 1 <= limit <= 1000,
            "invalid result window")
    filters = {} if filters is None else filters
    require(type(filters) is dict and set(filters) <= set(LIBRARY_DIMENSIONS), "unsupported filter")
    for key, value in filters.items():
        require(type(value) is (bool if key in ("system_branch", "default_branch") else str), "invalid filter value")
    index = repository_library(state, source_head, generated_at, stale_after_seconds)
    terms = query.casefold().split()
    matches = []
    for row in index["branches"]:
        if any((value not in row[key] if key == "attention" else row[key] != value) for key, value in filters.items()):
            continue
        # Only recorded fields; never open historical source or infer relationships.
        values = [row[key] for key in ("id", "name", "tip", "purpose", "disposition", "historical_role",
                                      "activity", "completion", "integration", "restrictions", "identity_state",
                                      "presence", "current_presence", "freshness")]
        values += row["previous_names"] + row["possible_predecessors"] + row["attention"]
        for event in row["history"]:
            values.extend((event["id"], event["kind"], event["recorded_at"]))
            for transition in (event["before"], event["after"]):
                if transition:
                    values.extend(transition.values())
        haystack = "\n".join(values).casefold()
        if all(term in haystack for term in terms):
            matches.append(row)
    return {**{k: v for k, v in index.items() if k != "branches"},
            "match_count": len(matches), "offset": offset, "limit": limit,
            "next_offset": offset + limit if offset + limit < len(matches) else None,
            "branches": matches[offset:offset + limit]}

def inspect_library_record(state, source_head, generated_at, branch_id, stale_after_seconds=604800):
    require(ident(branch_id, "br"), "stable branch ID required")
    index = repository_library(state, source_head, generated_at, stale_after_seconds)
    for row in index["branches"]:
        if row["id"] == branch_id:
            return row
    raise ValueError("branch identity not found")

def verify_library_view(state, source_head, generated_at, stored, stale_after_seconds=604800):
    """Compare full derived content; never trust digest or metadata alone."""
    expected = repository_library(state, source_head, generated_at, stale_after_seconds)
    try:
        return type(stored) is dict and json_text(stored) == json_text(expected)
    except (TypeError, ValueError):
        return False


def check_library_views(state, source_head, as_of, stored_index, stored_markdown,
                        stale_after_seconds=604800):
    """Verify both projections and separately assess observation age at as_of.

    source_head identifies the independently pinned generation input, not the
    containing output commit. The caller verifies that relationship separately.
    """
    current = repository_library(state, source_head, as_of, stale_after_seconds)
    result = {"integrity": "invalid", "coverage": current["coverage"],
              "freshness": current["freshness"], "regeneration_required": True}
    if stored_index is None or stored_markdown is None:
        result["integrity"] = "missing"
        return result
    if type(stored_index) is not dict or type(stored_markdown) is not str:
        return result
    try:
        stored_time = stored_index.get("generated_at")
        if instant(stored_time) > instant(as_of):
            return result
        if stored_index.get("source_head") != source_head or stored_index.get("canonical_digest") != current["canonical_digest"]:
            result["integrity"] = "outdated"
            return result
        expected = repository_library(state, source_head, stored_time, stale_after_seconds)
        if json_text(stored_index) != json_text(expected) or stored_markdown != render_repository_library(expected):
            return result
    except (TypeError, ValueError, OverflowError):
        return result
    result["integrity"] = "valid"
    # Refresh only if the time-sensitive labels have changed, not just because
    # the evaluation timestamp differs. Regeneration never refreshes evidence.
    by_id = {row["id"]: row for row in expected["branches"]}
    result["regeneration_required"] = (expected["freshness"] != current["freshness"] or
        any(row["freshness"] != by_id[row["id"]]["freshness"] for row in current["branches"]))
    return result

def render_repository_library(index):
    lines = ["# Repository Branch Library", "",
             "Derived navigation only. Canonical records remain authoritative.", "",
             "Repository: " + markdown_literal(index["repository"]),
             "", "Source head: " + index["source_head"],
             "", "Generated: " + markdown_literal(index["generated_at"]),
             "", "Coverage: " + index["coverage"] + " | Freshness: " + index["freshness"],
             "", "Observation source: " + markdown_literal(index["observation_source"] or "unavailable"),
             "", "Last observed: " + markdown_literal(index["last_observed_at"] or "unavailable"),
             "", "[Workspace Branch Coordination](WORKSPACE.md) · [Machine-readable index](branch-index.json)", "",
             "Recorded SHAs are references, not backups. Source reachability, dependencies and classification authority are not verified by this view.",
             "", "Known identities: " + str(index["counts"]["total"]) + " | Present: " + str(index["counts"]["present"]) +
             " | Absent: " + str(index["counts"]["absent"]) + " | Unresolved: " + str(index["counts"]["unresolved"]), ""]
    if index["observation_path"]:
        lines += ["[Latest observation receipt](../" + index["observation_path"] + ")", ""]
    for limitation in index["limitations"]:
        lines.append("- Coverage limitation: " + markdown_literal(limitation))
    lines += ["", "## Inventory", "",
              "Search the JSON index or use the read-only library helper to filter independent dimensions. Attention labels are advisory.", "",
              "| Branch / canonical record | Presence / freshness | Purpose / disposition / historical role | Activity / completion / integration / restrictions | Evidence / history |",
              "| --- | --- | --- | --- | --- |"]
    for row in index["branches"]:
        label = "[" + markdown_literal(row["name"]) + "](../" + row["record_path"] + ")"
        if row["system_branch"]:
            label += " (canonical system branch)"
        if row["default_branch"]:
            label += " (default branch)"
        elif row["bound_default_name"]:
            label += " (bound default name; presence not confirmed)"
        status = row["current_presence"] + " / " + row["freshness"] + " / identity " + row["identity_state"]
        if row["attention"]:
            status += " / " + ", ".join(row["attention"])
        lifecycle = " / ".join(markdown_literal(row[key]) for key in ("purpose", "disposition", "historical_role"))
        condition = " / ".join(markdown_literal(row[key]) for key in ("activity", "completion", "integration", "restrictions"))
        evidence = "[Observation](../" + row["observation_path"] + ") · tip " + row["tip"]
        if row["history"]:
            evidence += " · [" + row["history"][-1]["kind"] + "](../" + row["history"][-1]["path"] + ") · " + str(len(row["history"])) + " event(s)"
        if row["previous_names"]:
            evidence += " · prior names: " + ", ".join(markdown_literal(n) for n in row["previous_names"])
        lines.append("| " + " | ".join((label, status, lifecycle, condition, evidence)) + " |")
    lines += ["", "Each row links to the latest branch receipt and most recent event; the machine-readable index lists every recorded event and its evidence. Recorded classifications are not authenticated decisions.", ""]
    return "\n".join(lines).rstrip() + "\n"

def generate_views(state, source_head, generated_at):
    validate(state); require(sha(source_head), "source head required"); instant(generated_at)
    branches = [deepcopy(r) for _, r in entries(state, "branches/records/")]
    observations = [r for _, r in entries(state, "observations/runs/")]
    latest = max(observations, key=lambda r: instant(r["recorded_at"]), default=None)
    require(latest is None or instant(generated_at) >= instant(latest["recorded_at"]), "view predates observation")
    members = {}
    for _, r in entries(state, "workspace/memberships/"):
        prev = members.get(r["branch_id"])
        require(prev is None or instant(prev["recorded_at"]) != instant(r["recorded_at"]), "ambiguous membership decisions")
        if prev is None or instant(prev["recorded_at"]) < instant(r["recorded_at"]):
            members[r["branch_id"]] = r
    participants = [deepcopy(r) for r in members.values() if r["state"] == "Participating"]
    participants.sort(key=lambda r: r["branch_id"])
    unresolved = sorted(r["id"] for r in branches if r["id"] not in members or members[r["id"]]["state"] == "Unresolved")
    meta = {"source_head": source_head, "generated_at": generated_at, "coverage": latest["coverage"] if latest else "unavailable",
            "observation_id": latest["id"] if latest else None, "last_observed_at": latest["recorded_at"] if latest else None}
    header = "Derived view. Source head: " + source_head + "\n\nCoverage: " + meta["coverage"] + ".\n\n"
    library = _library_projection(state, source_head, generated_at, 604800)
    ws = ["# Workspace Branch Coordination\n\n" + header, "Confirmed participating memberships: " + str(len(participants)) + ".", "Unresolved branch identities: " + str(len(unresolved)) + "."]
    for r in participants:
        ws.append("- [" + r["branch_id"] + "](../branches/records/" + r["branch_id"] + ".json)")
    return {"views/branch-index.json": json_text(library),
            "views/workspace-index.json": json_text({**meta, "participating": participants, "unresolved": unresolved}),
            "views/REPOSITORY-OVERVIEW.md": render_repository_library(library),
            "views/WORKSPACE.md": "\n".join(ws) + "\n"}

def prepare_files(state, source_head, generated_at):
    """Serialize an atomic candidate; never write or delete any files or refs."""
    views = generate_views(state, source_head, generated_at)
    return {**{p: json_text(v) for p, v in state.items()}, **views}

# Exact consumer tree allowlist; development records and workflows never ship.
PACKAGE_PATHS = frozenset(("README.md", "AGENTS.md", "LICENSE", "tools/README.md", "tools/arch_core.py", "tools/arch_storage.py")) | SCHEMA_PATHS
LICENSE_BLOB = "90abd0e6c64a135f42451762337a397bf27f4862"

def git_blob_sha(text):
    data = text.encode("utf-8")
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def prepare_installation(provider_id, repository, default_branch, default_head,
                         source_revision, snapshot, package_files, source_blobs, recorded_at):
    """Stage a fresh consumer tree without creating a ref or claiming installation.

    Source content and source_blobs must be obtained from the independently pinned
    distribution commit by the authorized caller. A source digest alone is not
    proof of authority or source provenance. The consumer default head is only
    the bootstrap parent; no A.R.C.H head exists until publication.
    """
    require(sha(default_head), "expected consumer default head required")
    require(isinstance(snapshot, dict) and snapshot.get("coverage") == "complete"
            and isinstance(snapshot.get("pages"), int) and not isinstance(snapshot["pages"], bool)
            and snapshot["pages"] > 0 and snapshot.get("limitations") == []
            and isinstance(snapshot.get("refs"), dict), "complete inventory required")
    for name, tip in snapshot["refs"].items():
        branch_name(name); require(sha(tip), "malformed ref")
        folded = name.casefold()
        require(folded != "a.r.c.h" and not folded.startswith("a.r.c.h/"), "canonical branch collision")
    require(snapshot["refs"].get(default_branch) == default_head, "default head drift")
    require(isinstance(package_files, dict) and isinstance(source_blobs, dict)
            and set(package_files) == PACKAGE_PATHS and set(source_blobs) == PACKAGE_PATHS,
            "unexpected or missing distribution files")
    for path, content in package_files.items():
        require(isinstance(content, str) and sha(source_blobs[path])
                and git_blob_sha(content) == source_blobs[path], "distribution digest mismatch")
    require(source_blobs["LICENSE"] == LICENSE_BLOB, "unexpected license")
    require(all(package_files[p] == content for p, content in schema_documents().items()), "schema package mismatch")
    state = initial_state(provider_id, repository, default_branch, source_revision, recorded_at)
    # Bootstrap does not invent the not-yet-created system ref or an observation
    # receipt tied to a nonexistent A.R.C.H head. Observe after verified readback.
    return {"expected_parent": default_head, "target_branch": "A.R.C.H",
            "files": {**package_files, **prepare_files(state, default_head, recorded_at)}}
