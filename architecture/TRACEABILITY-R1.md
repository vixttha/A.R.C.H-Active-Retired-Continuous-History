# A.R.C.H Architecture Revision 1 — Acceptance-Criterion Traceability

**Document ID:** ARCH-TRACE-R1  
**Architecture:** ARCH-ARCH-R1  
**Requirements baseline:** eb954e2879a525a0e94e3cdb99bdded6b3832aba  
**Status:** Design coverage review; implementation and testing not started.

This matrix maps every one of the 102 frozen acceptance criteria to the architecture sections that address it. Criterion descriptions are concise labels, not replacements for the canonical wording. The authoritative wording remains in the Provenistem feature records at the requirements baseline.

**Coverage meaning:** A mapping means the architecture defines a component, data contract, boundary or workflow intended to satisfy the requirement. It does not mean the feature is implemented, tested, independently audited or accepted for release.

| Feature / criterion | Requirement covered | Architecture coverage |
|---|---|---|
| FEAT-000001 AC-01 | Inventory all visible refs with complete pagination | §§4.2, 8.1–8.2 |
| FEAT-000001 AC-02 | Record repository identity, branch name and observed tip | §§6.1–6.3, 8.1 |
| FEAT-000001 AC-03 | Record source, time, scope, pagination and coverage | §§6.3, 8.2, 16 |
| FEAT-000001 AC-04 | Identify the canonical A.R.C.H branch separately | §§4.1, 4.3 |
| FEAT-000001 AC-05 | Distinguish confirmed absence from incomplete observation | §§6.3, 8.2, 16 |
| FEAT-000001 AC-06 | Include historical, retired, infrastructure and unreleased refs | §§2, 4.2, 11.1 |
| FEAT-000001 AC-07 | Use one inventory for both pillars; do not infer membership | §§3, 7.3, 11.2 |
| FEAT-000002 AC-01 | One repository-local canonical A.R.C.H branch | §§4.1, 5.1, 18 ADR-001 |
| FEAT-000002 AC-02 | Human-readable README and navigation | §§4.3, 11 |
| FEAT-000002 AC-03 | Project-specific agent identity and bounded instructions | §§4.3, 10 |
| FEAT-000002 AC-04 | Compatible human/agent access without a required model | §§2.1, 10.1 |
| FEAT-000002 AC-05 | Generated views, not a manually maintained second registry | §§5.3, 11.3, 18 ADR-011 |
| FEAT-000002 AC-06 | Preserve default branch, application source and unrelated branches | §§4.2, 14.1, 18 ADR-009 |
| FEAT-000002 AC-07 | Discover from a main-only starting point when ref access exists | §§4.2, 10.2 |
| FEAT-000002 AC-08 | Provide both Library and Workspace overviews | §§3, 11 |
| FEAT-000003 AC-01 | Keep lifecycle dimensions independently representable | §7.1 |
| FEAT-000003 AC-02 | Define Active, Legacy, Retired and Unknown dispositions | §§7.1–7.2 |
| FEAT-000003 AC-03 | Represent Historical as an independent preservation role | §7.1 |
| FEAT-000003 AC-04 | Separate activity, completion and integration | §§7.1–7.2 |
| FEAT-000003 AC-05 | Record restrictions without claiming provider enforcement | §§7.1, 13.1 |
| FEAT-000003 AC-06 | Document transitions; prohibit heuristic lifecycle changes | §§7.2, 7.4 |
| FEAT-000003 AC-07 | Allow valid combinations of disposition and historical role | §§7.1, 7.3 |
| FEAT-000003 AC-08 | Keep age and observed activity as measurements | §7.1 |
| FEAT-000003 AC-09 | Separate workspace participation and work-scope release | §§7.3–7.5 |
| FEAT-000004 AC-01 | Stable immutable branch identity across verified rename | §§5.4, 6.2, 8.3 |
| FEAT-000004 AC-02 | Retain names, revisions, purpose, state and relationships | §6.2 |
| FEAT-000004 AC-03 | Distinguish provider facts, reports and derived recommendations | §§5.3, 6.2–6.5 |
| FEAT-000004 AC-04 | Represent typed branch relationships | §§6.2, 12 |
| FEAT-000004 AC-05 | Preserve purpose, incomplete work and continuation context | §§6.2, 8.4 |
| FEAT-000004 AC-06 | Preserve record after rename or disappearance; distinguish reachability | §§6.2, 8.3–8.4 |
| FEAT-000004 AC-07 | Expose concise context for selective agent inspection | §§6.2, 11.1 |
| FEAT-000004 AC-08 | Reference workspace membership by stable branch identity | §§6.6, 7.3 |
| FEAT-000005 AC-01 | Record ordered events and distinguish event from record time | §§6.4, 15 |
| FEAT-000005 AC-02 | Preserve actor/source, reason and exact revision references | §§6.4, 10.1 |
| FEAT-000005 AC-03 | Record discovery, state, rename, retirement and replacement events | §§6.4, 13 |
| FEAT-000005 AC-04 | Retirement entry includes reason, tip, dependencies and authorization | §§6.4, 13.3 |
| FEAT-000005 AC-05 | Preserve prior names and SHAs without claiming a source backup | §§6.4, 8.4 |
| FEAT-000005 AC-06 | Append corrections rather than rewriting prior history | §6.4 |
| FEAT-000005 AC-07 | Search historical records by purpose, defect and prior implementation | §§8.4, 11.1 |
| FEAT-000005 AC-08 | Route agents to prior fixes and failed attempts for investigation | §§8.4, 10.2 |
| FEAT-000005 AC-09 | Treat historical code as evidence, not current authority | §§8.4, 10.3 |
| FEAT-000006 AC-01 | Compare current refs with prior inventory and identify changes | §8.2 |
| FEAT-000006 AC-02 | Record source, time, pagination, permissions and coverage | §§6.3, 8.2 |
| FEAT-000006 AC-03 | Keep observations separate from declarations and accepted state | §§5.3, 8.2 |
| FEAT-000006 AC-04 | Handle missing refs according to successful coverage | §§8.2, 16 |
| FEAT-000006 AC-05 | Keep possible rename unresolved until verified | §8.3 |
| FEAT-000006 AC-06 | Observation does not mutate provider refs or lifecycle decisions | §§8.2, 13.1 |
| FEAT-000006 AC-07 | Support automatic observation and manual fallback with freshness | §§14.1–14.5 |
| FEAT-000006 AC-08 | Observe integration and release evidence independently | §§6.6, 7.5, 14 |
| FEAT-000007 AC-01 | Separate read access from authorized reporting | §10.1 |
| FEAT-000007 AC-02 | Preserve reporter, source, time, reason and evidence | §§6.5, 10.1 |
| FEAT-000007 AC-03 | Represent started, paused, blocked, incomplete and completed reports | §6.5 |
| FEAT-000007 AC-04 | Retain conflicting and stale reports for reconciliation | §§6.5, 16 |
| FEAT-000007 AC-05 | No required multi-agent runtime or orchestration | §§2.2, 10.1 |
| FEAT-000007 AC-06 | Reports do not authorize destructive or provider operations | §§10.1, 13 |
| FEAT-000007 AC-07 | Allow reports about unreleased work and dependencies | §§6.5, 7.3, 10.1 |
| FEAT-000007 AC-08 | Separate reader, reporter, approver and operator authority | §§10.1, 13.3 |
| FEAT-000008 AC-01 | Separate durable naming roles from temporary work conditions | §7.6 |
| FEAT-000008 AC-02 | Keep Retired, Legacy and Historical meanings distinct | §§7.1, 7.6 |
| FEAT-000008 AC-03 | Treat prefixes as hints; canonical records remain authoritative | §§4.1, 7.1, 7.6, 11 |
| FEAT-000008 AC-04 | Do not rename automatically on pause, block or freeze | §§7.6, 13.1–13.2 |
| FEAT-000008 AC-05 | Require owner approval for naming conventions | §§7.6, 13.3, 18 ADR-010 |
| FEAT-000008 AC-06 | Preserve rename lineage and authorization in history | §§6.4, 13.4 |
| FEAT-000008 AC-07 | Workspace/release changes do not themselves rename branches | §§7.3, 7.6, 13.2 |
| FEAT-000009 AC-01 | Generate a repository-wide overview from canonical records | §§5.3, 11 |
| FEAT-000009 AC-02 | Filter by independent lifecycle dimensions | §§7.1, 11.1 |
| FEAT-000009 AC-03 | Link each entry to its canonical record and history | §§4.3, 11.1 |
| FEAT-000009 AC-04 | Show source, time, coverage and freshness | §§6.3, 11.3 |
| FEAT-000009 AC-05 | Use repository-native Markdown/JSON without a hosted UI | §§2.1, 11, 14.1 |
| FEAT-000009 AC-06 | View generation does not change canonical state | §§5.3, 11.3 |
| FEAT-000009 AC-07 | Provide distinct Library and Workspace views | §§3, 11.1–11.2 |
| FEAT-000009 AC-08 | Help agents select relevant branches without opening all history | §§4.2, 10.2, 11 |
| FEAT-000010 AC-01 | Surface explainable attention signals | §12 |
| FEAT-000010 AC-02 | Inspect available PR, commit, workflow, script and config dependencies | §12 |
| FEAT-000010 AC-03 | Attach source, time, confidence and coverage limitations | §§6.3, 12 |
| FEAT-000010 AC-04 | Do not infer abandonment or recommend deletion | §§12, 13.2 |
| FEAT-000010 AC-05 | Keep attention advisory and non-mutating | §12 |
| FEAT-000010 AC-06 | Avoid issue tracking, scheduling and project-management scope | §2.2 |
| FEAT-000010 AC-07 | Identify dependencies and blockers in current unreleased work | §§7.3, 12 |
| FEAT-000010 AC-08 | Locate historical branch references for investigations | §§8.4, 12 |
| FEAT-000011 AC-01 | Define supported owner-authorized non-destructive operations | §13.1 |
| FEAT-000011 AC-02 | Retirement preserves the branch reference and history | §13.2 |
| FEAT-000011 AC-03 | Branch deletion is unsupported | §13.2 |
| FEAT-000011 AC-04 | External disappearance preserves records and last known facts | §§8.2, 16 |
| FEAT-000011 AC-05 | Require revision-bound dependency review before retirement/rename | §§12, 13.3 |
| FEAT-000011 AC-06 | Bind requests to repository, identity, exact tip, effects and approval | §§6.7, 13.3 |
| FEAT-000011 AC-07 | Require explicit owner authority for accepted changes and operations | §§4.1, 10.1, 13.3 |
| FEAT-000011 AC-08 | Disclose GitHub rename side effects before approval | §13.4 |
| FEAT-000011 AC-09 | Do not claim descriptive restrictions enforce provider protections | §§7.1, 13.1 |
| FEAT-000011 AC-10 | Verify actual operation result by post-operation readback | §§6.7, 13.3 |
| FEAT-000011 AC-11 | Reconcile retirement with workspace membership and reinstatement | §§7.3–7.4, 13.2 |
| FEAT-000011 AC-12 | Use verified native rename; preserve exact tip/tree and stop on uncertainty | §13.4 |
| FEAT-000012 AC-01 | Define Workspace as current unreleased development, not worktrees | §7.3 |
| FEAT-000012 AC-02 | Require evidence/authorized declaration for membership | §§6.6, 7.3, 10.1 |
| FEAT-000012 AC-03 | Separate membership, disposition, activity, completion and release | §§7.1, 7.3 |
| FEAT-000012 AC-04 | Show participating branches, status, blockers and context at a glance | §11.2 |
| FEAT-000012 AC-05 | Route agents to relevant branches and historical context | §§8.4, 11.2 |
| FEAT-000012 AC-06 | Bind release condition to relevant work and revisions | §§6.6, 7.5 |
| FEAT-000012 AC-07 | Record workspace entry/exit and preserve branch identity | §7.4 |
| FEAT-000012 AC-08 | Refresh views without overwriting conflicts or unobserved work | §§8.2, 15–16 |
| FEAT-000012 AC-09 | Coordinate branch relationships without task/agent orchestration | §§2.2, 9 |
| FEAT-000012 AC-10 | Derive workspace from the same branch records without main changes | §§3, 4.2, 5.1, 7.3 |

