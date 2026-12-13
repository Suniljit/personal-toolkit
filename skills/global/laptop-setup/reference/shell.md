# Shell

## Oh My Zsh and plugins

Clone whatever is missing (no installer script, so an existing `~/.zshrc` is untouched):

```bash
git clone --depth 1 https://github.com/ohmyzsh/ohmyzsh ~/.oh-my-zsh
```

```bash
for p in zsh-users/zsh-completions zsh-users/zsh-autosuggestions zsh-users/zsh-syntax-highlighting Aloxaf/fzf-tab; do
  d=~/.oh-my-zsh/custom/plugins/${p#*/}
  [ -d "$d" ] || git clone --depth 1 "https://github.com/$p" "$d"
done
```

## ~/.zshrc

Target: `assets/zshrc.zsh`. With no `~/.zshrc`, copy it. With one, merge: keep the user's own exports and aliases, and keep the asset's order, which is load order.

Remove what conflicts, after showing it: a second `compinit`, `zsh-autocomplete`, Powerlevel10k (including `~/.p10k.zsh` sourcing), an Oh My Zsh theme, the `z` plugin (zoxide replaces it), and any Conda init block.

## Verify

- `zsh -i -c 'whence -w _auto_venv; alias ll; echo $plugins'` shows the function, the alias and all plugins, with no errors.
- Venv: in a temporary directory run `uv venv`, then `zsh -i -c 'cd <dir> && echo $VIRTUAL_ENV'` prints its `.venv`.
- Speed: `d=$(mktemp -d) && git clone --depth 1 https://github.com/romkatv/zsh-bench "$d" && "$d/zsh-bench"`. Report `first_prompt_lag_ms` and `command_lag_ms` against its thresholds (50 and 10). If the shell feels slow, find the cost with `zmodload zsh/zprof` at the top of `.zshrc` and `zprof` at the bottom, and offer to drop a plugin.
