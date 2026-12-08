# v0.0.0.9 — Acceptance reconciliation

Frozen requirements: [Provenistem records](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/tree/eb954e2879a525a0e94e3cdb99bdded6b3832aba/provenistem/features/records). Architecture: R1 c6f57e665445f9324ffa031ac5faef495fd64816. Baseline: 4b155694a14663a39cad67b149c3516bc6732f6c. Each row uses the exact ordinal of the original criterion; no requirement is changed or superseded. PASS means the criterion is supported within the described ordinary evidence; BLOCKED means an implementation/authority gap; NOT RUN means missing required execution evidence. All results are same-agent review, not independent qualification. PASS is subject to candidate regression confirmation. File references name ordinary tests, not a claim that each requirement has its own dedicated test.

## FEAT-000001 — Repository-wide Branch Discovery & Inventory

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000001 / 1 | PASS | Complete public inventory and page callback; pilot run 48158967543; test_core pagination. |
| FEAT-000001 / 2 | PASS | Manifest provider identity, branch name/tip, derived default flag; test_core and test_library. |
| FEAT-000001 / 3 | BLOCKED | Receipt source is generic github:branches even for Git transport; access scope and not-requested facts not fully represented. |
| FEAT-000001 / 4 | PASS | System-branch flag validated and shown; test_core, pilot readback. |
| FEAT-000001 / 5 | PASS | Complete absence versus partial unresolved, records retained; test_core/test_library. |
| FEAT-000001 / 6 | PASS | All visible refs collected without name classification; live 12-ref snapshot and test_core. |
| FEAT-000001 / 7 | PASS | Shared canonical records; no membership or release inference; test_workspace and pilot. |

## FEAT-000002 — Dedicated Repository Lifecycle Branch & Agent Entry Point

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000002 / 1 | BLOCKED | Fresh one-branch onboarding verified; separately authorized canonical migration not implemented. |
| FEAT-000002 / 2 | PASS | Consumer README and generated navigation; pilot readback and test_library links. |
| FEAT-000002 / 3 | PASS | Installed AGENTS.md defines entry point, boundaries and repository context via manifest. |
| FEAT-000002 / 4 | PASS | Plain Markdown/JSON readable without AI runtime; installed package evidence. |
| FEAT-000002 / 5 | PASS | Generated views with canonical links, no duplicate registry; test_library and pilot. |
| FEAT-000002 / 6 | BLOCKED | Live install and isolated update preserve refs; migration and live upgrade preservation not verified. |
| FEAT-000002 / 7 | PASS | Exact A.R.C.H discovery convention; partial/unavailable vs absent tests in test_adoption. |
| FEAT-000002 / 8 | PASS | Both linked views verified in pilot; stable record paths and source pointers. |

## FEAT-000003 — Multidimensional Branch Lifecycle Classification

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000003 / 1 | PASS | Independent schema dimensions; test_lifecycle classifications. |
| FEAT-000003 / 2 | PASS | Disposition enum and explicit retirement; test_lifecycle. |
| FEAT-000003 / 3 | PASS | Independent historical role and disposition; test_lifecycle. |
| FEAT-000003 / 4 | BLOCKED | Enums implemented; actual last activity collection and age distinct from last observed not implemented. |
| FEAT-000003 / 5 | PASS | Separate restrictions labels, no provider protection mutation; test_lifecycle. |
| FEAT-000003 / 6 | BLOCKED | Transition and labels documented in pieces; complete definitions/context/transition guide and authority enforcement not established. |
| FEAT-000003 / 7 | PASS | Legacy/active and historical/read-only independent dimensions; test_lifecycle and branch schema. |
| FEAT-000003 / 8 | PASS | Separate work, integration, release and disposition; test_workspace/test_lifecycle. |
| FEAT-000003 / 9 | PASS | Independent membership and release conditions, blocked integrated unreleased fixture; test_workspace. |

## FEAT-000004 — Persistent Branch Identity & Records

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000004 / 1 | BLOCKED | UUID lineages and reuse tests; verified rename continuity unsupported. |
| FEAT-000004 / 2 | BLOCKED | Core identity and classifications present; prior names, richer relationship/context and source reachability incomplete. |
| FEAT-000004 / 3 | PASS | Observed facts, claims, decisions and advisory outputs separately represented; test_reporting. |
| FEAT-000004 / 4 | BLOCKED | Scope relationships/replacements supported; broader upstream/downstream, supersession and PR associations incomplete. |
| FEAT-000004 / 5 | BLOCKED | History and scopes provide partial why/what/next; general branch-level context incomplete. |
| FEAT-000004 / 6 | BLOCKED | Disappearance preserves identity; native rename and actual historical object reachability missing. |
| FEAT-000004 / 7 | BLOCKED | Library and scope pointers available; full context and relationship metadata incomplete. |
| FEAT-000004 / 8 | PASS | Membership references stable canonical IDs; test_workspace and pilot. |

