#!/usr/bin/env bash
# Symlink this repo's skills and Claude agents into a .claude folder you pick.
set -euo pipefail
shopt -s nullglob

repo="$(cd "$(dirname "$0")" && pwd -P)"

# Open a shell so you can cd to the folder; where it exits is the folder used.
rc="$(mktemp "${TMPDIR:-/tmp}/link.XXXXXX")"
picked="$(mktemp "${TMPDIR:-/tmp}/link.XXXXXX")"
trap 'rm -f "$rc" "$picked"' EXIT
cat >"$rc" <<'EOF'
PS1='pick folder: \w $ '
trap 'pwd >"$PICKED"' EXIT
EOF

echo "cd to your .claude folder, home folder or project root, then type 'exit'."
PICKED="$picked" BASH_SILENCE_DEPRECATION_WARNING=1 bash --rcfile "$rc" -i || true

dest="$(cat "$picked")"
[[ -n "$dest" ]] || { echo "No folder picked." >&2; exit 1; }
[[ "$(basename "$dest")" == .claude ]] || dest="${dest%/}/.claude"

read -r -p "Link into $dest? [y/N] " answer
[[ "$answer" == [yY] ]] || { echo "Cancelled."; exit 0; }

# Link $1 into folder $2, leaving anything that isn't already our link alone.
link() {
  local src="$1" target="$2/$(basename "$1")"
  if [[ -e "$target" || -L "$target" ]] &&
    ! [[ -L "$target" && "$(readlink "$target")" == "$repo"/* ]]; then
    echo "skipped (already exists): $target"
    return
  fi
  ln -sfn "$src" "$target"
  echo "linked: $target"
}

mkdir -p "$dest/skills" "$dest/agents"
# Skills are grouped by category here, but Claude Code expects them one level deep.
for skill in "$repo"/skills/*/*/; do link "${skill%/}" "$dest/skills"; done
for agent in "$repo"/agents_claude/*.md; do link "$agent" "$dest/agents"; done
