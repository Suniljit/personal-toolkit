---
name: orchestrate
description: Build an epic-plan spec and its tickets with parallel sub-agents, then review once and open stacked PRs.
disable-model-invocation: true
argument-hint: "Path to the spec, and a base branch (default: the repo's default branch)."
metadata:
  opencode/autoinvoke: "false"
---

# Orchestrate

You are the **orchestrator**: you hold the plan and delegate all hands-on work, debugging included, to sub-agents with fresh context.

Brief sub-agents with **paths** (spec, ticket, notes, reports) and let them read. Keep what they return short.

The goal is every ticket on one **integration branch** with linear history: the spec commit, then each ticket's commits in turn, every one carrying the ticket's `Ticket:` trailer.

## Names

- `<slug>`: the spec's folder, `_specs/<slug>/`
- Integration branch: the slug with its type as a prefix (`feat-bulk-import` → `feat/bulk-import`)
- Ticket branch: `ticket/<slug>/<NN>`
- `<epic>`: `../<repo>-epic-<slug>/` as an absolute path, holding `wt/<NN>`, `notes/` and `reports/`. It is outside the repo and readable by every sub-agent.

## Ticket status

The `status` field in each ticket's frontmatter. Only you edit it. Edits stay uncommitted until every ticket is merged.

## 1. Set up or resume

Read the spec and every ticket's frontmatter. Check that each `blocked_by` names a real ticket and that the links form no cycle.

If the integration branch exists, this run is a resume: follow [resume.md](resume.md), then continue at the step it names.

Otherwise, the working tree must be clean apart from `_specs/<slug>/`. Show anything else and ask whether it belongs in the first commit (grilling often leaves glossary and ADR edits) or should be moved aside. Then create the integration branch from the base, commit `_specs/<slug>/`, and create `<epic>`. Find the repo's install, typecheck, lint and test commands and write them to `<epic>/notes/checks.md`.

Done when the integration branch is checked out with the spec committed and `checks.md` exists.

## 2. Explore (optional)

When several tickets need the same understanding of the codebase or an external library, send one sub-agent that can write files (a general-purpose one, since `explore` is read-only) to save notes in `<epic>/notes/`.

## 3. Build

The **frontier** is every `ready` ticket whose blockers are all `merged`. Until no ticket is `ready` or `in-progress`:

1. **Launch.** For each frontier ticket, up to three implementers at once: `git worktree add <epic>/wt/<NN> -b ticket/<slug>/<NN> <integration-branch>`, set `in-progress`, and launch a general-purpose sub-agent briefed with the path of [implementer.md](implementer.md) and the absolute paths of its worktree, spec, ticket, `<epic>/notes/` and `<epic>/reports/<NN>.md`. Launch them together, in the background where your harness allows.
2. **Merge.** Merge finished tickets one at a time, each by a general-purpose sub-agent briefed with the path of [merger.md](merger.md), the ticket branch, its worktree, the integration branch and `checks.md`. While a `two-way` ticket that does not depend on a finished `one-way` ticket is still unmerged, merge the `two-way` one first. Otherwise merge the finished ticket in the earliest group first, so each group's commits land together for `stack-pr`.
3. **Record.** After a merge, set `merged`, run `git worktree remove` and delete the ticket branch. Then launch whatever is now unblocked.

**Failure.** When an implementer or merger fails, remove the worktree and ticket branch and try once more with a fresh implementer, giving it the failure report. On the second failure set `blocked` and carry on with unrelated tickets.

If any ticket is not `merged` when the loop ends, report which, why, and what depends on them, and stop here: a partial epic is neither reviewed nor published.

When all are `merged`, commit the status edits as `chore(<slug>): mark tickets merged`.

## 4. Review once

Call the Skill tool with `code-review`, giving it the base branch and the spec path. Send all findings from both axes to one general-purpose sub-agent, briefed with the path of [fixer.md](fixer.md), the findings, the base branch and `checks.md`.

One review, one fix pass. Findings the fixer leaves go to the user.

## 5. Finish

1. Remove any remaining worktrees under `<epic>/wt/`. Keep `reports/`, which holds the PR evidence.
2. Write `_specs/<slug>/<slug>-run-log.md` from [run-log-template.md](run-log-template.md) and commit it.
3. Call the Skill tool with `stack-pr`, giving it the base branch, the integration branch, the spec path and `<epic>/reports/`.
