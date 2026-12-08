# R1 initial record contract

Candidate field definitions are implemented in tools/arch_core.py under validate(), initial_state(), prepare_observation() and generate_views(). They use the R1 manifest, repository, policy, branch, event, observation, membership, scope and views paths. They are deliberately incomplete and not a released compatibility promise. Separate JSON Schema documents, full domain enums, authorization and identity-resolution workflows, reports, operation requests/receipts, evidence validation and upgrade migration are pending. Do not publish real consumer data from this candidate without the separate authorized adoption gate.

Coverage is explicit; partial observation cannot mark unobserved refs absent. Previously absent names receive new identities, possible predecessors remain unresolved, matching SHA alone never joins identities. A continuously observed name is a provisional lineage, not evidence that no deletion/recreation occurred between observations. Workspace membership is never inferred; acceptance and authentication remain external and unimplemented. The helper never writes Git refs or files. Initial consumer tree staging is available; actual canonical publication and atomic publisher verification remain pending.

The canonical system branch is explicitly identified when observed. Current branch facts and absence states are checked against their referenced observation receipts. View generation records the pinned source input head, not its own future output commit.

A complete observation must include the reserved canonical branch at the pinned expected head. A partial observation may omit that ref but may not contradict its expected revision; independent head verification is still required before publication.
