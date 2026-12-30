---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
metadata:
  opencode/autoinvoke: "false"
argument-hint: "Specify a spec to implement and a base branch to perform code review against."
---

Implement the work described by the user in the spec.

If the spec is a GitHub or GitLab issue, read its body and comments, and put `Closes #<n>` in the message of the final commit, so the issue closes when that commit reaches the default branch.

Call the Skill tool with "tdd" where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

If the spec is organized into phases, checkpoint each one: implement it, then typecheck and run any tests that already exist for it (a phase with no tests yet just needs a clean typecheck) → verify: both pass, then commit → verify: `git status` clean before starting the next phase.

Then call the Skill tool with "code-review" to review the work. Commit any fixes on top.
