# Product Consolidation — evidence and dispositions

This candidate remains unreleased. Approved scope: issue #9. Historical documents, records, schemas and verification drivers are retained. Exact v0.0.1.7 production baseline `bb83501c4519a69084a02c4f88edb57e5949c197`: [main CI 49645087498](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49645087498), 178 ordinary and 178 isolated preview tests; [adoption 49650122845](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49650122845), permanent head `6ea952716d6e43541179594082b04485fb0f7d31`; [closed issue #8 and G8 evidence](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/8). At the .1.7 upgrade, 426 history/evidence files and 461 non-metadata canonical records from .1.6 were preserved. .1.7 appended 15 records (one branch, seven events, one observation, three requests and three receipts), giving the current .1.7 baseline 478 canonical files (476 excluding manifest/repository), 35 observed refs, 116 requests, 117 receipt records, eight scopes and eleven memberships, zero pending, manual Option C. Four participating and 31 unresolved; no inferred membership or public release.

## Findings and bounded changes

- F01/F02/F05/F06: reconcile current README, development/acceptance closure, installation registry guidance and schema status; historical details remain in ancestry and retained sections.
- F03: evidence proposal below; no catalog writes.
- F04/F09: execute the six exact historical verifiers (.1.2–.1.7) once each in chronological order. Each successor validates the preceding stage's source-bound receipt instead of launching the predecessor again. Preserve original verifier source, milestone checks, saved observations, fixture refs and historical clock behavior; no skipped check or automatic retry.
- F07/F08: current read-only RepoTracelith pilot evidence is reconciled in the dedicated section below. The current RepoTracelith readback is documented below, including the independently successful scheduled observation run 49927284949. Its workspace still has 39 unresolved refs and no grounded next action; A.R.C.H Issue #1 remains open. The workspace-index schedule-status projection remains unverified despite the actual scheduled event; no external change was made by this .1.8 task.
- F10: internal production acceptance is not public release, reuse permission, generalized adoption or formal qualification.
- No arbitrary core refactoring: no concrete benefit has been established that warrants changing shared Library/Workspace algorithms. Preserve existing tested behavior. The runtime change adds the exact fifteenth supported predecessor only. Current installation instructions use the registry as the one source of supported package pins.

## Historical run 49701341790

Candidate 228188a5888666650a738616995c6e41707d5837: ordinary regression tests PASS 178/178 in 78.377 seconds; authenticated workflow authority PASS. Historical replay FAILed when the nested v0.0.1.2 subprocess exceeded its 360-second timeout. The later isolated integration preview, native Provenistem checks, exact 102-criterion comparison and G5 acceptance were NOT RUN at that checkpoint. This was a verification-orchestration timeout, not evidence of a v0.0.1.2 product defect.

## Candidate run 49904926252 — verifier correction required

Candidate 88f304af31ae165a2290b867a4ee592a20cce14b:

- Ordinary regression suite: PASS, 186/186 tests, 85.191 seconds.
- Authenticated workflow authority: PASS; two isolated metadata receipts; no live project metadata mutation.
- Product Consolidation verifier: FAIL in the predecessor audit.
- The first registry entry (.1.7) passed its exact fifteen package-path blob comparisons. A subsequent over-broad assertion compared the entire distribution directory with the installed-package allowlist and incorrectly treated distribution documentation as package files. The remaining fourteen package audits and all later checks were NOT RUN.
- Historical replay, isolated .1.7 upgrade, native Provenistem checks, exact 102-criterion comparison and G5: NOT RUN / NOT ACCEPTED.

This was an over-broad verifier assertion, not evidence of a package-content defect. The correction limits predecessor comparison to the exact fifteen supported package paths and their blob pins; separate distribution documentation remains outside the installed package allowlist. Per-predecessor PASS evidence is emitted. No remote or permanent state changed.

## Candidate run 49905575229 — coordinator correction required

Candidate 03a96c6ea0b0fb7fc4e9f63284e7ed0560c143ea:

- Ordinary regression suite: PASS, 186/186 tests.
- Authenticated workflow authority: PASS.
- All fifteen predecessor packages: PASS, 225 exact package-path blob comparisons; nine schemas included.
- Historical replay coordinator: FAILed before the first stage because the stage-input helper expected the exact twelve-field tuple but was passed an eleven-field dictionary.
- No historical milestone, isolated upgrade, preview, native catalog check or exact 102-criterion comparison was reached.

