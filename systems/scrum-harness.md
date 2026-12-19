---
type: system
tags: [os, system, process, scrum]
---
# Scrum Harness

The estate's agile process. The operative procedure lives in the [[skills/agile-process/SKILL|agile-process]] skill;
this node just anchors it into the OS and records the invariants.

## Source of truth

The backlog has one authority per space, and the instance declares which: the agile pack's `config.tracker` and `config.backlog-layout` (in `.packs.yaml`), and the authority order in the instance's `.claude/CLAUDE.md`.

| Declared | The authority | What follows |
|---|---|---|
| `tracker: local` with `backlog-layout: per-item` | the per-item files in the mirror repository | No external tracker, nothing to reconcile with. `config.tooling` is the only writer |
| `tracker: local` with a monolith | the mirror's `backlog.json` | The same, in one file |
| `tracker: jira` | the external tracker | The mirror is a copy, reconciled against it; on a conflict the tracker wins |

Whatever the order, **the higher source wins** on a conflict. A code PR never edits a backlog file by hand: the only backlog write is through `config.tooling`.

## What the harness covers (via [[skills/agile-process/SKILL|agile-process]])

- Backlog refinement, and reconciliation where an external tracker is declared.
- Ceremonies: new/implement story, sprint open/close, daily retro/standup.
- Status transitions, one-story-one-branch, draft-PR discipline.
- New-service design swarm + 5-epic skeleton.

## For a full parallel sprint

Use [[systems/swarm-harness]] + the [[skills/agile-swarm/SKILL|agile-swarm]] skill — dependency-free items become
independent worktree-isolated lanes.

## Gotchas

- Judge Definition-of-Ready from the authority, never from a copy: a monolith mirror of an external tracker stores no acceptance criteria, while a per-item file carries its own.
- Where an external tracker is declared, reconciliation treats only missing-either-side, status and estimate drift as real; label drift is noise.
