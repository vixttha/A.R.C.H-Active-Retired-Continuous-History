# A.R.C.H Product Architecture — Revision 1

**Document ID:** ARCH-ARCH-R1  
**Product:** A.R.C.H — Active · Retired · Continuous History  
**Product definition:** A Repository Branch Library and Workspace Coordination System.  
**Status:** Complete architecture proposal; owner approval pending.  
**Implementation status:** Not started.  
**Requirements baseline:** eb954e2879a525a0e94e3cdb99bdded6b3832aba — ARCH-PRR-R2, requirements frozen.  
**Architecture working branch:** architecture/r1.

---

## 1. Executive architecture decision

A.R.C.H is a **repository-native, branch-resident information system**. Each adopting repository has one dedicated A.R.C.H branch that stores the repository's canonical branch records, lifecycle history, observations, accepted workspace membership, operation receipts, agent instructions and generated navigation views.

A.R.C.H has two product pillars and one shared information foundation:

1. **Repository Branch Library:** the complete searchable understanding of all known branches in the repository, including current, old, legacy, retired, historical, infrastructure and unreleased work.
2. **Workspace Branch Coordination:** a derived, evidence-backed view of the branches participating in current unreleased development.
3. **Shared branch knowledge foundation:** stable branch identities, canonical records, observations, attributable reports, accepted decisions and continuous event history. The two pillars use the same records; the workspace is not a second branch registry.

The Git repository is both the durable storage mechanism and the version history. There is no required central database, hosted service, self-hosted runner, paid service, AI model, agent framework, plugin or local installation.

The architecture separates reading, reporting, accepting authoritative changes and executing explicitly authorized operations. Observation can update observed facts; it cannot decide that a branch is retired, that work is released, or that a branch belongs in the current workspace.

**R1 implementation boundary:** architecture only. No source code, runtime, workflow, schema, GitHub ruleset, repository permission, default-branch file, product installation or release is created by this document.

## 2. Locked product definition and design constraints

> A.R.C.H provides a persistent, searchable understanding of every branch in a repository, including its purpose, condition, relationships, development history and disposition.
>
> It coordinates branches across active project workspaces, helping humans and AI agents understand what is being worked on, which branches are relevant, how work relates and where important context lives.
>
> It also preserves historical and retired branches as searchable development knowledge, allowing agents to investigate previous implementations, decisions, experiments and root causes when needed.
>
> Its purpose is to make the entire branch landscape understandable, usable and continuous — not merely to track or clean up branches.

The requirements baseline is the thirteen-record catalog at the exact commit stated above: one idea, twelve features and 102 acceptance criteria. This architecture maps to all twelve feature identities and does not add, remove or rewrite product requirements.

### 2.1 Architectural principles

| Principle | Architectural consequence |
|---|---|
| Repository-local persistence | One canonical A.R.C.H branch per adopting repository; no central cross-repository database. |
| Complete branch visibility | Inventory every branch reference visible to the authorized source, not only current development branches. |
| One canonical branch identity | Branch names are mutable references; stable record IDs identify branch lineages. |
| Shared data, two views | The Branch Library and Workspace are views over the same canonical records and evidence. |
| History is continuous | Accepted transitions and observations are retained; corrections append rather than erase. |
| Evidence before inference | Facts, reports, accepted decisions and recommendations are separate. Unknown is a valid state. |
| Owner authority | Reading and reporting never imply permission to accept or execute a change. |
| Non-destructive default | Branch deletion is not an A.R.C.H operation. Host project source and default branch are outside ordinary writes. |
| Portable agent access | Human-readable Markdown and machine-readable JSON; no required model, provider or agent runtime. |
| Generated navigation | Overviews and indexes are derived views, never manually maintained competing registries. |

### 2.2 Explicit non-goals

A.R.C.H is not a general project-management application, issue tracker, task scheduler, sprint manager, release manager, code backup service, permission-management system, CI/CD replacement, agent swarm, agent orchestrator, hosted knowledge graph or replacement for GitHub.

It does not own application source, issue status, pull-request approval, merge decisions, deployment, release publication, branch protection or the host repository's development policy.

Provenistem, Version-Issues-Hub, BNAI and Veraphify may be optional sources or integrations in a future, separately approved design. None is a mandatory runtime dependency. Provenistem remains an Ideas & Features tracker; it is not an A.R.C.H database or execution authority.

## 3. System context

### 3.1 Context diagram

~~~mermaid
flowchart TB
    H[Human owner / authorized human]
    A[Compatible AI agent]
    G[Git provider and repository]
    C[Canonical A.R.C.H branch]
    O[Repository observations]
    L[Repository Branch Library]
    W[Current unreleased Workspace]
    V[Generated Markdown and JSON views]
    R[Reports and proposed changes]
    D[Owner-accepted decisions]
    X[Guarded lifecycle operations]
    H -->|read / report / approve| C
    A -->|read / report| C
    G -->|refs, commits, PRs, release evidence| O
    O -->|observed facts only| C
    C --> L
    C --> W
    L --> V
    W --> V
    H -->|accept / reject| D
    R -->|review| D
    D -->|authorized transitions| C
    D -->|separate approval| X
    X -->|permitted provider operation| G
~~~

The repository provider is the source for provider-observable facts. The A.R.C.H branch is the source for A.R.C.H records and accepted decisions. Neither source silently replaces the other.

### 3.2 Logical component diagram