The predecessor package verification is now fully passing. The remaining failure is a coordinator wiring defect. The correction passes each exact pinned twelve-field stage tuple directly and adds a regression assertion for the stage-spec shape. No product or production state changed.

## Candidate run 49906117703 — historical replay passes; canonical count corrected

Candidate 8b517ca44a832cd4eb683dbb113ddf39999d95f3:

- Ordinary regression suite: PASS, 186/186.
- Authenticated workflow authority: PASS.
- All fifteen predecessor packages: PASS; 225 exact package-path blob comparisons, including nine schemas.
- Historical replay: PASS, all six exact verifiers (.1.2–.1.7) executed once in sequence; zero nested predecessor executions; zero automatic retries; six source/fixture/observation-bound receipts. Elapsed 783.193 seconds.
- Isolated .1.7-to-.1.8 upgrade stopped before mutation because the verifier expected 461 paths. That number describes the records present before the .1.7 production upgrade, not the current .1.7 installation.
- Exact current permanent .1.7 tree readback: 497 files total; 15 package files; four derived views; 478 canonical state files, comprising 476 paths excluding manifest and repository binding; 116 operation requests and 117 receipt files.
- The isolated upgrade, current .1.8 preview suite, current native catalog check/build/check and final exact 102-criterion comparison were NOT RUN. G3–G5 were not accepted from this run.

The correction uses the actual current .1.7 inventory: require all 478 canonical state files and report the 476 non-manifest/non-repository paths separately. The upgrade must preserve every prior canonical file byte-for-byte except the explicitly permitted source-revision metadata fields. No permanent or external state changed.

## Retained implementation design

1. Replace recursive predecessor execution with a sequential coordinator for the six exact historical milestones, .1.2 through .1.7. Each verifier runs once from its pinned commit against its saved observation-derived fixture. Successors verify exact source, observation, fixture-reference digest, evaluation time and exit-status receipts. Preserve the original milestone checks and the special .1.3 test-clock scope. No automatic retries.
2. Reconcile ACCEPTANCE.md and this file with run 49701341790 and the current read-only RepoTracelith pilot observation.
3. Verify all fifteen supported predecessor commits against all fifteen package-path blob pins (225 exact blob comparisons), including the nine schema files, package allowlist and license. Rehearse the exact .1.7 upgrade in an isolated store. Preserve all 478 current canonical state files (476 paths excluding manifest and repository binding), validate 115 metadata/canonical-migration receipt chains, all 116 operation requests and all 117 receipt files, including native rename history; no permanent upgrade.
4. Run the full ordinary suite and isolated candidate preview (178 existing tests plus nine focused consolidation tests = 187), native Provenistem check/build/check, and exact identity/102-criterion comparison.
5. Complete the same-agent Internal Auditor → Head review. This is not independent third-party verification.
6. Stop at G5 and merge review. No main merge, permanent A.R.C.H upgrade, catalog write, external repository mutation or public release.

## Candidate run 49909481182 — receipt inventory reconciliation required

Candidate `c8642eea231ff4b4b3d45234da0235ed952f87a6`; job `153818451559`; Linux x64; run attempt 1.

- Ordinary regression suite: PASS, 186/186 tests in 89.238 seconds.
- Authenticated workflow authority: PASS.
- All 15 supported predecessor packages: PASS, 225 exact package-path blob comparisons, including nine schemas.
- Sequential historical replay: PASS, all six pinned verifiers (.1.2–.1.7), 995.132 seconds, zero nested predecessor executions, zero automatic retries.
- Product Consolidation then failed at the stale assertion `len(receipts) == 116`. The current .1.7 inventory contains 116 operation requests and 117 receipt files, but only 115 requests of kinds `metadata` or `canonical_migration`. The earlier .1.6 baseline had 112 such requests; .1.7 added three `context_decision` request/receipt pairs. The candidate had conflated total requests with metadata/canonical-migration requests.
- The .1.8 isolated upgrade, candidate preview, final native catalog check/build/check and exact 12-feature/102-criterion comparison: NOT RUN because the stale assertion stopped execution.
- G3–G5: NOT ACCEPTED from this run. The next candidate validates 115 metadata/canonical-migration receipt chains, all 116 requests and all 117 receipt records through operation-history and native-rename checks. No request or receipt is discarded or reclassified.

