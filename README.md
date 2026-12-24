# personal-toolkit

## Link skills and agents

`link.sh` creates symbolic links from a `.claude` folder back to this repo, so edits here show up there.

1. Open Terminal and run:

   ```bash
   ~/repos/personal-toolkit/link.sh
   ```

2. At the `pick folder:` prompt, `cd` to where you want the links. Tab completion and `ls` work.

   | To install for | Command |
   |---|---|
   | every project | `cd ~/.claude` |
   | one project | `cd ~/path/to/project` |

3. Type `exit`.
4. Check the folder shown, then type `y`. Anything else cancels.

Skills are linked into `.claude/skills` and Claude agents into `.claude/agents`.

### Good to know

- A `skipped (already exists)` line means something with that name is already there. To replace it with a link, back up anything you changed in it, remove it, and run the script again.
- Run the script again after adding or renaming a skill. Links to the old name are not removed.
- The links point to paths on your computer, so don't commit them in a project repo.
- If you get `permission denied`, run `chmod +x ~/repos/personal-toolkit/link.sh`.