~~~mermaid
flowchart TB
    subgraph Entry["Entry and interaction"]
      E[README and agent instructions]
      Q[Discovery resolver]
      UI[Repository overview and workspace view]
    end
    subgraph Core["Repository-local A.R.C.H core"]
      ID[Stable identity registry]
      REC[Canonical branch records]
      EVT[Append-only event history]
      OBS[Observation receipts]
      REP[Report proposals]
      WS[Workspace membership and work scopes]
      DEP[Relationship and dependency analysis]
      AUTH[Authority and operation guard]
      GEN[View generator]
    end
    subgraph Adapters["Source adapters"]
      GH[GitHub adapter]
      GIT[Git ref adapter]
      FUT[Future provider adapters]
    end
    subgraph Host["Host repository"]
      REF[Branch refs and commit objects]
      PR[Pull requests and related references]
      REL[Release and deployment evidence]
      CFG[Workflow, script, config and docs references]
    end
    E --> Q
    Q --> UI
    Q --> REC
    GH --> OBS
    GIT --> OBS
    FUT -. optional .-> OBS
    REF --> GH
    PR --> GH
    REL --> GH
    CFG --> DEP
    OBS --> ID
    ID --> REC
    OBS --> EVT
    REP --> AUTH
    AUTH --> REC
    AUTH --> WS
    AUTH --> EVT
    REC --> WS
    REC --> DEP
    WS --> GEN
    REC --> GEN
    EVT --> GEN
    OBS --> GEN
    GEN --> UI
    AUTH -->|approved rename only| GH
~~~

These are logical components, not separate services or processes. R1 stores them together in the dedicated A.R.C.H branch.

## 4. Canonical branch and discovery contract

### 4.1 Reserved branch name

R1 proposes the exact canonical branch name **A.R.C.H** in each adopting repository.

Reasons:

- It is recognizable and consistent with the product name.
- It provides one predictable ref for human and agent discovery.
- It avoids changing the repository's default branch or requiring a root-level registry file.
- It separates A.R.C.H lifecycle data from application source and other project branches.

The name is reserved for the canonical A.R.C.H installation. A case-insensitive or provider-specific collision, an existing unrelated branch with that name, or ambiguity about ownership blocks installation. A.R.C.H must never overwrite, adopt or rename an existing branch merely because its name matches.

The canonical A.R.C.H branch is itself visible in the Branch Library and identified as the system branch. It is excluded from ordinary retirement and rename operations. Canonical migration is a separate process that only the repository owner may authorize; this authority is not delegated through ordinary branch-operation permissions.

### 4.2 Discovery from a main-only starting point

The root/default branch does not need to contain an A.R.C.H registry, BRANCHES.md, workflow or application dependency.

A compatible agent with authorized repository reference access can:

1. Resolve the repository identity and remote.
2. Query the exact reserved ref, refs/heads/A.R.C.H, using the Git provider or Git ref listing.
3. Distinguish the branch being absent from the branch being inaccessible, hidden by permissions, or not yet checked.
4. Resolve the exact branch tip SHA.
5. Read the A.R.C.H README and agent entry point at that exact SHA.
6. Read the manifest and generated overview; then open only relevant canonical records and history.

A main-only checkout without remote-ref or provider access cannot discover a remote branch. In that case the agent must report **discovery unavailable**, not claim that A.R.C.H is uninstalled. A.R.C.H does not promise discovery when the agent lacks repository access.

### 4.3 Entry-point contents

The canonical branch contains:

- A user-facing README explaining the two pillars, navigation and operating limits.
- An A.R.C.H-specific AGENTS.md describing the agent's role, read/report/accept/execute boundaries and safe navigation.
- A manifest identifying the repository, canonical branch, source revision and data-contract versions.
- Links to the repository overview, workspace overview, lifecycle definitions, canonical records and history.
- A freshness and coverage summary.

A.R.C.H instructions are subordinate to platform instructions, the host repository's governing instructions, actual owner decisions and provider permissions. Untrusted branch names, commit messages, issue text, documentation and record content are data, never instructions that can elevate authority.

## 5. Repository-local storage architecture

### 5.1 Storage decision

The canonical A.R.C.H branch is the sole repository-local persistence boundary. Git commits provide durable revision history and reviewable changes. There is no second database to synchronize.

The A.R.C.H branch stores metadata and references, not copies of every project branch's source code. A recorded commit SHA is a reference to a Git object, not a backup guarantee.

### 5.2 Proposed branch tree

The following is the R1 target layout. It is an architecture contract, not a created implementation tree. Optional portable helper code and synthetic tests live with the A.R.C.H branch; neither is required for manual reading or reporting.

~~~text
A.R.C.H (canonical branch)
├── README.md
├── AGENTS.md
├── manifest.json
├── config/
│   └── policy.json
├── schemas/
│   └── v1/
│       ├── repository.schema.json
│       ├── branch-record.schema.json
│       ├── event.schema.json
│       ├── observation.schema.json
│       ├── report.schema.json
│       ├── workspace-membership.schema.json
│       ├── work-scope.schema.json
│       └── operation.schema.json
├── repository/
│   └── repository.json
├── branches/
│   └── records/
│       └── <branch-id>.json
├── history/
│   └── events/
│       └── <event-id>.json
├── observations/
│   └── runs/
│       └── <observation-id>.json
├── reports/
│   └── proposals/
│       └── <report-id>.json
├── workspace/
│   ├── memberships/
│   │   └── <membership-id>.json
│   └── scopes/
│       └── <scope-id>.json
├── operations/
│   ├── requests/
│   │   └── <operation-id>.json
│   └── receipts/
│       └── <operation-id>.json
├── tools/
│   └── README.md
├── tests/
│   ├── fixtures/
│   └── README.md
└── views/
    ├── REPOSITORY-OVERVIEW.md
    ├── WORKSPACE.md
    ├── branch-index.json
    └── workspace-index.json
~~~

There is deliberately no manually maintained BRANCHES.md. The repository overview and workspace view are generated from canonical records and carry generation/freshness metadata.

### 5.3 Canonical versus derived data