## Provenistem evidence proposal (not applied)

At 389eb46c34a2705b4bef6e798796118291664611, the twelve feature identities and ordered 102 criteria match frozen eb954e2879a525a0e94e3cdb99bdded6b3832aba; release_membership remains NOT_ASSERTED. IDEA-000001 retains its identity and original summary text as a prefix, with the owner-approved Option C clarification, decision, evidence and implementation/testing status reconciled in the current catalog. It is not byte-identical to the frozen record. The .1.8 verifier checks identity, original-summary preservation and append-only evidence, plus all twelve feature IDs and exact criteria. Keep existing evidence and statuses. Proposed append-only evidence, after owner authorizes the catalog write: add exact source revision, source path ACCEPTANCE.md, and matching actual CI/production closure references below. No new identity or altered criterion. Claims limited to the named ordinary scoped evidence; no claim of generalized qualification.

| Existing IDs | Proposed evidence basis |
|---|---|
| IDEA-000001; FEAT-000001 through FEAT-000012 | v0.0.1.7 exact main bb83501c4519a69084a02c4f88edb57e5949c197, run 49645087498, issue #8 G8; complete original regression and historical replays, controlled same-repository installation run 49650122845. |
| FEAT-000001, 004, 005, 006, 009, 010 | Library and historical intelligence scoped evidence: issues #3, #5; exact main revisions f8325416758a4b7e58fd7eb670bef5b997fd7285 and 6bb1751735a116a28b05ff08e76f691974eb199a. |
| FEAT-000004, 007, 009, 010, 012 | Workspace and usability: issues #4 and #7, exact main revisions 65cc1633844b2ce98b6308d41a3623e4935e5893 and d0db55309d899c062eabe78b4e20bd6f1c1d0b83, runs 49302740703 and 49492553866. |
| FEAT-000002, 003, 006, 007, 008, 011 | Installation, lifecycle and reliability: issue #6, exact main 078c1d74e4d9a4ca225a83d175fa3f725b57eaaf, main CI 49482125201; issue #8 main CI 49645087498 and adoption 49650122845. No new live lifecycle claim. |
| IDEA-000001 only (proposal, not applied) | v0.0.1.8 consolidation evidence: exact candidate `2ac8dffcfdb650ed1c57c81f427cb35f6d26dfe2`, run 49921445838/job 153860863093, source path `ACCEPTANCE.md`. This supports preservation, compatibility, historical replay and catalog-identity verification only; it is not new feature behavior, generalized qualification or release evidence. No feature-level evidence append is proposed from this consolidation-only result.

Each proposed record append must be reconciled against existing references before authorization. Exact candidate execution is complete; the proposal row below identifies the source and run, but no catalog write is authorized or performed. Provenistem native check/build/check is confined to a disconnected checkout in the verifier; structural validity is not feature qualification.

## Candidate acceptance

The first exact run [49701341790](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49701341790) passed its 178-test baseline and authenticated workflow authority, then exposed the nested .1.2 replay timeout. All subsequent failed candidates and their exact verifier corrections are retained below as historical evidence; none has been deleted or rewritten.

The final exact candidate `2ac8dffcfdb650ed1c57c81f427cb35f6d26dfe2` passed [run 49921445838](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49921445838), job `153860863093`:

- 187/187 ordinary regressions and 187/187 isolated candidate-preview regressions.
- Actual authenticated workflow authority; owner trigger verified, separate Operator/Reporter/Approver grants checked, Reporter escalation denied, no live project metadata mutation.
- 15/15 supported predecessors, 225 exact package blob comparisons, nine schemas.
- Six exact historical verifiers (.1.2–.1.7) executed once in sequence; 935.345 seconds; zero nested predecessor executions and zero automatic retries.
- Exact isolated .1.7-to-.1.8 upgrade preserved 478 canonical files, including 476 non-metadata paths byte-for-byte; 115 metadata/canonical-migration receipt chains, 116 requests, 117 receipt records, and no pending metadata or rename operations.
- Navigation preserved 35 branch identities and 440 history events, with exact links and no mutation.
- Native Provenistem check/build/check passed structurally only; frozen identity comparison passed for IDEA-000001, twelve features and all 102 ordered criteria.
- Final result explicitly reports `release=false` and `remote_write=false`.

