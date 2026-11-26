# mv-skills

Claude Code skills for Mobile Vikings processes: Jira, Confluence and the FE
board. The repo is a plugin. It is private. The marketplace that lists it is
`fredericlenaerts/claude-marketplace`.

The general coding skills are in `fredericlenaerts/coding-skills`. A skill here
can call a skill there: `start-ticket` uses `coding-skills:grill` and
`coding-skills:tdd`. Install both.

## Install

```
/plugin marketplace add fredericlenaerts/claude-marketplace
/plugin install mv-skills@fredericlenaerts
```

## Skills

| Skill | Use |
|---|---|
| `start-ticket` | Start an FE ticket: read its FEAT, PP and Confluence requirements, map the criteria onto the code, grill the open decisions, write a spec, then build it with `coding-skills:tdd`. |
| `jira-ticket` | Create or update a ticket on the Mobile Vikings FE board in house style, with a duplicate search and a checked write. |

Each skill starts its own subagents from `agents/`. A plugin agent is named
`mv-skills:<name>`.

## Hooks

The `jira-ticket` guards run as plugin hooks in `hooks/hooks.json`. Plugin
hooks are active in every session, so they also check a Jira create, edit or
link that the main thread makes without the skill.
