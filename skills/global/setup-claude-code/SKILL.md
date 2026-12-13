---
name: setup-claude-code
description: Interactively set up Claude Code config, either machine-wide (toolkit install, MCP, safety, preferences) or for one repo (instructions, permissions, formatter, MCP). Also checks an existing setup.
disable-model-invocation: true
---

# Set up Claude Code

Settings merge in layers: user (`~/.claude/settings.json`), repo (`.claude/settings.json`, committed), repo-local (`.claude/settings.local.json`, ignored). Later layers override earlier ones; permission rules add up across all of them. MCP servers live elsewhere (`claude mcp add`, `.mcp.json`). Docs: <https://code.claude.com/docs/en/settings>; schema `https://json.schemastore.org/claude-code-settings.json`. Fetch the docs when unsure of a key or shape.

Ask one question at a time with the question tool: current value or recommended default first, skip allowed. Merge answers into the existing file and leave other keys alone. After each section, show the diff and wait for approval before writing.

Rules that **tighten** (deny, ask, sandbox) you write. Rules that **loosen** (allow rules, `defaultMode` beyond `acceptEdits`) you print as a snippet for the user to paste.

## 0. Mode

Ask: **machine setup**, **repo setup** (current directory), or **doctor** (check only)? Read the target files that exist, and note `claude --version` if the CLI is on `PATH`. Done when the mode is chosen and the existing files have been read.

## 1. Machine setup

**1a. Toolkit.** Offer to link this repo's instructions, agents and skills: `bin/toolkit.sh install --global --agent claude` from the personal-toolkit checkout (ask for its path if unknown). It moves an existing `~/.claude/CLAUDE.md`, `agents/` or same-named skill into a backup and symlinks the repo's copy, so name what will move before running it. Done when `~/.claude/CLAUDE.md` resolves into the checkout, or the user skips.

**1b. MCP servers.** Offer Atlassian (`https://mcp.atlassian.com/v2/mcp`) at user scope, and ask which other servers to add. Add with `claude mcp add --transport http --scope user <name> <url>`, then have the user sign in through `/mcp`. Without the CLI, print the command for them. Done when each chosen server shows as connected.

**1c. Safety.** Offer each separately:

- Deny reads of secrets: `Read(~/.ssh/**)`, `Read(~/.aws/**)`.
- Ask before `Bash(git push *)`.
- Sandbox (`sandbox.enabled`), with `sandbox.filesystem.denyRead` over the same paths. Read deny rules stop the built-in tools and plain `cat`; only the sandbox stops a script that opens the file itself.
- Default permission mode: print the snippet for the user's choice.

**1d. Preferences.** Offer, showing the current value:

- `model`, and `effortLevel`
- `attribution` (commit and PR credit lines): keep, or empty strings to drop them
- `cleanupPeriodDays` (how long transcripts are kept)
- `autoMemoryEnabled`
- A `Notification` hook that raises a macOS notification when Claude is waiting
- `statusLine` showing model, branch and context used

## 2. Repo setup

Run from the repo root. First check the machine layer exists; if not, offer machine setup.

**2a. Instructions.** `CLAUDE.md` is what Claude Code reliably loads. With an `AGENTS.md` present, make `CLAUDE.md` contain `@AGENTS.md`, keeping one source of truth. With neither, offer `/init`. Then ask for what the agent cannot discover by looking: the command that proves a change works, areas never to touch, and branch and PR conventions. Add only the answers.

**2b. Secrets.** In `.claude/settings.json`, deny `Read(**/.env)`, `Read(**/.env.local)`, `Read(**/.env.*.local)`, `Read(**/.env.production)` (`.env.example` stays readable). Ask whether the repo has other secret paths.

**2c. Formatter.** Find the toolchain (`package.json`, `pyproject.toml`, `biome.json`) and propose a `PostToolUse` hook, matcher `Edit|Write`, that formats the edited file: its path is `.tool_input.file_path` in the JSON on stdin. Skip the section if the repo has no formatter.

**2d. Commands.** From the repo's own scripts, propose allow rules for test, lint and build, plus `git status` and `git diff`. Print them as a snippet.

**2e. MCP and siblings (optional).** Project MCP servers go in `.mcp.json` (`claude mcp add --scope project`), with no tokens in the file. Sibling repos go in `permissions.additionalDirectories` in `.claude/settings.local.json`, since the paths are personal.

**2f. Ignore.** Ensure `.claude/settings.local.json` and `CLAUDE.local.md` are git-ignored.

Done when every section is applied or skipped by the user.

## 3. Doctor

Read-only. Report pass or fail per item, and fix only with the user's go-ahead:

- Every settings file parses; `claude doctor` rejects no entry.
- `/status` lists the expected setting sources. Ask the user to run slash commands and paste the result.
- No plaintext secret in any settings file or `.mcp.json`.
- `/mcp` shows every configured server connected.
- Repo mode: a read of a denied path is refused (test on a file that exists), and the formatter hook changes a badly formatted scratch file.

Done when every item has a result and every fail is fixed or explicitly deferred.
