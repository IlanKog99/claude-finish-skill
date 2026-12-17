"""PreCompact hook for the /finish skill.

Reads the hook input from stdin, finds the last ```finish-notes block that
/finish wrote in this session's transcript, and prints it. Claude Code uses
a PreCompact hook's stdout as instructions for the compaction summary.

Notes count only if nothing came after them: a compaction or a new user
message makes them stale, and then this prints nothing (a normal /compact).

Registered a second time as a SessionStart hook (matcher "compact"): if the
notes were used for this session's compaction, it shows a confirmation and
asks the agent to confirm it in its next reply.
"""
import json
import os
import sys
import time

FENCE = "```finish-notes"


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content
                         if isinstance(b, dict) and b.get("type") == "text")
    return ""


def is_real_user_message(entry):
    if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isCompactSummary"):
        return False
    content = entry.get("message", {}).get("content")
    if isinstance(content, list) and any(
            isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
        return False
    text = text_of(content)
    if not text.strip() or "<command-name>/compact" in text or "<local-command" in text:
        return False
    return True


def last_notes(lines):
    notes = None
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("subtype") == "compact_boundary" or is_real_user_message(entry):
            notes = None
        elif entry.get("type") == "assistant":
            text = text_of(entry.get("message", {}).get("content"))
            start = text.rfind(FENCE)
            if start != -1:
                body = text[start + len(FENCE):]
                end = body.find("```")
                notes = (body[:end] if end != -1 else body).strip() or None
    return notes


def log(msg):
    """One line per run, newest last, so a run can be confirmed afterwards."""
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "precompact.log")
        lines = open(path, encoding="utf-8").read().splitlines()[-19:] if os.path.exists(path) else []
        lines.append(time.strftime("%Y-%m-%d %H:%M:%S ") + msg)
        open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    except Exception:
        pass


def flag_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes-used.json")


def after_compact(data):
    try:
        with open(flag_path(), encoding="utf-8") as f:
            used = json.load(f)
        os.remove(flag_path())
    except Exception:
        return
    if used.get("session_id") != data.get("session_id"):
        return
    log("after compact: confirmation shown")
    msg = "Compacted with /finish notes."
    sys.stdout.buffer.write(json.dumps({
        "systemMessage": msg,
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "This session was just compacted using the /finish notes. "
                                 "Start your next reply with the line: \u2713 " + msg,
        },
    }).encode("utf-8"))


def main():
    try:
        data = json.load(sys.stdin)
        if data.get("hook_event_name") == "SessionStart":
            return after_compact(data)
        with open(data["transcript_path"], encoding="utf-8") as f:
            notes = last_notes(f)
    except Exception as e:
        log("error: %r" % e)
        return  # never block or break /compact
    log("trigger=%s notes=%s" % (data.get("trigger"), "found" if notes else "none"))
    if not notes:
        return
    out = ("Start the summary with the line: (summary guided by /finish notes)\n"
           "Summarize this session following these notes from /finish:\n" + notes)
    extra = (data.get("custom_instructions") or "").strip()
    if extra:
        out += "\nThe user also asked: " + extra
    try:
        with open(flag_path(), "w", encoding="utf-8") as f:
            json.dump({"session_id": data.get("session_id")}, f)
    except Exception:
        pass
    sys.stdout.buffer.write(out.encode("utf-8"))


if __name__ == "__main__":
    main()
