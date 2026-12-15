# VS Code

## Extensions

Compare `code --list-extensions` with `assets/extensions.txt` and install what is missing with `code --install-extension <id>`. Without `code` on `PATH`, use `"/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"`.

List any installed formatter or linter that competes with Ruff (Black, isort, Flake8, Pylint) and offer to uninstall it.

## Settings

Target: `~/Library/Application Support/Code/User/settings.json`, merged key by key from `assets/settings.json`. The file may contain comments; keep them.

## ty and Pylance

ty is the Python language server: its extension turns Pylance's off. If a project needs something ty lacks (such as extract-refactoring), switch that project only, in its `.vscode/settings.json`:

```json
{
  "python.languageServer": "Pylance",
  "ty.disableLanguageServices": true,
  "python.analysis.typeCheckingMode": "off",
  "python.analysis.ignore": ["*"]
}
```

ty still reports type errors; Pylance supplies the editor features. The last two keys silence Pylance's own diagnostics and are untested.

## Verify

Every id in `assets/extensions.txt` is listed, and every key in `assets/settings.json` is present with its value. Then ask the user to open a `.py` file and a notebook: the ruler shows at the line length, saving formats, and the chat side bar stays closed (in a folder opened before, Cmd+Option+B closes it once).
