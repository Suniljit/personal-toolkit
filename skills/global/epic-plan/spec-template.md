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
_Required for every seam that doesn't exist yet and isn't in Shared Contracts: exact signature, input and return types, how errors surface. Otherwise optional, for non-obvious interface design._ Sketch-level.

## Validation Rules
_Optional: only for non-trivial input constraints._

- `fieldName`: constraint, normalisation, what is rejected and the error response

## Shared Contracts
Exact names, types, routes, config keys, the feature flag and log event names used by more than one ticket. Parallel agents cannot see each other's work, so anything left out here gets invented twice.

| Contract | Exact definition | Used by |
|---|---|---|
| ... | ... | ... |

## Seams
Public boundaries this spec is tested at. A seam not in the codebase yet has its signature in Code Shape or Shared Contracts.

| Seam | Catches | Misses |
|---|---|---|
| `ServiceName.method()` | ... | ... |

## Acceptance Criteria
Checkable, observable statements that define done, numbered so tickets can cite them. Cover end-to-end and non-functional checks too.

- AC1: ...

## Logging
_Optional: only for runtime behaviour worth tracing (API calls, external services, state transitions, retries)._ Follow the logging rules in the `feature-plan` skill's Guidelines; don't copy them here. Event names and fields are shared contracts: tickets log exactly these.

| Event | Level | Fields | Example | Alert |
|---|---|---|---|---|
| ... | ... | ... | concrete values | ... |

## Edge Cases
Only those that aren't obvious or need special handling, numbered (EC1, …) so the one ticket that owns each can cite it.

## Risks & Unknowns

## Rollout
- **One-way doors:** which changes are costly to revert, or none.
- **Feature flag:** its name and default, or why none is needed.
- **Revert:** how to undo the change.

## Out of Scope
