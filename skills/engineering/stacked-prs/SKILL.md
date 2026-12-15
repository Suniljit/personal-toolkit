---
name: stacked-prs
description: "Split the current branch into stacked PRs, each reviewable on its own: a run of two-way doors ending in one one-way door."
disable-model-invocation: true
metadata:
  opencode/autoinvoke: "false"
argument-hint: "Base branch (default: the repo's default branch)."
---

Break the current branch into **stacked diffs**: a chain of PRs, each targeting the one below it, each small enough to review on its own. The alternative to the `pr` skill, which opens one PR for the whole branch.

## Doors

Every PR in the stack is a door:

- **Two-way door**: merge it and revert it any time, nothing lost.
- **One-way door**: very hard to unmerge. It mutates data, speaks to an external service, or opens a security window.

The stack is a run of two-way doors finishing in a single one-way door.

## 1. Propose the stack

Read the branch against the base: its commits and its diff. Cut it into PRs, bottom first, so each one:

- tells one story a reviewer can hold in one sitting;
- builds and passes the tests with only the PRs below it merged;
- is a two-way door, except the last.

Show the proposal as a numbered list: each PR's title, what it holds, its door.

Done when the user approves the stack.

## 2. Build it

Create one branch per PR, named `<branch>-<n>`, each on top of the one below it (the first on the base). Move each PR's part of the diff over from the branch and commit it with a message that tells that PR's story. Run the build and tests on every branch.

When a branch fails, the cut is wrong: move what it needs down from a higher PR, or merge it into its neighbour, and rebuild from there. A fix that would merge the one-way door into a two-way door goes back to the user.

Done when every branch passes and `git diff <branch>-<top> <branch>` is empty.

## 3. Open the PRs

Push the branches and open a **draft** PR for each, bottom first: the first targets the base, each later one targets the branch below it. Write each body with the `pr` skill, describing only that PR's own diff, with its stack line (`Stack: n of m, merge after #<below>`).

Done when every PR is open. List them bottom to top with their links, and point the user at the one-way door: it is the PR their own review matters most on.
