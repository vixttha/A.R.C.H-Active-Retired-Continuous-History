# A.R.C.H

**Active · Retired · Continuous History**

A Repository Branch Library and Workspace Coordination System.

A.R.C.H is designed to give developers and AI agents a durable, repository-native understanding of Git branches: why they exist, how they relate, what work remains, and where previous decisions and implementations can be found.

**Project status: v0.0.1.8 Product Consolidation candidate (unreleased).** v0.0.1.7 is integrated, installed and operationally closed. This candidate consolidates existing behavior and evidence without adding features or schemas. A.R.C.H is not a scheduler. Generalized live adoption and public distribution remain separately gated; no product release is claimed. See [acceptance evidence](ACCEPTANCE.md).

## Two pillars, one source of branch knowledge

| Pillar | Intended purpose |
| --- | --- |
| Repository Branch Library | Understand every known branch, including its identity, purpose, lifecycle, relationships, history and evidence. |
| Workspace Branch Coordination | Understand current unreleased development, participating branches, dependencies, progress, blockers and integration readiness. |

The two pillars are designed to use the same canonical records rather than maintain competing inventories.

## What A.R.C.H is designed to do

- Discover repository branches and distinguish incomplete observations from confirmed absence.
- Preserve stable branch identities, previous names, exact revisions and lifecycle events.
- Keep active, retired, legacy and historical information understandable and searchable.
- Help a developer or agent resume unfinished work using recorded context and evidence, including outstanding scopes omitted from a newer decision and historical scopes that are not current assignments.
- Generate distinct library and workspace views from canonical records.
- Support owner-authorized, non-destructive lifecycle operations while preserving history.

These are full-product design commitments. The current acceptance candidate implements these commitments within the verified scope; see the [candidate template](distribution/README.md) for exact limits.

## How adoption is intended to work

Each adopting repository will have one dedicated `A.R.C.H` branch containing its own canonical branch intelligence, observation evidence and derived views. The host repository remains authoritative for its application source, tests, issues and releases.

The architecture proposes this sequence:

1. Verify the target repository and a reviewed A.R.C.H distribution revision.
2. Check permissions and existing branch or installation conflicts.
3. Establish the dedicated branch without changing the host's default branch.
4. Observe visible branch references, retain evidence and initialize repository-local records.
5. Validate the branch library and workspace views against those records.

The [candidate installation and upgrade procedure](distribution/INSTALLATION.md) supports isolated bare Git stores. Owner-authorized pilot upgrade, historical initial observation publication and dedicated native GitHub rename are verified; the former recurring observation workflow is retired from this product. General-purpose live installation and supported distribution remain gated: general adoption requires separate rights, authority and host-specific preflight. Do not copy this development repository or its project records into an adopter as an installation.

## Start here

For this repository's installed instance, open the [canonical manifest](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/A.R.C.H/manifest.json), [Branch Library](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/A.R.C.H/views/REPOSITORY-OVERVIEW.md) or [Workspace](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/A.R.C.H/views/WORKSPACE.md). These links navigate to the live ref; pin its exact head before using evidence. To resume, compare the relevant observed tip against GitHub, then read the linked current scope and branch context. Earlier scope records are not automatically current instructions. See [installation entry](distribution/AGENTS.md) and [installation guide](distribution/INSTALLATION.md). No automatic refresh or write is required for reading.

| Reader task | Reference |
| --- | --- |
| Understand the system design | [Product Architecture — Revision 1](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/c6f57e665445f9324ffa031ac5faef495fd64816/architecture/ARCHITECTURE-R1.md) |
| Review requirements | [Provenistem feature records](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/tree/389eb46c34a2705b4bef6e798796118291664611/provenistem/features/records) |
| Recover original purpose and decision history | [Historical master idea dossier](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/a347a93f324465879b6986a1e4d3d00287d5fcb1/provenistem/context/ideas/IDEA-000001.md) — historical, not the current catalog |
| Inspect acceptance-criterion design coverage | [Traceability matrix](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/c6f57e665445f9324ffa031ac5faef495fd64816/architecture/TRACEABILITY-R1.md) |
| Understand the current project operating contract | [A.R.C.H project instructions](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/cecf7b1751e044a498661575334f11a48f32d67b/projects/a-r-c-h/v0.0.1/CHATGPT_PROJECT_INSTRUCTIONS.md) |
| Check distribution availability | [Releases](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/releases) |

For now, inspect the architecture and requirements, or read the [Library helper guide](distribution/tools/README.md) for the current candidate's read-only interface. Two owner-authorized installations are verified; general adoption remains gated.

## Preservation and authority

A.R.C.H is designed around Git-native persistence and owner control.

- Branch deletion is outside its product scope.
- Provider observations, agent reports, accepted decisions and recommendations remain distinct.
- Unknown or unresolved states are preferable to invented certainty.
- Historical records are preserved; corrections retain provenance.
- Generated indexes help navigate canonical records but do not replace them.
- A recorded proposal or passing documentation check does not authorize a merge, release or lifecycle operation.

The baseline design requires no central database, paid hosting, mandatory AI provider or agent framework. External observation invocation and its permissions require separate review; A.R.C.H does not own timers, task schedules or unattended snapshot publication. Ordinary regression, real owner/delegation checks, live upgrade/publication and dedicated native rename are verified. Canonical migration is verified in isolated Git. Actual cron invocation and generalized host coverage are not asserted.

## Development and verification

The current requirements baseline contains one idea, twelve features and 102 acceptance criteria. Architecture R1 maps all 102 criteria to proposed design components; it does not demonstrate that those components work.

