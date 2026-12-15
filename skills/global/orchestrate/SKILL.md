---
name: orchestrate
description: Build an epic-plan spec and its tickets with parallel sub-agents, then review once and open stacked PRs.
disable-model-invocation: true
argument-hint: "Path to the spec, and a base branch (default: the repo's default branch)."
metadata:
  opencode/autoinvoke: "false"
---

# Orchestrate

You have an approved `epic-plan` spec at `_specs/<slug>/<slug>-spec.md`, with its tickets in `_specs/<slug>/tickets/`. The goal is the whole spec built on one **integration branch**, reviewed, and handed to `stack-pr`. The integration branch is the slug with its type as a prefix: `feat-bulk-import` → `feat/bulk-import`.

The tickets are a **task graph**, not a list. The **frontier** is every ticket whose `blocked_by` tickets are all merged.

Delegate all hands-on work, debugging included, to sub-agents with fresh context. Brief them with **context pointers** (the paths of the spec, the ticket, the notes folder) instead of copying what those files say, and keep what they return short.

## Steps

1. **Set up.** The working tree must be clean apart from `_specs/<slug>/` and any glossary or ADR edits from grilling; ask the user about anything else. Create the integration branch from the base and commit them. Create a notes folder outside the repo that every sub-agent can read, and save the repo's install, typecheck, lint and test commands in it. If the integration branch already exists, this is a resume: a ticket whose work is already on it is merged.

2. **Explore (optional).** When several tickets need the same understanding of the codebase or a library, send one general-purpose sub-agent (it must be able to write files) to save notes in the notes folder.

3. **Build.** For each frontier ticket, up to three at once, launch a general-purpose **implementer** sub-agent in the background, in its own worktree outside the repo on its own branch from the integration branch tip. Brief it with these rules and the paths:
   - Work only inside the worktree, and install dependencies there first.
   - Read the spec, the ticket and the notes. Call the Skill tool with `tdd` and build the ticket's tasks at its agreed seams, using the spec's shared contracts exactly. A ticket whose seams are `none` runs the check it names instead.
   - It cannot ask questions. If the ticket is wrong, unclear, or needs a contract the spec lacks, stop and report instead of guessing.
   - Commit as the work naturally divides, leaving `_specs/` unchanged. Merge the integration branch tip in, run every check, and return `done` or `failed` with a one-line reason.

4. **Merge.** As each implementer finishes, have a **merger** sub-agent put its branch onto the integration branch with every check green, using the `resolving-merge-conflicts` skill on conflicts. Remove the worktree and ticket branch, then launch whatever the frontier now holds. Retry a failed ticket once with a fresh implementer given the failure; after a second failure, carry on with unrelated tickets.

   If any ticket is still unmerged when the frontier is empty, report which, why, and what depends on them, and stop: a partial epic is neither reviewed nor published.

5. **Review.** Call the Skill tool with `code-review`, giving it the base branch and the spec path. Send every finding to one fresh sub-agent that fixes them in commits on top, with every check green. Findings it leaves go to the user.

6. **Finish.** Remove any remaining worktrees, then call the Skill tool with `stack-pr`, giving it the base branch, the integration branch and the spec path.
