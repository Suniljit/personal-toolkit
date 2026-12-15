---
name: setup-opencode
description: Interactively set up OpenCode config, either machine-wide (global gateway, MCP, models) or for one repo (permissions, formatters). Also repairs and checks an existing setup.
disable-model-invocation: true
metadata:
  opencode/autoinvoke: "false"
---

# Set up OpenCode

Config merges in layers: global (`~/.config/opencode/opencode.json`), then each repo's `opencode.json`, which overrides it. Global holds the machine and the user; the repo holds the project. The schema is the source of truth for field names: <https://opencode.ai/config.json>, guide <https://opencode.ai/docs/config/>. V2 names differ from V1 (`permissions` array, `providers`, `mcp.servers`, `settings.apiKey`); fetch the guide when unsure of a shape.

Ask one question at a time with the question tool: a recommended default first, skip allowed. Merge answers into the existing file and leave other keys alone. After each section, show the diff and wait for approval before writing.

## 0. Mode

Ask: **machine setup** (global) or **repo setup** (current directory)? Read the target file if it exists. Done when the mode is chosen and the existing file, if any, has been read.

## 1. Machine setup

Sections 1a, 1b are optional (they exist for a government laptop; other providers are set up in the desktop app). 1c onward apply to everyone.

**1a. Government gateway provider.** Details in [reference/gateway.md](reference/gateway.md). Store the key in a mode-600 file and reference it with `{file:...}`; the key never appears in chat or in the config. Done when `apiKey` is a `{file:}` reference and the key file is mode 600.

**1b. Government MCP gateway.** Add the Seed gateway as a remote server with `oauth`. Offer direct Atlassian (`https://mcp.atlassian.com/v2/mcp`) as an alternative. Done when the server is listed under `mcp`.

**1c. Per-agent models.** Offer Haiku for `explore` and `code-reviewer`, and the model for the `title` agent (session titles; confirm the key against the schema first).

**1d. Behaviour.** Ask about `update` (`notify` default), `snapshots` (on by default; powers `/undo`), `warming`, and a default `model`.

## 2. Repo setup

Run from the repo root. First confirm the global config exists; if not, offer to run machine setup first.

**2a. Secrets.** Deny reads of local env files (V2 already asks on `*.env` and `*.env.*`; these rules make the local and production variants a hard deny). Use the four rules in this repo's `opencode.json` as the template.

**2b. Formatters.** `"formatter": true` runs the built-ins whose tool the repo has. Look at the repo's toolchain (`package.json`, `pyproject.toml`, `biome.json`) and propose either `true` or a named entry.

**2c. Guards (optional).** Offer, separately: an `external_directory` `ask` rule; a shell allowlist (`ask` by default, `allow` for `git status *` and `git diff *`, `deny` for `git push *`).

**2d. Pointers (optional).** `instructions` files and `references` to sibling repos.

## 3. Doctor

Read-only. Report pass or fail per item, and fix only with the user's go-ahead:

- The file parses and every key is valid against the schema; flag V1 names (`provider`, `permission`, `mcp.<name>` without `servers`).
- No plaintext secret: no value matching `sk-` or a long token in any config string.
- Every `{file:}` target exists; key files are mode 600.
- Gateway: a models request with the key returns 200 and lists each configured model.
- Repo mode: a read of a denied path is refused.

Done when every item has a result and every fail is fixed or explicitly deferred.
