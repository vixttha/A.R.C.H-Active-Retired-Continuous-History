"""Compatibility entry for the pinned historical Library replay.

The full original v0.0.1.2 verifier remains in Git at its exact source commit.
Do not run that old live-ref-dependent scenario against a newer installation.
"""
from verify_workspace_intelligence import main

if __name__ == "__main__":
    import sys
    sys.argv.append("--historical-only")
    main()
