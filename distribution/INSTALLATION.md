# Candidate installation procedure — not a live adoption receipt

This is an agent-driven installation design for the first consumer trial. Do not execute against a repository without explicit target authorization, confirmed rights and a reviewed source revision. The product remains unreleased. A.R.C.H has no provider writer or automatic installer in this checkpoint.

## Stage

1. Pin this development commit and verify its tests and source license. Resolve the exact adopter repository identity, default branch, default head, and accessible ref inventory. A partial or unavailable inventory blocks installation; no case-insensitive canonical ref or prefix collision is allowed.
2. Read the exact source blobs at the approved source revision. Map only these source files to the new branch:
   - distribution/README.md → README.md
   - distribution/AGENTS.md → AGENTS.md
   - LICENSE → LICENSE
   - distribution/tools/README.md → tools/README.md
   - distribution/tools/arch_core.py → tools/arch_core.py
   - distribution/tools/arch_storage.py → tools/arch_storage.py
   - distribution/schemas/v1/*.schema.json → schemas/v1/ (exact allowlist in arch_core.py)
3. Verify the source blob hashes against the pinned commit. Use prepare_installation() with the verified provider ID, default head, complete snapshot, source revision, mapped files and hashes. The result is a staged fresh file tree, not a write. The manifest contains new repository-local identities and no development project records. Coverage starts unavailable because the canonical ref does not yet exist.
4. Review the exact tree and host side effects. The intended commit has the adopter's current default head as its single parent and a clean replacement tree containing only the staged files; it does not import A.R.C.H's development history or modify the adopter's default ref. Recheck the default head and collision state before committing. A race, permission failure or ambiguity blocks publication.

## Publish only with authorized provider access

Create the tree without a base tree, create the commit with the pinned host parent, then create the reserved A.R.C.H ref at that exact commit. Never update an existing ref as an installation fallback. Verify the ref, tree, manifest, license, default head and unrelated refs. A provider API success without readback is unresolved. Record the exact adopter, source and target revisions in the approved evidence location, not in an unrelated repository.

After verified creation, perform a fresh complete read-only inventory including the canonical branch. Prepare the observation against the actual canonical head, review the result and publish all changes in one non-force expected-head commit with readback. Do not claim installation or refresh success until these steps have executed. No default-branch workflow is required for manual operation.

## Current verification

The staged tree and collision/digest/isolation checks are ordinary synthetic tests. Provider publication, live consumer adoption, operational authorization, upgrades, reserved record workflows, all 102 criteria and release remain unverified. The helper cannot authenticate an owner or enforce provider access. PolyForm Strict does not grant third-party modification or redistribution permissions; additional rights must be established where required.
