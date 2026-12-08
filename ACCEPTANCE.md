# v0.0.0.9 — Acceptance reconciliation

Frozen requirements: [Provenistem records](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/tree/eb954e2879a525a0e94e3cdb99bdded6b3832aba/provenistem/features/records). Architecture: R1 c6f57e665445f9324ffa031ac5faef495fd64816. Baseline: 4b155694a14663a39cad67b149c3516bc6732f6c. Each row uses the exact ordinal of the original criterion; no requirement is changed or superseded. PASS means the criterion is supported within the described ordinary evidence; BLOCKED means an implementation/authority gap; NOT RUN means missing required execution evidence. All results are same-agent review, not independent qualification. PASS is subject to candidate regression confirmation. File references name ordinary tests, not a claim that each requirement has its own dedicated test.

## FEAT-000001 — Repository-wide Branch Discovery & Inventory

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000001 / 1 | PASS | Complete public inventory and page callback; pilot run 48158967543; test_core pagination. |
| FEAT-000001 / 2 | PASS | Manifest provider identity, branch name/tip, derived default flag; test_core and test_library. |
| FEAT-000001 / 3 | PASS | Observation provenance records exact transport, visible repository/access scope, metadata coverage and unavailable facts; test_observation_provenance and real REST run 48173136041. |
| FEAT-000001 / 4 | PASS | System-branch flag validated and shown; test_core, pilot readback. |
| FEAT-000001 / 5 | PASS | Complete absence versus partial unresolved, records retained; test_core/test_library. |
| FEAT-000001 / 6 | PASS | All visible refs collected without name classification; live 12-ref snapshot and test_core. |
| FEAT-000001 / 7 | PASS | Shared canonical records; no membership or release inference; test_workspace and pilot. |

## FEAT-000002 — Dedicated Repository Lifecycle Branch & Agent Entry Point

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000002 / 1 | BLOCKED | One dedicated canonical ref and verified onboarding exist; owner-only canonical migration preserving former branch and unambiguous designation still needs approved design and execution. |
| FEAT-000002 / 2 | PASS | Consumer README and generated navigation; pilot readback and test_library links. |
| FEAT-000002 / 3 | PASS | Installed AGENTS.md defines entry point, boundaries and repository context via manifest. |
| FEAT-000002 / 4 | PASS | Plain Markdown/JSON readable without AI runtime; installed package evidence. |
| FEAT-000002 / 5 | PASS | Generated views with canonical links, no duplicate registry; test_library and pilot. |
| FEAT-000002 / 6 | BLOCKED | Actual pilot bytes upgraded in an isolated clone, preserving 26 canonical records and 14 unrelated refs (48173136041). Live update and canonical migration not executed. |
| FEAT-000002 / 7 | PASS | Exact A.R.C.H discovery convention; partial/unavailable vs absent tests in test_adoption. |
| FEAT-000002 / 8 | PASS | Both linked views verified in pilot; stable record paths and source pointers. |

## FEAT-000003 — Multidimensional Branch Lifecycle Classification

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000003 / 1 | PASS | Independent schema dimensions; test_lifecycle classifications. |
| FEAT-000003 / 2 | PASS | Disposition enum and explicit retirement; test_lifecycle. |
| FEAT-000003 / 3 | PASS | Independent historical role and disposition; test_lifecycle. |
| FEAT-000003 / 4 | PASS | Independent activity and age signals distinguish commit timestamp, last observed tip change, last observation and declared work condition; test_observation_provenance. |
| FEAT-000003 / 5 | PASS | Separate restrictions labels, no provider protection mutation; test_lifecycle. |
| FEAT-000003 / 6 | PASS | Consumer README defines dimensions and transitions; revision-bound lifecycle and context decisions require externally attested authority; test_lifecycle/test_branch_context. Actual host authority remains gated. |
| FEAT-000003 / 7 | PASS | Legacy/active and historical/read-only independent dimensions; test_lifecycle and branch schema. |
| FEAT-000003 / 8 | PASS | Separate work, integration, release and disposition; test_workspace/test_lifecycle. |
| FEAT-000003 / 9 | PASS | Independent membership and release conditions, blocked integrated unreleased fixture; test_workspace. |