| Evidence | Status |
| --- | --- |
| Requirements-to-architecture mapping | Documented; [pinned matrix](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/c6f57e665445f9324ffa031ac5faef495fd64816/architecture/TRACEABILITY-R1.md) |
| Architecture approval | Implementation direction authorized in owner conversation; canonical architecture approval record unchanged |
| Product implementation | v0.0.1.7 integrated and installed; v0.0.1.8 passed G5 engineering acceptance and is at merge review, not integrated or released. |
| Historical .9 product acceptance | 102 PASS — ordinary scoped acceptance; [criterion matrix](ACCEPTANCE.md) |
| .12 corrective acceptance | Historical: 102 criteria reconciled and 20 scoped checks supported. Former scheduled witness is owner-superseded, not passed. |
| Historical clean consumer adoption (.9) | [RepoTracelith pilot](https://github.com/vixttha/RepoTracelith/tree/7e96048077a203321c3ff8dd58cb9c7a270d5eb4); verified by [run 48177656766](https://github.com/vixttha/RepoTracelith/actions/runs/48177656766) |
| Current read-only RepoTracelith pilot | [Workspace view](https://github.com/vixttha/RepoTracelith/blob/7d61dbcea39b0a78ed2490be1be7d7406fb23a2a/views/WORKSPACE.md) and [observation](https://github.com/vixttha/RepoTracelith/blob/7d61dbcea39b0a78ed2490be1be7d7406fb23a2a/observations/runs/obs_7386db6089f84464b65693e9a39ea09f.json); installed source remains v0.0.0.9 (`9f16a06`), not .1.7. RepoTracelith scheduled run [49927284949](https://github.com/vixttha/RepoTracelith/actions/runs/49927284949) succeeded and published A.R.C.H head `7d61db`; the projection still says `host_schedule_activation=unverified`. 39 refs, 38 match live refs, expected self-publication advance; 0 participating, 0 not-participating, 39 unresolved. [A.R.C.H Issue #1](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/1) and separate [RepoTracelith Issue #1](https://github.com/vixttha/RepoTracelith/issues/1) remain open. No action inferred or external write by this task. |
| v0.0.1 production | [Main CI](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48281712927) and [live adoption](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48282221783) PASS; publication separate. |
| v0.0.1.1 production | [Main CI](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48286684304), [live adoption](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48286965351) and [closure](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48287997518) PASS; publication separate. |
| v0.0.1.2 production | [Main CI](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48297185253), [live adoption](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48298044301), [closure issue #3](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/3); publication separate. |
| v0.0.1.3 production | [Main CI](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49302740703), [production adoption](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49304259798), [closure](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/4#issuecomment-7701657215); unreleased. |
| v0.0.1.4 production | [Closed issue #5](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/5); unreleased. |
| v0.0.1.5 production | [Main CI](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49482125201), [adoption](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49484545154), [closure](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/6#issuecomment-7726795604); unreleased. |
| v0.0.1.6 production | [Main CI](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49492553866), [production](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49498938883), [closed issue #7](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/7#issuecomment-7729151943); unreleased. |
| v0.0.1.7 production | [Main CI](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49645087498), [adoption](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49650122845), [closed issue #8](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/8); unreleased. |
| v0.0.1.8 development | Candidate `2ac8dff`; [run 49921445838](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49921445838) passed 187/187 ordinary and isolated-preview tests, six historical verifiers, 15 predecessor packages/225 exact blobs, nine schemas, 478-file isolated preservation, 35 branch/440-event navigation, structural Provenistem check/build/check, and exact 12-feature/102-criterion identity. Same-agent G5 accepted; merge review only. No main merge, permanent upgrade, catalog write or release. [Issue #9](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/9). |
| Product release | Not published |

The [development plan](DEVELOPMENT.md) records the implementation scope and pinned baselines. The [acceptance reconciliation](ACCEPTANCE.md) records remaining release gates. Do not promote or merge a new candidate without exact owner approval; publication remains separate.

## License and reuse

A.R.C.H's owner-selected license is [PolyForm Strict 1.0.0](LICENSE), SPDX identifier `PolyForm-Strict-1.0.0`, for original A.R.C.H material made available under these terms. Third-party material retains its own applicable terms; this selection does not relicense material on other branches or in prior releases.

The license permits noncommercial use but does not grant permission to modify or redistribute the software. Commercial use, modifications or redistribution require separate permission from the rights holder unless another legal right applies. A.R.C.H is source-available, not open-source software.

The intended consumer installation procedure must respect these terms. No general permission to copy, adapt or redistribute A.R.C.H into another repository is implied by this README. The installable file set and any additional permissions needed for adoption remain release prerequisites.

The license text is reproduced unchanged from the [official PolyForm 1.0.0 source](https://github.com/polyformproject/polyform-licenses/blob/1.0.0/PolyForm-Strict-1.0.0.md), under the project's [license-text reproduction terms](https://github.com/polyformproject/polyform-licenses/blob/1.0.0/LICENSE.md).

<!--
Documentation provenance: original A.R.C.H prose authored using README HQ's guide at b1bbc9a72a5193afcaeaf823f097753070bfa43f.
Technique library revision: 88feb6971d2f49c530535f09d0defb1e9e1808bf.
Adapted technique IDs: project-purpose-statement, project-status-and-maturity, role-based-entry-points, declared-versus-observed-evidence, license-and-reuse-link.
Applicability: purpose, maturity, reader navigation, scoped evidence, and distribution boundary.
No README HQ templates, code, assets, or source text copied.
-->
