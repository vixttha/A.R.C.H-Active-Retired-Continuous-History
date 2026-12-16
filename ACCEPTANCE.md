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
| FEAT-000002 / 1 | PASS | Owner-approved fixed-name canonical generation migration preserves exact former head at arch-preserved ref, same repository identity, atomic isolated replacement, two successive generations and denied/failed migration tests; test_metadata_receipts; 48180308957. Live migration not requested/executed. |
| FEAT-000002 / 2 | PASS | Consumer README and generated navigation; pilot readback and test_library links. |
| FEAT-000002 / 3 | PASS | Installed AGENTS.md defines entry point, boundaries and repository context via manifest. |
| FEAT-000002 / 4 | PASS | Plain Markdown/JSON readable without AI runtime; installed package evidence. |
| FEAT-000002 / 5 | PASS | Generated views with canonical links, no duplicate registry; test_library and pilot. |
| FEAT-000002 / 6 | PASS | Live RepoTracelith upgrade 48177047774 and publication d83f1e266fe3d07cd1bf9924caf7130b353f1509 preserved 26 canonical records and 17 unrelated refs; isolated migration preserves prior bytes and refs; source self-adoption 48180308957. Separately approved adopter main shim is not an ordinary operation. |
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
| FEAT-000003 / 6 | PASS | Consumer README defines dimensions and transitions; revision-bound lifecycle and context decisions require externally attested authority; test_lifecycle/test_branch_context. Actual scoped owner/delegation verification: 48180308957. |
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
| FEAT-000006 / 7 | PASS | Configured hourly workflow and manual fallback installed in RepoTracelith; initial push-triggered publication 48177656766 verified. Interval/due, failed attempt, last attempted/successful and stale/partial coverage tested. Actual cron-triggered event not yet observed. |
| FEAT-000006 / 8 | PASS | Read-only GitHub adapter observes exact integration comparison and published release tag targets independently; test_github_read_adapter plus real REST comparison and empty release list in run 48173136041. No release inference. |

## FEAT-000007 — Human & Agent Lifecycle Reporting

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000007 / 1 | PASS | Connected owner identity and host admin/push readback; actual owner-triggered delegated Reporter and Approver in isolated store 48179737290 and 48180308957. Read-only access alone denied reporting, exact-request authority tests. |
| FEAT-000007 / 2 | PASS | Proposal actor, source, reason, evidence and time preserved; test_reporting. |
| FEAT-000007 / 3 | PASS | Work condition proposals do not mutate disposition; test_reporting. |
| FEAT-000007 / 4 | PASS | Conflicting/stale/incomplete reports visible; append-only review tests. |
| FEAT-000007 / 5 | PASS | Repository-local agent instructions; no mandatory model, scheduler or multi-agent runtime. |
| FEAT-000007 / 6 | PASS | Reports only append report records; no operational authority; test_reporting. |
| FEAT-000007 / 7 | PASS | Membership/release/blocker/context proposals and separate authoritative record acceptance; test_reporting and schema. |
| FEAT-000007 / 8 | PASS | Distinct Reader, Reporter, Approver, Operator boundaries; Owner-only migration. Real workflow verifies owner, run, attempt, repository, revision and exact grant; denied role escalation 48180308957; actual Operator dispatch and terminal receipt. |

## FEAT-000008 — Branch Naming & Disposition Conventions

| Criterion | Status | Evidence or remaining gap |
| --- | --- | --- |
| FEAT-000008 / 1 | PASS | Candidate prefixes distinguished from temporary conditions in distribution README. |
| FEAT-000008 / 2 | PASS | Retired/Legacy/Historical independent in schema and naming guide. |
| FEAT-000008 / 3 | PASS | Canonical record authoritative, no name-derived classification; test_core and guide. |
| FEAT-000008 / 4 | PASS | No automatic rename from temporary states; lifecycle operations reject rename. |
| FEAT-000008 / 5 | PASS | No selected prefix or bulk rename; guidance explicitly optional. |
| FEAT-000008 / 6 | PASS | Actual native Git rename in an isolated repository, durable request/readback receipt and prior-name history preserve lineage; test_rename_protocol. Live dedicated native rename and stable identity verified in 48180308957. |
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
| FEAT-000011 / 1 | PASS | Ordinary non-destructive metadata operations and retirement/reinstatement tests, guarded native GitHub execution on dedicated validation ref 48180308957; canonical generation migration separate and owner-only. |
| FEAT-000011 / 2 | PASS | Retirement retains exact tip/tree and ref in isolated publication; test_lifecycle. |
| FEAT-000011 / 3 | PASS | Deletion unsupported and rejected by lifecycle API; test_lifecycle. |
| FEAT-000011 / 4 | PASS | External absence preserves record and retirement context; test_lifecycle. |
| FEAT-000011 / 5 | PASS | Nine-category revision-bound review plus actual visible PR, rules/protection, deployments, ancestry, scoped literal scan and side-effect check 48180308957. Dedicated ref only; external consumers not exhaustive; earlier unsafe ancestry probe blocked; unknown material evidence blocks dispatch. |
| FEAT-000011 / 6 | PASS | Exact request, immutable intent and result receipts with planned blob changes and actual commit/tree/ref readback for six metadata operations; test_metadata_receipts. Actual native pre-dispatch receipt and one-use claim, revision and authority recheck and terminal receipt 48180308957. |
| FEAT-000011 / 7 | PASS | Connected owner identity checked; actual owner-triggered Reporter, Approver and Operator grants verified 48180308957. Owner-only migration accepted/denied in isolated test; delegated workflow cannot confer Owner. No provider permission changes. |
| FEAT-000011 / 8 | PASS | Actual GitHub dedicated native rename 48178203269 and integrated product rename 48180308957 preserve exact tip/tree, unrelated refs and main; visible PR, deployment and rules/protection effects checked. External consumer coverage bounded. |
| FEAT-000011 / 9 | PASS | Restrictions are metadata, no permission changes; test_lifecycle. |
| FEAT-000011 / 10 | PASS | Durable metadata request and actual success/failure/unresolved receipts, denied post-intent and interrupted intent readback tests; test_metadata_receipts. Native unresolved attempt followed by verified live result 48180308957. Terminal results immutable; unresolved metadata requires explicit reconciliation, no automatic retry. |
| FEAT-000011 / 11 | PASS | Retirement withdraws membership; reinstatement linked, no auto participation; test_lifecycle. |
| FEAT-000011 / 12 | PASS | Actual integrated native POST, exact ref absence/new tip/tree, stable identity br_d92c45d7496f45cbbffd9e5382b7bdd2, prior name, linked terminal receipt op_d71149b32d23459195bca62a7b31c372 and valid views at f81cc5eaf2b9688291c41b909ef3abb23e98029e; 48180308957. No create/delete substitute. |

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

102 PASS, 0 BLOCKED, 0 NOT RUN within ordinary scoped acceptance. **Release authorization: NOT GRANTED.** Ordinary scoped acceptance is not a release authorization. Original 102 criteria and R1 architecture are unchanged.

Continuation from 82a2ae53df470ba61356837ab11c9c41386b0928: 20 additional criteria supported by ordinary implementation evidence. Run [48173136041](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48173136041) verified exact implementation candidate `5c5771f8ea0754d7b71e4c872364d3e8f2b85126`: 120 ordinary tests, real read-only REST inventory (15 visible refs), complete open PR read (0), exact integration comparison, and release list (0). The actual pinned v0.0.0.8 pilot package was upgraded and refreshed in a temporary isolated Git clone; 26 canonical records and 14 unrelated refs preserved, both derived views valid and fresh. Live A.R.C.H ref remained `8ba608d230be85cf0e61ae4c8738899898e5fa19`; no remote mutation or authenticated user authority claim. The 12 remaining criteria require canonical migration, live publication/scheduling, real host authority, provider-native operations/effects, or uniform durable operation results. No general distribution grant or release authorization implied.

Continuation from `fef82d5b84a49c9193ef78710415a57fb3965748`: [run 48175029041](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48175029041) verifies implementation candidate `2e085b4190e39442189a77a300f796e8f7f9ff49`, 129 passing tests, guarded isolated native dispatch, synthetic GitHub native dispatch and failure/denial/replay boundaries, and actual read-only provider risk inspection. RepoTracelith had 16 visible refs; its isolated upgrade preserved 26 canonical records and 15 unrelated refs. The selected prospective rename was blocked because source ancestry in main was not established. The live canonical ref remained `8ba608d230be85cf0e61ae4c8738899898e5fa19`. No actual provider-native dispatch, owner identity authentication, schedule, migration or live upgrade performed. The acceptance count is unchanged: implementation progress is not missing operational evidence.


## Owner-authorized completion evidence

