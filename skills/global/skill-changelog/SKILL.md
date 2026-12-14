---
name: skill-changelog
description: Changelog that carries personal skill edits between machines. Use after creating, editing, renaming or removing one of the user's personal skills or global AGENTS.md/CLAUDE.md, or when the user wants to apply a changelog to their personal toolkit.
---

# Skill changelog

The work machine cannot reach GitHub, so the user carries one file from it to the personal toolkit by hand. **Record** writes that file; **apply** replays it.

To apply a changelog, follow [APPLY.md](APPLY.md). To record, continue here.

## Record

The changelog is `~/.skill-changes/changelog.md`, appended to and never rewritten.

In scope: the user's personal skills and global `AGENTS.md` / `CLAUDE.md`. A project's own steering files belong to that project and stay out.

Add one entry for each atomic change made in this session and not yet recorded:

~~~~~markdown
## <local time, YYYY-MM-DDTHH:MM:SS> | <skill or file> | <one-line summary>

Source: retro | sync-shared | manual
Why: <the problem the change solves>
File: <path relative to the skill folder>

Before:
~~~~
<exact old text; "(new)" for an addition>
~~~~

After:
~~~~
<exact new text; "(removed)" for a deletion>
~~~~
~~~~~

The reader has only this file, so each entry stands alone: a new file goes in whole, and a rename names both the old and new name. Give entries that depend on each other a shared `Group: <name>` line.

The toolkit is public and this file leaves the work machine. Write every entry, including **Why**, in generic form: placeholders for employer, client, product, people, hosts, internal URLs and secrets. A change that only makes sense with those details stays out.

Done when every in-scope change from this session is an entry or was left out with a reason. Tell the user what was recorded, generalised and left out.
