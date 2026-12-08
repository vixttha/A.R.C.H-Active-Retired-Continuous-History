"""Internal observation, workspace and lifecycle metadata publisher for an explicitly authorized bare Git store.

No network, GitHub write, installation, force-push or lifecycle operation.
An approval reference records a caller claim; it does not authenticate authority.
"""
from pathlib import Path
import os
import subprocess
import tempfile
import arch_core as core

REF = "refs/heads/A.R.C.H"
VIEW_PATHS = frozenset(("views/branch-index.json", "views/workspace-index.json",
                        "views/REPOSITORY-OVERVIEW.md", "views/WORKSPACE.md"))

def load_tree(files):
    core.require(isinstance(files, dict) and all(isinstance(p, str) and isinstance(v, str) for p, v in files.items()), "invalid tree")
    core.require(core.PACKAGE_PATHS <= set(files), "package incomplete")
    core.require(core.git_blob_sha(files["LICENSE"]) == core.LICENSE_BLOB, "license mismatch")
    core.require(all(files[p] == v for p, v in core.schema_documents().items()), "schema mismatch")
    for name in ("arch_core.py", "arch_storage.py"):
        core.require(files["tools/" + name] == Path(__file__).with_name(name).read_text(encoding="utf-8"), "running source differs from installed source")
    state = {}
    for path, content in files.items():
        if path in core.PACKAGE_PATHS or path in VIEW_PATHS:
            continue
        core.schema_name(path)
        state[path] = core.strict_json(content)
    core.validate(state)
    return state

class BareGitStore:
    """Explicit bare SHA-1 repository only. No worktree or remote mutation."""
    def __init__(self, directory):
        self.directory = Path(directory).resolve(strict=True)
        core.require(self.git("rev-parse", "--is-bare-repository").strip() == b"true", "bare repository required")
        core.require(self.git("rev-parse", "--show-object-format").strip() == b"sha1", "SHA-1 repository required")
        core.require(Path(os.fsdecode(self.git("rev-parse", "--absolute-git-dir").strip())).resolve() == self.directory, "repository path mismatch")

    def git(self, *args, data=None, index=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_REPLACE_OBJECTS="1",
                   GIT_AUTHOR_NAME="A.R.C.H", GIT_AUTHOR_EMAIL="arch@example.invalid",
                   GIT_COMMITTER_NAME="A.R.C.H", GIT_COMMITTER_EMAIL="arch@example.invalid")
        if index is not None:
            env["GIT_INDEX_FILE"] = str(index)
        result = subprocess.run(["git", "--git-dir=" + str(self.directory), "-c", "core.hooksPath=" + os.devnull, *args],
                                input=data, capture_output=True, env=env, check=True)
        return result.stdout

    def reject_symbolic_canonical(self):
        try:
            self.git("symbolic-ref", "--quiet", REF)
        except subprocess.CalledProcessError as error:
            core.require(error.returncode == 1, "canonical ref identity unavailable")
            return
        raise ValueError("canonical ref must not be symbolic")

    def head(self):
        self.reject_symbolic_canonical()
        return self.git("show-ref", "--verify", "--hash", REF).decode("ascii").strip()

    def default_ref(self):
        return self.git("symbolic-ref", "HEAD").decode("utf-8").strip()

    def tree(self, commit):
        core.require(core.sha(commit), "invalid commit")
        result = {}
        for item in self.git("ls-tree", "-r", "-z", "--full-tree", commit).split(b"\0"):
            if not item:
                continue
            meta, name = item.split(b"\t", 1)
            mode, kind, blob = meta.decode("ascii").split()
            path = name.decode("utf-8")
            core.require(mode == "100644" and kind == "blob" and core.sha(blob) and path not in result, "unsupported tree entry")
            result[path] = self.git("cat-file", "blob", blob).decode("utf-8")
        return result

    def create(self, files, expected_head):
        core.require(core.sha(expected_head), "expected head required")
        with tempfile.TemporaryDirectory() as directory:
            index = Path(directory) / "index"
            for name, content in sorted(files.items()):
                blob = self.git("hash-object", "-w", "--stdin", data=content.encode("utf-8")).decode("ascii").strip()
                self.git("update-index", "--add", "--cacheinfo", "100644", blob, name, index=index)
            tree = self.git("write-tree", index=index).decode("ascii").strip()
        commit = self.git("commit-tree", tree, "-p", expected_head, "-m", "A.R.C.H observation refresh").decode("ascii").strip()
        core.require(self.git("rev-list", "--parents", "-n", "1", commit).decode("ascii").split() == [commit, expected_head], "unexpected ancestry")
        return commit

    def compare_and_swap(self, expected_head, candidate):
        core.require(core.sha(expected_head) and core.sha(candidate), "invalid revision")
        core.require(self.git("rev-list", "--parents", "-n", "1", candidate).decode("ascii").split() == [candidate, expected_head], "nonlinear candidate rejected")
        # Atomic old-value comparison in Git, not a precheck followed by unconditional write.
        self.reject_symbolic_canonical()
        self.git("update-ref", "--no-deref", REF, candidate, expected_head)

