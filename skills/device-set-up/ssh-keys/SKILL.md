---
name: ssh-keys
description: Set up or rotate an SSH key for GitHub or a GitLab host, with a Q&A.
disable-model-invocation: true
---

# SSH keys

Create or rotate one SSH key per git host. Works for github.com and any GitLab host.

## Steps

1. Ask in one batch with the `question` tool:
   - **Host**: `github.com`, `sgts.gitlab-dedicated.com`, `gitlab.com`, or typed. Multi-select; run steps 2-6 per host.
   - **Action**: `new` (Recommended) or `rotate`.
   - **Upload**: via CLI (`gh ssh-key add` / `glab ssh-key add`, if installed and logged in) or by hand (print the public key and open the host's SSH keys settings page).
2. List `~/.ssh/` and `grep -n -A6 "Host <host>" ~/.ssh/config`. Report any existing key for the host. For `new`, stop and ask if one exists; for `rotate`, treat it as the old key.
3. Generate `~/.ssh/id_ed25519_<host>` with `ssh-keygen -t ed25519 -C "<user.email>-<host>-<YYYY-MM>" -f <path>`. The passphrase prompt needs a terminal: give the user the exact command to run with the `!` prefix, then wait for them to say it is done. Setup continues once `<path>` and `<path>.pub` exist.
4. Add this block to `~/.ssh/config` (replace the host's old block on rotate):
   ```
   Host <host>
     HostName <host>
     User git
     IdentityFile ~/.ssh/id_ed25519_<host>
     IdentitiesOnly yes
     AddKeysToAgent yes
     UseKeychain yes
   ```
   Then `ssh-add --apple-use-keychain <path>` (another terminal step for the passphrase; give the `!` command).
5. Upload the public key with the title `<hostname of this machine>-<YYYY-MM>`, by the chosen route.
6. Run `ssh -T git@<host>`. The step is done when the host greets the user by name. On failure, run `ssh -vT git@<host>` and diagnose before going on.
7. Rotate only, after step 6 passes: ask before each deletion, then remove the old public key from the host (`gh ssh-key delete` / `glab ssh-key delete`, or by hand), run `ssh-add -d` on the old key, and delete the old key files. Finish by re-running `ssh -T git@<host>`.

## Notes

- Keys are ed25519, one per host, so a leak or rotation touches one host.
- Never read or print the private key; only the `.pub` file leaves the machine.
- Rotation order is new key first, old key last, so access never lapses.
