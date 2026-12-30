---
name: blueprint
description: >
  Document a feature or fix as an implementation-ready plan in a GitHub or GitLab issue.
disable-model-invocation: true
metadata:
  opencode/autoinvoke: "false"
---

# Blueprint

Publish a tight **agent-ready plan** as an issue on the repo's tracker.

The feature context comes from a completed `grill-with-docs` or `grill-me` session — decisions, constraints, and rationale should already be in the conversation.

---

## Step 1 — Generate the plan

Synthesize the grilling session discussion into every section of [template.md](template.md), in order.

**Brevity principle:** Every section should be as short as possible while still being useful. Prefer bullet points over prose. Cut words that don't add meaning. Extra detail is only warranted when it genuinely helps a reader understand something non-obvious — not just to be thorough.

**Say each fact once.** Detail the implementer needs is never cut for length; it gets one home and other sections point to it by name. A test step cites a Code Shape signature or Validation Rule rather than restating it; an edge case that is a test step stays out of Edge Cases.

**Existing tests.** List the existing tests a new rule, constraint or default touches (grep the fixtures they share) in the phase that turns them red, and say how each changes: `implement` needs the suite green at every phase checkpoint.

**No guessing.** A fresh agent picks up the published plan with no memory of the grilling session. If a detail needed to implement isn't nailed down in the conversation — a file path, a type shape, a config value, a test's expected value — resolve it before writing the section, don't leave it implicit or write around it.

---

## Step 2 — Publish the issue

Derive a git branch name from the feature title:
- lowercase, hyphen-separated, max ~50 chars
- prefix with the right conventional type: `feat/`, `fix/`, `refactor/`, `chore/`, `spike/`, `test/`, `docs/`, `perf/`, `ci/`

Call the Skill tool with "issue-tracker", then publish the plan as one issue: the feature title is the issue title, and the rest of the template is the body.

Confirm:
> *"Published <issue URL>. Recommended branch: `feat/add-csv-export`."*

---

## Guidelines

- **Agent-ready.** An implementing agent should be able to start immediately — no open questions.
- **Brief.** Short plans get read; long plans get skimmed. Cut mercilessly.
- **Problem before Solution.** State what's broken or missing before what fixes it — lets a human reviewer sanity-check the diagnosis before reading the plan.
- **Architecture diagram is mandatory.** ASCII, focused on this feature.
- **Seams are mandatory and confirmed with the user.** This is TDD's seam-agreement step, resolved at plan time instead of during `implement`. If the grilling session didn't settle them, propose each seam with what it catches and misses and get the user's confirmation before writing Implementation Plan. The plan records the confirmation so `tdd` doesn't ask again.
- **Phases = seams = commits.** One seam per phase, in vertical slices: tasks are test → implement pairs, in order, never a file-by-file or layer-by-layer breakdown. Work with no seam gets its own phase with a named check. Don't invent sub-tasks if only high-level phases were discussed.
- **Acceptance Criteria is mandatory and checkable.** It's the target state a reviewer or fresh agent verifies against — distinct from the per-phase task checklists, which are steps, not outcomes.
- **Out of Scope ≠ Future Work.** It just means "not here."
- **No placeholders.** Every section has real content or is explicitly noted as N/A.
- **Code Shape is required for new seams; otherwise it and Validation Rules are optional.** Include them when they add real clarity; omit them for simple CRUD or UI-only changes.
- **Logging is optional.** Include it when the feature has observable runtime behavior worth tracing; omit for pure UI/style/config changes. When included, every event table must have concrete examples of what to log — actual values, not counts. Entry/exit logs must capture inputs and outputs. DEBUG-level logs must show function args, return values, LLM prompts/completions, DB query params and results — the data you'd actually grep to debug the code. Follow these rules, but don't copy them into the plan:
  - ❌ Logging a count (`{processed: 42}`), presence only (`{validated: true}`), no values (`{result: "success"}`), or redacted data (`{email: "***"}`) — none of these help debugging.
  - Prefer structured (JSON) logs over interpolated strings.
  - Include a `correlationId` / `traceId` on every log line where possible.
  - Never log PII, secrets, or raw request bodies unless explicitly scrubbed and approved for the environment — this applies to DEBUG input/output logs (function args/returns, LLM calls, DB queries) too.
  - DEBUG logs can be disabled or sampled in production if volume/cost is a concern, but must be fully verbose in development/staging.
  - Fill the Alert column for any line that should feed an alert or dashboard metric (e.g., "External call failed" → alert oncall).
- **Don't write code.** Output is a plan issue only.
- **One home.** The issue is the plan's only copy.