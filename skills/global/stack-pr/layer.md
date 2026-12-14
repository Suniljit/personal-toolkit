# Layer brief

You are given one layer of a stack: its branch, the branch below it (the base, for layer 1), an output folder, and after an `epic-implement` run the spec and the ticket reports for this layer.

1. **Check the layer on its own.** `git worktree add --detach <tmp-dir> <layer>`, then install dependencies and run every check there. Remove the worktree afterwards.
2. **If a check fails,** save its output to `<out>/<n>-failure.log`, return `failed` with that path, and stop.
3. **Write the PR body** to `<out>/<n>.md` with the `pr` skill (call the Skill tool), describing only `git diff <branch-below>..<layer>`. Evidence comes from the ticket reports. Leave the stack line out: it is added when the PR is opened.

Change no code. Return only `passed` or `failed`, a PR title and the file path.
