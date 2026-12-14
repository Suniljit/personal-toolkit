---
name: sync-matt-skills
description: Review what changed in Matt Pocock's skills since the last run and pick, change by change, what to bring into this toolkit.
disable-model-invocation: true
---

# Sync Matt skills

**Upstream** is `github.com/mattpocock/skills`. **Local** is `skills/global/` in the toolkit. Changes flow one way, upstream to local, and each one is the user's call.

## Paths

- Toolkit: `git -C <this skill's directory> rev-parse --show-toplevel`
- Upstream clone: `mattpocock-skills`, a sibling of the toolkit. Clone it there if missing.
- Log: `LOG.md` beside this file.

## 1. Fix the range

`git -C <upstream> pull --ff-only`, then note `HEAD` as the **target**. The whole run reviews up to the target.

Read the log. Its **cursor** is the last upstream commit fully reviewed.

- No log: this is a **baseline** run (step 2a).
- Cursor equals target and nothing is deferred: report that there is nothing new, and stop.
- Cursor commit missing from the clone (history rewritten): use `git rev-list -1 --before=<cursor date> HEAD`, and tell the user.

## 2. Collect candidates

Buckets in scope are `engineering`, `productivity` and `misc`. From `in-progress` and `deprecated`, report only the names of skills added since the cursor.

A **candidate** is one atomic change upstream has and local lacks: a new behaviour or rule, a reworded instruction that changes behaviour, a new file, a new skill, a rename or a removal. A new skill is a single candidate.

### 2a. Baseline run

Compare every upstream skill at the target with its local counterpart. Match by name; where the name differs or is missing, match by purpose. Dispatch subagents to split the comparison. Text that only local has is the user's own and stays out of the list.

### 2b. Incremental run

Work from the net diff, so that a change upstream later reverted never reaches the user:

```bash
git -C <upstream> diff -M <cursor> <target> -- skills/engineering skills/productivity skills/misc
git -C <upstream> log --format='%h %ad %s%n%b' --date=short <cursor>..<target> -- skills
```

The commit messages and `.changeset/` give the reason for each change. Then read the local counterpart of each changed file.

### Filter

Drop a candidate that local already has, or that only touches formatting or upstream's own packaging. Check the rest against the log:

- **Rejected** before: drop it, unless upstream has revised it since. Then offer it again and say it was rejected.
- Belongs to an **ignored skill**: drop it.
- **Deferred**: add it back to the list, whether or not it is in the diff.

Done when every file in the diff (or every upstream skill, on a baseline run) is accounted for: a candidate, or dropped with a reason.

## 3. Ask, one at a time

Group candidates that depend on each other (one breaks or means nothing without the other), across skills if need be. Related only by topic stays separate. Order the groups: fixes to existing skills, then renames and removals, then new skills.

Tell the user how many groups there are. For each, in its own question (the harness's question tool, one question per call):

- the skill, and position such as 3 of 12
- what changes in behaviour, with the upstream wording beside the local wording
- why upstream made it
- your recommendation

Options: **Incorporate**, **Reject**, **Later**. For a new skill, Reject adds it to the ignored skills.

On Incorporate, apply it before asking the next one:

- Call the `writing-for-agents` skill before the first edit.
- Port the change into the local file, keeping the local wording and adaptations. Where it contradicts something local, show both and ask.
- Repoint references to skills or files that local lacks.
- A new or renamed skill gets `agents/openai.yaml` matching its siblings, with `allow_implicit_invocation: false` when the skill is user-invoked.

Record the decision in the log as soon as it is made, so an interrupted run loses nothing.

## 4. Close the run

Once every group has a decision, set the cursor to the target. A run that stops early leaves the cursor where it was.

Report counts per decision, the `in-progress` and `deprecated` names, and, for each added or renamed skill, the `bin/toolkit.sh install --global --skill <name>` command that links it. Offer to commit the edits together with the log.

## Log format

```markdown
# Matt skills sync log

Cursor: <full sha> (<commit date, YYYY-MM-DD>)

## Ignored skills
- <upstream skill>: <reason>

## Name map
- <upstream skill> -> <local skill>

## Deferred
- <skill>: <change> (upstream <short sha>)

## Decisions
- <run date> | <skill> | <change> | incorporated or rejected | upstream <short sha> | <user's reason, if given>
```

A baseline run that stops early has no cursor yet: write `Cursor: none`, and the next run redoes the baseline, filtered by the decisions so far.
