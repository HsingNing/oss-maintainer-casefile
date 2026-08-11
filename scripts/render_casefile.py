#!/usr/bin/env python3
"""Validate a maintenance-casefile JSON document and render Markdown."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

KINDS = {"bug", "regression", "feature", "dependency", "security", "documentation", "ci", "release", "maintenance"}
DISPOSITIONS = {"ready-to-fix", "needs-reproduction", "needs-design", "needs-maintainer", "duplicate-or-support"}
STATUSES = {"passed", "failed", "not-run", "blocked", "not-applicable"}
REQUIRED = {"title", "kind", "disposition", "summary", "user_impact", "evidence", "scope", "risks", "verification", "handoff"}


def fail(message: str) -> None:
    raise ValueError(message)


def text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(f"{name} must be a non-empty string")
    return value.strip()


def esc(value: str) -> str:
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")


def string_list(value: Any, name: str) -> list[str]:
    if not isinstance(value, list):
        fail(f"{name} must be an array")
    return [text(item, f"{name} item") for item in value]


def bullet(items: list[str]) -> list[str]:
    return [f"- {item}" for item in items] or ["- _None_"]


def render(data: dict[str, Any]) -> str:
    missing = REQUIRED - data.keys()
    if missing:
        fail("missing required fields: " + ", ".join(sorted(missing)))
    title = text(data["title"], "title")
    kind = text(data["kind"], "kind")
    disposition = text(data["disposition"], "disposition")
    if kind not in KINDS:
        fail(f"kind must be one of: {', '.join(sorted(KINDS))}")
    if disposition not in DISPOSITIONS:
        fail(f"disposition must be one of: {', '.join(sorted(DISPOSITIONS))}")
    evidence = data["evidence"]
    if not isinstance(evidence, list):
        fail("evidence must be an array")
    evidence_lines = []
    for index, item in enumerate(evidence, 1):
        if not isinstance(item, dict):
            fail(f"evidence item {index} must be an object")
        evidence_lines.append(f"- **{text(item.get('label'), f'evidence {index} label')}:** {text(item.get('detail'), f'evidence {index} detail')}")
    scope = data["scope"]
    if not isinstance(scope, dict):
        fail("scope must be an object")
    included = string_list(scope.get("included"), "scope.included")
    excluded = string_list(scope.get("excluded"), "scope.excluded")
    risks = data["risks"]
    if not isinstance(risks, list):
        fail("risks must be an array")
    risk_lines = []
    for index, item in enumerate(risks, 1):
        if not isinstance(item, dict):
            fail(f"risk item {index} must be an object")
        level = text(item.get("level"), f"risk {index} level").lower()
        if level not in {"low", "medium", "high", "critical"}:
            fail(f"risk {index} level must be low, medium, high, or critical")
        risk_lines.append(f"- **{level}:** {text(item.get('detail'), f'risk {index} detail')} _Mitigation:_ {text(item.get('mitigation'), f'risk {index} mitigation')}")
    verification = data["verification"]
    if not isinstance(verification, list):
        fail("verification must be an array")
    verification_lines = ["| Command | Status | Detail |", "| --- | --- | --- |"]
    for index, item in enumerate(verification, 1):
        if not isinstance(item, dict):
            fail(f"verification item {index} must be an object")
        status = text(item.get("status"), f"verification {index} status")
        if status not in STATUSES:
            fail(f"verification {index} status must be one of: {', '.join(sorted(STATUSES))}")
        verification_lines.append(f"| `{esc(text(item.get('command'), f'verification {index} command'))}` | `{status}` | {esc(text(item.get('detail'), f'verification {index} detail'))} |")
    issue = data.get("issue")
    if issue is not None:
        issue = text(issue, "issue")
    lines = [f"# Maintenance Casefile: {title}", "", f"- **Kind:** `{kind}`", f"- **Disposition:** `{disposition}`"]
    if issue:
        lines.append(f"- **Issue:** {issue}")
    lines.extend(["", "## Summary", "", text(data["summary"], "summary"), "", "## User impact", "", text(data["user_impact"], "user_impact"), "", "## Evidence", "", *evidence_lines, "", "## Scope", "", "### Included", "", *bullet(included), "", "### Explicitly excluded", "", *bullet(excluded), "", "## Risks and mitigations", "", *(risk_lines or ["- _None identified_"]), "", "## Verification", "", *verification_lines, "", "## Maintainer handoff", "", *bullet(string_list(data["handoff"], "handoff")), ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="JSON casefile path")
    parser.add_argument("--output", help="Markdown output path (default: stdout)")
    args = parser.parse_args()
    try:
        loaded = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            fail("root JSON value must be an object")
        output = render(loaded)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"casefile error: {error}", file=sys.stderr)
        return 2
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
