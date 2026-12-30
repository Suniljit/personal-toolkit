---
name: setup-playwright
description: Set up Playwright end-to-end tests, the CI job, and the agent's browser tooling for a web app.
disable-model-invocation: true
metadata:
  opencode/autoinvoke: "false"
---

# Setup Playwright

Two tools with separate jobs. **Playwright Test** runs the specs and prints text. **Playwright CLI** lets an agent drive a browser and look at it, which the `ui-checker` agent does on a cheap model.

This covers JS/TS web apps. For a UI in another language, ask the user before going on.

## Steps

### 1. Find the web app

Find each directory with a browser UI, its start command, its local URL and its package manager. Commands below use npm; translate to the repo's manager.

Done when you have `directory → start command, URL` for every UI. Run steps 2-4 in each.

### 2. Install Playwright Test

If `playwright.config.*` already exists, skip to step 3. Otherwise `npm init playwright@latest`, which prompts and has no documented flags to skip the prompts. If you can't answer them, ask the user to run it with: TypeScript, tests folder `e2e`, no GitHub Actions workflow, install browsers.

### 3. Configure quiet output

Merge into `playwright.config.ts`, keeping existing settings:

```ts
testDir: './e2e',
retries: process.env.CI ? 2 : 0,
forbidOnly: !!process.env.CI,
reporter: [[process.env.CI ? 'dot' : 'line'], ['html', { open: 'never' }]],
use: { baseURL: '<url>', trace: 'on-first-retry', screenshot: 'only-on-failure' },
webServer: {
  command: '<start command>',
  url: '<url>',
  reuseExistingServer: !process.env.CI,
},
```

`open: 'never'` matters: the default opens a report server after a failure.

- Add `"test:e2e": "playwright test"` to `package.json`.
- Add `test-results/`, `playwright-report/`, `blob-report/` and `.playwright-cli/` to `.gitignore`.
- Exclude `e2e/**` from the unit test runner (Vitest and Jest also match `*.spec.ts`).
- Keep `test:e2e` out of pre-commit and pre-push hooks. It is too slow; CI enforces it.

### 4. Write a smoke test

Replace the generated example specs with one in `e2e/` that loads the app and asserts something a user sees, using role or label locators.

Done when `npm run test:e2e` passes and the unit test command still passes.

### 5. Install Playwright CLI

```bash
npm install -g @playwright/cli@latest
playwright-cli install-browser
playwright-cli install --skills=claude
```

Run the last one at the repo root. It writes into `.claude/skills`, which Claude Code and OpenCode both read. The install is per machine; the skill files are committed.

### 6. Add the CI job

In `.github/workflows/ci.yml` (create it with `on: pull_request` if missing), add one job per UI:

```yaml
<dir>-e2e:
  runs-on: ubuntu-latest
  defaults:
    run:
      working-directory: <dir>
  steps:
    - uses: actions/checkout@v6
    - uses: actions/setup-node@v6
      with:
        node-version: lts/*
    - run: npm ci
    - run: npx playwright install --with-deps
    - run: npm run test:e2e
    - uses: actions/upload-artifact@v5
      if: ${{ !cancelled() }}
      with:
        name: <dir>-playwright-report
        path: <dir>/playwright-report/
        retention-days: 30
```

Services the app needs in CI (database, API, env vars) go in this job; ask the user for any you can't find in the repo. If branch protection requires checks, tell the user this job is not yet one of them.

### 7. Tell future agents

Add to the repo's `AGENTS.md`, filling in the values. If the repo has a `CLAUDE.md` that doesn't import `AGENTS.md`, add `@AGENTS.md` to it.

```markdown
## End-to-end tests

- Add or update a spec in `<dir>/e2e/` when a user flow changes.
- While iterating, run one spec: `npm run test:e2e -- e2e/<name>.spec.ts`. Run them all before finishing.
- To check the UI visually, start the app, then give the `ui-checker` agent the URL and the whole checklist in one call. For a single quick look, do it yourself.
```

Confirm a `ui-checker` agent is installed (`~/.claude/agents/`, `.claude/agents/`, or OpenCode's `agents/` folders). If it isn't, tell the user.

### 8. Commit

Stage the config, specs, `package.json`, lockfile, `.gitignore`, workflow, `AGENTS.md` and `.claude/skills` files. Commit with message: `Add Playwright end-to-end tests`.
