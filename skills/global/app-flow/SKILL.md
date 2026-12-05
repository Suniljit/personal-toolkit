---
name: app-flow
description: >
  Map how a user moves through the app — onboarding, core loops, screen map, edge states.
disable-model-invocation: true
argument-hint: "<app or feature name, optional>"
---

# App Flow

Design how a user will actually use the app, and save it as a flow doc at `docs/design/app-flow.md`.

## Step 1 — Ground the scope

If the app/feature and its primary user aren't already clear from the conversation, ask. Don't assume a persona or feature scope — get it from the user in a sentence or two before grilling.

## Step 2 — Grill the user

Run a `/grilling` session, with `/domain-modeling` alongside it, covering:

- **Onboarding & authentication flow** — sign-up, login, password recovery, MFA, initial setup/tour
- **Core feature loops** — the primary workflows step by step, one loop per must-have feature (e.g. browse → checkout → confirmation)
- **Screen-by-screen map** — every view, modal, slide-over, and contextual action reachable from the loops above, each with its route/deep link
- **State & edge logic** — what each interactive control does, loading states, empty states, error states

**Considerations** — ground recommendations in these rather than guessing:
- **Onboarding:** check whether social auth, guest/anonymous mode, or invite-only signup fits the persona — don't default to email/password if the persona suggests otherwise.
- **Core loops:** note each loop's frequency (daily habit vs. one-time setup) — high-frequency loops deserve shortcuts (quick actions, keyboard shortcuts) that low-frequency ones don't need.
- **Screen map:** cross-check against commonly-missed screens — settings/profile, notifications center, help/support, search results, empty-account first-run — before declaring the map complete.
- **Edge logic:** cover first-use empty states, error recovery (retry vs. dead-end), and concurrent-edit conflicts, not just the loading/empty/error triad per screen.

Lead each question with your recommended answer. Walk the feature list one at a time rather than asking about the whole app at once.

When the map feels complete, confirm:
> *"I think we have the flows mapped. Saving to `docs/design/app-flow.md` — ready?"*

## Step 3 — Write the doc

Use this structure — a floor, not a ceiling; add a section if the grilling surfaced something in scope with nowhere to go, matching this altitude and style:

```markdown
# [App / Feature Name] — App Flow

_Last updated: YYYY-MM-DD_

## Onboarding & Authentication Flow
Sign-up, login, password recovery, MFA, initial setup/tour — as a flow diagram plus notes.

```mermaid
flowchart LR
  Landing --> SignUp[Sign up] --> Verify[Verify email] --> Tour[Onboarding tour] --> Home
```

## Core Feature Loops
One subsection per loop, each as a short flow diagram plus notes on what happens at each step.

### [Loop name]
```mermaid
flowchart LR
  A[Step 1] --> B[Step 2] --> C[Step 3]
```

## Screen-by-Screen Map
| Screen | Route | Type | Reached from | Purpose |
|---|---|---|---|---|
| | `/path` | view / modal / slide-over | | |

## State & Edge Logic
Per screen or control: loading, empty, and error states, and what each action does.

### [Screen name]
- **Loading:** ...
- **Empty:** ...
- **Error:** ...
- **[Control] click:** ...
```

Use a Mermaid `flowchart` for every journey diagram — it renders in GitHub/GitLab and diffs line by line in review. Keep node labels short and the direction consistent within the doc.

Once there are more than ~8 screens or loops carrying real state/edge detail, split each into `docs/design/app-flow/<flow-slug>.md` and keep only a one-line gist plus a link in the screen map / loop list — a reader skimming the doc shouldn't have to open a file they don't need.

## Step 4 — Save

Save to `docs/design/app-flow.md`.

## Completion criterion

`docs/design/app-flow.md` exists with every section filled (no placeholders).

Confirm:
> *"Saved to `docs/design/app-flow.md`."*