Base 9f16a06ec4b844f97b8b95fde442df78db03c632. Reference BNAI e3d8098c19b55a8bd435d1a6d9769202f45e6922, Layers 1–3, one agent and sequential lane. The 12 outstanding rows are reconciled without changing the frozen requirements. [48180308957](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48180308957) at ebd480de25026b15c0dd0fe56154fcc6144351ff: 137 ordinary tests, actual authenticated role delegation and live integrated product native rename. Source self-adoption installed 0af1359131119b16bd2ddfc1a486fdf48efb2f41 at f81cc5eaf2b9688291c41b909ef3abb23e98029e, with preserved stable identity and prior name, actual native method, complete visible ref readback and valid Library/Workspace views. The [terminal receipt](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/f81cc5eaf2b9688291c41b909ef3abb23e98029e/operations/receipts/op_d71149b32d23459195bca62a7b31c372.json) links the preceding unresolved attempt and exact native result. RepoTracelith live upgrade and separately authorized hourly shim are verified by runs 48177047774 and 48177656766, respectively. Recorded inventory is not guaranteed current after unrelated work advances. Canonical generation migration and all six metadata operation receipt paths were validated in isolated Git; no live canonical migration or generalized host-wide write exclusion asserted. Actual cron-triggered invocation NOT RUN at reconciliation; initial real publication, configurable interval and fallback are verified. Dedicated rename effect review is scoped, not exhaustive of outside consumers. General reuse/distribution rights, release decision, integration, and independent qualification are separate gates. Same-agent review only. One-time write jobs are removed from ordinary CI after their results, retaining scripts and historical commits.

## v0.0.0.10 corrective scope

Preserve all 102 original criterion identities and the historical v0.0.0.9 ordinary scoped acceptance. Subsequent audits identified receipt recovery, exact-result, publication consistency and upgrade defects. WP01–WP04 / AC01–AC16 are owner-authorized corrective engineering; no renewed full-product acceptance or live upgrade is implied. The first .10 run [48192982187](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48192982187) at `ca3d30c53d3d474b4130a48969a4ef82a0ded8f0` ran 141 tests, with one stale version assertion failing. Final candidate evidence pending.

Second candidate `71e22331b0f7deae50c0453c08f13af500c36d36`: [run 48193366673](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48193366673), job 147926669942, exact candidate verified, 144/144 ordinary tests passed. The final review adds targeted migration interruption, abnormal byte readback, predecessor-history and recording-time checks, plus common legacy transaction code. Final exact-candidate run required.

Third candidate `17867391cb6b41fb352a25de5ebc5a7d9dc3296c`: [run 48193857950](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48193857950), job 147928370267, 147/147 ordinary tests passed. Same-agent final review identified the residual public no-verifier compatibility bypass. Supported wrappers now reject it before writes; the historical internal primitives retain their isolated transaction tests. Historical supersession is explicitly tested, and predecessor pin selection uses one mapping. No live operation, architecture or schema change.


### v0.0.0.10 scoped corrective acceptance

Implementation candidate `3f3745e4026bedb541da2f389e836dd2f107a712`: [public GitHub Actions run 48194156727](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48194156727), job 147929414358, exact checkout verified, Ubuntu runner, `python3 -m unittest discover -s tests -v`: **148/148 PASS**, 74.642 seconds. Fourth candidate supersedes the preceding corrective candidates; historical evidence remains intact. Same-agent Internal Auditor reviewed exact effects, compatibility and scope. No independent or formal qualification.

| Checkpoint check | Scoped result | Evidence |
| --- | --- | --- |
| AC01 | PASS | Automatic push CI ran on .10; development version pattern read back; live-only checks remain separately conditional. |
| AC02 | PASS | 148/148 ordinary regressions, including legacy isolated transaction coverage; old version assertion updated to .10. |
| AC03 | PASS | Existing unresolved receipt reaches linked failed or verified terminal result when exact evidence is sufficient. |
| AC04 | PASS | Interrupted intent and actual effect reconciliation does not redispatch. |
| AC05 | PASS | Terminal replay rejected; original receipt bytes retained. |
| AC06 | PASS | All six supported public metadata operations share receipt-backed publication; no-verifier lifecycle/workspace public calls rejected; private historical isolated primitives not a supported host entry. |
| AC07 | PASS | Actual Git path and blob delta, exact intent ancestry, immutable unrelated bytes; generated view integrity separate. |
| AC08 | PASS | Abnormal formatting-only actual changes remain unresolved; unexpected paths and removals cannot be omitted from exact-delta checks. |
| AC09 | PASS | Historical report rejection and supersession after branch-tip advance tested through supported publication. |
| AC10 | PASS | Stale report acceptance denied before intent. |
| AC11 | PASS | Future persisted recording time denied at isolated write boundaries, with ordinary observation and metadata regressions; historical occurrence claims remain separate. |
| AC12 | PASS | Exact self-installation predecessor package upgraded in isolated fixture with preserved canonical history. |
| AC13 | PASS | Exact RepoTracelith predecessor package upgraded in isolated fixture with preserved canonical history. |
| AC14 | PASS | Successive owner-only isolated migrations and interrupted migration readback preserve prior generation and stable identity. No live migration. |
| AC15 | PASS | Exact supported source pin mapping and ordinary tampered/unsupported/drift rejection tests. |
| AC16 | PASS | Existing installation and helper guides record supported API, exact source compatibility, recovery and limitations. |

WP01–WP04: engineering implementation and ordinary validation accepted within .10 scope. Affected original evidence includes FEAT-000002 / 1 and 6, FEAT-000005 / 1 and 6, FEAT-000007 / 2, 4, 6 and 8, and FEAT-000011 / 6 and 10; associated lifecycle/workspace publication regression coverage is retained. No new canonical criteria, full-product reacceptance, or production release assertion. The original 102 criterion rows and prior acceptance history remain unchanged.

Residual limits: reconciliation requires provable intent/effect and unrelated-ref evidence; unresolved evidence stays contained, never fabricated or redispatched. Pending metadata must be reconciled before upgrade or independent view recovery; cross-version recovery of an already-stuck older pending operation is not established. Legacy private isolated primitives are not host authorization boundaries. Generalized authenticated host operations, current scheduled observation, resource and workspace improvements remain later scope. No external installation mutation, main integration, release, advanced qualification or .11 work. Documentation-only closure records this exact implementation evidence and receives ordinary CI independently; the implementation candidate remains immutable.

## v0.0.0.11 — Authority & Operational Reliability

Owner-approved corrective scope WP05–WP07 and AC01–AC16; source baseline `5d3061a4731a11e468e69d8708eb54df33f1a259`; BNAI v0.0.0.4.1 `8b92d4b1690fc768b7746866d775e5c2982a813a`. Preserve R1, all 102 frozen criteria, canonical schemas, licensing and history. No main or external installation changes, release, formal qualification or .12.

Exact implementation `9b62e71ba331d18b3d1d383098308e988dd26053`: [run 48214741171](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48214741171), job 147999577438, GitHub-hosted Ubuntu, exact checkout, `python3 -m unittest discover -s tests -v`: **156/156 PASS** in 62.430 seconds. Actual authenticated owner-triggered workflow role validation also PASS: isolated observation Operator, separate Reporter/Approver grants, Reporter escalation denied, two metadata receipts, no live project metadata mutation. This is a push event, not a scheduled event. Direct authenticated-user adapter is covered by synthetic transport tests; no fresh live user credential qualification asserted.

Evidence progression: initial [48213864592](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48213864592) 148/148 in 165.043s; [48214169641](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48214169641) 148/148; [48214268992](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48214268992) 155/155; [48214406360](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48214406360) 155/155 in 53.173s and actual workflow role validation PASS after bounded batch blob reads. [48214571300](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48214571300) 155/156, one simulated-clock error (observation predates real-time configuration history). Corrected fixture clock, without weakening chronology, and reran exact implementation successfully. All evidence retained.