## FEAT-000005 — Continuous Branch Lifecycle & Retirement History

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000005 / 1 | BLOCKED | Ordered events and occurred_at supported; late-observation/uncertain chronology semantics incomplete. |
| FEAT-000005 / 2 | PASS | Actor/source, timestamps, reason, tip/tree and evidence; test_lifecycle. |
| FEAT-000005 / 3 | BLOCKED | Observation and metadata events implemented; verified rename and full supersession/dependency-review history missing. |
| FEAT-000005 / 4 | PASS | Retirement record retains reviewed tip/tree, original classification, reason, review, authorization, lessons; test_lifecycle. |
| FEAT-000005 / 5 | BLOCKED | Historical records navigable after external disappearance; rename and source reachability not verified. |
| FEAT-000005 / 6 | PASS | Append-only correction with linked previous event; test_lifecycle. |
| FEAT-000005 / 7 | PASS | Search recorded reasons/lessons/tips and evidence links; test_lifecycle/test_library. |
| FEAT-000005 / 8 | PASS | Historical search plus exact recorded commit/file inspection and tree comparison in isolated store; test_history_sources. Provider reachability explicitly unverified. |
| FEAT-000005 / 9 | PASS | Historical_context advisory flags and no mutation; test_lifecycle. |

## FEAT-000006 — Repository Branch Observation & Reconciliation

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000006 / 1 | PASS | Addition/change/absence and possible predecessor detection; test_core. |
| FEAT-000006 / 2 | BLOCKED | Receipt pagination and limitations implemented; exact transport and permission scope attribution incomplete. |
| FEAT-000006 / 3 | PASS | Observed refresh preserves declared classifications; test_core. |
| FEAT-000006 / 4 | PASS | Partial absence unresolved and history preserved; test_core/test_library. |
| FEAT-000006 / 5 | PASS | Matching SHA does not join identities; name reuse distinct and unresolved; test_core. |
| FEAT-000006 / 6 | PASS | Observation staged/read-only plus canonical-only publication; isolated tests and live pilot. |
| FEAT-000006 / 7 | BLOCKED | Manual refresh implemented; automatic trigger/schedule and explicit last successful/failed observation tracking missing. |
| FEAT-000006 / 8 | BLOCKED | Release and integration declarations distinct, but host integration/release observation adapter not implemented. |

## FEAT-000007 — Human & Agent Lifecycle Reporting

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000007 / 1 | NOT RUN | Role verifier and report staging tested synthetically; actual trusted host permission integration not exercised. |
| FEAT-000007 / 2 | PASS | Proposal actor, source, reason, evidence and time preserved; test_reporting. |
| FEAT-000007 / 3 | PASS | Work condition proposals do not mutate disposition; test_reporting. |
| FEAT-000007 / 4 | PASS | Conflicting/stale/incomplete reports visible; append-only review tests. |
| FEAT-000007 / 5 | PASS | Repository-local agent instructions; no mandatory model, scheduler or multi-agent runtime. |
| FEAT-000007 / 6 | PASS | Reports only append report records; no operational authority; test_reporting. |
| FEAT-000007 / 7 | PASS | Membership/release/blocker/context proposals and separate authoritative record acceptance; test_reporting and schema. |
| FEAT-000007 / 8 | BLOCKED | Role boundaries represented, but production auth/delegation and Operator execution interface incomplete. |

## FEAT-000008 — Branch Naming & Disposition Conventions

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000008 / 1 | PASS | Candidate prefixes distinguished from temporary conditions in distribution README. |
| FEAT-000008 / 2 | PASS | Retired/Legacy/Historical independent in schema and naming guide. |
| FEAT-000008 / 3 | PASS | Canonical record authoritative, no name-derived classification; test_core and guide. |
| FEAT-000008 / 4 | PASS | No automatic rename from temporary states; lifecycle operations reject rename. |
| FEAT-000008 / 5 | PASS | No selected prefix or bulk rename; guidance explicitly optional. |
| FEAT-000008 / 6 | BLOCKED | Authorized native rename and prior-name history not implemented. |
| FEAT-000008 / 7 | PASS | Workspace and lifecycle metadata do not rename refs; isolated Git tests. |

## FEAT-000009 — Repository Lifecycle Overview & Filtering

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000009 / 1 | PASS | Derived overview from validated state; test_library and pilot. |
| FEAT-000009 / 2 | PASS | Independent dimension filters and attention; test_library. |
| FEAT-000009 / 3 | PASS | Record and event links; test_library link checks. |
| FEAT-000009 / 4 | BLOCKED | Coverage/time/freshness/conflicts visible; precise observation transport attribution incomplete. |
| FEAT-000009 / 5 | PASS | Repository-native Markdown/JSON, no external service; pilot. |
| FEAT-000009 / 6 | PASS | Regeneration pure; recovery only derived views; test_library/test_adoption. |
| FEAT-000009 / 7 | PASS | Distinct linked Library and Workspace views and context links; pilot and test_workspace. |
| FEAT-000009 / 8 | PASS | Search/filter and normal ref entry convention; test_library/test_adoption. |

