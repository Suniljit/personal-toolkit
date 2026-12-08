# [Feature Title]

> 🌿 **Branch:** `<slug>` · 📅 **Date:** YYYY-MM-DD

## Problem & Solution
**Problem:** What's broken or missing today, and its impact. For a fix, describe the bug's actual observed behavior — not just "X doesn't work."
**Solution:** What this plan does about it, in one or two sentences. Mechanism detail belongs in Architecture, not here.

## Decisions
Two-tier table. **Constraints** are pre-existing and non-negotiable (infra limits, existing
conventions, prior decisions). **Choices** were made during planning and had real alternatives.
Omit rows that are obvious from the codebase.

| Type | Decision | Choice | Why |
|---|---|---|---|
| Constraint | ... | ... | ... |
| Choice | ... | ... | ... |

## Architecture
ASCII diagram — what changes, what it touches, how data flows.

```
[Trigger] ──► [Handler] ──► [Service] ──► [Store]
                                │
                          [Side Effect]
```

## Code Shape
_Optional — include only when interface design is non-obvious or worth locking in early._

Key types, interfaces, or function signatures. Sketch-level only — not full implementation.

```ts
// Example: port interface
export interface MyRepository {
  findById(id: string): Promise<MyRecord | null>;
}

// Example: request/response shape
type MyRequest = { id: string };
type MyResponse = { result: string | null };
```

## Validation Rules
_Optional — include only when there are non-trivial input constraints._

- `fieldName`: constraint (e.g. non-empty string, integer 2000–2100, valid ISO code)
- Normalize: trim, uppercase, deduplicate before processing
- Reject: what invalid input looks like and the expected error response

## Seams
Public boundaries this plan tests at, confirmed before any test is written. Each seam gets a one-line note on what it catches and what it misses.

| Seam | Catches | Misses |
|---|---|---|
| `ServiceName.method()` | ... | ... |

## Implementation Plan
Vertical slices, one seam per phase, small enough to be a single commit: red → green for one seam, then the next. Each phase lists the files it touches, then its tasks as test → implement pairs, in order — not a file-by-file breakdown.

### Phase 1: [Seam name]
Files touched: `path/to/file.ts`

- [ ] Test: [behavior, from the Seams table]
- [ ] Implement: minimal code to pass it

### Phase 2: [Seam name]
Files touched: `path/to/other.ts`

- [ ] Test: [behavior]
- [ ] Implement: minimal code to pass it

## Acceptance Criteria
Checkable, observable statements that define "done" for the whole feature — what a reviewer (human or agent) verifies against, independent of the phase checklists above. Broader than the Seams table: covers end-to-end and non-functional checks too, not just what's tested at a seam. Don't just restate the Seams rows.
- ...

## Logging
_Optional — include only when the feature has observable runtime behavior worth tracing (API calls, external services, state transitions, retries). Omit for pure UI/style/config changes._

What to capture and why — skip anything that doesn't help with observability, debugging, or auditing. See `SKILL.md` for the logging guidelines (structured fields, anti-patterns, PII rules) this table must follow.

| Event | Level | Fields | Example |
|---|---|---|---|
| Feature started | `info` | `userId`, `featureId`, `timestamp` | `{userId: "u123", featureId: "feat-export", timestamp: "2026-08-30T14:32Z"}` |

## Edge Cases
Only list edge cases that aren't obvious or need special handling.
- ...

## Risks & Unknowns
- ...

## Out of Scope
- ...