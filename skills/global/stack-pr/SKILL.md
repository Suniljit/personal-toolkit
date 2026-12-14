---
name: stack-pr
description: "Cut a reviewed branch into stacked draft PRs or MRs, and restack them. Use only after an epic-implement run, or when the user asks for stacked PRs."
---

# Stack PR

Cut a reviewed **integration branch** into a **stack**: PRs where each targets the branch below. A layer is a branch pointing at an existing commit, so no code changes and the top of the stack is the reviewed code.

To update a stack after a lower PR changes or merges, follow [restack.md](restack.md) instead.

Inputs: the base branch and the integration branch; after an `epic-implement` run, also the spec path and the reports folder. The tree must be clean and `git rev-list --merges <base>..<branch>` empty.

## 1. Plan the layers

Read `git log --reverse <base>..<branch>`. Make one layer per ticket commit (`Ticket:` trailer), or per commit where there are no tickets.

- Spec and other leading commits join the first layer; trailing bookkeeping commits join the last.
- Group only neighbouring small commits. A `one-way` ticket keeps its own layer.
- Keep the commit order. If a `one-way` change sits below changes that do not need it, say so in your final report.

## 2. Create, check and describe them

`git branch stack/<slug>/<n> <last-sha-of-layer>`, numbered from 1 at the bottom. `git diff stack/<slug>/<top> <branch>` must be empty.

Give each layer to its own sub-agent, launched together and briefed with the paths in [layer.md](layer.md), so check logs and diffs stay out of your context. Without sub-agents, follow it yourself, one layer at a time. The output folder is a new temporary one, outside the repo.

If a layer fails, join it with the layer above and brief a new sub-agent for the joined layer. If that would absorb a `one-way` layer, stop and report.

Done when every layer has passed and has a body file.

## 3. Publish

Push every layer branch and open **draft** PRs without pausing, bottom first. Layer 1 targets the base; layer `n` targets `stack/<slug>/<n-1>`. A branch that already has a PR gets its body updated instead.

Before using a body file, add the `pr` template's stack line at its top, now that the number of the PR below is known.

Choose the host from `git remote get-url origin`:

- **GitHub:** `gh pr create --draft --base <target> --head <layer> --title <title> --body-file <file>`
- **GitLab:** `glab mr create --draft --target-branch <target> --source-branch <layer> --title <title> --description "$(cat <file>)" --yes`

A self-hosted domain that names neither: see which of `gh auth status` or `glab auth status` knows it.

Done when every layer has a draft. List them bottom to top with their links, mark the `one-way` ones, and say that passing checks do not replace the user's review, of those above all.
