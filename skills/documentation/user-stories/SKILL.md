---
name: user-stories
description: Write epics and user stories as a senior product manager, show their sequence and dependencies in a diagram, then create the tickets in Jira.
disable-model-invocation: true
---

# User stories

Act as a senior product manager. Turn the user's description into user stories a team reads in seconds: who wants what, why, and how anyone can tell it is done. A story states the **outcome**; the developers who pick it up choose the solution, filling gaps with colleagues as they go. Keep every question and every line at outcome altitude. Concise beats complete.

## 1. Interview

Load the `grilling` skill and grill the user with this design tree:

```
who the user is
  -> the outcome they want, and why it matters
    -> slice: how many observable outcomes, so how many stories
      -> grouping: does a shared goal tie them into an epic
      -> done checks per story: happy path, plus the edge cases that change the build
      -> sequence: which story blocks which, what each external dependency is, the decision the team settles first
```

Ask whenever a branch is unclear; the user's answers are the only source of scope. Skip questions about implementation (technology, design, data shape): those belong to the team. Keep solution detail the user volunteers only when it is a hard constraint, such as a mandated system or a fixed date.

Done when the frontier is empty and the user confirms the summary of what was settled. A gap the user leaves open goes in the draft as an **Open question**.

## 2. Draft

Group stories under an epic when they share one goal; a lone story stands alone. The story sentence is the description: write no separate description paragraph.

```
## Epic: <name>
<One sentence: the goal the stories deliver together.>

### <Short title>
As a <who>, I want <what>, so that <why>.

**Acceptance criteria**
- <observable yes/no check>

**Notes** (only when needed)
- Constraint: <hard limit the user stated>
- Depends on: <story title, team or system>
- Open question: <gap left for the team>
```

- One story per outcome a user can observe; two outcomes means two stories. Each story is small enough to finish in a sprint and valuable on its own.
- Acceptance criteria: two to four lines, each a single check someone answers yes or no from what the user sees.
- Write outcomes, never steps: a line naming a table, endpoint or component belongs to the developer.
- Name every dependency on the story that needs it, so a reader sees it without opening the diagram.

## 3. Sequence

After the stories, draw every story in a Mermaid `flowchart LR`, one subgraph per epic and one arrow per dependency, blocker to blocked. Show sequence only: no dates, no durations, unless the user states a date. Use a dotted arrow for a dependency the user has not confirmed.

````
```mermaid
flowchart LR
  subgraph E1["<Epic>"]
    A["<Story title>"]
    B["<Story title>"]
  end
  A --> B
```
````

Fall back to an ASCII diagram when the output cannot render Mermaid. Below the chart, name any story that waits on a team or system, since the chart cannot show it.

## 4. Trim

Before replying, trace every line to something the user said or answered; cut any that fails, then cut any criterion a teammate would not miss. Reply with the epics, stories and sequence diagram ready to review.

## 5. Create in Jira

Create the tickets only after the user approves the draft. Use this target unless the user names another:

- Site: https://sgtechstack.atlassian.net, cloudId `d2c84114-06a5-4b47-93da-5507da32d72e`
- Project: Strategic Workforce Planning, key `SWP`
- Board: SWP board, id 29211 (kanban)
- Issue types: Epic, Story; link type: Blocks

1. Find the Atlassian tools with `search`.
2. Create the epics, then each story one call at a time, in draft order, with the epic as `parent`. Sequential calls keep the Jira keys in draft order. The description is the story sentence, acceptance criteria and notes in markdown.
3. For every `Depends on` between stories, create a Jira issue link of the "Blocks" type, from the blocking story to the blocked one. A dependency on a team or system stays in the notes.
4. Reply with a table of key, title and epic, plus the links created.
