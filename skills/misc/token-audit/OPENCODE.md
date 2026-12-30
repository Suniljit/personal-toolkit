# OpenCode

Also call the Skill tool with `opencode` for config and plugin-hook syntax.

**Transcripts**: `~/.local/share/opencode/opencode.db` (tables `session_message`, `session_part`; `data` is JSON). Session ids start `ses_`.

**Scope**: global config is `~/.config/opencode/`. Config files hold API keys: read them with `jq 'del(.provider, .providers)'`, never `cat`.

**Question tool**: `question` with `multiple: true`.

| Finding | Mechanism, then instruction |
| --- | --- |
| Bloat | `tool_output` limits in `opencode.json`; a plugin `tool` hook that trims results; then an AGENTS.md pointer to `read`/`grep` |
| Fixed overhead | prune AGENTS.md; `disable-model-invocation: true` on hand-fired skills; drop unused MCP servers or tools (config, or plugin `context` hook) |
| Carry | `compaction` settings; `handoff` between tasks; noisy exploration delegated to a subagent on a cheaper model |
| Cache miss | `warming`; no mid-session config or catalog churn (tool-catalog notices, config reloads) |
| Model fit | per-agent `model` in config; a plugin `context` hook for request options |

A new or edited plugin loads after a service restart.