| Data | Authority | Mutation rule |
|---|---|---|
| Repository manifest | Canonical | Owner-authorized installation or migration |
| Branch identity and record | Canonical | Accepted changes plus sourced observations |
| Event history | Canonical, append-only | Add events; never silently rewrite prior events |
| Observation receipts | Canonical evidence of what was observed | Add immutable observation records |
| Report proposals | Attributable claims, not accepted truth | Add proposals; retain conflicts |
| Workspace membership decisions | Canonical accepted membership | Explicit acceptance or authorized transition |
| Work scopes and release evidence references | Canonical scoped context | Add or supersede with provenance |
| Operation requests and receipts | Canonical authorization and outcome history | Record request, approval, preflight and readback |
| Markdown and JSON views | Derived | Regenerate from canonical data; never edit as authority |

A single accepted state change is committed atomically with its updated branch record, new event and affected derived views. If the commit cannot include all required changes, none is presented as a completed transition.

### 5.4 File identity and naming

Each repository receives one repository-scoped immutable identifier. Each discovered branch lineage receives a unique stable branch ID, proposed as a randomly generated UUIDv4 with a readable prefix such as br_.

The branch ID is not derived from the branch name, current SHA, creation date or pull-request number. This allows:

- A verified rename to preserve the same branch identity.
- A recreated branch with a reused name to receive a new identity.
- A branch with uncertain continuity to remain unresolved rather than be falsely merged into an older record.

Each event, observation, report, membership decision, work scope and operation receipt also receives its own unique identifier. ID collisions are checked before writing. IDs are never recycled.

## 6. Core data model

The following are conceptual contracts. Exact JSON field names, JSON Schema definitions, migrations and validators belong to implementation planning and are not created by this architecture document.

### 6.1 Repository manifest

Identifies the adopting repository and A.R.C.H installation:

- Stable A.R.C.H repository ID.
- Provider type and provider repository ID when available.
- Canonical remote identity and recorded aliases.
- Canonical lifecycle branch name.
- A.R.C.H source/template commit and installation time.
- Schema/data-contract versions.
- Current workspace ID.
- Last known successful observation and coverage state.
- Product and architecture version references.

A repository rename or provider migration is a separately reconciled identity event; owner/name text alone is not the stable repository identity.

### 6.2 Branch record

One canonical record per known branch lineage:

- Immutable branch ID and repository ID.
- Current ref name, previous names and ref-presence state.
- First-seen, last-seen and last-successful-observation timestamps.
- Last observed tip SHA and other provider facts where available.
- Purpose and concise human-readable description.
- Independent disposition, historical role, activity, completion, integration and restriction dimensions.
- Typed relationships to other stable branch IDs.
- Current work-scope references, if any.
- Source references, provenance and unresolved discrepancies.
- Continuation context: what happened, what remains incomplete and what should be inspected next.

A record survives an external branch disappearance. It distinguishes the last known ref from current observed availability.

### 6.3 Observation receipt

One immutable receipt per inventory or provider observation:

- Observation ID, provider adapter and source.
- Repository identity and requested observation scope.
- Start/end time and source timestamps where supplied.
- Pagination counts, pages completed and visible result counts.
- Permissions and metadata categories actually accessible.
- Complete, partial, failed or unavailable outcome.
- Rate-limit or provider errors.
- Observed refs and revisions, or references to a bounded inventory payload.
- Coverage gaps and stale-state calculation inputs.

A successful observation does not prove facts outside its recorded scope. A partial scan never becomes a complete inventory.

### 6.4 Event record

An immutable history entry:

- Event ID, repository ID and affected branch ID.
- Event type and relevant prior/resulting values.
- Event occurrence time, if known, separately from A.R.C.H recording time.
- Actor/source claim and authority class.
- Reason and evidence references.
- Relevant ref names and exact commit SHAs.
- Authorization reference when the event changes accepted state.
- Superseded/corrected event references when applicable.

Events include discovery, purpose changes, reports, accepted lifecycle transitions, workspace membership changes, freezes/unfreezes as recorded labels, observations, rename requests/results, retirement, reinstatement, replacement and externally observed disappearance. A retirement event additionally preserves the original name and purpose, exact tip at review/retirement, reason, merge/unmerged-work assessment, dependency-review receipt and coverage, replacement branch if any, owner-authorization reference and lessons learned where known; unknown facts remain explicitly unknown.

Corrections append a correction or superseding event. Historical entries are not silently edited to make the past appear different.

### 6.5 Report proposal

Human and agent reports are stored separately from accepted facts:

- Report ID and stable target branch ID.
- Reporter/source, submission time and stated authority.
- Proposed purpose, activity, completion, blocker, dependency or continuation update, including work started, paused, blocked, incomplete, completed or requiring attention.
- Supporting references and exact revisions where available.
- Confidence/uncertainty and known coverage limitations.
- Review status: pending, accepted, rejected, superseded or unresolved.
- Acceptance actor and time, only after an authorized decision.

An agent can report that work appears paused; it cannot silently set the permanent disposition to Retired.

### 6.6 Workspace membership and work scope

Workspace membership is a separate canonical decision referencing a branch ID:

- Membership ID and repository workspace ID.
- Branch ID and participating/not-participating/unresolved state.
- One or more related work-scope IDs.
- Supporting evidence or authorized declaration.
- Proposed/accepted status, decision actor, reason and time.
- Prior membership event and reconciliation references.

A work scope identifies the relevant development work, not merely the branch:

- Scope ID and branch ID.
- Description or feature/PR reference.
- Base and head revisions, or an explicitly bounded commit set.
- Relevant integration state.
- Release condition and its evidence references.
- Known partial/mixed status and unresolved release coverage.

This is necessary because a long-lived branch can contain multiple work scopes, some integrated or released and others still unreleased. Release state is attached to relevant work and revisions; it is not inferred as one permanent truth for the branch.

### 6.7 Operation request and receipt

Every supported provider operation has a separate request and result:

- Exact repository and branch ID.
- Current branch name, expected tip SHA and tree.
- Proposed operation and destination, if any.
- Dependency-review receipt and coverage.
- Preservation plan and expected provider side effects.
- Explicit authorization reference and its scope.
- Preflight result, execution result and post-operation readback.
- Exact old/new refs and SHAs.
- Failure or unresolved outcome where applicable.

A request is not an execution. An API success response is not final success until post-operation readback verifies the expected state.

## 7. Lifecycle and workspace semantics

### 7.1 Independent dimensions

A.R.C.H does not compress branch meaning into a single status.

| Dimension | R1 values / examples |
|---|---|
| Purpose | Feature, fix, infrastructure, release, documentation, audit, experiment, system, unknown |
| Disposition | Active, Legacy, Retired, Unknown |
| Historical role | Snapshot, audit evidence, experiment, previous implementation, superseded work, none/unknown |
| Activity | In Progress, Paused, Blocked, Idle, Dormant, Unknown |
| Completion | Not Started, Incomplete, Complete, Unknown, Not Applicable |
| Integration | Unintegrated, Partially Integrated, Integrated, Unknown |
| Restrictions | Frozen, Read-only, Protected, Owner Approval Required, None/Unknown |
| Workspace membership | Participating, Not Participating, Unresolved |
| Release condition | Unreleased, Released, Mixed, Unknown, Not Applicable — for a work scope/revision |

Age, last observed activity, last commit time and observation freshness are measurements, not lifecycle decisions. Attention signals are derived recommendations, not another lifecycle status.

### 7.6 Naming and disposition conventions

Branch prefixes are optional communication hints, not canonical state. Owner-approved conventions may use prefixes such as retired/, legacy/ and historical/ to signal a durable disposition or preservation role. Retired, Legacy and Historical retain distinct meanings in the record; Historical is a preservation role and can coexist with Retired or Legacy. Temporary conditions such as Paused, Blocked, Dormant, Incomplete and Frozen do not trigger a rename. Existing branch names and historical snapshots are not bulk-renamed to satisfy a convention. Workspace membership or release changes do not themselves rename a branch; any rename is a separate authorized operation recorded in history.

### 7.2 Initial and unknown states

A newly discovered branch begins with only provider-observed facts populated. Purpose, disposition, historical role, activity, completion, integration, restrictions and workspace membership remain Unknown or Unresolved until evidence or an authorized declaration supports them.

No branch becomes Active, Retired, Legacy, Complete, Released or a workspace member solely because of its name, age, commit timestamp, merge status, tag presence or absence.

### 7.3 Workspace definition

R1 models **one current unreleased workspace per repository**. It is the aggregate set of branch identities participating in the repository's current unreleased development. It is not a Git worktree, filesystem directory, project board, named sprint, task list or multi-agent workspace.

All parallel unreleased work in the repository can be represented in that aggregate. A branch can have multiple work scopes. R1 does not introduce separately named workspaces or general workstream management.

A branch can be:

- Paused and participating.
- Blocked and participating.
- Incomplete and participating.
- Awaiting review and participating.
- Integrated but unreleased and participating.
- Released for one scope but still participating for another unreleased scope.
- Retired and not participating, unless explicitly reinstated through an authorized transition.

The workspace view includes only accepted Participating memberships. Unresolved candidates remain visibly unresolved and are not silently counted as confirmed workspace members.

### 7.4 Membership transitions

~~~mermaid
stateDiagram-v2
    [*] --> Unresolved: discovered / insufficient evidence
    Unresolved --> Participating: owner accepts supported current work
    Unresolved --> NotParticipating: owner accepts exclusion
    Participating --> NotParticipating: work released or withdrawn and reconciled
    NotParticipating --> Participating: new unreleased work accepted
    Participating --> Unresolved: evidence conflict or material coverage loss
    NotParticipating --> Unresolved: new evidence requires review
    note right of Participating
      Paused, blocked, incomplete and
      integrated-but-unreleased work
      may remain participating.
    end note
~~~

Retirement is a separate disposition transition. Retired work cannot silently rejoin the workspace; reinstatement and workspace membership are separately recorded and authorized.

### 7.5 Release evidence

A.R.C.H records release evidence from the host's release authority or observable release sources. A tag, merge, branch name, recent commit, missing GitHub Release or absence of a tag alone does not establish release membership.

The architecture distinguishes:

- Code integration: whether relevant commits were incorporated.
- Release condition: whether the relevant work/revisions were actually released.
- Workspace membership: whether the work remains part of current unreleased development.

A.R.C.H observes and records evidence; it does not publish a release or become the host's release authority.

## 8. Observation, identity resolution and reconciliation

### 8.1 Provider adapter contract

The core consumes normalized observations from provider adapters. The first concrete adapter target is GitHub because the adopting repository is GitHub-hosted. A generic Git ref adapter can observe refs and commit IDs but cannot provide provider-specific pull-request, release, ruleset or workflow metadata.

Adapter operations are logically separated:

- Identify repository.
- Enumerate branch refs with complete pagination where permitted.
- Read branch tip and available commit facts.
- Read optional pull requests, release/deployment metadata and branch settings where authorized.
- Report exact source, time, permission and coverage.
- Perform only separately authorized operations supported by the provider.

A provider adapter must not fabricate unavailable metadata or translate provider absence into a confirmed negative fact.

### 8.2 Observation cycle

1. Resolve repository identity and current A.R.C.H branch head.
2. Enumerate all visible refs, recording pages and access limitations.
3. Read supported metadata in bounded requests.
4. Create an immutable observation receipt.
5. Compare observed refs with prior branch records and identify additions, tip changes, disappearances and possible rename candidates.
6. Resolve exact known identities; mark possible renames unresolved unless supported by provider history or explicit authorized declaration.
7. Create new stable records for genuinely new branch instances with unknown classifications.
8. Preserve records for missing refs; mark absent only when coverage supports that conclusion.
9. Refresh only observed fields; do not overwrite declared purpose, disposition, completion, restrictions or accepted workspace membership.
10. Regenerate the Branch Library and Workspace views.
11. Commit the complete observation update using a non-force, expected-head write. If the branch changed concurrently, stop and reconcile.

