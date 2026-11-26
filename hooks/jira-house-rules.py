#!/usr/bin/env python3
"""PreToolUse hook: block Jira creates, edits and links that break the house rules.

Only rules that need no judgment live here. The estimation card, the commit
SHA check and the read-back stay in the jira-ticket-apply agent.
Exit 2 blocks the call and shows the reasons to Claude.
"""
import json
import re
import sys

PLACEHOLDERS = ("_Please provide the impact_", "_Please provide the root cause_")


def text_problems(name, text):
    out = []
    if re.search(r"\bFEAT-\d+", text):
        out.append(f"{name}: contains a FEAT key")
    for phrase in ("app team", "web team", "owned by"):
        if re.search(rf"\b{phrase}\b", text, re.IGNORECASE):
            out.append(f'{name}: says "{phrase}"')
    if re.search(r"github\.com/[^\s)]+/pull/\d+", text):
        out.append(f"{name}: contains a pull request link")
    if "`**" in text:
        out.append(f"{name}: bold text ends on inline code")

    plain = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    plain = re.sub(r"`[^`\n]*`", " ", plain)
    plain = re.sub(r"\]\([^)]*\)", "]", plain)
    plain = re.sub(r"https?://\S+", " ", plain)
    for p in PLACEHOLDERS:
        plain = plain.replace(p, " ")
    tokens = []
    for line in plain.splitlines():
        line = re.sub(r"^\s*(?:[*-]|\d+\.)\s+", "", line)
        line = line.replace("**", "")
        tokens += re.findall(r"\S*[_*]\S*", line)
    if tokens:
        uniq = sorted(set(tokens))[:8]
        out.append(
            f"{name}: `_` or `*` outside backticks in {', '.join(uniq)}. "
            "Put each identifier in backticks"
        )
    return out


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    inp = data.get("tool_input") or {}
    problems = []

    if tool.endswith("createIssueLink"):
        if "comment" in inp:
            problems.append("a link carries no comment")
        texts = {}
    elif tool.endswith("createJiraIssue"):
        if "transition" in inp:
            problems.append("a create does not transition the issue")
        fields = inp.get("additional_fields") or {}
        texts = {"summary": inp.get("summary"), "description": inp.get("description")}
        project = str(inp.get("projectKey") or inp.get("projectId") or "")
        itype = str(inp.get("issueTypeName") or inp.get("issueTypeId") or "")
        is_bug = itype.lower() in ("bug", "1")
        if project in ("FE", "12508"):
            if itype.lower() not in ("story", "bug", "10001", "1"):
                problems.append(f"issue type {itype!r}: FE takes only Story or Bug")
            if not fields.get("components"):
                problems.append("no components")
            if is_bug:
                if fields.get("customfield_10004") is not None:
                    problems.append("Story Points on a Bug")
                if not fields.get("customfield_13341"):
                    problems.append("Bug without Discovery (customfield_13341)")
                if not fields.get("customfield_13405"):
                    problems.append(
                        "Bug without Has Viking impact (customfield_13405). "
                        "Jira defaults it to Yes. Yes only when the end user is affected"
                    )
                desc = inp.get("description") or ""
                if isinstance(desc, str):
                    pos = {h: desc.find(f"### {h}") for h in ("Impact", "Root cause", "Technical notes")}
                    if pos["Impact"] < 0 or pos["Root cause"] < 0:
                        problems.append("Bug description without ### Impact and ### Root cause")
                    elif pos["Technical notes"] >= 0 and pos["Technical notes"] < max(pos["Impact"], pos["Root cause"]):
                        problems.append("### Technical notes is not after Impact and Root cause")
            if fields.get("customfield_14191") is not None:
                problems.append("create sets Detection Gap (customfield_14191)")
    elif tool.endswith("editJiraIssue"):
        fields = inp.get("fields") or {}
        texts = {"summary": fields.get("summary"), "description": fields.get("description")}
    else:
        return 0

    for name, text in texts.items():
        if isinstance(text, str):
            problems += text_problems(name, text)

    if problems:
        print("Jira house rules blocked this call:", file=sys.stderr)
        for p in problems:
            print(f"- {p}", file=sys.stderr)
        print("Fix the payload, or ask the user to approve the exception.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
