# claude-skills

Personal skills for [Claude Code](https://claude.com/claude-code).

## Skills

### agent-standup

Surveys every live Claude Code session on the machine and reports what needs
you, most urgent first. It reads session transcripts as a pure observer (never
messages the sessions), verifies each blocker it finds (PR state, awaited Slack
replies), then prints a three-tier report: needs you / waiting / stale.

Install by copying into your skills directory:

```sh
cp -R skills/agent-standup ~/.claude/skills/agent-standup
```

Then ask Claude Code for a standup: "what did I leave running?", "what's
waiting on me?".

Requires `jq`, and `gh` for PR verification. Slack verification uses whatever
Slack tooling the session has; without it, blocked items are reported as
unverified rather than dropped.
