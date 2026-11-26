---
name: jira-ticket
description: "Create, update or rescope a Jira ticket on the FE board in house style: duplicate search, a draft the user approves, then a checked write. Use when the user asks to log, create, file or open a ticket, story or bug, to update, improve, rewrite or rescope a ticket's text, or to set a ticket's fields or estimate."
argument-hint: "<what to log, or which ticket to change>"
---
Ticket: $ARGUMENTS

Two agents do the Jira work:

- `mv-skills:jira-ticket-brief` reads Jira, Confluence and Sentry, searches for duplicates and drafts the text. It is read-only.
- `mv-skills:jira-ticket-apply` writes payloads that the user approved, checks them, reads them back and posts the estimation card comment.

The agents hold the house rules, the field ids and the layout. Do not repeat them in a prompt. A plugin hook blocks any create, edit or link that breaks the rules that need no judgment, also from the main thread. When it blocks, fix the payload and send it again. If the user wants the exception, they make the change by hand in Jira.

## Create a ticket

1. Give `jira-ticket-brief` the facts: the user's words, what you found in the code, the Sentry issue ids, and whether it is a Story or a Bug. Ask for a draft and a duplicate search. Give facts, not wording.
2. Show the user the draft, the field values and any duplicate. In the same message, ask for what is still open:
   - Story: the estimation card. Read the `CATEGORIES` array in `apps/estimation-cards/estimation-cards.html` in the bifrost repository and propose two or three cards with their points.
   - Bug: Discovery and Has Viking impact. Give the brief's proposal and its reason.
   - The component, if the brief did not find one clear choice.
3. Make the user's text changes to the draft yourself.
4. Send `jira-ticket-apply` the line `approved: new-1` and the final payload in full: project, issue type, summary, description, `additional_fields` with ids, and the card name for a Story. Add a link only when the user asked for it. For a Story, when the session does not run in the bifrost repository, also give the full path to the estimation cards file.
5. Report the key and the URL in one line.

## Change a ticket

- One edit on one issue: make it yourself. Read the issue with `getJiraIssue`, then send the full new text with `editJiraIssue` and `contentFormat: markdown`.
- Two or more edits, or an edit together with a create or a link: send them to `jira-ticket-apply` in one call.
- New text for a rescope or a rewrite: ask `jira-ticket-brief` for it. Give the current description and the new facts.
- When a Bug's root cause becomes known, remove the evidence bullets from Technical notes in the same edit.

## Rules for each call to jira-ticket-apply

- Send the final text in full. Never ask the agent to move, merge, fix or write text. If it skips a key, fix the payload yourself and send it again.
- Act only on what the user approved in this conversation. "Log it", "create it" and "update the ticket" approve the draft you showed.
- Do not ask for the full old or new description back. The agent returns the first 60 characters.
- Never transition an issue. Never add a comment. The agent adds the estimation card comment itself.
