---
name: finish
description: Use when the user types /finish to wrap up the current session.
disable-model-invocation: true
argument-hint: "[archive|compact]"
hooks:
  PreCompact:
    - hooks:
        - type: command
          command: python "${CLAUDE_SKILL_DIR:-$HOME/.claude/skills/finish}/precompact.py"
---

# Finish

Wrap up this session so nothing useful is lost, then archive it or get it ready for `/compact`. Work through the steps in order.

"The session" below means everything before the `/finish` message. The `/finish` run itself (its questions, cleanup and checks) is never saved or summarized.

Argument given with /finish: `$ARGUMENTS`. `archive` or `compact` picks the path in step 4. Any other text is the user's note on what is done or still open; weigh it in step 1. No argument: decide alone.

## 1. List the open items

Go through the session and sort what is still open:

- **Open work:** anything not done, not verified, or waiting on a person, ticket, delivery or date.
- **Doubts:** the user's confirmation was vague, a question of yours went unanswered, or a leftover needs their decision (a backup or temp file on a host, uncommitted changes).

## 2. Clean up what is yours

- Stop background jobs and monitors this session started, unless open work needs them.
- Delete scratch files this session made, unless open work needs them.
- Leave hosts, repos and anything you did not create as they are. Report them as leftovers.

## 3. Save to memory

Follow the memory instructions already in your context. Save a fact only if a future session would act differently because of it and could not easily find it elsewhere. Saving nothing is a valid result.

- Update the existing memory on the topic before creating a new one.
- OPEN memories this session resolved: if the cause or fix could help again, mark them RESOLVED with it; otherwise delete them. Delete memories this session proved wrong.
- Open work gets one OPEN memory: current state, next step, who or what it waits on, and the paths, hosts and commands needed to continue.
- A leftover on a host or in a repo always gets saved, with its path and what must happen to it, in the memory on that topic. After archiving, memory is the only record of it.
- Passwords, tokens and keys stay out of memory.

A lesson that belongs in CLAUDE.md, a skill or a runbook becomes a one-line suggestion in the report. Do not edit those files.

## 4. Choose the path

Use the first row that matches:

| Argument | Open items | Path |
|---|---|---|
| `compact` | any | Compact, without asking |
| `archive` | No open work (doubts are reported, not asked) | Archive, without asking |
| `archive` | Open work | Ask: "Keep and compact (Recommended)" or "Archive anyway". Name the open work in the question. |
| none or a note | Open work | Compact |
| none or a note | Only doubts | Ask: Archive, or Keep and compact. Name the doubt. Recommend Keep and compact if the result itself is in doubt, Archive if only a leftover remains. |
| none or a note | None | Archive |

Ask with AskUserQuestion, the recommended option first and marked "(Recommended)". Open work keeps its OPEN memory whatever the answer. If an answer changes a memory, update it before the report.

## 5. Report

Write this as normal text. Omit Leftovers or Suggestions when there are none:

- **Status:** one sentence: finished, or what is still open and the next step.
- **Memory:** one line per file, starting with added, updated or deleted. If none: "nothing worth saving".
- **Leftovers:** things someone still has to remove or decide on, and where. The finished work itself is not a leftover.
- **Suggestions:** one line each.

## 6. End the session

**Archive path.** Archiving ends the conversation, so the report from step 5 must already be written. `/finish` is the user's agreement to archive this session, and only this one.

1. Load the tools: ToolSearch `select:mcp__ccd_session_mgmt__get_session,mcp__ccd_sidebar__set_pinned,mcp__ccd_session_mgmt__archive_session`. If they do not exist here, say the session is ready to archive by hand, and stop.
2. Call `get_session` with `session_id: "self"`. If it is pinned, call `set_pinned` with `session_id: "self"`, `pinned: false`.
3. Call `archive_session` with `session_id: "self"` as the very last action.
4. If it is refused, do not retry. Pin the session again if you unpinned it, and give the reason in one sentence.

**Compact path.** Leave the session and its pin alone. You cannot run `/compact` yourself. End the report with a notes block fenced as `finish-notes`, filled in with this session's real details, and nothing after it except the line: "Type `/compact` to compact with these notes." No triple backticks inside the block.

````
```finish-notes
Keep: <goal>; <current state>; <next step>; <open items and who they wait on>; <key paths, hosts, commands>.
Drop: <finished side topics>, and everything from /finish onward.
```
````

A hook this skill installs passes the block to `/compact` as its instructions. It is used only if the user's next message is `/compact`; after any other message it goes stale.
