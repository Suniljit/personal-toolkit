# [Feature Title]

> 🌿 **Branch:** `<type>/<name>` · 📅 **Date:** YYYY-MM-DD

## Problem & Solution
**Problem:** What's broken or missing today, and its impact. For a fix, the observed behaviour.
**Solution:** What this spec does about it, in one or two sentences.

## Decisions
**Constraints** are pre-existing and non-negotiable. **Choices** were made during grilling and had real alternatives. Omit rows obvious from the codebase.

| Type | Decision | Choice | Why |
|---|---|---|---|
| Constraint | ... | ... | ... |
| Choice | ... | ... | ... |

## Architecture
ASCII diagram (mandatory): what changes, what it touches, how data flows.

```
[Trigger] ──► [Handler] ──► [Service] ──► [Store]
```

## Code Shape
_Optional: only when interface design is non-obvious._ Key types and signatures, sketch-level.

## Validation Rules
_Optional: only for non-trivial input constraints._

- `fieldName`: constraint, normalisation, what is rejected and the error response

## Shared Contracts
Exact names, types, routes and config keys used by more than one ticket. Parallel agents cannot see each other's work, so anything left out here gets invented twice.

| Contract | Exact definition | Used by |
|---|---|---|
| ... | ... | ... |

## Seams
Public boundaries this spec is tested at.

| Seam | Catches | Misses |
|---|---|---|
| `ServiceName.method()` | ... | ... |

## Acceptance Criteria
Checkable, observable statements that define done, numbered so tickets can cite them. Cover end-to-end and non-functional checks too.

- AC1: ...

## Edge Cases
Only those that aren't obvious or need special handling.

## Risks & Unknowns

## Rollout
- **One-way doors:** which changes are costly to revert, or none.
- **Feature flag:** its name and default, or why none is needed.
- **Revert:** how to undo the change.

## Out of Scope
