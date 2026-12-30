---
name: setup-home-repo
description: Set up a Home Repo with the user, a single git repo that holds shared skills, AGENTS.md and shared docs, and points at their other repos. It inventories repos and agent material, agrees a plan, then applies it.
disable-model-invocation: true
---

# Set up a Home Repo

A **Home Repo** holds the user's shared skills, AGENTS.md and shared docs, and has one **pointer** per other repo, so an agent started there can open or clone any of them. Code, history and repo-specific docs stay in each repo. Background: <https://www.aihero.dev/the-home-repo-pattern>.

## How to work

- Look up every fact yourself with the filesystem, `git` and `gh`/`glab`. Send wide searches to the `explore` subagent. Bring the user decisions only.
- Ask decisions in **rounds** with the question tool. Number each question, put the recommended answer first, and word it so "yes" accepts it. Hold back any question that depends on one still open until a later round.
- Stay read-only until the user approves the plan in Step 3.
- Leave `.env` and other secret files unread.

## Step 1: Inventory the repos

Find every git repo under `~`, skipping dependency and cache folders (`node_modules`, `.venv`, `vendor`, `Library`, `.cache`). For each, record path, remote, visibility (public or private, from `gh`/`glab` or the host) and last commit date.

Round 1 asks:

1. Which repos the Home Repo points at. Recommend the ones with commits in the last ~90 days.
2. Where it lives and whether it's new or an existing repo. Recommend a new private repo next to the others.
3. Whether it's personal or shared with a team.
4. Which file the harness loads at session start: AGENTS.md, CLAUDE.md or both. Recommend what the user's setup shows (`~/.claude`, `~/.config/opencode`, existing repo files).
5. Whether personal skills live in a separate **toolkit** repo, linked in as the user-level skills folder. Recommend yes if a repo found holds mostly skills, or if `~/.claude/skills` is already a symlink.

Done when every repo found is marked in or out and questions 2–5 are answered.

## Step 2: Inventory the shared material

Across the chosen repos and the user-level skill folders (`~/.claude/skills`, `~/.config/opencode/skills`, `~/.agents/skills`), list:

- every skill (a folder containing `SKILL.md`)
- every AGENTS.md and CLAUDE.md
- every agent definition (`.claude/agents/`, `.opencode/agents/`)
- every doc written for agents: coding standards, glossaries, ADRs

Put each item in exactly one **bucket**:

- **shared**: true across repos, and used by everyone who works in them
- **personal** (only with a toolkit): the user's own working style, useful in any project
- **duplicate**: the same item in several places. Diff the copies and mark the newest.
- **repo-specific**: about one repo's code, commands or domain
- **installed**: from a published skills repo or marketplace (check lockfiles, plugin manifests, symlinks)

Done when every item is in exactly one bucket.

## Step 3: Agree the plan

Show a table with one row per item: item, bucket, current location(s), destination.

- shared and duplicate: move to the Home Repo, one copy, the newest version
- personal: move to the toolkit's `skills/`, one copy, the newest version
- repo-specific: stays in its repo
- installed: stays installed

Under the table, show the draft Home Repo AGENTS.md: a short intro, a note on where skills live, then an `## Other Repos` section with one pointer per repo:

```
<name> (<what it is>): <local path>. Clone from <remote> if missing.
```

Add a hint where a repo needs one, such as "Read its AGENTS.md first." With a toolkit, add this pointer so edits made from the Home Repo, such as a retro, land in the toolkit instead of creating a copy:

```
Personal skills live in <toolkit path>/skills (linked as ~/.claude/skills). Edit them there and commit in the toolkit. .claude/skills here holds only shared skills.
```

With more than about 20 repos, group the pointers into one file per area (`repos/<area>.md`) and point at those files instead.

Offer these extras as questions, and recommend them only where the inventory shows a need:

- If both Claude Code and OpenCode are in use, keep skills in `.claude/skills/` (both read it) and agent definitions in both `.claude/agents/` and `.opencode/agents/`.
- If repos share contracts (an API schema used by a frontend), add a dependency map that names the files to review after a change.

Settle open items in more rounds. Done when the user approves the table and the AGENTS.md.

## Step 4: Apply the plan

1. Create the Home Repo (`git init`, no remote unless the user gave one) and write its AGENTS.md. If the harness loads a different file, add that file as a one-line pointer to AGENTS.md.
2. Copy in each shared and duplicate item, keeping skill folders whole.
3. With a toolkit:
   1. Copy each personal skill into the toolkit's `skills/`, keeping folders whole.
   2. Rename each existing user-level skills folder to `<folder>.bak`, then link it to the toolkit: `ln -s <toolkit>/skills ~/.claude/skills`, and the same for `~/.config/opencode/skills` if OpenCode is in use.
   3. Confirm each harness lists a toolkit skill in a new session. If one doesn't, report it and keep the `.bak` folder.
4. In each child repo, create a new local branch (`home-repo/move-shared`) and remove the copies that moved. Leave repo-specific material in place. Commit on that branch, and don't push.
5. Commit in the Home Repo, and in the toolkit if it changed, with `git commit -m`. Pushing is the user's call.

Done when every table row is applied. Report each row's outcome, the branch created in each repo, the links made, and every skipped row with its reason.
