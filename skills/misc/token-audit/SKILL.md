---
name: token-audit
description: "Audit recent Claude Code or OpenCode sessions for token waste, then implement the fixes."
argument-hint: "[claude-code | opencode] [sessions to analyse (default 5) | session id | repo name]"
disable-model-invocation: true
---

The user has asked for a **token audit**. You are finding where recent sessions spent tokens for no benefit, then changing the **environment** (config, hooks, steering files, skills) so future runs spend fewer.

One audit covers one **harness**: the one the argument names, else the one you are running in. Read its file before step 1, for where transcripts live, which levers exist and how to edit its config: [`CLAUDE-CODE.md`](CLAUDE-CODE.md) or [`OPENCODE.md`](OPENCODE.md).

## Steps

1. Call the Skill tool with `writing-for-agents` for the style guide to steering files, and load whatever the harness file names.

2. Measure. Run `uv run <this skill's folder>/scripts/session_stats.py --harness <claude-code|opencode> --since last` (`--help` lists `--limit N`, `--dir <repo>`, `--session <id prefix>`, `--turns`). `--since last` selects only sessions newer than this harness's last recorded audit and ends with a table comparing their per-session metrics against it. Map the argument: a number is `--limit`, a session id is `--session`, a repo name is `--dir`; with any of those, drop `--since last`. Done when you have read every section of the output, including the comparison table when there is one.

3. Diagnose. The script says what and where; the transcript says why. For every outlier, read the surrounding messages and record the cause. Outliers: each of the top 3 largest tool outputs, each session whose peak context passes 150k, each cache-miss row, each repeat.

4. Find candidates in these categories.

- **Fixed overhead**: `ctx@1` is paid on every session before any work. Sources: steering files, skill descriptions, tool and MCP catalog, system prompt. _Use when_ `ctx@1` is high, or the sources hold no-ops or restate the environment.
- **Bloat**: tool output the model did not need. Whole-file `cat` or `git diff` through the shell where a ranged read or a search would do, un-paged web fetches, scripted edits where the edit tool would do. _Use when_ the largest-outputs or repeats tables show it.
- **Carry**: every turn re-reads the whole context, so a long session costs turns × context, not the sum of its work. _Use when_ `peak` or `cache re-read total` dwarfs the other sessions, or a session mixed unrelated tasks.
- **Cache miss**: a mid-session turn that re-writes the prefix, from idling past the cache TTL or from the prefix changing. A large write alone can also be new content; a miss shows cache-read falling on the same turn (`--turns`). _Use when_ the cache-miss table has rows.
- **Model fit**: a premium model on mechanical work, exploration done in the main thread, high reasoning share on simple turns. _Use when_ the output-split or model column shows it.

   Weigh by price, not volume: typical Anthropic pricing makes cache-read ≈ 0.1×, cache-write ≈ 1.25×, output ≈ 5× fresh input. Tokens are the only measure; neither harness's cost figure is used.

5. Present the candidates to the user in order of tokens saved. Each carries: the measured evidence (numbers quoted from the script run this session), the cause from step 3, the lever, and its scope (global or this repo). Ask which to implement with the harness's multi-select question tool.

6. Implement the approved ones. Prefer a **mechanism** over an instruction: an instruction costs context on every turn and the model may ignore it; a mechanism acts every time. The harness file maps each category to its mechanisms. Edit steering files by the `writing-for-agents` rules. Done when each approved change is applied and checked: config parses, and a hook fires on one trial call and changes the output it targets.

7. Record the audit: re-run the step 2 command with `--record` added, which appends the newest session reviewed and the metrics to `state.jsonl`; the next audit's `--since last` starts after it. Skip `--record` for a `--session` run. Report each change with its baseline number from the step 2 output. Commit only when asked.