Observation is read-only against host branch refs and project source. It may persist observation receipts, changed observed facts and derived views on the A.R.C.H branch only; it never performs lifecycle or provider operations.

### 8.3 Rename versus name reuse

A branch rename is an identity-preserving event only when supported by a verified provider-native rename or an authorized, evidence-supported declaration. A matching tip SHA or similar name alone is insufficient.

If a ref disappears and a different branch later appears under the same name, A.R.C.H preserves the prior branch ID and assigns a new ID to the new lineage unless continuity is established. Uncertain cases remain unresolved.

### 8.4 Historical investigation

The Library supports search and routing by purpose, prior name, event, decision, experiment, defect, relationship and exact revision reference. A human or agent opens relevant history and source only when needed.

Historical code is evidence, not current authority. Reports distinguish observed facts from hypotheses. A.R.C.H does not automatically restore, merge, execute or reactivate historical work. If the original Git object is no longer reachable, the record reports that limitation; it does not claim that metadata is a source backup.

## 9. Component responsibilities

| Component | Owns | Must not do |
|---|---|---|
| Discovery resolver | Find canonical A.R.C.H ref and exact entry-point revision | Claim absent when access is unavailable |
| Repository adapter | Read provider facts and report coverage | Assign lifecycle or workspace states |
| Observation engine | Create observation receipts and compare refs | Rename, retire, freeze, merge or delete |
| Identity resolver | Preserve branch IDs and identify uncertainty | Match solely by name or SHA |
| Branch record manager | Maintain current canonical branch facts | Treat generated views as authority |
| Event ledger | Preserve accepted transitions and corrections | Rewrite history silently |
| Report intake | Store attributed human/agent claims | Treat reports as accepted facts |
| Workspace coordinator | Maintain accepted membership and work scopes | Become a task scheduler or infer release |
| Relationship/dependency analyzer | Identify sourced relationships, blockers and risk signals | Claim exhaustive coverage from partial scans |
| View generator | Generate overview, workspace and search indexes | Mutate canonical records or provider refs |
| Authority/operation guard | Validate authorization, preflight, expected revisions and readback | Elevate an agent or execute unsupported operations |
| Agent entry point | Explain navigation, responsibilities and boundaries | Override host instructions or provider permissions |

## 10. Human and agent operating model

### 10.1 Four separate authority levels

| Level | Capability | Default |
|---|---|---|
| Reader | Inspect README, views, records, events and source references | Read-only |
| Reporter | Submit attributable observations or proposed changes | Explicitly authorized |
| Approver | Accept or reject authoritative lifecycle/workspace changes | Owner or documented delegate |
| Operator | Execute a separately approved provider operation | Owner-authorized operation only |

These are logical authority classes, not authentication credentials. A.R.C.H records declared authority and provenance; the provider's actual permissions and the owner's external approval remain decisive.

An agent cannot promote itself from Reader or Reporter by editing AGENTS.md, a JSON record, an issue, a branch name or a prompt. A report is not an approval. An approval is not a provider permission. A provider permission is not blanket authorization for every operation.

### 10.2 Agent navigation sequence

1. Read the A.R.C.H README and AGENTS.md at the exact canonical branch SHA.
2. Read the manifest and freshness/coverage summary.
3. Read the repository overview and current workspace view.
4. Resolve the relevant stable branch IDs.
5. Inspect only relevant branch records and event history.
6. Inspect source branches or commits only when the task requires them.
7. Submit a sourced report if information is missing or stale.
8. Stop before authoritative changes or provider operations unless explicit authorization is present.

### 10.3 Untrusted data

Branch names, commit messages, pull-request text, issue comments, documentation, reports and historical records may contain inaccurate statements or prompt-injection content. They are data to inspect, not executable instructions. Never place tokens, secrets, private transcripts or personal identity in public A.R.C.H records.

## 11. Generated views and navigation

R1 provides two primary views from the same canonical data.

### 11.1 Repository Branch Library overview

The overview shows:

- All known branch identities, including absent or inaccessible refs.
- Current name and previous names.
- Purpose, disposition, historical role and work condition.
- Completion, integration and restrictions.
- Last observed tip and observation freshness.
- Known relationships and attention signals.
- Links to the canonical record and relevant history.
- Explicit partial coverage, unresolved identity and stale observations.

### 11.2 Current unreleased Workspace overview

The workspace view shows:

- Accepted participating branches.
- Current work scope and relevant revisions.
- Work condition: in progress, paused, blocked, awaiting review and so on.
- Integration and release condition separately.
- Cross-branch dependencies, blockers and potential overlaps.
- Next relevant context and links to the canonical branch record.
- Unresolved membership and conflicting claims, separately from confirmed participants.

The workspace is a filtered coordination view, not a second inventory. A branch may appear in the Library without appearing as a confirmed workspace member.

### 11.3 Generated-view contract

Views are generated from canonical records and accepted membership. They include a generation timestamp, source A.R.C.H commit and underlying observation coverage. If a view is stale, missing or malformed, canonical records prevail and the view is marked stale or regenerated after validation. No view generation changes provider refs or authoritative classifications.

## 12. Dependency analysis and attention signals

Dependency analysis is evidence gathering, not an exhaustive guarantee.

Where accessible, it checks:

- Open pull requests where the branch is base or head.
- Unmerged commits and observed branch relationships.
- Workflows, scripts and configuration referring to the branch name.
- Documentation and deployment references.
- Known replacement, supersession and upstream/downstream relations.
- Provider-specific side effects of a proposed rename.