| Checkpoint check | Scoped result | Evidence |
| --- | --- | --- |
| AC01 | PASS | Manual and configured observation require exact Operator verification; supported metadata paths retain .10 verification. Shared isolated publication. |
| AC02 | PASS | Synthetic authenticated-user adapter and actual owner-triggered workflow Operator, Reporter and Approver; distinct roles and escalation rejection. |
| AC03 | PASS | Timed attestations reject expired/revoked grants; scope and host permission rejection; revocation between collection and publication denies write. Minimal legacy attestation depends on trusted host's current grant check. |
| AC04 | PASS | Observation existing provenance reference retains public-safe authority, actor and exact payload digest; canonical prior bytes preserved. |
| AC05 | PASS | Read-only health available despite default-branch drift; actual write restrictions separate; no default migration or access bypass. |
| AC06 | PASS | Aligned UTC windows tolerate early/late invocation relative to minute 17; old elapsed mode remains optional. |
| AC07 | PASS | Isolated scheduled-window invocation rejects duplicate/stale head; simulated interruption after actual Git transaction readback failure does not republish within slot. |
| AC08 | PASS | Failed/partial evidence and last complete observation retained; missed complete windows advisory; no fabricated provider event. Bootstrap requires first complete inventory for stable system identity. |
| AC09 | PASS | Package/view integrity, freshness, actual isolated project-ref drift and default status separate; saved views label live status unverified. |
| AC10 | PASS | Explicit authorized manual refresh works independently of interval activation. |
| AC11 | PASS | Exact .10 package upgraded in isolated fixture; stale workflow source/blob pin yields repin_required; matching pin does not authorize activation. Actual live shim repin NOT RUN. |
| AC12 | BLOCKED | Actual schedule-triggered execution of corrected .11 not established. Fresh read-only API checks found zero schedule-triggered runs in source and existing pilot. Default-branch/external installation mutation prohibited by assignment; push/fixture evidence does not satisfy this check. |
| AC13 | PASS | Routing builds one Library projection, equivalent Library results and unchanged canonical digest; bounded batch tree read removes per-small-blob subprocess. |
| AC14 | PASS | Git command timeout, prechecked blob/tree entry/byte bounds, exact batch header/byte readback, simulated resource failure preserves refs. No hard total disk/process-tree quota claimed. |
| AC15 | PASS | Representative fixture 42 branches and six observations; canonical digest unchanged; measured separate reads 0.017288s vs shared route 0.009107s, one Library construction rather than two. Single-run illustrative measurement, not universal speed guarantee. |
| AC16 | PASS | 156/156 ordinary tests and actual isolated authenticated workflow validation PASS at exact implementation; .10 148-test baseline retained. |

**Disposition: 15/16 scoped checks PASS; AC12 BLOCKED. WP05 and WP07 ordinary engineering accepted; WP06 implemented and validated in isolated scope, live scheduled witness outstanding. v0.0.0.11 not fully accepted.** Affected original criteria include FEAT-000001 / 3, FEAT-000002 / 6, FEAT-000005 / 1, FEAT-000006 / 1–8, FEAT-000007 / 1 and 8, FEAT-000009 / 4 and 6, FEAT-000011 / 6, 7 and 10, and FEAT-000012 / 5. Original acceptance rows are historical and remain unchanged; no renewed full-product acceptance.

Same-agent Internal Auditor reviewed authority boundaries, exact Git effects, timing, resource handling, compatibility and scope. Corrected repeated Git subprocess cost and fixture chronology; no independent qualification. Residual limitations: host callbacks are trusted; actual external revocation enforcement depends on current host grant state, provider-wide writer exclusion not supplied, scheduled delivery best-effort, cross-version recovery of already-stuck older metadata remains unverified. Existing live shims remain on older pins; corrected scheduled behavior is not active there. No main/installation modifications or release. AC12 requires specifically authorized live schedule integration and actual schedule-event readback, or explicit owner-approved scope deferral. This documentation-only record captures the exact passing implementation and receives ordinary CI independently.

### Owner-approved scope reconciliation — .11 closure

The owner explicitly approved deferring **AC12 (genuine scheduled execution witness) to v0.0.1 integration**, reconciling .11 and completing its existing development checkpoint without modifying main or external installations, merging, publishing or beginning .12. The prior 15/16 result, AC12 BLOCKED finding, failed and passing runs and all 102 original criterion rows above remain intact as historical evidence. This decision supersedes only the .11 completion disposition, not the implementation or original requirements. BNAI reference for closure: v0.0.0.4.2 at `33fceda1c09f009c7143438907e44e46d1795d2e`; Layers 1–3 and the one-agent sequential workflow retained.

The exact prior closure `8af61cfaac40444ce9655bab9f303a9da4d27b0d` passed [public runner 48215020152](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48215020152), job 148000517698, exact checkout, `python3 -m unittest discover -s tests -v`: 156/156 PASS in 44.561 seconds. Actual isolated authenticated workflow delegation also PASS; Operator observation, distinct Reporter and Approver grants, escalation denied. Push-triggered evidence remains distinct from a schedule event.

| Reconciled scope | Result |
| --- | --- |
| AC01–AC11, AC13–AC16 | 15/15 PASS — accepted ordinary engineering scope |
| AC12 | DEFERRED by owner to v0.0.1 integration; genuine witness NOT RUN |
| WP05–WP07 | Complete within revised .11 engineering scope |

**Head disposition:** .11 implementation and revised scoped acceptance complete, subject to ordinary CI at the documentation reconciliation commit. AC12 is neither PASS nor waived from the product integration scope. The required future witness is an actual authorized GitHub schedule event against the corrected installed package and matching workflow pin, with exact event/run/revision and observation publication/readback evidence; a manual dispatch, push, simulation or older package event is insufficient. No live mutation is authorized by this deferral. Retain the original criterion and this explicit handoff in the existing acceptance record for v0.0.1 integration. Residual technical limitations stated above remain unchanged. This is not full-product acceptance, release authorization, or permission to begin .12.

## v0.0.0.12 — Product & Governance Consolidation

Owner-approved WP08–WP12 / AC01–AC20 from integrated .11 baseline `e2e3e49a8d69d4194dbab64f1649d8aebdc3145e`; BNAI v0.0.0.4.3 `38a31d160a3d6050b7e878a9123c6e0e36dcdf97`. One sequential agent; Layers 1–3 only. Preserve both pillars, all twelve feature identities, 102 original criterion identities/wording, R1, nine schemas, license, canonical history. Ordinary public runner validation, no merge, release, external installation or v0.0.1 implementation.

Exact implementation `f39abac11f2ba3175675f1ccbec1a4bc88ae0efe`, [run 48222023189](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48222023189), job 148024322437, GitHub-hosted Ubuntu, exact checkout, `python3 -m unittest discover -s tests -v`: **161/161 PASS** in 72.065s. Actual authenticated owner-triggered workflow validation also PASS, with verified Operator observation, separate Reporter/Approver grants, denied escalation, two isolated metadata receipts and no live project mutation. Baseline .11 main run 48219479324 passed 156/156. Five new test methods; original tests retained, version assertion advanced.

Earlier evidence retained: [48221344555](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48221344555) 154/156 (empty result fields broke existing search shape); [48221508763](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48221508763) and [48221661693](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48221661693) each 158/160 (legacy absent timestamp and synthetic evaluation before actual receipt time). Corrected both without inventing timestamps or weakening chronology. [48221774515](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48221774515) 161/161 and actual isolated delegation PASS; [48221909959](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48221909959) 161/161 and actual delegation PASS after status decision links and membership indexing. Final review distinguishes the participating selection establishing an obligation from a later unresolved selection; final run above passes. No failed evidence removed.

| Checkpoint check | Scoped result | Evidence |
| --- | --- | --- |
| AC01 | PASS | Shared _advance_scope_obligations transition reused by validator and projection. Original release/exclusion semantics retained. |
| AC02 | PASS | test_omitted_outstanding_scope_stays_visible_and_routable; newer scope does not erase older obligation; unresolved decision retains original participating decision link. |
| AC03 | PASS | Derived current/outstanding/unresolved/historical/released/withdrawn labels; original immutable release_condition retained, no inferred release. test_historical_scope_search_separates_release_and_withdrawal and existing mixed/reentry/legacy tests. |
| AC04 | PASS | Existing release closure and exclusion tests retained; test_provider_release_evidence_for_omitted_outstanding_scope marks contradiction unresolved without changing accepted membership. |
| AC05 | PASS | workspace_relationship_analysis includes current, unresolved and historical scope claims; only current participating scopes and supported targets enter advisory dependency-cycle analysis. Existing cycle and new omitted-scope edge assertions. |
| AC06 | PASS | search_library and historical_context include recorded scope content, IDs, revisions, status and exact record/decision paths; historical search regression. No source-code search asserted. |
| AC07 | PASS | route_workspace exposes outstanding continuation, blocker and scope evidence; optional unresolved rows and separate Library matches. Scope status decision paths identify the actual recorded basis. |
| AC08 | PASS | test_route_and_history_pagination and existing deterministic Library pagination/input rejection; independent branch row windows, counts and next offsets. Nested canonical history not silently truncated. |
| AC09 | PASS | Historical matches remain advisory, not current assignments or permission; withdrawn/released scope search and route separation tested. |
| AC10 | PASS | Workspace format 2 renderer exposes purpose, disposition, completion, integration, tip, scope status, blockers, continuation and exact canonical links; existing reproducibility/escaping/link assertions retained. |
| AC11 | PASS | Existing helper and consumer guides reconciled to supported observation, search, receipt, authority and provider boundaries. |
| AC12 | PASS | Existing installation guide matches exact predecessor allowlist, upgrade and derived-view recovery; actual old runtime upgrade, view verification and prior-format handling tested. This .12 AC12 is documentation, not the deferred .11 schedule witness. |
| AC13 | PASS | VERSION advanced to .12; prior DEVELOPMENT and ACCEPTANCE bytes preserved by append, prior README/guide revisions retained in Git. Existing version/readme/pinned baseline assertions pass. |
| AC14 | PASS | Reopened all twelve canonical feature records at Provenistem eb954e2879a525a0e94e3cdb99bdded6b3832aba; same identities and ref. |
| AC15 | PASS | 102 exact ordered criterion identities match original acceptance rows; original wording and evidence retained. Current scoped evidence reconciliation below; not blanket renewed live/release acceptance. |
| AC16 | PASS | R1 branch c6f57e665445f9324ffa031ac5faef495fd64816 unchanged, all nine schema blobs and license unchanged against .11, exact license hash test. No new canonical paths/fields. |
| AC17 | PASS | test_exact_11_upgrade_from_actual_predecessor_runtime loads the genuine .11 core/storage/package from pinned source, installs isolated, publishes actual receipt-backed workspace decision, verifies old view, upgrades, preserves prior tree, canonical record bytes and stable identity; new format 2 verified and historical receipt independently read back from actual old commit/tree. All earlier predecessor/tamper/recovery tests retained. |
| AC18 | PASS | 161/161 ordinary regressions and actual isolated authenticated workflow validation on exact implementation in run 48222023189. No advanced qualification. |
| AC19 | PASS | Same-agent Internal Auditor reviewed shared transition semantics, legacy formats, selection vs obligation provenance, unresolved release evidence, advisory graph/search, prior-format view handling, exact receipt compatibility, source/permissions/scope. Corrections rerun successfully; no independent reviewer claimed. |
| AC20 | PASS | Owner-approved .11 AC12 genuine schedule witness remains explicitly deferred to v0.0.1 integration. Exact candidate and release obligations below; no live repin or activation performed. |