## FEAT-000004 — Persistent Branch Identity & Records

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000004 / 1 | PASS | Stable identity survives verified native Git rename in isolated store; possible continuity and name reuse remain distinct/unresolved; test_rename_protocol/test_core. |
| FEAT-000004 / 2 | PASS | Canonical branch context, prior names, exact tip, dimensions, source pointers and relationships; test_branch_context/test_rename_protocol. |
| FEAT-000004 / 3 | PASS | Observed facts, claims, decisions and advisory outputs separately represented; test_reporting. |
| FEAT-000004 / 4 | PASS | Typed upstream/downstream, related, supersession, replacement, overlap and PR associations, with attributable evidence; test_branch_context. |
| FEAT-000004 / 5 | PASS | Revision-bound description, prior work, remaining work and next context with retained earlier events; test_branch_context. |
| FEAT-000004 / 6 | PASS | Isolated native rename retains lineage and prior names; absence preserves metadata; bounded historical source inspection reports local reachability separately; test_rename_protocol/test_history_sources. |
| FEAT-000004 / 7 | PASS | Current and prior revision context, relationships, work state and source pointers available in Library/Workspace; test_branch_context/test_workspace. |
| FEAT-000004 / 8 | PASS | Membership references stable canonical IDs; test_workspace and pilot. |

## FEAT-000005 — Continuous Branch Lifecycle & Retirement History

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000005 / 1 | PASS | Append-only recorded chronology distinguishes claimed occurrence time, unknown occurrence and observation time; test_branch_context and observation replay. |
| FEAT-000005 / 2 | PASS | Actor/source, timestamps, reason, tip/tree and evidence; test_lifecycle. |
| FEAT-000005 / 3 | PASS | Lifecycle events, dependency review, contextual supersession and verified isolated rename events preserved and replayed; test_lifecycle/test_branch_context/test_rename_protocol. |
| FEAT-000005 / 4 | PASS | Retirement record retains reviewed tip/tree, original classification, reason, review, authorization, lessons; test_lifecycle. |
| FEAT-000005 / 5 | PASS | Prior name and exact revision remain navigable after verified isolated rename or observed absence; available local objects and unavailable evidence are distinct; test_rename_protocol/test_history_sources. |
| FEAT-000005 / 6 | PASS | Append-only correction with linked previous event; test_lifecycle. |
| FEAT-000005 / 7 | PASS | Search recorded reasons/lessons/tips and evidence links; test_lifecycle/test_library. |
| FEAT-000005 / 8 | PASS | Historical search plus exact recorded commit/file inspection and tree comparison in isolated store; test_history_sources. Provider reachability explicitly unverified. |
| FEAT-000005 / 9 | PASS | Historical_context advisory flags and no mutation; test_lifecycle. |

## FEAT-000006 — Repository Branch Observation & Reconciliation

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000006 / 1 | PASS | Addition/change/absence and possible predecessor detection; test_core. |
| FEAT-000006 / 2 | PASS | Receipts capture transport, times, repository/access scope, pagination, metadata coverage and limitations; failed and unavailable observations cannot assert absence; test_observation_provenance and real REST read. |
| FEAT-000006 / 3 | PASS | Observed refresh preserves declared classifications; test_core. |
| FEAT-000006 / 4 | PASS | Partial absence unresolved and history preserved; test_core/test_library. |
| FEAT-000006 / 5 | PASS | Matching SHA does not join identities; name reuse distinct and unresolved; test_core. |
| FEAT-000006 / 6 | PASS | Observation staged/read-only plus canonical-only publication; isolated tests and live pilot. |
| FEAT-000006 / 7 | BLOCKED | Manual/interval configuration and authorized due invocation, failed attempt preservation and last-success tracking tested. GitHub scheduling shim and remote publication not installed or validated. |
| FEAT-000006 / 8 | PASS | Read-only GitHub adapter observes exact integration comparison and published release tag targets independently; test_github_read_adapter plus real REST comparison and empty release list in run 48173136041. No release inference. |

## FEAT-000007 — Human & Agent Lifecycle Reporting

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000007 / 1 | NOT RUN | GitHub authenticated-user verifier implemented and tested with synthetic transport. Actual authenticated human/agent authority integration NOT RUN; runner read token is not owner authority. |
| FEAT-000007 / 2 | PASS | Proposal actor, source, reason, evidence and time preserved; test_reporting. |
| FEAT-000007 / 3 | PASS | Work condition proposals do not mutate disposition; test_reporting. |
| FEAT-000007 / 4 | PASS | Conflicting/stale/incomplete reports visible; append-only review tests. |
| FEAT-000007 / 5 | PASS | Repository-local agent instructions; no mandatory model, scheduler or multi-agent runtime. |
| FEAT-000007 / 6 | PASS | Reports only append report records; no operational authority; test_reporting. |
| FEAT-000007 / 7 | PASS | Membership/release/blocker/context proposals and separate authoritative record acceptance; test_reporting and schema. |
| FEAT-000007 / 8 | BLOCKED | Exact-request role and host-access intersection implemented; actual delegated authority and live Operator execution still not verified. |