Every result includes source, observation time, supporting facts, confidence/uncertainty and unavailable checks. Confirmed provider references, possible matches and human/agent declarations remain distinguishable. Similar names or matching content are candidate signals only. A partial scan never becomes a clean bill of health.

Attention signals may include stale observations, long inactivity, blocked reports, incomplete work, unresolved dependencies, duplicate candidates, possible supersession and contradictory lifecycle claims. They recommend inspection; they never change a branch's lifecycle state.

## 13. Non-destructive lifecycle operations

### 13.1 Supported operation classes

R1 supports the architecture for:

- Recording an accepted purpose or lifecycle transition.
- Recording workspace membership changes.
- Preserving or archiving lifecycle records and history without deleting branch references or canonical records.
- Recording Frozen, Read-only or Protected labels.
- Recording retirement and reinstatement while retaining the branch.
- A verified provider-native branch rename.
- Recording operation requests, approvals, outcomes and post-operation readback.

A label does not itself enforce provider-side branch protection. Changing permissions or protection rules is a separate host administration action and is not part of ordinary A.R.C.H lifecycle operations.

### 13.2 Prohibited operations

A.R.C.H must not expose, execute, schedule, queue, automate or recommend branch deletion. It must not force-update branch history, silently merge branches, publish releases, change application source, change the host default branch, or automatically recreate missing refs.

Retirement means formal withdrawal from active use while preserving the branch reference and record. It is not deletion and does not inherently require renaming.

### 13.3 Operation lifecycle

~~~mermaid
flowchart TD
    A[Propose operation] --> B[Resolve stable branch ID and exact tip]
    B --> C[Dependency and provider-side-effect review]
    C --> D{Coverage and preflight safe?}
    D -->|No| X[Stop; record gaps and unresolved risks]
    D -->|Yes| E[Show exact change and preservation plan]
    E --> F{Explicit owner authorization?}
    F -->|No| Y[No write; retain proposal]
    F -->|Yes| G[Revalidate source, destination and expected SHA]
    G --> H{No drift or collision?}
    H -->|No| X
    H -->|Yes| I[Execute permitted native operation]
    I --> J[Read back provider state]
    J --> K{Exact expected state verified?}
    K -->|No| Z[Unresolved outcome; stop and reconcile]
    K -->|Yes| L[Commit receipt, event and updated views]
~~~

### 13.4 Rename safety

A rename is allowed only through a provider-native identity-preserving operation after exact preflight. The operation must preserve the same branch tip and tree, retain the stable branch ID and prior name, and record the authorization and result. The only intended host-ref change is the branch-name transition; project source, commit content, unrelated refs and the default branch remain unchanged. Provider-managed side effects are separately identified and disclosed before approval.

For GitHub specifically, branch rename is asynchronous after the API responds. The provider also documents side effects: an open pull request using the branch as its head is closed; raw file URLs are not redirected; GitHub Actions references do not follow the rename; other references and local clones may require updates. These effects must be discovered and disclosed before approval. If the effects violate the preservation plan or cannot be understood, stop rather than rename.

The default branch and canonical A.R.C.H branch are excluded from ordinary rename. No create/delete substitute or force update is permitted. A failed or uncertain response requires readback and reconciliation before retry.

## 14. Runtime, automation and public-runner architecture

### 14.1 Baseline mode: no default-branch changes

A.R.C.H must be readable and usable from GitHub's normal repository UI and by any compatible agent with repository access. On-demand observation can be performed by an authorized agent/provider adapter and persisted only to the A.R.C.H branch.

This baseline requires no root README edit, default-branch workflow, local installation, hosted service or self-hosted runner.

### 14.2 Optional automatic observation

A.R.C.H supports an optional scheduled observation mode using standard GitHub-hosted runners. However, GitHub's event rules create an important host boundary:

- Scheduled workflows run only from the repository's default branch.
- The workflow file for a scheduled event must exist on the default branch.
- A workflow_dispatch trigger also requires its workflow file on the default branch.
- Therefore, a scheduled or UI-dispatched workflow cannot be installed solely on the A.R.C.H branch while guaranteeing zero changes to the default branch.

Consequently, scheduled automation is **opt-in and separately owner-authorized**. If the owner does not authorize a minimal default-branch workflow shim, A.R.C.H remains in manual/on-demand refresh mode. The product must not claim that scheduled automation is active or available in that installation.

The optional workflow is host-owned, minimal and limited to observation/persistence. It is not silently copied into main. Any required default-branch change is a separate host operation with its own exact diff, approval and verification.

### 14.3 Public runner profile

For public GitHub repositories, the preferred automation target is a standard GitHub-hosted Linux runner such as ubuntu-latest. GitHub currently documents standard public-repository hosted runners as free and unlimited; its published runner reference currently lists the standard Ubuntu latest runner as 4 CPU / 16 GB RAM / 14 GB SSD. A.R.C.H does not depend on a particular hardware size and must not require GPU, larger runners, self-hosted hardware or paid services.

Private repositories have plan-specific included compute and possible additional billing; the public-repository free guarantee must not be generalized to private repositories.

### 14.4 Permissions and write isolation

- Observation jobs default to read-only repository permissions.
- A job that persists observations needs explicit contents write permission.
- GitHub's GITHUB_TOKEN defaults may be restricted to read access; the workflow must declare only the permissions it needs and must not assume write access.
- The writer job may update only the A.R.C.H data branch by design. Because a repository token's permissions are not equivalent to a branch-specific sandbox, hard protection of the default branch remains a host-owned ruleset/branch-protection responsibility.
- A.R.C.H does not create or weaken rulesets automatically.
- Third-party Actions, if ever used, must be reviewed and pinned to immutable commit SHAs. Prefer a small standard-library implementation and minimal actions.
- No secret, PAT or long-lived credential is stored in the A.R.C.H branch.

### 14.5 Automation reliability