### Frozen requirement evidence reconciliation

Canonical source: [twelve records at eb954e2879a525a0e94e3cdb99bdded6b3832aba](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/tree/eb954e2879a525a0e94e3cdb99bdded6b3832aba/provenistem/features/records). Architecture source: [R1 traceability](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/blob/c6f57e665445f9324ffa031ac5faef495fd64816/architecture/TRACEABILITY-R1.md). All twelve canonical JSON records were read; ordered criterion IDs were compared with all 102 historical rows above, exactly matching without omissions or duplicates. Original historical results are not rewritten. The following ranges account for every original row, carrying prior evidence forward where its claim and implementation remain applicable and adding the .10–.12 corrective evidence. All referenced ordinary suites ran at the exact .12 implementation. Historical live runs remain historical, not new live .12 witnesses.

| Original feature / criteria | Scoped evidence reconciliation |
| --- | --- |
| FEAT-000001 / 1–7 (7) | test_core, test_library, test_observation_provenance, test_github_read_adapter, test_workspace; prior provider/pilot inventory readback retained. Shared inventory and no inferred membership retained; visible coverage remains limited to authorized source. |
| FEAT-000002 / 1–8 (8) | test_adoption, test_metadata_receipts, test_library and guides; exact prior package pins and genuine .11 isolated upgrade, fixed canonical ref/migration preservation, both generated views, existing .9 pilot/self-install evidence. Live canonical migration remains NOT RUN; no generalized adoption claim. |
| FEAT-000003 / 1–9 (9) | test_lifecycle, test_branch_context, test_observation_provenance, test_workspace; independent dimensions and integrated-but-unreleased state retained; derived scope status does not replace classification or authorize provider protections. |
| FEAT-000004 / 1–8 (8) | test_core, test_rename_protocol, test_branch_context, test_history_sources, test_reporting, test_workspace; .12 historical/outstanding scope search and exact decision links supplement continuation context. Stable IDs and original native rename evidence retained. Reachability and claim authority remain separate. |
| FEAT-000005 / 1–9 (9) | test_lifecycle, test_branch_context, test_history_sources, test_rename_protocol, test_library; .10 chronology and exact receipt corrections plus .12 historical context pagination. Recorded and occurrence chronology stay distinct; no source backup guarantee. |
| FEAT-000006 / 1–8 (8) | test_core, test_observation_provenance, test_configured_observation, test_github_read_adapter, test_workspace; .11 window/health/authority and .12 omitted-scope release contradiction tested. Criterion 7 ordinary configurable invocation/manual fallback supported; genuine corrected cron event remains deferred .11 AC12, NOT RUN, not a renewed live schedule pass. |
| FEAT-000007 / 1–8 (8) | test_reporting, test_metadata_receipts, test_github_read_adapter and current actual isolated workflow delegation; separate claims, accepted decisions and execution grants. Live credential/revocation generalization not asserted; trusted host grant required. |
| FEAT-000008 / 1–7 (7) | Existing classification/naming guides, test_core, test_lifecycle, test_rename_protocol and historical dedicated live native rename. No prefix policy, automatic rename, deletion or new provider mutation. |
| FEAT-000009 / 1–8 (8) | test_library, test_workspace, test_adoption, test_observation_provenance; format 2 derived Workspace with exact scope/decision links, purpose/work state, old format regeneration; Library remains canonical-derived and shared. No extra registry/UI. |
| FEAT-000010 / 1–8 (8) | test_reporting, test_github_read_adapter, test_branch_context, test_workspace, test_history_sources; advisory unresolved/historical relationships and scope search now visible. Historical provider probes retained; no exhaustive dependency scan, automatic clearance or integration order. |
| FEAT-000011 / 1–12 (12) | test_lifecycle, test_rename_protocol, test_github_native_dispatch, test_metadata_receipts, test_adoption; .10 recovery and byte-exact receipt checks, .11 verified role/observation, .12 old receipt verification after actual isolated package upgrade. Prior dedicated live native rename remains scoped. Host-wide exclusion and generalized side-effect coverage not asserted. |
| FEAT-000012 / 1–10 (10) | test_workspace, test_github_read_adapter, test_adoption; shared replay preserves omitted obligations, distinct release/withdrawal, unresolved release evidence, searchable historical scopes, bounded route pagination and advisory relations. No inferred membership, task scheduling, merge or release. |

Total: 12 features, 102 original criteria reviewed; scoped ordinary evidence reconciled. No new canonical requirements. No full live-product or release acceptance claimed. .11 AC12 deferred obligation survives unchanged.

**Head disposition: 20/20 scoped .12 checks PASS at exact implementation; WP08–WP12 engineering accepted, subject to ordinary CI at the documentation closure.** No actionable in-scope implementation defect remains in tested scope. First-functional-release handoff: select exact candidate after owner-authorized .12 integration; verify intended standalone installation/upgrade and matching shim pin on the authorized host, obtain the actual schedule-triggered event and observation publication/readback for deferred .11 AC12, reconcile any remaining integration evidence, verify actual main and obtain separate publication/reuse authorization. Existing limits remain: trusted host callbacks, no host-wide writer exclusion, best-effort scheduling, no strict total runner disk/process-tree quota, older already-pending metadata cross-version recovery unestablished, no exhaustive external consumers or live canonical migration claim. Ordinary engineering acceptance is not formal qualification. No external installation, main mutation, merge, publication or v0.0.1 work authorized here.

## v0.0.1 first-functional-release candidate

Owner-approved design and build only, exact integrated scheduling baseline `0c9629037be9e15a74422804e0c9c7dce9fa163c`. The [live configuration activation](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48275530669) verified the .12 pin, actual authenticated owner-triggered Approver grant, policy receipt and fresh remote readback at `e0f0f896d3a151a7c2d5e7efa5d389fa7bced276`; 213 immutable history paths and 26 other refs retained by activation. The [post-integration run](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48275530819) passed 161 ordinary regressions and actual isolated delegated authority. Phase VI and freeze evidence: runs 48266182205, 48275013843 and 48277280097. No original acceptance row rewritten. .11 AC12 is NOT RUN at candidate planning (no schedule event observed); activation push does not satisfy it. New exact .12 predecessor upgrade and candidate checks require actual CI. Live canonical migration, generalized provider-side effect coverage/exclusive writers and older already-pending cross-version recovery remain unestablished. Same-repository adoption evidence is scoped; PolyForm Strict licensing remains unchanged. Candidate source integration, live .12 → .1 upgrade and corresponding shim repin, publication/reuse approval and any later qualification are separately bounded. No release or blanket live qualification asserted. See DEVELOPMENT.md for bounded WP01–05.

## Current v0.0.1 acceptance boundary — owner-approved Option C