## FEAT-000008 — Branch Naming & Disposition Conventions

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000008 / 1 | PASS | Candidate prefixes distinguished from temporary conditions in distribution README. |
| FEAT-000008 / 2 | PASS | Retired/Legacy/Historical independent in schema and naming guide. |
| FEAT-000008 / 3 | PASS | Canonical record authoritative, no name-derived classification; test_core and guide. |
| FEAT-000008 / 4 | PASS | No automatic rename from temporary states; lifecycle operations reject rename. |
| FEAT-000008 / 5 | PASS | No selected prefix or bulk rename; guidance explicitly optional. |
| FEAT-000008 / 6 | PASS | Actual native Git rename in an isolated repository, durable request/readback receipt and prior-name history preserve lineage; test_rename_protocol. Live GitHub rename is not established. |
| FEAT-000008 / 7 | PASS | Workspace and lifecycle metadata do not rename refs; isolated Git tests. |

## FEAT-000009 — Repository Lifecycle Overview & Filtering

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000009 / 1 | PASS | Derived overview from validated state; test_library and pilot. |
| FEAT-000009 / 2 | PASS | Independent dimension filters and attention; test_library. |
| FEAT-000009 / 3 | PASS | Record and event links; test_library link checks. |
| FEAT-000009 / 4 | PASS | Derived Library identifies transport, scope, time, coverage, last attempted/complete and uncertainty; test_observation_provenance. |
| FEAT-000009 / 5 | PASS | Repository-native Markdown/JSON, no external service; pilot. |
| FEAT-000009 / 6 | PASS | Regeneration pure; recovery only derived views; test_library/test_adoption. |
| FEAT-000009 / 7 | PASS | Distinct linked Library and Workspace views and context links; pilot and test_workspace. |
| FEAT-000009 / 8 | PASS | Search/filter and normal ref entry convention; test_library/test_adoption. |

## FEAT-000010 — Branch Attention & Dependency Signals

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000010 / 1 | PASS | Advisory old commit/unchanged observed tip, predecessor/duplicate, supersession, blocker and conflict signals; test_observation_provenance/test_branch_context/test_reporting. No inferred inactivity fact. |
| FEAT-000010 / 2 | PASS | Bounded Git source/commit scans, attributed typed relationships, normalized GitHub open PR collection; test_github_read_adapter/test_branch_context/test_reporting. Real REST PR read verified; coverage and side effects remain limited. |
| FEAT-000010 / 3 | PASS | Dependency analysis returns per-category source, time, confidence, limitations; test_reporting. |
| FEAT-000010 / 4 | PASS | Possible matches and claims separated; no clearance/deletion; test_reporting. |
| FEAT-000010 / 5 | PASS | Advisory analysis does not write; test_reporting. |
| FEAT-000010 / 6 | PASS | Focused branch intelligence, no issue tracker/scheduler/score. |
| FEAT-000010 / 7 | PASS | Recorded dependencies, blockers and overlap are surfaced; advisory graph flags unresolved targets and possible cycles. No inferred execution order; test_workspace. |
| FEAT-000010 / 8 | PASS | Historical search and advisory source pointers without root-cause inference; test_lifecycle. |

