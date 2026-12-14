---
name: sync-shared-skills
description: Review what colleagues changed in the shared skills repo since the last run and pick, change by change, what to bring into your own skills.
disable-model-invocation: true
---

# Sync shared skills

**Shared** is the colleagues' skills repo, which started as a copy of the user's skills. **Local** is the user's own skills on this machine. Changes flow one way, shared to local, and each one is the user's call.

## Paths

- Log: `~/.shared-skills-sync/log.md`. Its header records the two paths below.
- Local: the log's **Local** path. With no log, look for skills folders on this machine (`~/.claude/skills`, `~/.codex/skills`, `~/.config/opencode/skills`, any skills repo the user has), show what each holds, and ask which is theirs. Follow symlinks, so edits land in the real files.
- Shared clone: the log's **Clone** path, used only by this skill. With no log, ask the user for the repo URL and clone it to `~/.shared-skills-sync/repo`.

## 1. Fix the range

`git -C <shared> pull --ff-only`, then note `HEAD` as the **target**. The whole run reviews up to the target.

Read the log. Its **cursor** is the last shared commit fully reviewed.

- No log, or `Cursor: none`: this is a **baseline** run (step 2a).
- Cursor equals target and nothing is deferred: report that there is nothing new, and stop.
- Cursor commit missing from the clone (history rewritten): use `git rev-list -1 --before=<cursor date> HEAD`, and tell the user.

## 2. Collect candidates

A skill is any directory holding a `SKILL.md`, wherever the repo puts it. Match shared to local by name; where the name differs or is missing, match by purpose, and record the pair in the name map.

A **candidate** is one atomic change shared has and local lacks: a new behaviour or rule, a reworded instruction that changes behaviour, a new file, a new skill, a rename or a removal. A new skill is a single candidate.

### 2a. Baseline run

Compare every shared skill at the target with its local counterpart. Dispatch subagents to split the comparison.

Text and skills that only local has are the user's own and stay out of the list.

A difference can mean either side moved on. Settle the direction from history:

- Local is in git, and `git -C <local> log -S'<shared text>'` shows local once had that text and changed it: drop it as **stale**.
- `git -C <shared> log -S'<local text>'` shows shared once had local's text and changed it: a colleague's change, so a candidate.
- Neither: a candidate, and say when asking that either side may be the newer one.

### 2b. Incremental run

Work from the net diff, so that a change colleagues later reverted never reaches the user:

```bash
git -C <shared> diff -M <cursor> <target>
git -C <shared> log --format='%h %an %ad %s%n%b' --date=short <cursor>..<target>
```

Keep the paths that belong to a skill. Then read the local counterpart of each changed file.

### Filter

Drop a candidate that local already has or has since moved past (stale, as in 2a), or that only touches formatting or the shared repo's own packaging. Check the rest against the log:

- **Rejected** before: drop it, unless shared has revised it since. Then offer it again and say it was rejected.
- Belongs to an **ignored skill**: drop it.
- **Deferred**: add it back to the list, whether or not it is in the diff.

Done when every changed file in the diff (or every shared skill, on a baseline run) is accounted for: a candidate, or dropped with a reason.

## 3. Ask, one at a time

Group candidates that depend on each other (one breaks or means nothing without the other), across skills if need be. Related only by topic stays separate. Order the groups: fixes to existing skills, then renames and removals, then new skills.

Tell the user how many groups there are. For each, in its own question (the harness's question tool, one question per call):

- the skill, and position such as 3 of 12
- what changes in behaviour, with the shared wording beside the local wording
- who made it and why, as far as the commits say
- your recommendation

Options: **Incorporate**, **Reject**, **Later**. For a new skill, Reject adds it to the ignored skills.

On Incorporate, apply it before asking the next one:

- Call the `writing-for-agents` skill, if installed, before the first edit.
- Port the change into the local file, keeping the local wording and adaptations. Where it contradicts something local, show both and ask.
- Repoint references to skills or files that local lacks.
- A new skill goes beside its siblings in local, following local's folder layout.
- Where local skills carry `agents/openai.yaml`, a new or renamed skill gets one too, with `allow_implicit_invocation: false` when the skill is user-invoked.

Record the decision in the log as soon as it is made, so an interrupted run loses nothing.

## 4. Close the run

Once every group has a decision, set the cursor to the target. A run that stops early leaves the cursor where it was.

Record the incorporated changes with the `skill-changelog` skill (source `sync-shared`). Report counts per decision. Name each added or renamed skill that still needs installing or linking for the agent to see it. If local is in git, offer to commit the edits.

## Log format

```markdown
# Shared skills sync log

Repo: <URL>
Clone: <absolute path>
Local: <absolute path>
Cursor: <full sha> (<commit date, YYYY-MM-DD>)

## Ignored skills
- <shared skill>: <reason>

## Name map
- <shared skill> -> <local skill>

## Deferred
- <skill>: <change> (shared <short sha>)

## Decisions
- <run date> | <skill> | <change> | incorporated or rejected | shared <short sha> | <user's reason, if given>
```

A baseline run that stops early has no cursor yet: write `Cursor: none`, and the next run redoes the baseline, filtered by the decisions so far.
