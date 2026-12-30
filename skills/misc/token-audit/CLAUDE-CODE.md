# Claude Code

For any setting, variable or hook shape beyond this file, check `https://code.claude.com/docs` before editing.

**Transcripts**: `~/.claude/projects/<project>/<session>.jsonl`, subagents under `<session>/subagents/`. Lines of one API response repeat its `usage` and share `message.id`. Transcripts are deleted after `cleanupPeriodDays` (default 30), so audit more often than that.

**Scope**: global is `~/.claude/` (`settings.json`, `CLAUDE.md`, `skills/`); this repo is `.claude/`. Settings can hold secrets in `env`: read them with `jq 'del(.env)'`, never `cat`.

**Question tool**: `AskUserQuestion` with `multiSelect: true`. It takes 4 options a question, so split a longer list.

**Fixed overhead by source**: ask the user to run `/context` and paste it; `/usage` adds attribution by skill, subagent and MCP server.

| Finding | Mechanism, then instruction |
| --- | --- |
| Bloat | env `BASH_MAX_OUTPUT_LENGTH`, `MAX_MCP_OUTPUT_TOKENS`, `CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS`; a `PreToolUse` hook returning `updatedInput`, or a `PostToolUse` hook returning `updatedToolOutput`; then a CLAUDE.md line |
| Fixed overhead | prune CLAUDE.md, moving area-specific rules to `.claude/rules/*.md` with `paths:`; `disable-model-invocation: true` on hand-fired skills, or `skillOverrides`; disable unused plugins and MCP servers (`/plugin`, `/mcp`); keep `ENABLE_TOOL_SEARCH` deferring |
| Carry | `autoCompactWindow`; `/clear` between tasks; noisy exploration delegated to a subagent on a cheaper model |
| Cache miss | `promptCacheTtl`, `subagentPromptCacheTtl` (`5m` or `1h`); no mid-session model, fast-mode or MCP changes |
| Model fit | `model:` in agent frontmatter, `CLAUDE_CODE_SUBAGENT_MODEL`, `effortLevel` |

**Hooks**: both `updated*` fields go inside `hookSpecificOutput` beside `hookEventName`. `updatedInput` replaces the whole input object, so carry unchanged fields. `updatedToolOutput` must match the tool's output shape (Bash: `stdout`, `stderr`, `interrupted`, `isImage`), else the original may reach the model.