The six legacy per-version workflow steps appear as branch-gated skips on the .1.8 lane. This does not omit their checks: the consolidated coordinator executed each exact historical verifier, and all six emitted explicit PASS events. G3 mechanical verification and isolated preview pass. G4 same-agent review and G5 Head engineering acceptance are recorded in `ACCEPTANCE.md`; no independent third-party review is claimed.

**G5 disposition: PASS — engineering merge review only.** G6 remains a separate owner decision binding this exact candidate and the verified main baseline. No main merge, permanent A.R.C.H upgrade, Provenistem catalog write, external repository mutation, advanced qualification, public release or generalized distribution permission is authorized.

### Candidate run 49914290215 — upgrade and replay pass; frozen path filter defect

Candidate `f7bacea2eff83bd8cda1a74c96ee565772ac5341`; job `153835662481`; [public runner evidence](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49914290215).

- Ordinary regression suite: PASS, 186/186 tests in 41.792 seconds; authenticated workflow authority PASS.
- Fifteen supported predecessor packages: PASS, 225 exact blob comparisons; nine schemas.
- All six sequential historical verifiers (.1.2–.1.7): PASS in 772.672 seconds; zero nested executions and zero automatic retries.
- Exact isolated .1.7-to-.1.8 upgrade: PASS; 478 canonical files preserved (476 non-metadata records), 115 metadata/canonical-migration receipt chains, 116 requests, 117 receipt records, 15 package blobs and nine schemas.
- Read-only navigation: PASS; 35 branch identities, 440 history events, exact links, no mutation.
- Exact candidate preview: PASS, 186/186 tests.
- Native Provenistem check/build/check: PASS structurally (one idea, twelve features).
- The final `verify_catalog_identity` check failed at the feature path-count assertion. `git ls-tree` returns the tracked `.gitkeep` support file alongside JSON records: twelve feature JSONs plus one placeholder, and one idea JSON plus one placeholder. The verifier incorrectly counts every path as a record.
- Independent read-only blob comparison of the twelve current/frozen feature JSON pairs confirms all IDs and all ordered criteria are identical (102 total); all current feature release-membership values remain `NOT_ASSERTED`. `IDEA-000001` retains its ID and original summary as a prefix. Frozen/current support-path lists are identical. This is a verifier defect, not evidence of a catalog identity change.
- Correction: classify `.json` paths as canonical catalog records and compare non-JSON support paths separately; add a regression test covering both feature and idea directories. Do not weaken the twelve-feature/102-criterion comparison.

G3–G5 remain NOT ACCEPTED until the corrected exact candidate completes identity verification, AC01–20 reconciliation and same-agent Internal Auditor → Head review. No merge, permanent catalog write, production upgrade, external repository mutation or release.

### Candidate run 49918331476 — path filtering passes; singleton type mismatch remains

Candidate `3c3e5d9661c0e46cac1adb2d14ebb5faeca70652`; job `153849944129`; [public runner evidence](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49918331476).

- Ordinary regression suite: PASS, 187/187 tests in 40.029 seconds; authenticated workflow authority PASS.
- Fifteen supported predecessor packages: PASS, 225 exact blob comparisons; nine schemas.
- All six sequential historical verifiers (.1.2–.1.7): PASS in 768.929 seconds; zero nested executions and zero automatic retries.
- Exact isolated .1.7-to-.1.8 upgrade: PASS; 478 canonical files preserved (476 non-metadata records), 115 metadata/canonical-migration receipt chains, 116 requests, 117 receipt records, 15 package blobs and nine schemas.
- Read-only navigation: PASS; 35 branch identities, 440 history events, exact links, no mutation.
- Exact candidate preview: PASS, 187/187 tests.
- Native Provenistem check/build/check: PASS structurally (one idea, twelve features, 102 criteria).
- Feature JSON record inventory and support-path equality passed. The final master-idea assertion failed because the helper returns a tuple while the expected singleton was written as a list. The actual frozen/current idea JSON path and support path are identical; independent blob comparison confirms `IDEA-000001` identity and original summary preservation.
- Correction is one type-consistent expected singleton: `(IDEA_PATH,)`. No canonical catalog write, feature change or criteria change is warranted.

