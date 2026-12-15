# macOS and work extras

## macOS defaults

Read each with `defaults read <domain> <key>`, show what would change, ask, then write.

| Domain | Key | Value | Effect |
|---|---|---|---|
| `NSGlobalDomain` | `KeyRepeat` | `-int 2` | Held keys repeat faster |
| `NSGlobalDomain` | `InitialKeyRepeat` | `-int 15` | Repeat starts sooner |
| `NSGlobalDomain` | `ApplePressAndHoldEnabled` | `-bool false` | Held letters repeat instead of offering accents |
| `com.apple.finder` | `AppleShowAllFiles` | `-bool true` | Finder shows dotfiles |

Then `killall Finder`. Key settings apply after the next log out. On a managed work laptop a setting may be locked: report it and move on.

## Work laptop only

Skip on a personal laptop. Ask which of these apply, and take every URL from the user.

- **Proxy**: `HTTPS_PROXY`, `HTTP_PROXY`, `NO_PROXY` in `~/.zshrc`. If TLS fails behind it, the user needs the company CA; check the uv and git docs for how to use the system certificates.
- **Private package index**: add to `~/.config/uv/uv.toml`:

  ```toml
  [[index]]
  url = "<index url>"
  default = true
  ```

- **Cloud CLIs**: `brew install awscli`, `brew install --cask gcloud-cli`, `brew install --cask azure-cli`. The user signs in (`aws configure sso`, `gcloud auth login`, `az login`).

Credentials stay with the user and the CLI's own store, never in a repo or `assets/`.

Done when each chosen item is verified (for the index: `uv pip install --dry-run <any package>` resolves; for a cloud CLI: it reports a signed-in account).
