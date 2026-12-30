---
name: setup-opencode
description: Interactively set up OpenCode config, either machine-wide (gateway on a government device, MCP, subagents, models, guard hooks) or for one repo (permissions, formatters). Also repairs and checks an existing setup.
disable-model-invocation: true
---

# Set up OpenCode

Config merges in layers: global (`~/.config/opencode/opencode.json`), then each repo's `opencode.json`, which overrides it. Global holds the machine and the user; the repo holds the project. The schema is the source of truth for field names: <https://opencode.ai/config.json>, guide <https://opencode.ai/docs/config/>. V2 names differ from V1 (`permissions` array, `providers`, `mcp.servers`, `settings.apiKey`); fetch the guide when unsure of a shape.

Ask one question at a time with the question tool: a recommended default first, skip allowed. Merge answers into the existing file and leave other keys alone. After each section, show the diff and wait for approval before writing.

**swp-home** below is this skill's checkout (`git rev-parse --show-toplevel` from the skill folder), usually `~/repos/swp-home`.

## 0. Mode

Ask: **machine setup** (global), **repo setup** (current directory) or **doctor** (check only)? For machine setup, also ask: **is this a government device?** Read the target file if it exists. Done when the mode is chosen, the device question is answered for machine setup, and the existing file, if any, has been read.

## 1. Machine setup

1a and 1b run on a government device only. 1c onward apply to every device.

**1a. Government gateway provider.** Details in [reference/gateway.md](reference/gateway.md). Store the key in a mode-600 file and reference it with `{file:...}`; the key never appears in chat or in the config. Done when `apiKey` is a `{file:}` reference and the key file is mode 600.

**1b. Seed MCP gateway.** Add the Seed gateway as a remote server with `oauth`. Done when the server is listed under `mcp.servers` and the user has signed in through `/mcps`.

**1c. MCP (other devices).** On a non-government device, offer direct Atlassian (`https://mcp.atlassian.com/v2/mcp`) with `opencode mcp add <name> --global --url <url>`; the user signs in through `/mcps`.

**1d. Subagents.** Install swp-home's `.opencode/agents/*.md` into `~/.config/opencode/agents/` as copies, so every project sees them. A copy already there may hold a deliberate local edit: show its diff against swp-home and ask per file whether to overwrite, keep, or skip. Done when each agent is installed, kept or skipped.

**1e. Per-agent models.** Agent files carry no model; the model for each role lives in `agents.<id>.model` in the global config, so the same files work on every device. List the choices with `opencode models` (on a government device, the `gov-gateway/...` ids from [reference/gateway.md](reference/gateway.md)). Offer:

| Role | Agents | Recommended |
|---|---|---|
| fast | `explore`, `browser-check`, `screenshot-check`, `title` | Haiku |
| mid | `code-reviewer`, `general` | Sonnet |

Done when every agent in the table has a model the device lists, or the user leaves it to inherit the session's model.

**1f. Guard hooks.** Offer each separately; both live in swp-home's `agent-hooks/` as one Python policy plus an OpenCode adapter, shared with `setup-claude-code`:

- **read-guard** (`agent-hooks/opencode/read-guard`): refuses whole reads of large files and `cat` of large files, and redirects to a slice.
- **diff-stat-first** (`agent-hooks/opencode/diff-stat-first`): rewrites an unscoped `git diff` to `--stat`.

Add each chosen one to the global `plugins` array as an absolute path to its folder. Done when `opencode plugin list` shows each chosen plugin.

**1g. Behaviour.** Ask about `update` (`notify` default), `snapshots` (on by default; powers `/undo`), `warming`, and a default `model`.

## 2. Repo setup

Run from the repo root. First confirm the global config exists; if not, offer to run machine setup first.

**2a. Secrets.** Deny reads of local env files (V2 already asks on `*.env` and `*.env.*`; these rules make the local and production variants a hard deny). Use the four rules in swp-home's `opencode.json` as the template.

**2b. Formatters.** `"formatter": true` runs the built-ins whose tool the repo has. Look at the repo's toolchain (`package.json`, `pyproject.toml`, `biome.json`) and propose either `true` or a named entry.

**2c. Guards (optional).** Offer, separately: an `external_directory` `ask` rule; a shell allowlist (`ask` by default, `allow` for `git status *` and `git diff *`, `deny` for `git push *`).

**2d. Pointers (optional).** `instructions` files and `references` to sibling repos.

**2e. One config file.** If the repo has both `opencode.json` and `.opencode/opencode.json`, offer to merge them into `opencode.json`.

## 3. Doctor

Read-only. Report pass or fail per item, and fix only with the user's go-ahead:

- The file parses and every key is valid against the schema; flag V1 names (`provider`, `permission`, `mcp.<name>` without `servers`).
- No plaintext secret: no value matching `sk-` or a long token in any config string.
- Every `{file:}` target exists; key files are mode 600.
- Government device: a models request with the key returns 200 and lists each configured model.
- Every `agents.<id>.model` appears in `opencode models`.
- Each installed agent in `~/.config/opencode/agents/` matches swp-home's copy, or the difference is a known local edit.
- Each chosen guard plugin is listed by `opencode plugin list`, and `python3 <swp-home>/agent-hooks/read_guard.py <<< '{}'` exits 0.
- Repo mode: a read of a denied path is refused.
- No file under `~/.config/opencode/` outside `secrets/` (backups included) holds a plaintext key: `grep -rlE 'sk-[A-Za-z0-9-]{20,}' --exclude-dir=secrets ~/.config/opencode` lists none.
- Each MCP server connects: `grep 'mcp connect failed' ~/.local/share/opencode/log/opencode.log | tail -3` shows nothing newer than the last restart. `needs_auth` or `invalid_grant` means the sign-in expired; the user signs in again through `/mcps`. A config that parses can still hold a dead login, so look in the log before blaming the config.

Done when every item has a result and every fail is fixed or explicitly deferred.