G3–G5 remain NOT ACCEPTED until the corrected exact candidate completes identity verification, AC01–20 reconciliation and same-agent Internal Auditor → Head review. No merge, permanent catalog write, production upgrade, external repository mutation or release.

### Candidate run 49921445838 — final exact candidate validation

Candidate `2ac8dffcfdb650ed1c57c81f427cb35f6d26dfe2`; job `153860863093`; [public runner evidence](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49921445838); attempt 1; Linux x64.

- Ordinary regression suite: PASS, 187/187 tests in 78.494 seconds.
- Authenticated workflow authority: PASS; owner trigger verified, Operator/Reporter/Approver grants checked, Reporter escalation denied, two isolated metadata receipts, no live project metadata mutation.
- All fifteen predecessor packages: PASS; 225 exact package-path blob comparisons, nine schemas and LICENSE.
- Sequential historical replay: PASS; all six exact verifiers (.1.2–.1.7) executed once in order in 935.345 seconds; zero nested predecessor executions and zero automatic retries.
- Exact isolated .1.7-to-.1.8 upgrade: PASS; 478 canonical files preserved, 476 non-metadata paths byte-for-byte; 115 metadata/canonical-migration receipt chains; 116 requests; 117 receipt records; no pending metadata or rename operations.
- Navigation: PASS; 35 branch identities, 440 history events, exact links, no mutation.
- Exact candidate preview: PASS, 187/187 tests in 78.076 seconds.
- Native Provenistem check/build/check: PASS — STRUCTURE ONLY; one idea and twelve features. No external evidence or authority was verified by this structural check.
- Frozen identity comparison: PASS; IDEA-000001 identity and original summary, append-only evidence, twelve feature identities and all 102 ordered criteria preserved; `release_membership=NOT_ASSERTED`.
- Final verifier: `release=false`, `remote_write=false`.
- The six legacy per-version workflow steps show branch-gated skips on .1.8, but the coordinator executed each exact historical verifier; all six emitted explicit PASS events. No required historical check was omitted.

Same-agent Internal Auditor → Head review completed. G5 PASS for engineering merge review only. G6 remains a separate owner decision; no merge, permanent upgrade, catalog write, external mutation or release.

## Current RepoTracelith pilot readback — read-only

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
- No RepoTracelith external write, branch change, issue update or pilot upgrade was performed by this .1.8 task; its independent owner-approved scheduled workflow published the observation described above. The independent owner-approved RepoTracelith scheduled workflow performed the observation publication described above.


## Final branch-tip validation and merge-review boundary

The implementation candidate `2ac8dffcfdb650ed1c57c81f427cb35f6d26dfe2` passed G5 in [run 49921445838](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49921445838). The documentation-only follow-up `8971d963bd1ee9478603aa5ebf790cb530103e44` changed only `README.md`, `ACCEPTANCE.md`, `CONSOLIDATION.md` and `DEVELOPMENT.md`; its exact branch-tip run [49928478367](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/actions/runs/49928478367) also passed.

- Ordinary regression: 187/187 PASS; isolated candidate preview: 187/187 PASS.
- Supported predecessor packages: 15/15 PASS; 225 exact package-path blob comparisons, including nine schemas and LICENSE.
- Historical replay: six of six exact verifiers PASS in 942.936 seconds; zero nested predecessor executions and zero automatic retries.
- Isolated upgrade: 478 canonical files preserved, including 476 non-metadata paths byte-for-byte; 115 metadata/canonical-migration receipt chains, 116 operation requests and 117 receipt records.
- Navigation: 35 branch identities and 440 history events; exact links and no mutation.
- Native Provenistem check/build/check: PASS, STRUCTURE ONLY; one idea, twelve features. Frozen identity: one master idea, twelve feature identities and 102 ordered criteria; release membership remains `NOT_ASSERTED`.
- Final run explicitly reported `release=false` and `remote_write=false`.

The current exact branch tip after the final documentation consistency correction, and its final public-runner result, are recorded in [A.R.C.H Issue #9](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/issues/9). G5 is PASS for engineering merge review only. G6 is not authorized. Main, permanent A.R.C.H and Provenistem remain unchanged; no RepoTracelith external write, branch change, issue update or pilot upgrade was performed by this task. The independent owner-approved RepoTracelith scheduled workflow published the observation described above.
