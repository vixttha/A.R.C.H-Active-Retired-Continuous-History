# A.R.C.H

## Active · Retired · Continuous History

**A Repository Branch Library and Workspace Coordination System.**

A.R.C.H provides a persistent, searchable understanding of every branch in a repository, including its purpose, condition, relationships, development history and disposition.

It coordinates branches across active project workspaces, helping humans and AI agents understand what is being worked on, which branches are relevant, how work relates and where important context lives.

It also preserves historical and retired branches as searchable development knowledge, allowing agents to investigate previous implementations, decisions, experiments and root causes when needed.

**Its purpose is to make the entire branch landscape understandable, usable and continuous — not merely to track or clean up branches.**

## The two product pillars

1. **Repository Branch Library** — the complete, persistent and searchable understanding of the repository's branch landscape.
2. **Workspace Branch Coordination** — the evidence-backed view of branches participating in current unreleased development.

Workspace means current unreleased development in the repository. It does not mean Git worktrees, folders, arbitrary named workstreams or agent orchestration.

## Product records and architecture

- [Requirements-frozen product catalog](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History/tree/Provenistem/provenistem)
- [Product Architecture — Revision 1](architecture/ARCHITECTURE-R1.md)
- [Architecture workspace index](architecture/README.md)

## Current status

The product requirements are frozen at ARCH-PRR-R2. Architecture Revision 1 is a design candidate pending owner review. This architecture work adds documentation only: no runtime, workflow, schema implementation, repository automation or product installation is included. The branch retains the frozen Provenistem catalog as its requirements baseline.

The canonical A.R.C.H branch described by the architecture has not been installed in this repository. No changes to the default branch are authorized or implied by this document.
