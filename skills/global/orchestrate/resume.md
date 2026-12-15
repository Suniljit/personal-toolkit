# Resume

Check out the integration branch and run `git worktree prune`. Uncommitted status edits in `_specs/<slug>/tickets/` are expected. Recreate `<epic>` and `checks.md` if they are gone.

Git is the truth about what is merged. For each ticket, take the first case that matches:

| State | Action |
|---|---|
| A commit on the integration branch carries the trailer `Ticket: <slug>/<NN>` | Set `merged`; remove its leftover worktree and branch |
| Its branch has commits with that trailer, its worktree is clean, and `<epic>/reports/<NN>.md` starts `status: done` | Merge it (step 3.2). Recreate the worktree first if it is gone |
| `in-progress` otherwise | Remove the worktree (`--force`) and branch, set `ready` |
| `blocked` | Tell the user why (`<epic>/reports/<NN>.md`); retry only if they say so |

Then continue:

- Any ticket unmerged: step 3.
- All merged, no `<slug>-run-log.md`: commit any status edits, then step 4. If `git log` shows `fixup!` commits or a rebase is in progress, the review already ran: hand that state to the fixer and do not review again.
- Run log committed: step 5.3.