def refresh_observation(store, *, expected_head, provider_id, repository, snapshot,
                        recorded_at, authorization):
    core.require(isinstance(store, BareGitStore), "unsupported store")
    core.require(isinstance(authorization, str) and bool(authorization.strip()), "explicit authorization reference required")
    core.require(core.sha(expected_head) and store.head() == expected_head, "stale canonical head")
    original = store.tree(expected_head)
    state = load_tree(original)
    manifest = state["manifest.json"]
    core.require(store.default_ref() == "refs/heads/" + manifest["default_branch"], "default ref binding mismatch")
    core.require(type(provider_id) is int and provider_id == manifest["provider_id"] and repository == manifest["repository"], "repository identity mismatch")
    updated = core.prepare_observation(state, snapshot, provider_id, expected_head, recorded_at)
    for path, record in state.items():
        if not path.startswith("branches/records/"):
            core.require(updated.get(path) == record, "immutable state changed")
    files = {**{p: original[p] for p in core.PACKAGE_PATHS},
             **core.prepare_files(updated, expected_head, recorded_at)}
    # Retain exact bytes for all unchanged canonical records, including history.
    for path, record in state.items():
        if updated.get(path) == record:
            files[path] = original[path]
    load_tree(files)
    candidate = store.create(files, expected_head)
    core.require(store.tree(candidate) == files, "candidate tree mismatch")
    try:
        store.compare_and_swap(expected_head, candidate)
    except subprocess.CalledProcessError as error:
        raise ValueError("publication rejected; read back and reconcile") from error
    core.require(store.head() == candidate and store.tree(candidate) == files, "publication outcome unresolved")
    return {"status": "verified", "repository": repository, "provider_id": provider_id,
            "previous_head": expected_head, "candidate": candidate, "authorization": authorization}


def publish_workspace_decision(store, **decision):
    """Publish one independently authorized, append-only workspace decision.

    The caller establishes actual authority and evidence authenticity. The Git
    old-value comparison protects the pinned canonical revision, not remote
    branch state or the authenticity of a supplied approval reference.
    """
    core.require(isinstance(store, BareGitStore), "unsupported store")
    expected_head = decision.get("expected_head")
    core.require(core.sha(expected_head) and store.head() == expected_head, "stale canonical head")
    original = store.tree(expected_head)
    state = load_tree(original)
    manifest = state["manifest.json"]
    core.require(store.default_ref() == "refs/heads/" + manifest["default_branch"], "default ref binding mismatch")
    updated = core.prepare_workspace_decision(state, **decision)
    additions = set(updated) - set(state)
    core.require(all(updated.get(p) == record for p, record in state.items()), "workspace decision changed existing canonical records")
    core.require(sum(p.startswith("workspace/memberships/") for p in additions) == 1 and
                 all(p.startswith(("workspace/memberships/", "workspace/scopes/")) for p in additions), "unexpected decision changes")
    files = {**{p: original[p] for p in core.PACKAGE_PATHS},
             **core.prepare_files(updated, expected_head, decision["recorded_at"])}
    for path in state:
        files[path] = original[path]
    load_tree(files)
    candidate = store.create(files, expected_head)
    core.require(store.tree(candidate) == files, "candidate tree mismatch")
    try:
        store.compare_and_swap(expected_head, candidate)
    except subprocess.CalledProcessError as error:
        raise ValueError("publication rejected; read back and reconcile") from error
    core.require(store.head() == candidate and store.tree(candidate) == files, "publication outcome unresolved")
    return {"status": "verified", "previous_head": expected_head, "candidate": candidate,
            "membership_path": next(p for p in additions if p.startswith("workspace/memberships/")),
            "authorization": decision["authorization"]}


