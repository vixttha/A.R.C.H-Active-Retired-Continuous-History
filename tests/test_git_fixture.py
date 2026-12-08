"""Ordinary synthetic Git isolation regression; no remote or real adopter."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("arch_core", ROOT / "distribution/tools/arch_core.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)

class GitFixtureTests(unittest.TestCase):
    def test_bootstrap_refresh_and_stale_write(self):
        package = {name: (ROOT / ("LICENSE" if name == "LICENSE" else "distribution/" + name)).read_text(encoding="utf-8") for name in core.PACKAGE_PATHS}
        digests = {name: core.git_blob_sha(text) for name, text in package.items()}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            host = root / "host"
            host.mkdir()
            def git(*args, data=None, env=None, check=True):
                result = subprocess.run(["git", *args], cwd=host, input=data, text=True,
                    capture_output=True, env=env, check=check)
                return result.stdout.strip() if check else result
            git("init", "--initial-branch=main")
            git("config", "user.name", "A.R.C.H fixture")
            git("config", "user.email", "fixture@example.invalid")
            (host / "app.txt").write_text("consumer source")
            git("add", "app.txt")
            git("commit", "-m", "consumer baseline")
            main = git("rev-parse", "refs/heads/main")
            git("branch", "work")
            def inventory():
                refs = {}
                for line in git("for-each-ref", "--format=%(refname:strip=2) %(objectname)", "refs/heads").splitlines():
                    name, tip = line.split(" ")
                    refs[name] = tip
                return {"refs": refs, "pages": 1, "coverage": "complete", "limitations": []}
            def make_commit(files, parent, label):
                index = root / (label + ".index")
                env = {**os.environ, "GIT_INDEX_FILE": str(index)}
                for name, content in sorted(files.items()):
                    blob = git("hash-object", "-w", "--stdin", data=content)
                    git("update-index", "--add", "--cacheinfo", "100644", blob, name, env=env)
                tree = git("write-tree", env=env)
                return git("commit-tree", tree, "-p", parent, "-m", label)
            t0 = "2026-12-08T00:00:00+00:00"
            t1 = "2026-12-08T00:01:00+00:00"
            before = inventory()["refs"]
            source = os.environ.get("GITHUB_SHA", "a" * 40)
            staged = core.prepare_installation(42, "fixture/consumer", "main", main, source,
                        inventory(), package, digests, t0)
            first = make_commit(staged["files"], staged["expected_parent"], "bootstrap")
            git("update-ref", "refs/heads/A.R.C.H", first, "0" * 40)
            self.assertEqual(git("rev-parse", "refs/heads/A.R.C.H"), first)
            self.assertEqual(set(git("ls-tree", "-r", "--name-only", first).splitlines()), set(staged["files"]))
            self.assertNotIn("app.txt", staged["files"])
            self.assertEqual(git("show", first + ":LICENSE"), package["LICENSE"].strip())
            # Read back actual committed canonical files rather than reusing staged state.
            state = {p: json.loads(git("show", first + ":" + p)) for p in
                     ("manifest.json", "repository/repository.json", "config/policy.json")}
            refreshed = core.prepare_observation(state, inventory(), 42, first, t1)
            files = {**package, **core.prepare_files(refreshed, first, t1)}
            second = make_commit(files, first, "refresh")
            git("update-ref", "refs/heads/A.R.C.H", second, first)
            self.assertEqual(git("rev-parse", "refs/heads/A.R.C.H"), second)
            after = inventory()["refs"]
            self.assertEqual({n: v for n, v in after.items() if n != "A.R.C.H"}, before)
            lib = json.loads(git("show", second + ":views/branch-index.json"))
            self.assertEqual({r["name"] for r in lib["branches"]}, {"main", "work", "A.R.C.H"})
            self.assertEqual(sum(r["system_branch"] for r in lib["branches"]), 1)
            self.assertEqual(json.loads(git("show", second + ":views/workspace-index.json"))["participating"], [])
            stale = git("update-ref", "refs/heads/A.R.C.H", first, first, check=False)
            self.assertNotEqual(stale.returncode, 0)
            self.assertEqual(git("rev-parse", "refs/heads/A.R.C.H"), second)
            self.assertEqual(git("rev-parse", "HEAD"), main)
            self.assertEqual((host / "app.txt").read_text(), "consumer source")

if __name__ == "__main__":
    unittest.main()