This section supersedes prior recurring-schedule acceptance dispositions, not original acceptance criteria or historical evidence. The prior .11 AC12 cron witness is historically NOT RUN; it is superseded, not counted as passed. Original FEAT-000006 criterion 7 explicitly leaves trigger/schedule mechanism as an architecture decision; it remains unchanged. A.R.C.H provides externally callable authorized observation and manual fallback, coverage/freshness/provenance and prior-fact preservation. It owns no recurring schedule, timer, unattended snapshot publication or scheduler dependency. Actual owner-approved retirement [run 48279212634](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48279212634) restored manual mode, verified no-write configured invocation, and disabled the historical workflow, canonical `905c3e593a3fa572beaf45103c1a0040a6320bef`. The preceding exact candidate run 48278284925 passed ordinary regression and real-installation isolated .12 upgrade (243 canonical records, 57 receipt readbacks, 15 package files). New acceptance is exact candidate CI plus actual-installation isolated upgrade, independently invoked observation and no-write denial/manual compatibility. Existing source and package history retained. Separate live upgrade and main integration remain owner-authorized; no scheduler reactivation, new feature, release or advanced qualification. Live canonical migration, generalized provider effects/exclusive writers and prior pending cross-version recovery remain explicitly unestablished.

### First-functional-release engineering evidence and integration handoff

Exact previous Option C candidate `a8e313a33da3b8ad9c35364c01b2d70c651444af` passed [run 48279600561](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48279600561) (job 148218310168): 161/161 ordinary tests, actual authenticated isolated Operator/Reporter/Approver delegation and denied escalation, isolated .12-to-v0.0.1 upgrade on `905c3e593a3fa572beaf45103c1a0040a6320bef` retaining 245 canonical records (excluding the two source-revision identity fields), 58 verified metadata receipts, 15 exact package files, nine original schemas, authorized external observation of 28 refs, manual-mode configured no-op and denied invocation no-write, catalog `c1b5d4461afd900fb211413ce63cd336f233f761` with 12/102 preserved and native check/build/check. Catalog subsequently published and read back on the permanent Provenistem branch. The source repository's historic hourly workflow remains disabled_manually and the installed policy manual. This is scoped ordinary acceptance, not live upgrade or public release. The final source review corrects stale status/navigation and verifies the exact proposed main state in a disconnected clone; actual main CI will exercise the same checks on the approved integration commit. Main integration and production readback are pending; current Workspace context must be refreshed with exact current work, retaining previous scope obligations and historical blockers rather than silently overwriting them. Release boundary: supported repository-local observation/library/workspace/authorized operations under existing contracts; no general installation/distribution permission, live canonical migration or generalized provider atomicity/side effects/exclusive writers or pending cross-version recovery claim. Prior .11 AC12 is superseded (historical NOT RUN). No release until owner separately approves exact production state and applicable reuse terms.

## v0.0.1.1 — Practical Adoption Baseline acceptance

