# /finish: a Claude Code skill to wrap up a session

Type `/finish` at the end of a Claude Code session. The agent:

1. Lists what is still open: unfinished work, things waiting on someone, leftovers that need your decision.
2. Cleans up its own background jobs and scratch files. It reports anything else it finds and leaves it alone.
3. Saves to memory only what a future session would need.
4. Then does one of two things:
   - **Archive:** nothing is left open, so it unpins and archives the session.
   - **Compact:** work is still open, so it writes a short notes block, and you type `/compact`.

It asks with buttons, recommended option first, only when the choice is unclear.

## Usage

| Command | What happens |
|---|---|
| `/finish` | The agent picks archive or compact |
| `/finish archive` | Archive. If work is still open, it asks first. |
| `/finish compact` | Compact, no questions |
| `/finish <note>` | Your note (for example "the vendor replied, all done") is taken into account |

## How the compact notes reach `/compact`

The skill installs a `PreCompact` hook (`precompact.py`) for the rest of the session. When you type `/compact`, the hook finds the last `finish-notes` block the agent wrote and passes it to the summary as instructions. There is nothing long to paste.

The notes count only if your next message is `/compact`. Any other message, or a compaction in between, makes them stale, and `/compact` then behaves as usual. The hook never blocks `/compact`: on any error it prints nothing.

## Install

Copy the `finish` folder to `~/.claude/skills/finish`. New skills load mid-session; if `/finish` doesn't show up, start a new session.

## Requirements

- **Archiving** uses the session tools of the Claude desktop app (Code tab). Elsewhere, the agent tells you to archive by hand.
- **The hook** runs `python` from a bash-style shell. If your system only has `python3`, change the command in the `SKILL.md` frontmatter. The script has been tested on Windows with Git Bash.
- The skill writes memory through Claude Code's auto-memory. Without it, the memory step has nothing to write to.

## License

MIT
