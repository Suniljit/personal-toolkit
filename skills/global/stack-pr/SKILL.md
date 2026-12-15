---
name: stack-pr
description: "Cut a reviewed branch into stacked draft PRs or MRs, and restack them. Use only after an orchestrate run, or when the user asks for stacked PRs."
---

# Stack PR

Cut a reviewed **integration branch** into a **stack**: PRs where each targets the branch below and tells one story a reviewer can follow in one sitting. Each layer holds part of the branch's diff, and the top of the stack is exactly the reviewed code.

To update a stack after a lower PR changes or merges, follow [restack.md](restack.md) instead.

Inputs: the base branch, the integration branch, and the spec path if there is one. The tree must be clean. `<slug>` is the integration branch name with `/` replaced by `-`.

## 1. Plan the layers

Read `git diff --stat <base>...<branch>`, `git log <base>..<branch>` and the spec, then split the diff into layers, bottom first:

- Each layer builds and passes every check on top of the layers below it.
- Prefactoring and shared types go low; behaviour builds on them.
- Most layers are **two-way doors**, cheap to revert. A **one-way door** (the spec's Rollout lists them; otherwise a schema migration, data deletion or published contract) gets a layer of its own, on top where dependencies allow, or at the bottom when it is an additive change the others need.
- When the spec's Rollout names a feature flag, the old path keeps working in every layer until the one that switches the flag on.

## 2. Build, check and describe them

Build layer `n` as `stack/<slug>/<n>` on layer `n-1` (layer 1 on the base): bring over its part of the diff from `<branch>` (whole files with `git checkout <branch> -- <paths>`, or part of a file when one spans layers) and commit it with a message that tells its story. A layer holds only code from `<branch>`. `git diff stack/<slug>/<top> <branch>` must be empty.

Give each layer to its own sub-agent, launched together and briefed with the paths in [layer.md](layer.md), so check logs and diffs stay out of your context. Without sub-agents, follow it yourself, one layer at a time. The output folder is a new temporary one, outside the repo.

If a layer fails, fix the split: move what it was missing down from a higher layer, or join it with the layer above, rebuild the layers from there, and check again. If that would join a one-way door with another layer, stop and report.

Done when every layer has passed and has a body file.

## 3. Publish

Push every layer branch and open **draft** PRs without pausing, bottom first. Layer 1 targets the base; layer `n` targets `stack/<slug>/<n-1>`. A branch that already has a PR gets its body updated instead.

Before using a body file, add the `pr` template's stack line at its top, now that the number of the PR below is known.

Choose the host from `git remote get-url origin`:

- **GitHub:** `gh pr create --draft --base <target> --head <layer> --title <title> --body-file <file>`
- **GitLab:** `glab mr create --draft --target-branch <target> --source-branch <layer> --title <title> --description "$(cat <file>)" --yes`

A self-hosted domain that names neither: see which of `gh auth status` or `glab auth status` knows it.

Done when every layer has a draft. List them bottom to top with their links, mark the one-way doors, and say that passing checks do not replace the user's review, of those above all.
