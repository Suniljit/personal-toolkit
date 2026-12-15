# Python

uv comes from the Brewfile. Projects use uv with a `.venv`.

Install Python one minor version behind the latest stable release: if 3.15 is the latest, install 3.14. `uv python list --all-versions` shows the releases; put the chosen version in place of `<version>`.

```bash
uv python install <version>
uv tool install --python <version> ruff
uv tool install --python <version> ty
uv tool upgrade --all
```

Copy `assets/ruff.toml` to `~/.config/ruff/ruff.toml`. Its line length matches the VS Code ruler in `assets/settings.json`; change both together.

Per project, pin the tools so editor and CI agree: `uv add --dev ruff ty`, plus stub packages such as `pandas-stubs` (ty does not bundle them). A project that relies on mypy plugins also needs mypy.

## Verify

`uv --version`, `ruff --version` and `ty --version` succeed, and `ruff check --show-settings .` in a new directory holding one empty `.py` file names `~/.config/ruff/ruff.toml`.
