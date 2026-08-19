#!/usr/bin/env python3
"""Digest a Claude Code transcript JSONL into where-the-session-left-off JSON.

Transcripts run 150KB-13MB; this streams the file so nothing large ever
enters an agent's context. Emits: first/last real user messages, final
assistant text, timestamps, git branch, message counts.
"""
import json
import sys

SKIP_PREFIXES = (
    "<local-command",
    "<command-name>",
    "<command-message>",
    "Caveat:",
    "<system-reminder",
    "[Request interrupted",
    "<task-notification",
    "[SYSTEM NOTIFICATION",
    "<cross-session-message",
)


def text_of(msg):
    c = msg.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return " ".join(
            b.get("text", "")
            for b in c
            if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def is_real_user(entry):
    if entry.get("isMeta"):
        return False
    t = text_of(entry.get("message", {})).strip()
    return bool(t) and not t.startswith(SKIP_PREFIXES)


def main(path):
    first_ts = last_ts = branch = version = None
    users = []
    last_assistant = ""
    last_assistant_ts = None
    n = 0
    with open(path, errors="replace") as fh:
        for line in fh:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            n += 1
            ts = e.get("timestamp")
            if ts:
                first_ts = first_ts or ts
                last_ts = ts
            if e.get("gitBranch"):
                branch = e["gitBranch"]
            if e.get("version"):
                version = e["version"]
            if e.get("isSidechain"):
                continue  # subagent sidechain turns are not the main conversation
            t = e.get("type")
            if t == "user" and is_real_user(e):
                users.append({"ts": ts, "text": text_of(e["message"]).strip()[:600]})
            elif t == "assistant":
                txt = text_of(e.get("message", {})).strip()
                if txt:
                    last_assistant = txt
                    last_assistant_ts = ts
    print(
        json.dumps(
            {
                "path": path,
                "lines": n,
                "first_ts": first_ts,
                "last_ts": last_ts,
                "git_branch": branch,
                "cc_version": version,
                "n_user_messages": len(users),
                "first_user": users[:2],
                "last_user": users[-3:],
                "last_assistant_ts": last_assistant_ts,
                "last_assistant": last_assistant[:2000],
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main(sys.argv[1])
