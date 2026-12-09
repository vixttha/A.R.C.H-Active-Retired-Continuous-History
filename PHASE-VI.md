# Phase VI — First Functional Release Readiness

Owner assignment: plan/design and execute readiness work, without merging or publishing a release. This is the existing self-dogfood workspace; not the product source tree. BNAI Layers 1–3, one sequential agent, ordinary GitHub-hosted Ubuntu validation only. Exact inputs: [phase_vi_plan.json](tools/phase_vi_plan.json). Preserve all twelve features, 102 criteria, nine schemas, source history, permanent installation and licensing.

## Work packages and acceptance

| WP | Deliverable | Acceptance |
|---|---|---|
| 01 | Exact source, installation and catalog reconciliation | Source package 15/15 blobs; catalog records and 102 ordered criteria equal frozen requirements; native check/build/check; acceptance table exact coverage. |
| 02 | Practical product verification | Recover saved current assignment from actual installation; 27 identities, 26 contexts; 13 historical snapshots; exact old VERSION and historical pagination; live drift explicitly reported. |
| 03 | Ordinary operational checks | Full source unit suite; current saved-view and receipt readback; manual policy no-write; matching/stale schedule pin behavior, isolated configuration and invocation tests, no remote writes. |
| 04 | Schedule activation design and witness | Design matching package pin, approved workflow and isolated exact grant; actual schedule-event publication/readback remains mandatory. No schedule/default-branch write in this readiness lane. |
| 05 | Scope and release boundaries | Distinguish ordinary acceptance from live migration, generalized concurrent provider operations, licensing and release permission. |
| 06 | Final review | Exact run, candidate and independent remote ref readback; reconcile limitations; no release assertion unless all required evidence and authority exist. |

## Proposed .11 AC12 integration design

Use the exact already installed .12 source and 15 package blob pins from the plan. A separately approved default-branch shim must load its trusted source from the reviewed pin, verify the actual repository ID/default/head/package, and call verify_observation_workflow_pin. A mismatch stops writes. Use manual mode until explicit configuration approval; configuration requires a receipt-backed Approver decision, not schedule self-activation. The hourly proposal is UTC minute 17, interval 3600 seconds, window offset 1020 seconds. Use the existing configured-observation entry point with exact-request Operator delegation, authenticated run/repository/actor/head/workflow/event readback, and independently approved grant. Use a disconnected disposable bare clone, before/after ref checks and a non-force publication of only the canonical ref. No force, rename, release, cross-repository mutation, policy self-activation or retry after uncertain readback. Check due status and do not count not_due or manual/push/simulated execution as the publication witness. Verify exact event=schedule, correct package/source, actual observation receipt and saved-view validity from a fresh remote clone, unrelated-ref preservation, no pending operation and durable evidence. GitHub schedules are best effort; no guarantee of timing or exclusive future writers. Scope any shim change and merge separately; the self-dogfood tree must not be merged into main. A prospective first release branch must be created from product main, not overwrite the misleading historical development/v0.0.1 ref.

The pilot [schedule run 48253997202](https://github.com/vixttha/RepoTracelith/actions/runs/48253997202) actually published observation 23468d8e00bf7f1f09790c7f5be4ac9a65182309 using older source 9f16a06ec4b844f97b8b95fde442df78db03c632. It is historical genuine schedule evidence only, NOT the corrected .11 AC12 witness. No pilot write is in scope. Self repository has no schedule-triggered runs at preflight.

## Release boundaries

- Original acceptance has 102 ordinary PASS rows; .12 has 20 scoped checks. These are not release authorization. The .11 AC12 witness remains mandatory and BLOCKED pending explicit default-branch integration approval and actual event evidence.
- Live canonical migration is NOT RUN; existing isolated atomic migration evidence is retained. No live migration is needed for this same-repository upgrade; do not remove it from catalog or imply full migration qualification. Owner must decide supported release scope versus separately authorized live proof.
- Generalized provider-wide atomicity/exclusive writers and exhaustive external effects are not established. The live self-adoption evidence is bounded to the actual repository and 56 receipted operations. Preserve old pending-operation cross-version recovery limitation.
- PolyForm Strict 1.0.0 remains in force. Same-repository use is not a general redistribution grant. First release/publication and reuse terms require separate explicit owner decision.
- Version remains v0.0.0.12 until exact source candidate and integration scope are selected. No release tag, merge, external upgrade, live canonical migration, scheduled activation or formal qualification in this lane.

## Verification

The read-only runner checks actual source, live canonical installation and catalog from exact refs. It replays ordinary tests in a temporary source checkout, native catalog validation in a separate temporary checkout, and read-only receipt/navigation/health checks on the pinned actual installation. It records drift caused by the readiness commit without pretending the saved observation is current. No remote writes. Phase V's prior one-shot write workflow is superseded by a read-only workflow; the historical scripts/commits remain. Actual run results are evidence, not this plan. If any unrelated ref drifts, reconcile before further publication. Final acceptance is blocked if required live evidence is absent.