v0.0.1 exact main `b56ebfbe5a4e7e6e727f0f6798f5632c904a82fa` integrated; actual main run 48281712927 passed 161/161, and live adoption run 48282221783 passed package verification and on-demand Workspace readback at `cb3d3a05eb6f2e6b567ae492ec07378cbe89b255`: 28 visible refs, 65 metadata receipts verified, 217 immutable prior paths preserved, manual observation, no scheduler, no release. This supersedes the earlier pending-production status for that exact version only. Current v0.0.1.1 lane [issue #2](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/2), eight bounded WPs and ten scoped checks in DEVELOPMENT.md. Original 102 criteria and 12 features stay frozen; current catalog `c1b5d4461afd900fb211413ce63cd336f233f761`. Actual findings: branch context revision status not shown in Library, earlier blockers indistinguishable from current ones in Workspace text, revision-bound continuation hidden in canonical context, technical entry and upgrade path, exact .1 predecessor not supported. Candidate modifies navigation and renderer only, exact predecessor compatibility and ordinary tests; no membership inference or new schema. Current validation is required on exact candidate. No formal adoption qualification, general distribution, live new-package upgrade, merge or release claim. Prior .11 AC12 remains historically NOT RUN, owner-superseded.

### Actual first implementation results and final catalog reconciliation

Run 48285040940 / job 148237327774 at `e6f768ba3d2b7ed58a2cb1df10440532e92ab821` passed all 161 ordinary regressions, real owner-triggered isolated delegation, actual-repository isolated entry/upgrade/continuity/fast-forward preview and native .32 validation. AC01–10 supported within ordinary engineering scope: 274 prior canonical records preserved, 65 historical receipts verified, 29 observed refs, three prior scopes preserved, two new isolated receipts, current lane routable after explicit decisions, no inferred membership or write from manual configured/denied invocation, 15 exact package files, nine unchanged schemas, 12 original features/102 criteria. Proposed catalog evidence commit `7a00c625386f68b79ae0f4fa4d63cd34b19ca741` appends one evidence item to each of the master idea and six existing feature records without changing any other record field, status or decision. Final exact-candidate CI must verify the delta and native indexes before catalog publication. No actual main integration or live candidate upgrade follows from the rehearsal. Unresolved memberships and older blockers remain evidence, not silently resolved. Checkout Node20 deprecation warning remains non-blocking under host Node24. Internal Auditor is same-agent, not independent qualification.

## v0.0.1.2 — Repository Library Intelligence

Prior v0.0.1.1 operational acceptance established by actual main CI 48286684304, live adoption 48286965351 and final closure 48287997518 at `873ed7f9c64162cd61c98f6e46b13ea47d7a0481`; 29 refs, 77 receipts, manual observation, issue #2 closed. Current issue #3, AC01–12 in DEVELOPMENT.md. Scope: exact recorded branch intelligence and optional search presentation, pinned checkpoint evidence and isolated context/lifecycle reconciliation, .1.1 predecessor compatibility. No canonical schema, license, feature, acceptance-string, membership inference, scheduling or release change. Candidate evidence required; actual .1.2 live adoption NOT RUN until owner integration approval.

### Ordinary implementation evidence

Run 48292203597 / 148262300351 at `e5b178f4c465a6bfb979d486be50f415c51348be` passed 162 tests, actual identity audit and isolated upgrade/context/lifecycle/search/continuity checks, 322 preserved canonical records, 77 historical receipts, 13 new isolated receipts, 12 contexts, 11 ancestry-backed relationships, 30 refs, five preserved scopes, nine schemas, 15 package files, manual policy and native frozen 12/102. No unauthorized classification, source/branch ref effects or release. Catalog evidence candidate `389eb46c34a2705b4bef6e798796118291664611` contains six append-only entries; final exact-source CI verifies this delta and original frozen criteria. Final objective-heading refinement and actual-main compatibility require exact candidate rerun. Same-agent Internal Auditor; no formal qualification claim. G6–G8 pending separate approval.

### v0.0.1.2 production closure (historical append)

Integrated source f8325416758a4b7e58fd7eb670bef5b997fd7285, [main run 48297185253](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48297185253): 163/163 ordinary tests, exact source and catalog verification. [Live adoption run 48298044301](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/48298044301): permanent A.R.C.H head e30488bfe3094e871df4e3bb8ffe0d7d9d7f7cf6, 292 immutable paths retained, 96 historical receipts verified, 29 unrelated refs preserved, manual mode. [Issue #3 closure](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/3#issuecomment-7550620433). Historical G7–G8 complete; release NOT_ASSERTED. Re-running the original Library rehearsal on the advanced live installation is not a valid replay. The .1.3 candidate separates historical input from current health. No new tests or release evidence asserted by this append.

### v0.0.1.3 candidate

Approved [issue #4](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/4), WP01–08 and AC01–16. Validation pending; no G5 acceptance yet.

### v0.0.1.3 production closure (historical append)

Exact main 65cc1633844b2ce98b6308d41a3623e4935e5893; [main CI 49302740703](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49302740703) 166/166 ordinary and 166/166 isolated preview tests. [Production run 49304259798](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49304259798) final canonical 68bea83ec91424647d9ea1bbe6517d70676879d2, 387 records retained during upgrade, 356 immutable history paths, 101 metadata receipts (96 prior + 5 new), 31 observed refs, 6 prior scopes retained, 3 completed integrated unreleased scopes, manual Option C. [Issue #4 closure](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/4#issuecomment-7701657215). G1–G8 historical PASS; release NOT_ASSERTED.

### v0.0.1.4 candidate

[Approved issue #5](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/5), WP01–08 and AC01–18. Validation pending; no G5 acceptance yet.

### v0.0.1.4 main-validation correction (December 15 UTC / December 14 EST)

Exact initially integrated candidate aee3461c87016cbb3d70733f17ea4f6a40e06586 remains in main ancestry. [Actual main run 49436098540](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49436098540) failed 9 of 169 ordinary tests when fixed December 8 observation fixtures crossed the seven-day freshness threshold. G7 validation failed; G8 not run. Correction is restricted to fixture time, explicit seven-day stale denial regression and historical replay harness. No runtime package, policy, source eligibility or freshness threshold change. New exact candidate requires separate owner authorization before advancing main. Final evidence recorded in issue #5 after execution.

Correction run [49436648858](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49436648858) passed 170 ordinary tests and authenticated authority, but its original historical preview reported one chronology error in the cross-runtime adoption fixture because only one runtime's clock was virtualized. Restrict the historical fixture clock to the two affected original test classes; the complete original suite still runs, other tests use real time, and all assertions remain unchanged. Final candidate acceptance pending exact rerun.

## v0.0.1.5 — Lifecycle Operations Maturity (Issue #6)

Owner-approved WP01–08 / AC01–18; G1–G5 only, baseline `6bb1751735a116a28b05ff08e76f691974eb199a`, installation `a3076c941ed1870fe3e09effeabc85328733d3f5`, catalog `389eb46c34a2705b4bef6e798796118291664611`. Preserve R1, Option C, all nine schemas and frozen twelve features / 102 criteria. No live lifecycle operations or classifications, external writes, integration, release or advanced qualification. Prior .1.4 failed main run 49436098540 remains history; corrected main run 49463427596 and production adoption run 49464409071 succeeded, issue #5 closed. The old failure was a time-relative fixture defect, not permission to weaken freshness checks.

See [Issue #6](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/6) for the approved milestone criteria. Candidate verification must include historical replay, current readback, exact isolated predecessor upgrade, focused lifecycle regressions, preview regression, receipt verification and native frozen catalog validation. All new acceptance results remain NOT RUN until actual exact-candidate evidence.

Candidate audit correction: the prior historical driver imports sibling verifier modules, so the replay bootstrap explicitly adds the pinned prior script directory. Current installation readback remains separate from the pinned rehearsal; future post-adoption main verification may read the candidate installation without substituting it for the historical predecessor fixture. Exact-candidate CI still required.


## v0.0.1.5 production closure (historical append)

Exact main 078c1d74e4d9a4ca225a83d175fa3f725b57eaaf; [main CI 49482125201](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49482125201) 173/173 ordinary and 173/173 preview. [Production 49484545154](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49484545154) final canonical 2c9b8d48a5cbf189f99d921d9418c703518cf1ef; 431 records preserved at upgrade, 398 immutable history paths, 109 verified metadata receipts, 110 requests/111 receipt records, 33 observed refs, eight prior scopes unchanged, manual Option C, zero pending or new lifecycle/membership decisions. [Closed issue #6](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/6#issuecomment-7726795604). G1–G8 historical PASS, release NOT_ASSERTED.

## v0.0.1.6 — Human & Agent Usability

Owner-approved [issue #7](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/7), WP01–08/AC01–18, G1–G5 only; exact base 078c1d74e4d9a4ca225a83d175fa3f725b57eaaf, installation 2c9b8d48a5cbf189f99d921d9418c703518cf1ef, catalog 389eb46c34a2705b4bef6e798796118291664611. Improve existing human and agent navigation, preserve all schemas, APIs, records, Option C and R1. No merge, production adoption, classification, live lifecycle operation, new canonical schema, mandatory CLI/MCP, hosted dashboard, external write or release. Execution checks NOT RUN until exact candidate evidence.


## v0.0.1.7 — Operational Reliability

Owner-approved [issue #8](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/8), WP01–08/AC01–18, G1–G5 only. Baseline d0db55309d899c062eabe78b4e20bd6f1c1d0b83; installed 7f66b154c5e0e434ca9479876187430de062bda3; Provenistem 389eb46c34a2705b4bef6e798796118291664611. Prior .1.6 main CI [49492553866](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49492553866) and production [49498938883](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49498938883) passed; 175 ordinary + 175 preview tests, 446 prior records preserved at upgrade, 412 immutable history files, 112 verified metadata receipts, 34 observed refs, 8 prior scopes, 113 requests/114 receipts, zero pending; [closure](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/7#issuecomment-7729151943). Preserve all original requirements, R1, manual Option C and history. No new schemas, automatic retry, live lifecycle action, classification, external write, merge or release. Candidate checks NOT RUN until actual exact execution. Older failure evidence remains historical. Scope is bounded ordinary reliability, not advanced qualification.

## v0.0.1.7 — Verified production closure

Exact v0.0.1.7 production baseline `bb83501c4519a69084a02c4f88edb57e5949c197`: [main CI 49645087498](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49645087498), 178 ordinary and 178 isolated preview tests; [adoption 49650122845](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49650122845), permanent head `6ea952716d6e43541179594082b04485fb0f7d31`; [closed issue #8 and G8 evidence](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/8). At the .1.7 upgrade, 426 history/evidence files and 461 non-metadata canonical records from .1.6 were preserved. .1.7 appended 15 records (one branch, seven events, one observation, three requests and three receipts), giving the current .1.7 baseline 478 canonical files (476 excluding manifest/repository), 35 observed refs, 116 requests, 117 receipt records, eight scopes and eleven memberships, zero pending, manual Option C. Four participating and 31 unresolved; no inferred membership or public release.

## v0.0.1.8 — Product Consolidation

Owner-approved [issue #9](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/9), WP01–08 and AC01–20, G1–G5 only. Exact base above; R1 c6f57e665445f9324ffa031ac5faef495fd64816; Provenistem 389eb46c34a2705b4bef6e798796118291664611; frozen eb954e2879a525a0e94e3cdb99bdded6b3832aba. Preserve nine schema bytes, existing APIs, all 102 ordered criteria, immutable evidence, historical drivers, manual Option C. Initial run 49701341790 remains preserved below as a historical failure checkpoint; its G3–G5 non-acceptance applied only to that run. The corrected implementation candidate `2ac8dffcfdb650ed1c57c81f427cb35f6d26dfe2` passed G5 in run 49921445838, and documentation-only follow-up `8971d963bd1ee9478603aa5ebf790cb530103e44` passed full validation in run 49928478367. The final documentation consistency correction remains within the same approved scope; the exact current branch tip and final validation are recorded in issue #9. G5 is accepted for merge review only. No main merge, permanent catalog writes, live lifecycle, external writes, advanced qualification or public release. See [consolidation evidence and dispositions](CONSOLIDATION.md).


### v0.0.1.8 historical execution evidence — run 49701341790

Candidate: 228188a5888666650a738616995c6e41707d5837.

- Ordinary regression suite: PASS, 178/178 tests, 78.377 seconds.
- Authenticated workflow authority: PASS.
- Historical replay: FAIL; the nested v0.0.1.2 subprocess exceeded its 360-second timeout.
- Isolated integration preview, candidate upgrade, native Provenistem checks and exact 102-criterion comparison: NOT RUN.
- G3–G5: NOT ACCEPTED from this run.

The failure demonstrates that the recursive historical verification arrangement exceeded its bounded execution time. It does not establish a product defect in the historical v0.0.1.2 milestone.

### v0.0.1.8 corrected-candidate attempt — run 49904926252

Candidate: 88f304af31ae165a2290b867a4ee592a20cce14b.

- Ordinary regression suite: PASS, 186/186 tests, 85.191 seconds.
- Authenticated workflow authority: PASS; two isolated metadata receipts; no live project metadata mutation.
- Product Consolidation: FAIL at the predecessor audit. The .1.7 package's exact fifteen pinned package blobs passed, but a broader directory check incorrectly counted distribution documentation as package files.
- Remaining fourteen predecessor packages, historical replay, isolated upgrade, native Provenistem checks and exact 102-criterion comparison: NOT RUN.
- G3–G5: NOT ACCEPTED from this run.

The verifier assertion is being narrowed to the exact package allowlist. This is a verifier defect, not evidence of a predecessor package defect.

### v0.0.1.8 coordinator attempt — run 49905575229

Candidate: 03a96c6ea0b0fb7fc4e9f63284e7ed0560c143ea.

- Ordinary regression suite: PASS, 186/186 tests.
- Authenticated workflow authority: PASS.
- All fifteen predecessor packages: PASS; 225 exact package-path blob comparisons, including all nine schemas.
- Historical replay: FAILed before the first stage because the coordinator passed an eleven-field dictionary to a helper requiring the exact twelve-field pinned stage tuple.
- Historical stages, isolated upgrade, preview, native catalog checks and exact 102-criterion comparison: NOT RUN.
- G3–G5: NOT ACCEPTED from this run.

The package audit now passes completely. The remaining issue is a coordinator wiring defect; the correction passes the exact stage tuple and adds a regression assertion for its shape.



### v0.0.1.8 canonical inventory reconciliation — run 49906117703

Candidate: 8b517ca44a832cd4eb683dbb113ddf39999d95f3.

- Ordinary regression suite: PASS, 186/186.
- Authenticated workflow authority: PASS.
- All fifteen predecessor packages: PASS; 225 exact package-path blob comparisons, including nine schemas.
- Historical replay: PASS, six of six exact historical verifiers; 783.193 seconds; zero nested predecessor executions; zero automatic retries.
- The isolated upgrade preview stopped at an incorrect expected count of 461. That count was the pre-.1.7 production-upgrade inventory, not the current .1.7 installed state.
- Actual current .1.7 tree: 497 files total; 15 package files; four derived views; 478 canonical state files (476 excluding manifest and repository binding); 116 requests and 117 receipt files.
- The isolated .1.7 upgrade, current .1.8 preview, current native catalog checks and final exact 102-criterion comparison were NOT RUN. G3–G5 were not accepted from this run.

The correction is to validate all 478 actual canonical state files and preserve the 476 non-manifest/non-repository paths byte-for-byte, while retaining the separate 116/117 operation counts.

### v0.0.1.8 exact candidate run 49909481182

Candidate `c8642eea231ff4b4b3d45234da0235ed952f87a6`; job `153818451559`; Linux x64; run attempt 1.

- Ordinary regression suite: PASS, 186/186 tests in 89.238 seconds.
- Authenticated workflow authority: PASS.
- All 15 supported predecessor packages: PASS, 225 exact package-path blob comparisons, including nine schemas.
- Sequential historical replay: PASS, all six pinned verifiers (.1.2–.1.7), 995.132 seconds, zero nested predecessor executions, zero automatic retries.
- Product Consolidation then failed at the stale assertion `len(receipts) == 116`. The current .1.7 inventory contains 116 operation requests and 117 receipt files, but only 115 requests of kinds `metadata` or `canonical_migration`. The earlier .1.6 baseline had 112 such requests; .1.7 added three `context_decision` request/receipt pairs. The candidate had conflated total requests with metadata/canonical-migration requests.
- The .1.8 isolated upgrade, candidate preview, final native catalog check/build/check and exact 12-feature/102-criterion comparison: NOT RUN because the stale assertion stopped execution.
- G3–G5: NOT ACCEPTED from this run. The next candidate validates 115 metadata/canonical-migration receipt chains, all 116 requests and all 117 receipt records through operation-history and native-rename checks. No request or receipt is discarded or reclassified.

### v0.0.1.8 exact candidate run 49914290215

Candidate `f7bacea2eff83bd8cda1a74c96ee565772ac5341`; job `153835662481`; Linux x64; run attempt 1.

- Ordinary regression suite: PASS, 186/186 tests in 41.792 seconds.
- Authenticated workflow authority: PASS.
- All 15 supported predecessor packages: PASS, 225 exact package-path blob comparisons, including nine schemas.
- Sequential historical replay: PASS, all six pinned verifiers (.1.2–.1.7), 772.672 seconds, zero nested predecessor executions, zero automatic retries.
- Isolated .1.7-to-.1.8 upgrade: PASS; all 478 canonical files preserved, including 476 non-metadata record paths byte-for-byte; 115 metadata/canonical-migration receipt chains, 116 requests and 117 receipt records; all 15 package blobs and nine schemas preserved.
- Navigation: PASS; 35 branch identities, 440 history events, exact links and no mutation.
- Exact candidate preview: PASS, 186/186 tests.
- Native Provenistem check/build/check: PASS structurally, one idea and twelve features. This does not itself establish external evidence or authority.
- Final frozen identity comparison failed because the verifier counted tracked `.gitkeep` placeholders as feature/idea records. Both frozen and current feature directories contain twelve JSON records plus `.gitkeep`; both idea directories contain one JSON record plus `.gitkeep`.
- Read-only comparison of all twelve feature JSON blobs confirms identical feature IDs and ordered acceptance criteria (102 total); every current feature retains `release_membership=NOT_ASSERTED`. The master `IDEA-000001` ID is unchanged and its original summary remains an exact prefix.
- The catalog itself is not shown to be defective. The verifier must compare JSON record paths separately from the identical non-record support paths. The next candidate adds this filter and a regression test.
- G3–G5: NOT ACCEPTED. Final identity verification, AC01–20 reconciliation and same-agent Internal Auditor → Head review must pass on the next exact candidate.

### v0.0.1.8 exact candidate run 49918331476

Candidate `3c3e5d9661c0e46cac1adb2d14ebb5faeca70652`; job `153849944129`; Linux x64; run attempt 1.

- Ordinary regression suite: PASS, 187/187 tests in 40.029 seconds.
- Authenticated workflow authority: PASS.
- All 15 supported predecessor packages: PASS, 225 exact package-path blob comparisons, including nine schemas.
- Sequential historical replay: PASS, all six pinned verifiers (.1.2–.1.7), 768.929 seconds, zero nested predecessor executions, zero automatic retries.
- Isolated .1.7-to-.1.8 upgrade: PASS; all 478 canonical files preserved, including 476 non-metadata record paths byte-for-byte; 115 metadata/canonical-migration receipt chains, 116 requests and 117 receipt records; all 15 package blobs and nine schemas preserved.
- Navigation: PASS; 35 branch identities, 440 history events, exact links and no mutation.
- Exact candidate preview: PASS, 187/187 tests.
- Native Provenistem check/build/check: PASS structurally, one idea, twelve features and 102 criteria; this is not external evidence or authority verification.
- Final identity check failed at the master idea inventory assertion. The helper returns a tuple of JSON record paths, but the expected singleton was expressed as a list. Feature JSON record and support-path inventory checks passed. Read-only comparisons confirm all twelve feature IDs and all 102 ordered acceptance criteria match; every current feature retains `release_membership=NOT_ASSERTED`. `IDEA-000001` retains its identity and original summary as an exact prefix.
- This is a verifier type mismatch, not evidence of a catalog identity change. The next candidate changes the expected singleton to `(IDEA_PATH,)`; no catalog or criteria changes are authorized or needed.
- G3–G5: NOT ACCEPTED. Final identity verification, AC01–20 reconciliation and same-agent Internal Auditor → Head review remain required.

### Current RepoTracelith pilot readback — read-only

The following readback was checked against the live public RepoTracelith repository without changing it. It is evidence about the installed pilot, not a current .1.7 adoption or .1.8 upgrade.

- Installed package source remains `9f16a06ec4b844f97b8b95fde442df78db03c632`; the `VERSION` file at that exact source revision is `v0.0.0.9`. The manifest records installation on `2026-12-08`. The RepoTracelith `A.R.C.H` branch head is now `7d61dbcea39b0a78ed2490be1be7d7406fb23a2a`.
- Installed policy remains `observation_mode=interval`, `interval_seconds=3600`; provider writes and automatic membership are false. The workspace-index projection still says `host_schedule_activation=unverified`.
- A real scheduled event is independently verified: [RepoTracelith Actions run 49927284949](https://github.com/vixttha/RepoTracelith/actions/runs/49927284949), event `schedule`, job `153881336167`, completed successfully at `2026-12-16T23:02:59Z`. Its workflow is `.github/workflows/arch-observation.yml` on RepoTracelith main, configured with `cron: '17 * * * *'`. The job log emitted `ARCH_OBSERVATION_PUBLICATION` with event `schedule`, new head `7d61db...`, previous head `96d264...`, source revision `9f16a06...`, 38 unrelated refs preserved, complete/fresh coverage and valid Library/Workspace integrity. This verifies one scheduled event, not uninterrupted hourly cadence.
- The projection's `host_schedule_activation=unverified` value has not been reconciled with that successful scheduled event. Both facts are retained; no external policy or projection field was changed.
- Current saved observation `obs_7386db6089f84464b65693e9a39ea09f`, blob `35b3b1f21d03e9d221805ac10a1e9c012efce986`, recorded `2026-12-16T23:02:54Z`. Coverage is complete, limitations are empty, and workspace freshness is `fresh`.
- The observation records 39 visible refs. The observed `main` ref `34217a54115b5b6db8906c7703d13ad85464e89e` matches current RepoTracelith main. Thirty-eight of the 39 refs match current live inventory; the sole difference is the A.R.C.H self-reference: the observation input is `96d2640f64e2ec21b7966413e66cc415f6d6f1ff`, while current RepoTracelith A.R.C.H head `7d61db...` is its direct child with commit message `A.R.C.H observation refresh`. This is the expected self-publication advance, not unexplained external drift.
- The generated workspace reports 0 participating, 0 not-participating and 39 unresolved. All visible branch contexts are unrecorded/Unknown; there is no confirmed current work item or grounded next action. No membership, branch assignment or next action is inferred.
- [Current workspace view](https://github.com/vixttha/RepoTracelith/blob/7d61dbcea39b0a78ed2490be1be7d7406fb23a2a/views/WORKSPACE.md), [workspace index](https://github.com/vixttha/RepoTracelith/blob/7d61dbcea39b0a78ed2490be1be7d7406fb23a2a/views/workspace-index.json), [observation](https://github.com/vixttha/RepoTracelith/blob/7d61dbcea39b0a78ed2490be1be7d7406fb23a2a/observations/runs/obs_7386db6089f84464b65693e9a39ea09f.json), and [current RepoTracelith main](https://github.com/vixttha/RepoTracelith/commit/34217a54115b5b6db8906c7703d13ad85464e89e).
- [A.R.C.H Issue #1](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/1), “Make the RepoTracelith pilot show one actionable workspace entry,” remains open. Its requested actionable entry is not supported by the current snapshot; it is reconciled as unresolved, not claimed fixed. The separate [RepoTracelith Issue #1](https://github.com/vixttha/RepoTracelith/issues/1), “Add a Resume work card to the dashboard,” is also open and is a dashboard feature request, not the A.R.C.H pilot issue.
- No external repository write, branch change, issue update or pilot upgrade was performed by this .1.8 task. The independent owner-approved RepoTracelith scheduled workflow performed the observation publication described above.

## v0.0.1.8 — G5 engineering acceptance

**G5 — PASS**

Exact candidate: `2ac8dffcfdb650ed1c57c81f427cb35f6d26dfe2`, branch `development/v0.0.1.8`, based on main `bb83501c4519a69084a02c4f88edb57e5949c197`. Exact public-runner evidence: [GitHub Actions run 49921445838](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49921445838), job `153860863093`, attempt 1, Linux x64. The run completed successfully and checked out the exact candidate.

| Approved acceptance criterion | Result | Evidence and disposition |
|---|---|---|
| AC01 — exact prior production documents | PASS | Prior documentation and records retained; current README, acceptance and consolidation evidence reconciled. No historical file deletion. |
| AC02 — historical claims and decisions | PASS | Earlier versions, failed runs, owner decisions, original criteria and prior evidence remain in Git history and retained records. |
| AC03 — simplification benefit and equivalence | PASS | Six pinned historical verifiers run once in sequence; successors validate exact predecessor receipts rather than recursively re-executing them. |
| AC04 — APIs, paths and nine schema bytes | PASS | Existing tests pass; all 15 supported packages match 225 exact blob pins, including nine schema files and LICENSE. No API or schema change. |
| AC05 — inventory and stable identities | PASS | Isolated upgrade preserves 478 canonical files, including 476 non-metadata paths byte-for-byte; 35 branch identities and 440 history events read back. |
| AC06 — historical evidence and reachability | PASS | All 440 timeline events and their canonical links resolve; six exact historical milestone sources, observations and fixture receipts validate. |
| AC07 — supported routing and obligations | PASS | Full/compact routes preserve branch and Library identities; pagination, history, unresolved obligations and no-execution-authority behavior pass. |
| AC08 — pilot Issue #1 reconciliation | PASS — reconciled, not resolved | Read-only RepoTracelith pilot readback is complete. A.R.C.H Issue #1 remains open because no current work item or grounded next action is supported. No membership is inferred. The independent RepoTracelith scheduled run 49927284949 published its observation; no external write was performed by this .1.8 task. |
| AC09 — uncertainty and classification | PASS | Unknown/Unresolved states remain explicit; no inferred membership, lifecycle decision, release membership or execution authority. |
| AC10 — exact .1.7 isolated upgrade | PASS | Disconnected .1.7-to-.1.8 rehearsal preserves all 478 canonical files (476 non-metadata paths byte-for-byte), with only the two explicitly permitted source-revision fields changed. |
| AC11 — earlier predecessors, records, receipts and history | PASS | 15/15 predecessor revisions, 225/225 package blobs, nine schemas; 115 metadata/canonical-migration receipt chains, 116 requests and 117 receipt records verified. |
| AC12 — fail-closed recovery, authority and pending operations | PASS | No pending metadata/rename operations; tamper, unsupported predecessor, stale authority, revoked grant and pending-rename denial regressions pass. Actual workflow authority check passed with owner trigger verified, Operator/Reporter/Approver grants checked, Reporter escalation denied and no live project metadata mutation. |
| AC13 — Option C and no automatic retry | PASS | Manual policy retained; no product-owned scheduled workflow; zero nested predecessor executions and zero automatic retries. |
| AC14 — master idea and twelve feature identities | PASS | `IDEA-000001` identity and original summary prefix preserved; one master idea and twelve feature identities retained. |
| AC15 — exact 102 ordered criteria | PASS | All 102 ordered acceptance criteria match the frozen catalog exactly; every feature retains `release_membership=NOT_ASSERTED`. |
| AC16 — exact evidence proposals and no release assertion | PASS | Exact append-only evidence proposal recorded in `CONSOLIDATION.md`; not applied. Structural catalog validation is not represented as external evidence, qualification or release. |
| AC17 — existing regressions plus focused tests | PASS | 178 existing tests plus nine focused consolidation tests: 187/187 ordinary regressions and 187/187 isolated candidate-preview regressions. |
| AC18 — historical replay, authority and exact preview | PASS | Six of six exact historical verifiers emitted PASS; authenticated workflow authority PASS; isolated candidate preview PASS. Legacy per-version workflow steps are branch-gated on .1.8, but the coordinator executed all six required verifiers; no historical check was omitted. |
| AC19 — Internal Auditor findings | PASS | Same-agent adversarial review completed; documentation discrepancies were corrected. No actionable in-scope implementation defect remains. The external pilot's unresolved workspace entry and schedule-status projection are retained as external follow-up findings, not modified by this task. This is not independent third-party verification. |
| AC20 — maturity and remaining authority | PASS | Engineering acceptance is limited to G5. G6 requires a separate owner decision for the exact candidate and base. No merge, permanent upgrade, catalog write, external change, advanced qualification or public release is authorized. |

### Exact candidate run details

- Ordinary regression suite: **187/187 PASS** in 78.494 seconds.
- Authenticated workflow authority: **PASS**; two isolated metadata receipts; no live project metadata mutation.
- Supported predecessors: **15/15 PASS**, 225 exact package-path blob comparisons, nine schemas.
- Historical replay: **6/6 PASS** in 935.345 seconds; zero nested predecessor executions; zero automatic retries. Each stage emitted a source-, verifier-, fixture-, observation- and evaluation-time-bound receipt.
- Isolated .1.7 upgrade: **PASS**; 478 canonical files preserved, 476 non-metadata record paths byte-for-byte; 115 metadata/canonical-migration receipt chains; 116 requests; 117 receipt records; no pending metadata or rename operations.
- Navigation: **PASS**; 35 branch identities, 440 history events, exact links, no mutation.
- Isolated candidate preview: **187/187 PASS** in 78.076 seconds.
- Native Provenistem check/build/check: **PASS — STRUCTURE ONLY**; one idea and twelve features. It does not verify external evidence or authority.
- Catalog identity: **PASS**; `IDEA-000001`, twelve feature identities and all 102 ordered criteria retained; master-idea original summary preserved and evidence append-only; release membership remains unasserted.
- Final verifier emitted `release=false` and `remote_write=false`.

### Same-agent Internal Auditor → Head disposition

The adversarial review examined historical replay source pins and execution order, fixture/receipt binding, subprocess timeouts, shell quoting, Git isolation, expected-head ancestry, package allowlists, byte-preservation assertions, metadata and native-rename history, API/schema compatibility, routing, pagination, uncertainty, workflow permissions, no-retry behavior and release boundaries.

**Findings and dispositions:**

1. Stale acceptance and README status: corrected in the current documentation record.
2. RepoTracelith pilot provenance: clarified that the installed package is v0.0.0.9, not .1.7. A scheduled event run 49927284949 succeeded, while the workspace-index projection still says host-schedule activation is unverified; this discrepancy is retained without external edits.
3. A.R.C.H pilot Issue #1: read-only state reconciled; remains open because the snapshot supports no actionable workspace entry. No membership or next action inferred.
4. RepoTracelith Issue #1: separately identified as a dashboard “Resume work” card request; remains open and is not conflated with A.R.C.H Issue #1.
5. Historical workflow step labels: individual milestone steps are intentionally branch-gated on .1.8; the consolidated coordinator executed and passed all six exact historical verifiers.

Non-blocking warnings retained: Python `SyntaxWarning` in pinned historical verifier source, Python `PurePath.is_reserved` deprecation in the pinned Provenistem library, and the GitHub checkout action's Node.js 20 deprecation notice. None caused a failed check; no unrelated historical or external dependency was changed.

**Head decision: G5 PASS.** The exact candidate is accepted for engineering merge review only. G6 integration authorization is not granted by this decision. Main and permanent A.R.C.H remain on v0.0.1.7; the candidate remains unreleased. Generalized distribution/adoption rights remain unresolved.


### Final merge-review status

The implementation candidate `2ac8dffcfdb650ed1c57c81f427cb35f6d26dfe2` completed G5 in [run 49921445838](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49921445838). The subsequent documentation-only branch tip `8971d963bd1ee9478603aa5ebf790cb530103e44` passed the full workflow in [run 49928478367](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49928478367), including all six historical verifiers, 15 predecessor packages/225 exact blob pins, the 478-file isolated preservation check, 187 ordinary and 187 isolated-preview tests, native Provenistem structural check/build/check, and exact 12-feature/102-criterion identity. The final documentation consistency commit is limited to these existing documentation paths; its exact candidate SHA and final run are recorded in issue #9. G5 remains engineering acceptance for merge review only; G6 requires a separate explicit owner decision. No merge, permanent upgrade, catalog write, external mutation or release.
