#!/bin/bash
# Enumerate live Claude Code sessions from the registry, one JSON object per line.
# The registry is never garbage-collected, so entries are filtered by pid liveness.
# The session running the standup is excluded via CLAUDE_CODE_SESSION_ID.
set -uo pipefail

SELF_SESSION="${CLAUDE_CODE_SESSION_ID:-}"

for f in "$HOME"/.claude/sessions/*.json; do
  pid=$(jq -r '.pid // empty' "$f" 2>/dev/null)
  [ -n "$pid" ] || continue
  kill -0 "$pid" 2>/dev/null || continue
  sid=$(jq -r '.sessionId' "$f")
  [ "$sid" = "$SELF_SESSION" ] && continue
  cwd=$(jq -r '.cwd' "$f")
  # Transcript dir slug: every non-alphanumeric character becomes '-'
  slug=$(printf '%s' "$cwd" | sed 's/[^A-Za-z0-9]/-/g')
  t="$HOME/.claude/projects/$slug/$sid.jsonl"
  if [ -f "$t" ]; then
    bytes=$(stat -f%z "$t")
    mtime=$(stat -f%Sm -t '%Y-%m-%dT%H:%M:%S' "$t")
  else
    bytes=0 mtime="" t=""
  fi
  jq -c --arg transcript "$t" --argjson bytes "${bytes:-0}" --arg mtime "$mtime" \
    '{name, pid, kind, cwd, sessionId, version,
      transcript: $transcript, transcript_bytes: $bytes, transcript_mtime: $mtime}' "$f"
done
