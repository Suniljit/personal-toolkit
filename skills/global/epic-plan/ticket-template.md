---
id: "03"
title: Upload endpoint
status: ready      # ready | in-progress | merged | blocked
blocked_by: ["01"]
group: upload      # subfeature; one stacked PR per group
door: two-way      # two-way | one-way
---

## What to build
The end-to-end behaviour this ticket makes work.

## Spec items
Cite by name or number; the implementer reads the spec, so don't copy definitions.
- Shared contracts used: ...
- Acceptance criteria: AC1, AC3
- Edge cases and validation rules owned (this ticket alone tests or handles them): EC2, `fieldName`

## Files likely touched
Source, tests and shared fixtures.

## Existing tests changed
`path/to/file.test.ts` › "test name": the new expectation. Or none.

## Seams
From the spec's Seams table. Or `none — verified by <check>` for work with no behaviour to test at a seam (a migration, an expand or contract step).

## Tasks (test, then implement, in pairs)
- [ ] Test: given `<input>`, when `<call>`, then `<concrete expected value>`
- [ ] Implement: `fn()` in `path/to/file.ts` gains ...

## Acceptance criteria
Ticket-level checks beyond the spec ACs above, if any.

## Out of scope