## FEAT-000010 — Branch Attention & Dependency Signals

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000010 / 1 | BLOCKED | Stale/incomplete/blocked/reconciliation signals exist; true inactivity and full duplicate/supersession signals incomplete. |
| FEAT-000010 / 2 | BLOCKED | Bounded literal source and PR claims supported; complete host collection and richer relationships missing. |
| FEAT-000010 / 3 | PASS | Dependency analysis returns per-category source, time, confidence, limitations; test_reporting. |
| FEAT-000010 / 4 | PASS | Possible matches and claims separated; no clearance/deletion; test_reporting. |
| FEAT-000010 / 5 | PASS | Advisory analysis does not write; test_reporting. |
| FEAT-000010 / 6 | PASS | Focused branch intelligence, no issue tracker/scheduler/score. |
| FEAT-000010 / 7 | PASS | Recorded dependencies, blockers and overlap are surfaced; advisory graph flags unresolved targets and possible cycles. No inferred execution order; test_workspace. |
| FEAT-000010 / 8 | PASS | Historical search and advisory source pointers without root-cause inference; test_lifecycle. |

## FEAT-000011 — Owner-Controlled Non-Destructive Lifecycle Operations

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000011 / 1 | BLOCKED | Metadata operations implemented; verified native rename missing. |
| FEAT-000011 / 2 | PASS | Retirement retains exact tip/tree and ref in isolated publication; test_lifecycle. |
| FEAT-000011 / 3 | PASS | Deletion unsupported and rejected by lifecycle API; test_lifecycle. |
| FEAT-000011 / 4 | PASS | External absence preserves record and retirement context; test_lifecycle. |
| FEAT-000011 / 5 | BLOCKED | Nine-category review requirement implemented; actual provider dependency collection and rename preflight incomplete. |
| FEAT-000011 / 6 | BLOCKED | Metadata targets and expected-head transaction available; complete operation request/receipt and destination/effects checks missing. |
| FEAT-000011 / 7 | BLOCKED | External authority callback tested; actual delegated/owner permission enforcement incomplete. |
| FEAT-000011 / 8 | BLOCKED | Native rename and provider side-effect verification missing. |
| FEAT-000011 / 9 | PASS | Restrictions are metadata, no permission changes; test_lifecycle. |
| FEAT-000011 / 10 | BLOCKED | Successful isolated readback returned; durable failure and operation receipts disabled. |
| FEAT-000011 / 11 | PASS | Retirement withdraws membership; reinstatement linked, no auto participation; test_lifecycle. |
| FEAT-000011 / 12 | BLOCKED | Native identity-preserving rename not implemented; no substitute allowed. |

## FEAT-000012 — Workspace Branch Coordination & Context Routing

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000012 / 1 | PASS | One repository-local current unreleased workspace; manifest and test_workspace. |
| FEAT-000012 / 2 | PASS | Stable IDs and revision-bound scope/decision evidence; test_workspace. |
| FEAT-000012 / 3 | PASS | Membership independent of work/release/disposition; test_workspace. |
| FEAT-000012 / 4 | PASS | Scope work condition, blocker, relationship and next context in linked views; test_workspace. |
| FEAT-000012 / 5 | PASS | Advisory task query and historical Library routing; test_workspace. |
| FEAT-000012 / 6 | BLOCKED | Five release conditions and declared evidence supported; actual host release evidence collection not implemented. |
| FEAT-000012 / 7 | PASS | Explicit closure/withdrawal/reentry and outstanding scope regression; test_workspace. |
| FEAT-000012 / 8 | BLOCKED | Partial/stale refs and reports visible; actual host release refresh and concurrent/unobserved work integration incomplete. |
| FEAT-000012 / 9 | PASS | Recorded relationships, possible overlap and integration context surfaced with advisory graph; no task scheduling or merge authority. test_workspace. |
| FEAT-000012 / 10 | PASS | Shared canonical identity and views; no mandatory external integration; live pilot. |

## Gate result

70 PASS, 31 BLOCKED, 1 NOT RUN. **Full product acceptance: BLOCKED.** Do not release v0.0.1. The v0.0.0.8 pilot verifies one actual fresh installation and observation, not full product acceptance. No new adopter writes or general license grant authorized here. Required work: native rename/continuity and durable operation receipts; owner-authorized canonical migration and configurable observation; authenticated provider authority and actual release/dependency evidence; historical reachability/context; live update and distribution rights. Ordinary regression and pinned pilot verification are separate from the missing acceptance evidence.

Continuation from ee2d6f69879de8ccc867d6c99755da57a537ffc6: exact historical file/tree reads and recorded dependency graph add ordinary evidence for three criteria. Prior candidate matrix remains in Git ancestry. Native rename continuity, richer canonical context, remote reachability, automatic observation, host authority, actual provider release/operation evidence and live upgrades/migration still blocked or not run. RepoTracelith read-only ref readback on 2026-12-08 confirms canonical pilot head unchanged at 8ba608d230be85cf0e61ae4c8738899898e5fa19; project refs advanced since the pinned observation. Do not present that snapshot as current. Candidate not installed there.
