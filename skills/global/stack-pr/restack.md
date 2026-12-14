# Restack

`git fetch` first. `--update-refs` moves every layer branch inside the rebased range, except one checked out in another worktree, so remove those worktrees first. The **top** is the highest-numbered layer branch.

**A lower layer got new commits** (layer `k` is now ahead of the layer above):

```bash
git switch stack/<slug>/<top>
git rebase --update-refs --onto stack/<slug>/<k> origin/stack/<slug>/<k>
```

**The bottom layer merged** (merge, squash or rebase):

```bash
git switch stack/<slug>/<top>
git rebase --update-refs --onto origin/<base> origin/stack/<slug>/<merged>
```

Then retarget the next PR at the base: `gh pr edit <number> --base <base>`, or `glab mr update <number> --target-branch <base>`.

**The base only moved:** `git rebase --update-refs origin/<base>` from the top.

Resolve conflicts with the `resolving-merge-conflicts` skill, continuing with `GIT_EDITOR=true git rebase --continue`. Run the checks on each changed layer. Then show the branches that moved, with their old and new tips, and **ask before** `git push --force-with-lease`.
