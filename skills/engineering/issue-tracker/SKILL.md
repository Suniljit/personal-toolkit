---
name: issue-tracker
description: How to publish, fetch, link and close issues on the repo's GitHub or GitLab tracker. Use when a spec or ticket is written to or read from an issue.
---

# Issue Tracker

Specs and tickets live as issues on the repo's tracker. `git remote -v` picks it; read that file only:

- GitHub → [GITHUB.md](GITHUB.md)
- GitLab (`gitlab.com` or self-hosted) → [GITLAB.md](GITLAB.md)

With no GitHub or GitLab remote, or a CLI that is missing or logged out, stop and tell the user what's missing.

## Publishing

- **Target:** before the first issue of a session, check which project the CLI resolves to. In a fork, or when it isn't the user's or their organisation's project, confirm it with the user.
- **Label:** every spec and ticket gets `ready-for-agent`. Create the label if the project lacks it.
- **Body:** write it to a file in a temporary directory outside the repo and publish from that file, so backticks and `$` survive the shell.
- Give the user each published issue's title and URL.