## FEAT-000011 — Owner-Controlled Non-Destructive Lifecycle Operations

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000011 / 1 | BLOCKED | Isolated native Git operator and guarded native GitHub dispatch interface implemented; synthetic provider dispatch and separate readback pass. Actual GitHub native execution remains NOT RUN. |
| FEAT-000011 / 2 | PASS | Retirement retains exact tip/tree and ref in isolated publication; test_lifecycle. |
| FEAT-000011 / 3 | PASS | Deletion unsupported and rejected by lifecycle API; test_lifecycle. |
| FEAT-000011 / 4 | PASS | External absence preserves record and retirement context; test_lifecycle. |
| FEAT-000011 / 5 | BLOCKED | Revision-bound nine-category review, read-only GitHub protection/rules/PR/deployment/ancestry risk inspection, and blocked live probe (48175029041) verified. Independent material-dependency clearance and exclusive host write scope remain unavailable. |
| FEAT-000011 / 6 | BLOCKED | Durable request, pre-dispatch attempt marker, exact canonical blob read, current authority and externally consumed one-use claim tested. Native GitHub dispatch remains unverified live; uniform metadata-operation receipts remain incomplete. |
| FEAT-000011 / 7 | BLOCKED | Exact external grant and host permission intersection implemented; real owner/delegation identity verification and owner-only migration approval remain unverified. |
| FEAT-000011 / 8 | BLOCKED | Isolated native Git preserves refs/tip/tree; read-only real provider risk probe checks PR, rules, protection and ancestry, correctly blocks unresolved ancestry. Actual remote side effects after native rename remain unverified. |
| FEAT-000011 / 9 | PASS | Restrictions are metadata, no permission changes; test_lifecycle. |
| FEAT-000011 / 10 | BLOCKED | Durable pre-dispatch and terminal rename receipts, unresolved observation-publication guard, ambiguous dispatch with no retry, and separate result reconciliation tested. Uniform durable failure receipts for other metadata operations and actual remote results remain incomplete. |
| FEAT-000011 / 11 | PASS | Retirement withdraws membership; reinstatement linked, no auto participation; test_lifecycle. |
| FEAT-000011 / 12 | BLOCKED | Guarded native GitHub POST interface tested with synthetic transport and independent one-use claim fixture. Actual native provider execution and post-operation side-effect readback remain unverified; no create/delete substitute. |

## FEAT-000012 — Workspace Branch Coordination & Context Routing

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000012 / 1 | PASS | One repository-local current unreleased workspace; manifest and test_workspace. |
| FEAT-000012 / 2 | PASS | Stable IDs and revision-bound scope/decision evidence; test_workspace. |
| FEAT-000012 / 3 | PASS | Membership independent of work/release/disposition; test_workspace. |
| FEAT-000012 / 4 | PASS | Scope work condition, blocker, relationship and next context in linked views; test_workspace. |
| FEAT-000012 / 5 | PASS | Advisory task query and historical Library routing; test_workspace. |
| FEAT-000012 / 6 | PASS | Revision-specific integration and published release evidence, declarations and independent five release conditions; test_github_read_adapter/test_workspace. No release inferred from missing tags or release records. |
| FEAT-000012 / 7 | PASS | Explicit closure/withdrawal/reentry and outstanding scope regression; test_workspace. |
| FEAT-000012 / 8 | PASS | Scope observations feed immutable revision evidence into views; contradictions reconcile as unresolved without altering accepted decisions; test_github_read_adapter/test_workspace. |
| FEAT-000012 / 9 | PASS | Recorded relationships, possible overlap and integration context surfaced with advisory graph; no task scheduling or merge authority. test_workspace. |
| FEAT-000012 / 10 | PASS | Shared canonical identity and views; no mandatory external integration; live pilot. |

## Gate result

90 PASS, 11 BLOCKED, 1 NOT RUN. **Full product acceptance: BLOCKED.** Ordinary scoped acceptance is not a release authorization. Original 102 criteria and R1 architecture are unchanged.

Continuation from 82a2ae53df470ba61356837ab11c9c41386b0928: 20 additional criteria supported by ordinary implementation evidence. Run [48173136041](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48173136041) verified exact implementation candidate `5c5771f8ea0754d7b71e4c872364d3e8f2b85126`: 120 ordinary tests, real read-only REST inventory (15 visible refs), complete open PR read (0), exact integration comparison, and release list (0). The actual pinned v0.0.0.8 pilot package was upgraded and refreshed in a temporary isolated Git clone; 26 canonical records and 14 unrelated refs preserved, both derived views valid and fresh. Live A.R.C.H ref remained `8ba608d230be85cf0e61ae4c8738899898e5fa19`; no remote mutation or authenticated user authority claim. The 12 remaining criteria require canonical migration, live publication/scheduling, real host authority, provider-native operations/effects, or uniform durable operation results. No general distribution grant or release authorization implied.

Continuation from `fef82d5b84a49c9193ef78710415a57fb3965748`: [run 48175029041](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48175029041) verifies implementation candidate `2e085b4190e39442189a77a300f796e8f7f9ff49`, 129 passing tests, guarded isolated native dispatch, synthetic GitHub native dispatch and failure/denial/replay boundaries, and actual read-only provider risk inspection. RepoTracelith had 16 visible refs; its isolated upgrade preserved 26 canonical records and 15 unrelated refs. The selected prospective rename was blocked because source ancestry in main was not established. The live canonical ref remained `8ba608d230be85cf0e61ae4c8738899898e5fa19`. No actual provider-native dispatch, owner identity authentication, schedule, migration or live upgrade performed. The acceptance count is unchanged: implementation progress is not missing operational evidence.
