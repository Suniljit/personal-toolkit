# GitLab

Use the [`glab`](https://gitlab.com/gitlab-org/cli) CLI.

- **Target:** `glab repo view`
- **Label:** `glab label list`, then `glab label create --name ready-for-agent` if absent
- **Create:** `glab issue create --title "..." --description "$(cat <file>)" --label ready-for-agent`
  - child of a parent: put `Part of #<parent>` at the top of the description, and add `--linked-issues <parent> --link-type relates_to`
  - blocked by other issues: `glab issue note <n> --message "/blocked_by #<blocker>"`. Native blocking needs Premium/Ultimate; where unavailable, put a `Blocked by: #<n>, #<n>` line at the top of the description
- **Fetch:** `glab issue view <n> --comments`
- **Children and blockers:** `glab api projects/:id/issues/<n>/links`
- **Comment:** `glab issue note <n> --message "..."`
- **Close:** `glab issue close <n>`, or `Closes #<n>` in a commit message or MR description, which closes it on merge to the default branch
