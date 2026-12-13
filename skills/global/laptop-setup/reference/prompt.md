# Prompt (Starship)

Target: `~/.config/starship.toml`. The saved pick is `assets/starship.toml`, when that file exists.

## Choose

With a saved pick, show how the current config differs and ask: keep current, apply saved, or choose again.

To choose, show `assets/picker.html`. The user picks a preset or shape, terminal theme, segments and colors.

- **In chat**, when you have a tool that renders HTML inline (`show_widget` in the Claude desktop app): pass the file's whole content, unchanged. Their button press arrives as a message holding the config. Write it to `~/.config/starship.toml` exactly as sent.
- **Otherwise**, run `open assets/picker.html`. They press **Copy config** and say so. Then `pbpaste > /tmp/starship.toml`, and move it into place once its first line starts with `# ghostty-theme:`. If it does not, the clipboard holds something else: ask them to copy again.

Mention once, if they enable it: Google Cloud shows on every prompt while a gcloud config is active.

The picker's presets are approximations. For an exact stock preset (`starship preset --list` shows all), use `starship preset <name> -o ~/.config/starship.toml`.

After a new pick, offer to save it as `assets/starship.toml`.

## Ghostty

Target: `~/.config/ghostty/config.ghostty`, from `assets/ghostty.ghostty`, with `theme` set to the name on the `# ghostty-theme:` line. A file at `~/Library/Application Support/com.mitchellh.ghostty/config.ghostty` overrides it: if one exists, show it and ask to merge.

## Verify

- `starship print-config >/dev/null` prints no warnings.
- `/Applications/Ghostty.app/Contents/MacOS/ghostty +validate-config` passes.
- Ask the user to open a new Ghostty window and confirm that icons render and the prompt looks as picked.