def _lifecycle_ref_readback(store, name, tip, tree):
    core.branch_name(name)
    ref = "refs/heads/" + name
    try:
        store.git("symbolic-ref", "--quiet", ref)
    except subprocess.CalledProcessError as error:
        core.require(error.returncode == 1, "target ref identity unavailable")
    else:
        raise ValueError("target ref must not be symbolic")
    core.require(store.git("show-ref", "--verify", "--hash", ref).decode("ascii").strip() == tip,
                 "target tip changed")
    core.require(store.git("rev-parse", tip + "^{tree}").decode("ascii").strip() == tree,
                 "target tree mismatch")

def _publish_lifecycle_transaction(store, expected, candidate, name, tip):
    """Lock/verify the project ref and compare-and-swap only the canonical ref."""
    core.branch_name(name)
    ref = "refs/heads/" + name
    core.require(ref != REF and core.sha(expected) and core.sha(candidate) and core.sha(tip), "invalid transaction target")
    core.require(store.git("rev-list", "--parents", "-n", "1", candidate).decode("ascii").split() == [candidate, expected], "nonlinear candidate rejected")
    store.reject_symbolic_canonical()
    # Ref names cannot contain whitespace or control characters after branch_name.
    commands = ("start\noption no-deref\nverify " + ref + " " + tip +
                "\noption no-deref\nupdate " + REF + " " + candidate + " " + expected +
                "\nprepare\ncommit\n")
    store.git("update-ref", "--stdin", data=commands.encode("utf-8"))

def publish_lifecycle_decision(store, **decision):
    """Record one independently authorized lifecycle decision in an isolated bare Git store.

    No project ref is changed. Readback is required, and a concurrent project
    ref change makes the outcome unresolved rather than authorizing a retry.
    """
    core.require(isinstance(store, BareGitStore), "unsupported store")
    expected = decision.get("expected_head")
    core.require(core.sha(expected) and store.head() == expected, "stale canonical head")
    original = store.tree(expected)
    state = load_tree(original)
    manifest = state["manifest.json"]
    core.require(store.default_ref() == "refs/heads/" + manifest["default_branch"], "default ref binding mismatch")
    bid = decision.get("branch_id")
    core.require(core.ident(bid, "br"), "invalid branch ID")
    path = "branches/records/" + bid + ".json"
    core.require(path in state, "unknown branch")
    record = state[path]
    tip, tree = decision.get("expected_tip"), decision.get("expected_tree")
    core.require(core.sha(tip) and core.sha(tree), "invalid target revisions")
    # System branch metadata changes would move its own tip during publication.
    core.require(not record["system_branch"], "canonical system branch excluded from lifecycle publisher")
    _lifecycle_ref_readback(store, record["name"], tip, tree)
    updated = core.prepare_lifecycle_decision(state, **decision)
    additions = set(updated) - set(state)
    core.require(all(updated.get(p) == v for p,v in state.items() if p != path),
                 "unexpected canonical changes")
    core.require(all(updated[path][k] == v for k,v in record.items() if k not in core.CLASSIFICATION_FIELDS),
                 "observed branch facts changed")
    core.require(sum(p.startswith("history/events/") for p in additions) == 1
                 and sum(p.startswith("workspace/memberships/") for p in additions) == (1 if decision["kind"] == "retirement" else 0)
                 and all(p.startswith(("history/events/", "workspace/memberships/")) for p in additions),
                 "unexpected lifecycle additions")
    files = {**{p: original[p] for p in core.PACKAGE_PATHS},
             **core.prepare_files(updated, expected, decision["recorded_at"])}
    for p, v in state.items():
        if updated[p] == v:
            files[p] = original[p]
    load_tree(files)
    candidate = store.create(files, expected)
    core.require(store.tree(candidate) == files, "candidate tree mismatch")
    _lifecycle_ref_readback(store, record["name"], tip, tree)
    try:
        _publish_lifecycle_transaction(store, expected, candidate, record["name"], tip)
    except subprocess.CalledProcessError as error:
        raise ValueError("publication rejected; read back and reconcile") from error
    core.require(store.head() == candidate and store.tree(candidate) == files, "publication outcome unresolved")
    try:
        _lifecycle_ref_readback(store, record["name"], tip, tree)
    except (ValueError, subprocess.CalledProcessError) as error:
        raise ValueError("publication outcome unresolved: target changed; reconcile without retry") from error
    return {"status": "verified", "previous_head": expected, "candidate": candidate,
            "event_path": next(p for p in additions if p.startswith("history/events/")),
            "preserved_tip": tip, "preserved_tree": tree, "authorization": decision["authorization"]}
