---
name: git-setup
description: Interactive global git setup for a new device, with a Q&A for each preference.
disable-model-invocation: true
---

# Git setup

Configure global git on a new device. Ask, then apply with `git config --global`.

## Steps

1. Read current values: `git config --global --list --show-origin`. Skip any question whose value is already set to the preferred answer, and show the current value as the default otherwise.
2. Ask every question below with the `question` tool, in one batch. Put the recommended option first. Free-text questions (name, email) take the typed answer.
3. Apply each answer with `git config --global`. Run `git config --global --get <key>` for each key and report the value read back. Setup is done when every answered question has a read-back matching its answer.

## Questions

**Identity** (free text; default from current config)
- `user.name`
- `user.email`

**Pull behaviour** (`pull.rebase`)
- `true` (Recommended): every `git pull` rebases
- `false`: merge
- `only-ff`: `pull.ff only`, fail unless fast-forward

**Default branch** (`init.defaultBranch`): `main` (Recommended), `master`

**Push** (`push.autoSetupRemote`): `true` (Recommended) so the first `git push` creates the upstream; `false`

**Fetch** (`fetch.prune`): `true` (Recommended) drops deleted remote branches on every fetch; `false`

**Conflict style** (`merge.conflictstyle`): `zdiff3` (Recommended, shows the base); `diff3`; `merge`

**Rerere** (`rerere.enabled`): `true` (Recommended) remembers conflict resolutions; `false`

**Autostash** (`rebase.autoStash`): `true` (Recommended) stashes a dirty tree around a rebase; `false`

**Branch sort** (`branch.sort`): `-committerdate` (Recommended); default

**Editor** (`core.editor`): `vim`, `nano`, `code --wait`, or typed

**Global ignore** (`core.excludesfile`): `~/.gitignore_global` seeded with `.DS_Store` (Recommended); skip

**Signing** (`commit.gpgsign`, `gpg.format`): skip (Recommended); SSH signing, which also asks for the public key path as `user.signingkey`

**Credential helper** (`credential.helper`): `osxkeychain` (Recommended on macOS); skip

## Agent rule: git without an editor

Every `core.editor` choice blocks an agent forever. After the questions, install this rule in the user-level agent files `~/.config/opencode/AGENTS.md` and `~/.claude/CLAUDE.md`, creating the file and its directory if missing. Append the block when the file lacks the heading `## Git without an editor`; leave a file that has it untouched. Report each file as installed or already present.

```md
## Git without an editor

The configured git `core.editor` blocks forever for an agent. Run git non-interactively: `GIT_EDITOR=true git rebase --continue`, `git commit -m`, `git merge --no-edit`, and rebase without `-i`.
```

## Alias: cleanup

Offer as a question: install with `-D` (Recommended), install with `-d`, or skip. Deletes local branches whose upstream is gone, after pruning. Explain the choice: squash and rebase merges leave the branch commits outside main, so `-d` refuses them as "not fully merged" and they stay behind; `-D` removes them (the commits stay recoverable via `git reflog`). Apply with this command, using `-D` or `-d` as chosen:

```sh
git config --global alias.cleanup '!git fetch --prune && git for-each-ref --format="%(refname:short) %(upstream:track)" refs/heads | awk "\$2==\"[gone]\"{print \$1}" | xargs -r git branch -D'
```
