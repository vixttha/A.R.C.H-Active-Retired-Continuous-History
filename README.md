# Instructions HQ — A.R.C.H Installation

**Status:** Installed on a dedicated branch; A.R.C.H profile v0.0.1 is a candidate.  
**Branch:** Instructions-HQ  
**Purpose:** Instruction engineering for creating, auditing, refining, validating, versioning, and maintaining project instructions.

## Installed source

The upstream Instructions HQ archive is mirrored under upstream/ from the BART repository. The selected source is v0.0.3 (candidate), pinned to commit b63b7b68495abcce76dfbc4341aa149ea15e0049. All 23 files are checked against their original Git blob SHA-1 values.

The upstream v0.0.1, v0.0.2, and v0.0.3 folders contain BART-specific instructions. They are preserved unchanged as source examples, not relabeled as A.R.C.H instructions.

## A.R.C.H profile

The first local profile is projects/a-r-c-h/v0.0.1/. Its copy-ready file contains the owner-selected BNAI Branch Product Designer & Engineer instructions v3. The file contains 7276 characters against the 8,000-character ChatGPT Project instructions limit.

- [Profile guide](projects/a-r-c-h/v0.0.1/README.md)
- [Copy-ready instructions](projects/a-r-c-h/v0.0.1/CHATGPT_PROJECT_INSTRUCTIONS.md)
- [Acceptance criteria](projects/a-r-c-h/v0.0.1/ACCEPTANCE.md)
- [Verification record](projects/a-r-c-h/v0.0.1/VERIFICATION.md)

## Operating contract

Read [AGENTS.md](AGENTS.md) before maintaining this branch. Use one agent and one lane: Head → Worker → Validate → Internal Auditor → Head. Preserve prior instruction versions; add a new version rather than overwriting accepted history.

## Boundaries

- This is an Instructions HQ installation branch, not A.R.C.H's canonical lifecycle branch.
- It does not implement A.R.C.H product features or approve Product Architecture Revision 1.
- A.R.C.H architecture/r1 is at c6f57e665445f9324ffa031ac5faef495fd64816; its README states owner approval is pending and implementation has not started.
- A.R.C.H main, architecture/r1, and Provenistem are not modified by this installation.
- GitHub commits do not automatically change ChatGPT Project settings. Follow the profile guide for manual installation and separate read-back.

## Source and validation

- [Pinned source manifest](SOURCE-MANIFEST.json)
- [Manual instruction lineage](graphify/versions.json)
- [Graphify lineage guide](graphify/README.md)
- [Installation validator](scripts/validate_install.py)
- [Public-runner validation workflow](.github/workflows/instructions-hq-validation.yml)

The upstream MIT license is preserved at upstream/LICENSE. It applies to the mirrored upstream archive and tooling under its terms; it does not automatically license A.R.C.H-authored material.
