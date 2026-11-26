# mv-skills

Claude Code skills for Mobile Vikings processes: Jira, Confluence and the FE
board. The repo is a plugin and a one-plugin marketplace. It is private.

The general coding skills are in `fredericlenaerts/coding-skills`. A skill here
can call a skill there, such as `coding-skills:grill`. Install both.

## Install

```
/plugin marketplace add fredericlenaerts/mv-skills
/plugin install mv-skills@fredericlenaerts-mv
```

## Skills

| Skill | Use |
|---|---|
| `jira-ticket` | Create or update a ticket on the Mobile Vikings FE board in house style, with a duplicate search and a checked write. |

Each skill starts its own subagents from `agents/`. A plugin agent is named
`mv-skills:<name>`.

## Hooks

The `jira-ticket` guards run as plugin hooks in `hooks/hooks.json`. Plugin
hooks are active in every session, so they also check a Jira create, edit or
link that the main thread makes without the skill.
