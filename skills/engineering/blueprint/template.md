# [Feature Title]

> 🌿 **Branch:** `<branch>` · 📅 **Date:** YYYY-MM-DD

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
_Required for every seam that doesn't exist yet: its exact signature, input and return types, and how errors surface — tests are written against it before the code exists. Otherwise optional, for interface design that is non-obvious or worth locking in early._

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
Public boundaries this plan tests at. Each seam gets a one-line note on what it catches and what it misses. A seam not in the codebase yet has its signature in Code Shape.

_Seams confirmed with the user on YYYY-MM-DD._

| Seam | Catches | Misses |
|---|---|---|
| `ServiceName.method()` | ... | ... |

## Implementation Plan
Vertical slices, one seam per phase, each a single commit: red → green for one seam, then the next. Each phase lists the files it touches (tests and fixtures included) and the existing tests it turns red, then its tasks as test → implement pairs, in order — not a file-by-file breakdown.

- **Test** steps read given / when / then with concrete values. The expected value is written here, from the spec or a worked example — never left for the implementer to derive from the code.
- **Implement** steps name the file and what it gains.
- Every edge case and validation rejection is a test step in some phase, or sits in its seam's Misses.
- Work with no seam (migration, config, wiring, removing an old path) gets its own phase, which names its check instead of tests.

### Phase 1: [Seam name]
Files: `src/csv/parse.ts`, `src/csv/parse.test.ts`
Existing tests changed: `import.test.ts` › "splits on comma" now expects `;` — or none

- [ ] Test: given `"a;b"`, `parseRow()` returns `["a", "b"]`
- [ ] Implement: `parseRow()` in `src/csv/parse.ts` splits on the configured delimiter
- [ ] Test: given `""`, `parseRow()` throws `EmptyRowError`
- [ ] Implement: empty-row guard in `parseRow()`

### Phase 2: [No seam — what it does]
Files: `migrations/0042_add_delimiter.sql`
Check: migration applies on a fresh DB; typecheck passes.

- [ ] Add `delimiter` column, default `','`

## Acceptance Criteria
Checkable, observable statements that define "done" for the whole feature — what a reviewer (human or agent) verifies against, independent of the phase checklists above. Broader than the Seams table: covers end-to-end and non-functional checks too, not just what's tested at a seam. Don't just restate the Seams rows.
- ...

## Logging
_Optional — include only when the feature has observable runtime behavior worth tracing (API calls, external services, state transitions, retries). Omit for pure UI/style/config changes._

What to capture and why — skip anything that doesn't help with observability, debugging, or auditing. See `SKILL.md` for the logging guidelines (structured fields, anti-patterns, PII rules) this table must follow.

| Event | Level | Fields | Example | Alert |
|---|---|---|---|---|
| Feature started | `info` | `userId`, `featureId`, `timestamp` | `{userId: "u123", featureId: "feat-export", timestamp: "2026-08-30T14:32Z"}` | — |

## Edge Cases
Only those not already a test step above: handled without a seam test, or needing special care. Don't repeat the ones Implementation Plan tests.
- ...

## Risks & Unknowns
- ...

## Out of Scope
- ...