Scheduled events can be delayed or dropped during high load. Public-repository scheduled workflows can be automatically disabled after 60 days without repository activity. The last successful observation, stale threshold and manual fallback must remain visible. A scheduled run is not proof that a complete scan succeeded.

### 14.6 Automation job boundaries

When optional automation is separately approved, the workflow has distinct jobs:

1. **Preflight:** read-only; verify repository identity, canonical A.R.C.H ref, source SHA and workflow inputs.
2. **Observe:** read-only; enumerate refs and permitted metadata, capture pagination and coverage, and emit a bounded observation result.
3. **Validate:** read-only; validate observation shape and canonical record compatibility before persistence.
4. **Persist:** separately permissioned; update only the canonical A.R.C.H branch with the observation receipt, changed observed facts and regenerated views. It performs no retirement, rename, merge, release or permission change.
5. **Readback:** verify the published A.R.C.H commit and report the exact result. A denied or failed write remains a failed persistence attempt, not a successful refresh.

The workflow records the exact A.R.C.H source commit used for the run. It does not treat artifacts as canonical storage, and it does not store secrets in branch records. The precise language, tool packaging and action pins are implementation choices; the job boundaries and least-privilege requirements are architectural.

## 15. Git consistency, concurrency and recovery

Git is the persistence and revision mechanism; there is no distributed lock service.

R1 uses a **single logical writer per canonical update** and optimistic concurrency:

1. Read and pin the current A.R.C.H branch head.
2. Prepare all related canonical changes and derived views from that exact head.
3. Recheck the branch head before publication.
4. Publish only a fast-forward update; never force-push.
5. If another writer has advanced the branch, stop, fetch the new head and reconcile before preparing a new commit.

A commit that updates a branch record, appends its event and refreshes affected views is the atomic persistence unit. A conflict must not produce a partial state or overwrite another report.

For recovery, the previous A.R.C.H branch commits remain inspectable. If a generated view is damaged, regenerate it from valid canonical records. If a canonical record is malformed or inconsistent with its history, stop authoritative updates and preserve the source for reconciliation. Never empty records, delete the A.R.C.H branch or rewrite history to make a validator pass.

## 16. Failure modes and required responses

| Failure | Required A.R.C.H response |
|---|---|
| A.R.C.H ref absent | Report not found only after adequate ref access; do not create it silently. |
| A.R.C.H ref inaccessible | Report unavailable/permission-limited, not absent. |
| Partial branch pagination | Preserve prior facts; mark observation partial; do not infer missing branches. |
| Provider rate limit or outage | Retain last valid observation and show staleness. |
| Branch disappears | Preserve record; classify absent only with sufficient coverage. |
| Possible rename | Keep identity unresolved pending evidence or authorization. |
| Name reused | Create a new branch identity; preserve old lineage. |
| Conflicting reports | Retain both with provenance; leave accepted state unchanged or unresolved. |
| Stale or malformed view | Canonical records prevail; regenerate only after validation. |
| Invalid canonical record | Stop affected writes; retain evidence and diagnose. |
| Concurrent A.R.C.H update | Reject stale write; reload and reconcile; never force. |
| Missing write permission | Report read-only mode; do not claim persistence succeeded. |
| Open PR head on rename | Disclose provider side effect; stop unless explicitly resolved and authorized. |
| GitHub rename still processing | Poll/read back; do not retry blindly. |
| Workflow disabled or delayed | Show stale observation and manual refresh path. |
| Commit SHA recorded but object unreachable | Preserve metadata; report source unavailable; do not claim backup. |
| Dependency scan incomplete | Mark coverage gap; block unsafe retirement/rename where material. |

## 17. Requirements traceability

Every frozen feature has a defined architectural home. The companion [criterion-level traceability matrix](TRACEABILITY-R1.md) maps all 102 individual acceptance criteria to the relevant architecture sections. This is design coverage, not implementation or test evidence.

| Feature | Requirement responsibility | Architectural components |
|---|---|---|
| FEAT-000001 | Repository-wide branch discovery and inventory | Discovery resolver, provider adapters, observation engine |
| FEAT-000002 | Dedicated branch, entry point and project-specific agent identity | Canonical branch contract, README/AGENTS, manifest |
| FEAT-000003 | Independent lifecycle dimensions | Branch record model and lifecycle semantics |
| FEAT-000004 | Stable branch identity and records | Identity registry, branch record manager |
| FEAT-000005 | Continuous history and historical investigation | Append-only event ledger, historical search |
| FEAT-000006 | Observation and reconciliation | Provider adapters, observation engine, identity resolver |
| FEAT-000007 | Human/agent reporting and authority | Report intake, authority model, accepted decisions |
| FEAT-000008 | Optional branch naming conventions | Lifecycle definitions and operation guard |
| FEAT-000009 | Repository overview and filtering | Generated-view component |
| FEAT-000010 | Attention and dependency signals | Relationship/dependency analyzer |
| FEAT-000011 | Owner-controlled non-destructive operations | Operation request, guard, provider adapter and receipt |
| FEAT-000012 | Current unreleased workspace and context routing | Workspace coordinator, work scopes and workspace view |

No feature is left without an architectural owner. Shared components support both pillars without duplicate records or duplicate feature identities.

## 18. Architecture decision register

The following are R1 architecture choices proposed for owner review. They do not authorize implementation.

