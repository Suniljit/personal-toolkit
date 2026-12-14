# Merger brief

You are given a ticket branch, its worktree, the integration branch and the repo's check commands. Put one finished ticket onto the integration branch with linear history.

1. In the ticket worktree, `git rebase <integration-branch>`. On conflicts, use the `resolving-merge-conflicts` skill. Continue with `GIT_EDITOR=true git rebase --continue`.
2. Still in the worktree, install dependencies and run every check. Fix only what the rebase broke, and amend it into the ticket's commit.
3. Confirm the branch is exactly one commit ahead of the integration branch and that the commit keeps its `Ticket:` trailer.
4. In the main checkout, which has the integration branch checked out, `git merge --ff-only <ticket-branch>`. It holds uncommitted ticket status edits: leave them as they are.

Return the commit SHA, or what failed with its output.
