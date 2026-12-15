---
name: epic-plan
description: Turn a grilling session into an approved spec and tickets for work too big for one agent.
disable-model-invocation: true
argument-hint: "Optional path to an approved spec, to go straight to tickets."
metadata:
  opencode/autoinvoke: "false"
---

# Epic Plan

Two stages, each ending at the user's approval: **spec**, then **tickets**. Given the path of an existing spec, start at Stage 2.

The context comes from a completed `grill-with-docs` or `grill-me` session in this conversation. `orchestrate` later builds the tickets with parallel sub-agents that share no memory and cannot ask questions, so every decision is made here.

## Stage 1: Spec

1. Derive the slug: the conventional type and the title, lowercase and hyphen-separated, max ~50 chars (`feat-bulk-import`).
2. Fill every section of [spec-template.md](spec-template.md), in order, from the session and the codebase. Use sub-agents to find facts.
3. Save to `_specs/<slug>/<slug>-spec.md`.
4. **Stop.** Give the path and ask the user to approve the spec. Revise until they approve.

Spec rules:

- **No guessing.** A path, type shape, config value or expected test value the session left open is a question for the user now.
- **Brief.** Bullets over prose; every section as short as it can be while still useful.
- **Say each fact once.** Detail an implementer needs is never cut for length; it gets one home and everything else cites it. Tickets cite the spec by name or number instead of copying it.
- **No code.** Signatures and type shapes in Code Shape are the only code.
- **Shared contracts** are every exact name, type, route, config key, feature flag and log event that more than one ticket will use.
- **Seams** are agreed with the user here. No test is written at any other seam.

## Stage 2: Tickets

Split the approved spec into tickets.

- Each ticket is a **vertical slice**: it fits one fresh context window and can be verified on its own.
- Sequence a wide refactor (one mechanical change that breaks call sites everywhere) as **expand, migrate, contract**.
- Every acceptance criterion in the spec maps to at least one ticket.
- Two tickets that edit the same file get a blocking link, unless the shared contracts settle the edit.
- Fix each ticket's seams, taken from the spec's Seams table. A ticket with no behaviour to test at a seam (a migration, an expand or contract step) says `none` and names the check that verifies it.
- Write each test task as given / when / then with a concrete expected value, and each implement task as the file and what it gains.
- Each spec edge case and validation rule is owned by exactly one ticket, which tests or handles it.
- Each ticket lists the existing tests it turns red and how each changes (grep the fixtures they share), with those test and fixture files in Files likely touched so the same-file rule sees them.
- Mark each ticket's **door**. `one-way` means costly to revert: a schema migration, data deletion, a published contract. Give it a ticket of its own, behind the feature flag named in Rollout, ordered last where dependencies allow. If later tickets cannot work without it, make it an additive change and order it first.
- Number from `01` in dependency order.
- Put each ticket in a **group**: a subfeature that becomes one stacked PR. A group tells one story a reviewer can follow and review in one sitting; split a group that grows past that. A `one-way` ticket is a group of its own. Groups are ordered by their lowest ticket number, and no ticket may be blocked by a ticket in a later group.

A ticket that needs a shared contract or decision the spec lacks means the spec is incomplete: amend it and get that change approved.

**Stop.** Show the list: number, title, group, door, `blocked_by`, files likely touched. Iterate until the user approves, and only then write each ticket to `_specs/<slug>/tickets/<slug>-<NN>-<name>.md` using [ticket-template.md](ticket-template.md).

Done when every acceptance criterion maps to a ticket, every edge case and validation rule has one owner, every pair sharing a file is linked or settled, no ticket is blocked by a later group, and the links form no cycle. Then tell the user to run `orchestrate _specs/<slug>/<slug>-spec.md` in a fresh session. Leave the files uncommitted: `orchestrate` commits them to the integration branch.
