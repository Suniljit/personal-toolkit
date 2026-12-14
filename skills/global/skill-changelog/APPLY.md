# Apply a changelog

Replay a changelog from another machine onto the personal toolkit.

- Changelog: the file the user names; ask for the path if they named none.
- Toolkit: the user's skills repo on this machine. `git -C <this skill's directory> rev-parse --show-toplevel`; if that fails, ask.
- Applied list: `APPLIED.md` beside this file, one line per entry already handled: `<entry time> | <skill or file> | applied, skipped or present`.

## Steps

1. The **pending** entries are those whose time and skill are not in the applied list. With none, say so and stop.
2. Compare each pending entry with the toolkit, taking entries for the same file oldest first and `Group` entries together. Where the toolkit already has the change, record it as present.
3. Call the `writing-for-agents` skill.
4. Apply each remaining entry by meaning: fit **After** into the current file, in its wording and structure. Where the toolkit has since diverged from **Before**, or the entry still holds workplace details, show the user and ask before editing. A new skill follows the folder layout and metadata files of its siblings.
5. Add each entry to the applied list as soon as it is handled.

Done when no entry is pending. Report what was applied, skipped and already present, plus any new skill that needs linking (`bin/toolkit.sh install`). Offer to commit the edits together with the applied list.
