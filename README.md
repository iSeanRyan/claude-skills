# claude-skills

Personal skills for [Claude Code](https://claude.com/claude-code). Each skill
lives in its own folder with a runbook README, the `SKILL.md` Claude reads,
and any scripts and evals it needs.

| Skill | What it does |
|---|---|
| [agent-standup](agent-standup/) | Surveys your live Claude Code sessions and reports what needs you, most urgent first |

To install one, copy its folder into your skills directory:

```sh
cp -R <skill-name> ~/.claude/skills/<skill-name>
```