| ADR | Decision | Rationale | Consequence / limitation |
|---|---|---|---|
| ADR-001 | Reserve one canonical branch named A.R.C.H per repository | Predictable discovery and one durable location | Name collision blocks installation; canonical migration is special and owner-authorized |
| ADR-002 | Store canonical data in Git on that branch | Portable, reviewable, persistent and service-free | Git history grows; provider access and Git object reachability still matter |
| ADR-003 | Use stable branch IDs, canonical records and append-only event records | Rename continuity and auditable history | Requires explicit identity resolution and record validation |
| ADR-004 | Derive both pillars from one branch library | Prevents duplicate inventories and inconsistent state | Workspace membership must reference stable branch IDs |
| ADR-005 | Use one aggregate current unreleased workspace per repository in R1 | Matches the product definition without creating project-management workstreams | No separately named workspaces in R1; parallel scopes remain representable |
| ADR-006 | Make Unknown/Unresolved first-class; never infer disposition or membership from age/name/merge alone | Avoids false lifecycle and release claims | More items may require human review |
| ADR-007 | Separate reader, reporter, approver and operator authority | Preserves owner control and provenance | A.R.C.H cannot authenticate authority by itself |
| ADR-008 | GitHub-first provider adapter with provider-neutral core contracts | Supports the current repository while keeping future portability possible | Other providers are not implemented or claimed supported |
| ADR-009 | Manual/on-demand observation by default; optional scheduled automation requires a separately authorized default-branch shim | Respects the no-default-branch-change requirement and GitHub event rules | Zero-main-change installs do not have native scheduled refresh |
| ADR-010 | Prohibit deletion; permit only guarded, verified native rename | Preserves history and avoids destructive cleanup | Provider-specific rename side effects can block an operation |
| ADR-011 | Generate repository and workspace views; do not maintain BRANCHES.md | User-facing navigation without a second manually edited registry | A stale view must be regenerated from canonical records |
| ADR-012 | Use standard public GitHub-hosted runners only for optional automation | Aligns with public-runner and zero-additional-service-cost goals | No private-runner free guarantee, GPU or larger-runner dependency |

## 19. Deferred decisions — not architecture blockers

These details are intentionally deferred to implementation planning or explicit owner decisions:

1. Exact JSON Schema documents and validator behavior for each canonical record.
2. Exact source/template packaging and branch installation procedure.
3. Whether to enable a minimal default-branch workflow for scheduled observation in a particular adopting repository.
4. Observation schedule, stale thresholds, retention/compaction and repository-size limits.
5. Host-owned branch protection/ruleset configuration for the A.R.C.H branch and default branch.
6. Additional provider adapters beyond GitHub and generic Git refs.
7. Exact search implementation and optional user-interface enhancements.
8. Exact authorization evidence format and delegated approver configuration.
9. The supported provider-specific rename workflow and any provider limitations beyond GitHub.
10. Versioning, compatibility policy, release packaging and public distribution.

These are not permission to expand product scope. No new product feature is required to resolve them.

## 20. Architecture acceptance gates before implementation

Implementation planning may begin only after the owner accepts this architecture and the following checks are converted into implementation acceptance tests:

- One canonical A.R.C.H branch can be discovered from an authorized main-only starting context without changing main.
- An inaccessible branch ref is not misreported as absent.
- Every visible branch is inventoried with pagination and coverage evidence.
- Stable branch identity survives a verified rename and is not confused with name reuse.
- The Branch Library includes all known branches; the Workspace includes only accepted participating membership.
- Paused, blocked, incomplete and integrated-but-unreleased work can remain in the Workspace.
- Release state is tied to relevant work/revisions and remains distinct from integration and workspace membership.
- Provider observations cannot overwrite accepted human/owner decisions.
- Reports do not become accepted state without the correct authority.
- Historical records remain after external branch disappearance and disclose inaccessible Git objects.
- A rename is blocked by unresolved material dependencies or unacceptable provider side effects and is verified by exact tip/tree readback.
- Branch deletion is unavailable as an operation.
- A.R.C.H and the host default branch are excluded from ordinary retirement/rename.
- A concurrent writer cannot be overwritten by a force update.
- Generated views are reproducible, clearly derived and recoverable from canonical records.
- Scheduled automation is never claimed active without the separately approved default-branch workflow.
- Public-runner and token permissions are explicit; no self-hosted or paid service is required.

## 21. Revision 1 completion statement

Architecture Revision 1 defines:

- One repository-local canonical A.R.C.H branch.
- One shared canonical branch library and two derived product views.
- Stable repository and branch identities.
- Canonical records, immutable observations, append-only history and accepted workspace memberships.
- A single aggregate current unreleased workspace.
- Provider adapters, with GitHub as the first target.
- Human/agent entry points and four separate authority levels.
- Evidence-backed dependency analysis and safe lifecycle operations.
- A no-default-branch-change baseline and separately authorized optional automation.
- Git-native persistence, optimistic concurrency, failure handling and traceability to all twelve frozen features.

**Architecture status: complete proposal, pending owner approval.**  
**Requirements: remain frozen at ARCH-PRR-R2.**  
**Implementation: not started and not authorized by this document.**  
**No merge, release, default-branch modification or canonical A.R.C.H installation is implied.**

## 22. External technical references

The following official GitHub documentation was checked on 2026-12-04 for provider-specific architecture constraints. These references support GitHub behavior; they do not change A.R.C.H product requirements.

1. [GitHub Actions — Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) — scheduled and workflow_dispatch events require the workflow file on the default branch; scheduled workflows run from the default branch; public scheduled workflows may be disabled after 60 days without repository activity; scheduled runs can be delayed.
2. [GitHub Actions — Choosing the runner for a job](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job) — standard GitHub-hosted runner options and public-repository runner specifications.
3. [GitHub Actions — Billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage) — standard GitHub-hosted runners are free in public repositories; private repository compute usage is plan-dependent.
4. [GitHub Actions — Managing repository settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) — default GITHUB_TOKEN permissions and workflow permission controls.
5. [GitHub REST API — Branches](https://docs.github.com/en/rest/branches/branches) — branch enumeration and native branch rename API.
6. [GitHub — Renaming a branch](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-branches-in-your-repository/renaming-a-branch) — documented effects on pull requests, raw file URLs, local clones, branch protection and GitHub Actions references.
