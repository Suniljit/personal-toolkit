# Python

uv comes from the Brewfile. Projects use uv with a `.venv`.

```bash
uv python install
uv tool install ruff
uv tool install ty
uv tool upgrade --all
```

Copy `assets/ruff.toml` to `~/.config/ruff/ruff.toml`. Its line length matches the VS Code ruler in `assets/settings.json`; change both together.

Per project, pin the tools so editor and CI agree: `uv add --dev ruff ty`, plus stub packages such as `pandas-stubs` (ty does not bundle them). A project that relies on mypy plugins also needs mypy.

## Verify

`uv --version`, `ruff --version` and `ty --version` succeed, and `ruff check --show-settings .` in a new directory holding one empty `.py` file names `~/.config/ruff/ruff.toml`.
