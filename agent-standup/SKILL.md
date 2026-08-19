---
name: agent-standup
description: Use when the user asks for a standup, morning catch-up, or status review across their open Claude Code sessions — "what are my sessions doing", "what did I leave running", "what's waiting on me", "check in on my agents".
---

# Agent Standup

Survey every live Claude Code session on this machine and report what needs the user, most urgent first. Act as a pure observer: never `SendMessage` the sessions being surveyed (it permanently injects turns into their contexts) — read their transcripts instead. Sessions idle while the user is away, so a transcript's ending IS that session's current state; what changes overnight is the world outside (Slack replies, PR reviews, CI), which is why verification is a separate required phase.

## Pipeline

1. **Enumerate** — run `scripts/list-sessions.sh`. One JSON line per live session: name, kind, cwd, transcript path and size. It already filters dead pids and excludes the current session.

2. **Digest in parallel** — split the sessions into 4–5 groups balanced by transcript size; dispatch one Explore subagent per group in a single batch. Each subagent runs `scripts/digest-transcript.py <transcript>` for each of its sessions (never Read a transcript directly — files run 150KB–13MB; the digest streams to ~2KB); a session whose `transcript` field is empty has no transcript yet — report it as "just started, state unknown" without digesting and returns per session: what it was working on, state (`awaiting-you` | `awaiting-external` | `mid-task` | `wrapped-up`), and every blocker with verifiable specifics — PR number + repo, Slack channel/person + topic, Linear ID, any prod-state claim.

3. **Verify every blocker** — this turns "was waiting on X" into "X arrived overnight", which is the standup's whole point; unverified blockers are the report's most likely wrong lines. For each blocker the digests surfaced:
   - PR → `gh pr view <n> --repo <owner>/<repo> --json state,mergedAt,reviewDecision`
   - Awaited Slack reply or unsent draft → Slack search for that channel/person/topic
   - Prod-state claim that decides a 🔴 item → one targeted check
   - Check not possible (auth, missing tool) → carry the item as "unverified: was waiting on X" — never silently drop it

4. **Report** — markdown in the terminal, three tiers:
   - 🔴 **Needs you** — a blocker cleared, or a question is sitting unanswered
   - 🟡 **Waiting / in progress** — blocker not yet cleared, or mid-task
   - ⚪ **Stale / closeable** — wrapped-up, or no activity ≥ 7 days

   Per entry: session name, repo + branch, age of last activity, ≤2 sentences of context, one concrete next action. Lead the report with the single most urgent item. Close with cross-cutting observations only if sessions genuinely overlap (same workstream, same blocker).

## Field notes

| Trap | Reality |
|---|---|
| Enumerating via `ListAgents` | Under-reports badly: it only shows messaging-capable peers (CC ≥ 2.1.224). The registry `~/.claude/sessions/*.json` is the ground truth; the script reads it. |
| Registry `status` field, project-dir mtimes | Both lie — `status` goes stale, transcript mtimes get batch-touched. Trust timestamps inside the transcript (the digest reports them). |
| `gh pr view` without `--repo` | Resolves the number against whatever repo the cwd is in — produced a wrong-PR near-miss in testing. Always pass `--repo`. |
| Multi-week, multi-MB transcripts | The digest reads endings, so mid-session abandoned tasks can be missed. Accepted trade-off; flag any session spanning >2 weeks so the user knows depth is limited. |
| "Report is already actionable — skip the Slack checks" | This exact call was made in baseline testing and it hid the cleared blockers the user cares most about. Verify or mark unverified; there is no third option. |
