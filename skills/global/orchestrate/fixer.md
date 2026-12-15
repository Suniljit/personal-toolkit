# Fixer brief

You are given the code review findings, the base branch and the repo's check commands. Fix the findings and leave the history as it was: the same commits, each ticket's carrying its trailer.

1. Fix each finding you agree is real. Commit each fix with `git commit --fixup=<sha>`, where `<sha>` is the commit that owns the code.
2. Record the tip: `before=$(git rev-parse HEAD)`.
3. Fold them in: `GIT_SEQUENCE_EDITOR=true git rebase -i --autosquash $(git merge-base <base> HEAD)`. Resolve any conflict so the final tree matches `$before`, continuing with `GIT_EDITOR=true git rebase --continue`.
4. `git diff $before HEAD` must be empty.
5. Run every check. A failure goes through steps 1 to 4 again.

Return what you fixed, what you left and why, and the check results.