## Coverage accounting

| Feature | Criteria mapped |
|---|---:|
| FEAT-000001 — Repository-wide Branch Discovery & Inventory | 7 |
| FEAT-000002 — Dedicated Repository Lifecycle Branch & Agent Entry Point | 8 |
| FEAT-000003 — Multidimensional Branch Lifecycle Classification | 9 |
| FEAT-000004 — Persistent Branch Identity & Records | 8 |
| FEAT-000005 — Continuous Branch Lifecycle & Retirement History | 9 |
| FEAT-000006 — Repository Branch Observation & Reconciliation | 8 |
| FEAT-000007 — Human & Agent Lifecycle Reporting | 8 |
| FEAT-000008 — Branch Naming & Disposition Conventions | 7 |
| FEAT-000009 — Repository Lifecycle Overview & Filtering | 8 |
| FEAT-000010 — Branch Attention & Dependency Signals | 8 |
| FEAT-000011 — Owner-Controlled Non-Destructive Lifecycle Operations | 12 |
| FEAT-000012 — Workspace Branch Coordination & Context Routing | 10 |
| **Total** | **102** |

## Review outcome

- All 12 canonical feature identities are represented.
- All 102 frozen acceptance criteria have an explicit architecture-section mapping.
- No new product feature or acceptance criterion is introduced by this matrix.
- Any implementation-level schema, provider, scheduling, retention or permission detail deferred in ARCH-ARCH-R1 remains deferred.
- This is architecture traceability, not test evidence. Implementation acceptance tests must be created and executed after architecture approval.
