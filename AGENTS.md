# Instructions HQ — A.R.C.H Installation Contract

## Mission

Maintain A.R.C.H project instructions using Instructions HQ: create, audit, refine, validate, version, and preserve instruction artifacts. This branch is an instruction-engineering workspace, not A.R.C.H product implementation.

## Trusted source

- Read this file, README.md, SOURCE-MANIFEST.json, and the active project profile before work.
- The upstream source is mirrored under upstream/ from vixttha/Blender-Agent-Refinement-Toolkit, branch chatgpt-project-instructions, commit b63b7b68495abcce76dfbc4341aa149ea15e0049.
- Treat upstream/ as immutable. Do not edit its 23 mirrored files to make them appear A.R.C.H-specific.
- Upstream v0.0.3 is a candidate. Preserve that status and its BART-specific context.
- The A.R.C.H profile is projects/a-r-c-h/v0.0.1/.

## Scope

This branch may maintain instruction documents, acceptance criteria, verification records, source manifests, lineage maps, and focused validation tooling.

Do not implement A.R.C.H product features here. Do not modify A.R.C.H main, architecture/r1, Provenistem, or other branches from this installation. Do not change A.R.C.H architecture, schemas, or canonical records without explicit owner approval. The architecture/r1 README records that Revision 1 awaits owner approval and implementation has not started.

## One-agent workflow

One agent performs all five sequential phases:

1. Head — inspect exact source/target revisions, authority, scope, and acceptance criteria.
2. Worker — make the smallest authorized instruction change.
3. Validate — run focused tests and public GitHub-hosted runner checks; bind evidence to the exact commit.
4. Internal Auditor — adversarially inspect content, authority, links, provenance, privacy, regressions, and evidence. Disclose same-agent review.
5. Head — reconcile findings, return defects to Worker, repeat validation/audit until criteria pass, then report.

No delegation, parallel lanes, or simultaneous writers.

## Authority and preservation

- Owner instructions and actual repository permissions govern; this contract does not grant access.
- Never merge to a protected/default/integration branch, publish, delete, rewrite history, or release without explicit owner authorization.
- Preserve prior versions. Add a new version directory for substantive changes; do not silently overwrite accepted history.
- Candidate, accepted, installed-in-ChatGPT, and freshly verified are separate statuses.
- A recorded instruction or decision is not implementation or release authorization.
- Do not create meta-prompts unless the owner explicitly requests them.
- Keep public artifacts free of personal identity, secrets, private handoffs, and private settings evidence.

## Installation and evidence

The GitHub branch is the durable archive; it does not write ChatGPT Project settings. The user must perform or authorize any settings change through the supported interface. Verify saved settings and fresh-chat behavior separately; keep private evidence out of this public branch.

Use standard free GitHub-hosted runners. Runners are ephemeral. Do not require local installations, self-hosted runners, paid services, or GPU availability. Mark unexecuted checks NOT RUN or BLOCKED.

## Completion

Do not declare an instruction version complete while actionable in-scope defects remain or required checks are incomplete. Report exact repository, branch, base/candidate SHAs, changed files, tests, runner evidence, audit findings, risks, and owner decisions.
