# A.R.C.H Product Architecture

**Revision:** 1  
**Document:** ARCH-ARCH-R1  
**Status:** Complete architecture proposal; owner approval pending  
**Implementation:** Not started  
**Requirements baseline:** eb954e2879a525a0e94e3cdb99bdded6b3832aba

## Primary document

[Read A.R.C.H Product Architecture — Revision 1](ARCHITECTURE-R1.md).

The architecture defines the repository-native branch library, the current unreleased workspace, canonical data and event history, identity, observation, agent entry point, authority boundaries, provider adapters, optional automation, safe lifecycle operations, failure handling and requirements traceability. The companion matrix maps all 102 frozen acceptance criteria to the architecture.

## Companion verification artifact

[102-criterion architecture traceability matrix](TRACEABILITY-R1.md).

## Guardrails

- This branch is the architecture work area, not the installed A.R.C.H lifecycle branch.
- The requirements-frozen Provenistem branch is the source baseline and is not modified by architecture work.
- The repository default branch is not modified.
- Architecture decisions do not authorize implementation, workflow installation, branch protection changes, renames, releases or merges.
- The proposed canonical lifecycle branch name for an adopting repository is A.R.C.H; it has not been created by this architecture exercise.
