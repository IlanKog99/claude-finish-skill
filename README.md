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

A `PreCompact` hook (`precompact.py`, registered in your settings, see Install) runs on every compaction. When you type `/compact`, it finds the last `finish-notes` block the agent wrote and passes it to the summary as instructions. There is nothing long to paste.

The notes count only if your next message is `/compact`. Any other message, or a compaction in between, makes them stale, and `/compact` then behaves as usual. The hook never blocks `/compact`: on any error it prints nothing. Each run adds one line to `finish/precompact.log` (last 20 runs kept), so you can check that it ran. When the notes were used, the summary starts with "(summary guided by /finish notes)" and the agent's next reply starts with "✓ Compacted with /finish notes."

## Install

1. Copy the `finish` folder to `~/.claude/skills/finish`.
2. Add the hook to `~/.claude/settings.json`, under `"hooks"`, with the full path to the script (`~` is not expanded on Windows):

```json
"PreCompact": [
  {
    "hooks": [
      { "type": "command", "command": "python C:/Users/YOU/.claude/skills/finish/precompact.py", "timeout": 15 }
    ]
  }
],
"SessionStart": [
  {
    "matcher": "compact",
    "hooks": [
      { "type": "command", "command": "python C:/Users/YOU/.claude/skills/finish/precompact.py", "timeout": 15 }
    ]
  }
]
```

The second entry is the same script. After a compaction that used the notes, it tells the agent to start its next reply with "✓ Compacted with /finish notes.", so you can see it worked.

Use `python3` if that is your interpreter's name. New skills load mid-session; if `/finish` doesn't show up, start a new session. Hooks in a skill's own frontmatter did not run in the desktop app when tested, which is why the hook goes in settings.

## Requirements

- **Archiving** uses the session tools of the Claude desktop app (Code tab). Elsewhere, the agent tells you to archive by hand.
- **The hook** needs Python 3 on PATH. It only uses the standard library.
- The skill writes memory through Claude Code's auto-memory. Without it, the memory step has nothing to write to.

## License

MIT
