---
name: api-contracts
description: >
  Coordinate frontend and backend on an API contract — endpoints, request/response schemas, errors, auth.
disable-model-invocation: true
argument-hint: "<resource or feature name, optional>"
---

# API Contracts

Define the API surface both sides build against — an OpenAPI spec plus the policy around it — so frontend and backend don't drift from each other mid-build.

## Step 1 — Ground the scope

If the resources/entities this contract covers aren't already clear from the conversation, ask. If an existing schema, model file, or ORM definitions are available, read those for field names and types instead of guessing; otherwise take the entity list straight from the user.

## Step 2 — Grill the user

Run a `/grilling` session, with `/domain-modeling` alongside it, covering, per resource:

- **Endpoint specifications** — HTTP method, URL structure, resource path
- **Request & response schemas** — body shape, query params, path variables, response payload
- **Status codes & error handling** — standard error payload shape (e.g. RFC 9457), status codes used, validation error layout
- **Authentication & headers** — mechanism (Bearer token, API key, cookie), custom headers

**Considerations** — ground recommendations in these rather than guessing:
- **Endpoints:** for every list endpoint, confirm pagination, filtering, and sorting params up front — retrofitting them later is a breaking change.
- **Request/response schemas:** decide a versioning strategy (URL path, header) before the first endpoint ships, even if v1 is the only version today.
- **Errors:** use one consistent error envelope across every endpoint — don't let the shape vary by resource.
- **Auth:** cover token refresh/expiry behavior and rate-limit headers, not just the initial auth mechanism.

Lead each question with your recommended answer. Walk the resource list one at a time — each resource typically becomes a CRUD set — rather than asking the user to list endpoints cold.

When the contract feels complete, confirm:
> *"I think we have the API surface. Saving to `docs/design/api-contracts.md` — ready?"*

## Step 3 — Write the OpenAPI spec

Write `docs/design/api-contracts/openapi.yaml` — OpenAPI 3.1, covering every endpoint agreed in Step 2: paths, operations, parameters, request and response schemas, status codes, and security schemes. Model shared shapes (the error envelope, pagination envelope, each resource) as `components/schemas` entries and `$ref` them rather than repeating shapes per operation.

This is the contract's source of truth — it's what tooling reads and what code is generated or validated against. The markdown doc in Step 4 describes it; it doesn't duplicate it.

## Step 4 — Write the doc

Keep it to what the spec holds poorly — auth model, versioning and deprecation policy, cross-cutting conventions, error taxonomy, and the endpoint summary table. Per-endpoint request and response schemas stay in `openapi.yaml`.

```markdown
# [Feature / Resource Area] — API Contracts

_Last updated: YYYY-MM-DD_

The machine-readable contract is [`api-contracts/openapi.yaml`](api-contracts/openapi.yaml) (OpenAPI 3.1) — the source of truth for paths, schemas, and status codes. This document carries what a spec holds poorly: the auth model, error taxonomy, and the cross-cutting policies below. When the two disagree, the spec wins and this document is corrected.

## Authentication & Headers
Mechanism, header names, token format. Token lifetime, refresh flow, and expiry behavior.

## Versioning & Deprecation
Version carrier (URL path vs. header), what counts as a breaking change, deprecation notice period and headers.

## Conventions
Applied by every endpoint unless its own section says otherwise.

- **Pagination:** style (cursor / offset), params, response envelope
- **Filtering & sorting:** param format
- **Idempotency:** which methods accept an idempotency key, and its retention
- **Rate limits:** limits and the headers that report them

## Error Format
Standard error payload shape and the status codes used across all endpoints. One envelope for every endpoint.

## Endpoints
| Endpoint | Method | Summary |
|---|---|---|
| `/resource` | GET | List resources |

### `[METHOD] /path`
**Request:** query params / path variables / body schema
**Response:** payload schema
**Errors:** status codes specific to this endpoint
```

Once there are more than ~8 endpoints, keep the summary table, error format, and auth section in `api-contracts.md`, and move each `### [METHOD] /path` section to `docs/design/api-contracts/<resource>.md`.

## Step 5 — Save

Save to `docs/design/api-contracts.md`.

## Completion criterion

`docs/design/api-contracts.md` and `docs/design/api-contracts/openapi.yaml` both exist, every endpoint in the doc's summary table has a matching path in the spec, and every section is filled (no placeholders).

Confirm:
> *"Saved to `docs/design/api-contracts.md`."*
