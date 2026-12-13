---
name: laptop-setup
description: Set up or check a Mac for Python data science work, stage by stage.
disable-model-invocation: true
metadata:
  opencode/autoinvoke: "false"
---

# Laptop setup

Bring a Mac (Apple Silicon) to the state described by `assets/`. The same run serves a new laptop and an already set-up one: every stage **checks, shows the difference, applies, verifies**.

- Check first. A stage that already matches is reported as done and left alone.
- Before writing over an existing config, show the diff, ask, and copy the old file to `<file>.bak-<YYYYMMDD-HHMMSS>`. Settings the user has beyond `assets/` stay; ask about ones that conflict.
- Commands that need a password or a browser sign-in are the user's to run: print the command and wait.
- Ask before installing anything or changing a system setting; one approval per stage is enough.
- When the user changes a pick (a package, a setting, a prompt), offer to save it back into `assets/` so the next laptop gets it.

## Stages

Run in order. Finish each stage's check before starting the next.

### 0. Preflight

Ask: **work or personal** laptop, and **full run or check only**. Check only means report every stage's difference and change nothing.

Check `xcode-select -p`. If missing, the user runs `xcode-select --install`. Done when it prints a path.

### 1. Homebrew and packages

If `/opt/homebrew/bin/brew` is missing, give the user the install command from <https://brew.sh> to run. Then ensure `~/.zprofile` contains `eval "$(/opt/homebrew/bin/brew shellenv)"`.

Run `brew bundle check --verbose --file assets/Brewfile`, show what is missing, then `brew bundle --file assets/Brewfile`. An app already in `/Applications` but installed by hand makes its cask fail: skip it with `HOMEBREW_BUNDLE_CASK_SKIP="ghostty visual-studio-code"`, naming only those present.

Done when `brew bundle check` passes, or each remaining item is a skipped app that exists.

### 2. Shell

Follow [reference/shell.md](reference/shell.md).

### 3. Prompt

Follow [reference/prompt.md](reference/prompt.md).

### 4. GitHub access

`gh auth status`. If signed out, the user runs `gh auth login` (GitHub.com, SSH, and let it create and upload a key). Done when `gh auth status` succeeds. Global git preferences belong to the `git-setup` skill, which the user runs separately.

Configure delta as the diff pager:

```bash
git config --global core.pager delta
git config --global interactive.diffFilter 'delta --color-only'
git config --global delta.navigate true
```

### 5. Python

Follow [reference/python.md](reference/python.md).

### 6. VS Code

Follow [reference/vscode.md](reference/vscode.md).

### 7. macOS and work extras

Follow [reference/system.md](reference/system.md).

### 8. Final check

Re-run every stage's check. Report a table of stage, pass / fail / skipped, and what is left for the user. Done when every stage has a result.
