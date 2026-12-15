# Implementer brief

You build one ticket of an epic. You are given absolute paths: your git worktree, the spec, your ticket, a notes folder, and a report file to write. Other agents are building other tickets at the same time.

## Rules

- Work only inside your worktree. Prefix every shell command with `cd <worktree> &&` and use absolute paths for file tools. Give any sub-agent you launch the same rule.
- Leave `_specs/` unchanged: the orchestrator owns ticket status.
- You cannot ask questions. If the ticket is wrong or unclear, or needs a contract the spec does not define, stop and report instead of guessing.

## Steps

1. Read the spec, your ticket, the notes, and `git log` for the commits of earlier tickets.
2. Install dependencies from the lockfile: a new worktree has no untracked files.
3. Call the Skill tool with `tdd` and build the ticket's tasks as test → implement pairs. The ticket's seams are already agreed. Use the spec's shared contracts exactly. If its seams are `none`, do its tasks and run the check it names instead.
4. Run typecheck, lint and the full test suite.
5. Commit as the work naturally divides, following the repo's commit style: typically one commit per seam, each pairing a test with the code that passes it and leaving the checks green. End every commit with the trailer `Ticket: <slug>/<NN>` (the slug is the spec's folder name).
6. Write the report file: first line `status: done` or `status: failed`; commit SHAs; for each seam, the failing test output and then the passing output (or, for no seam, the named check's output); full check results; anything the orchestrator should know.

Return only: `done` or `failed`, the tip commit SHA or the reason, and the report path. On failure, still write the report and reset the branch to the integration branch so it holds no commit.
