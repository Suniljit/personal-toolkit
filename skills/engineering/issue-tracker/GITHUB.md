# GitHub

Use the `gh` CLI. The sub-issue and blocking flags need `gh` 2.94+.

- **Target:** `gh repo view --json nameWithOwner,isFork`
- **Label:** `gh label list --search ready-for-agent`, then `gh label create ready-for-agent` if absent
- **Create:** `gh issue create --title "..." --body-file <file> --label ready-for-agent`
  - sub-issue of a parent: add `--parent <n>`
  - blocked by other issues: add `--blocked-by <n>,<n>`
- **Fetch:** `gh issue view <n> --json number,title,body,labels,state,comments,parent,blockedBy`
- **Sub-issues of a parent:** `gh api --paginate repos/{owner}/{repo}/issues/<n>/sub_issues`
- **Comment:** `gh issue comment <n> --body-file <file>`
- **Close:** `gh issue close <n>`, or `Closes #<n>` in a commit message or PR body, which closes it on merge to the default branch

Where the repo lacks sub-issues or issue dependencies, put `Part of #<parent>` and `Blocked by: #<n>, #<n>` lines at the top of the body instead.

GitHub numbers issues and PRs from one sequence: if `#<n>` is not an issue, try `gh pr view <n>`.
