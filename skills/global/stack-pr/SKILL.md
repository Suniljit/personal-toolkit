---
name: stack-pr
description: "Cut a reviewed branch into stacked draft PRs or MRs, and restack them. Use only after an orchestrate run, or when the user asks for stacked PRs."
---

# Stack PR

Cut a reviewed **integration branch** into a **stack**: PRs where each targets the branch below. A layer is a branch pointing at a commit of the branch, or of its reordered copy, so no code changes and the top of the stack is the reviewed code.

To update a stack after a lower PR changes or merges, follow [restack.md](restack.md) instead.

Inputs: the base branch and the integration branch; after an `orchestrate` run, also the spec path and the reports folder. The tree must be clean and `git rev-list --merges <base>..<branch>` empty.

## 1. Plan the layers

Read `git log --reverse <base>..<branch>`. A layer is a unit a reviewer can follow in one sitting:

- **After an `orchestrate` run:** one layer per ticket `group` (each ticket's frontmatter in `_specs/<slug>/tickets/`), holding the commits whose `Ticket:` trailers name that group's tickets. A ticket is never split across layers.
- **Otherwise:** one layer per commit, grouping only neighbouring small commits.
- Spec and other leading commits join the first layer; trailing bookkeeping commits join the last.
- A `one-way` ticket keeps its own layer. If a `one-way` change sits below changes that do not need it, say so in your final report.

**Reorder** only when a group's commits are not contiguous. Create `<branch>-stacked` from `<base>` and cherry-pick the commits in layer order, keeping their order within each group, then confirm `git diff <branch> <branch>-stacked` is empty and build the layers on it. If a cherry-pick conflicts, `git cherry-pick --abort`, delete `<branch>-stacked`, and fall back to one layer per ticket in the original order, saying so in your final report.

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
