# agent-standup runbook

A Claude Code skill that surveys every live Claude Code session on your
machine and reports what needs you, most urgent first.

## What it does

You leave sessions running overnight or across days. Each one idles at
whatever point you walked away from: waiting on a PR review, waiting on a
Slack reply, mid-task, or finished. This skill reads each session's
transcript, works out where it left off, checks whether its blockers have
cleared since (did the PR merge? did the person reply?), and prints a report
in three tiers:

- 🔴 needs you: a blocker cleared, or a question is sitting unanswered
- 🟡 waiting / in progress: blocker not yet cleared, or mid-task
- ⚪ stale / closeable: wrapped up, or no activity for 7+ days

Each entry gives the session name, repo and branch, age of last activity, two
sentences of context, and one concrete next action.

## Install

```sh
git clone https://github.com/iSeanRyan/claude-skills
cp -R claude-skills/agent-standup ~/.claude/skills/agent-standup
```

## Run

In any Claude Code session, ask for a standup in plain words:

- "what did I leave running?"
- "what's waiting on me?"
- "check in on my agents"

Claude picks the skill up from the description in `SKILL.md`; there is no
slash command to remember.

## How it works

Four phases, defined in [SKILL.md](SKILL.md):

1. Enumerate. `scripts/list-sessions.sh` reads the session registry at
   `~/.claude/sessions/*.json`, drops dead pids and the current session, and
   emits one JSON line per live session with its transcript path and size.
2. Digest. Transcripts run 150KB to 13MB, so they are never read directly.
   Subagents run `scripts/digest-transcript.py` on each one, which streams
   the file and emits a ~2KB summary: first and last user messages, final
   assistant text, timestamps, git branch.
3. Verify. Every blocker the digests surface gets checked against the world:
   `gh pr view --repo` for PRs, a Slack search for awaited replies. Anything
   that can't be checked is reported as "unverified: was waiting on X" rather
   than dropped.
4. Report. Markdown in the terminal, most urgent item first.

The skill is a pure observer. It never messages the sessions it surveys,
because a message would permanently inject a turn into that session's
context.

## Requirements

- `jq` (session enumeration)
- `gh`, authenticated (PR verification)
- Slack tooling in the session if you want Slack blockers verified; without
  it they are reported unverified

## Known limits

These are documented in the field notes table in `SKILL.md`:

- The digest reads transcript endings, so a task abandoned mid-session weeks
  ago can be missed. Sessions spanning more than 2 weeks are flagged so you
  know depth is limited there.
- The registry's `status` field and project-dir mtimes both go stale; the
  skill trusts timestamps inside the transcript instead.
- Sessions with no transcript yet are reported as "just started, state
  unknown".

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | The skill itself: pipeline, guardrails, field notes |
| `scripts/list-sessions.sh` | Enumerates live sessions from the registry |
| `scripts/digest-transcript.py` | Streams a transcript into a small JSON digest |
| `evals/evals.json` | Guardrail test cases to run after editing the skill |
