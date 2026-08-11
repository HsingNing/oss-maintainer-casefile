#!/usr/bin/env python3
"""Create a read-only Markdown inventory of an OSS repository."""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path

SKIP = {".git", ".hg", ".svn", "node_modules", "vendor", ".venv", "venv", "dist", "build", "coverage", "__pycache__"}
PATTERNS = {
    "Maintainer instructions": ("AGENTS.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "GOVERNANCE.md"),
    "Security and support": ("SECURITY.md", "SUPPORT.md", ".well-known/security.txt"),
    "Release signals": ("CHANGELOG.md", "RELEASE.md", ".releaserc", "release-please-config.json"),
    "Project manifests": ("package.json", "pyproject.toml", "Cargo.toml", "go.mod", "pom.xml", "build.gradle", "Gemfile"),
    "Test and quality config": ("pytest.ini", "tox.ini", ".pre-commit-config.yaml", "ruff.toml", "eslint.config.js", "jest.config.js"),
}


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(root), *args], text=True, capture_output=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else "unavailable"


def find_named(root: Path, names: tuple[str, ...]) -> list[str]:
    found: list[str] = []
    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        base = Path(current)
        for name in names:
            candidate = base / name
            if candidate.is_file():
                found.append(str(candidate.relative_to(root)))
    return sorted(set(found))


def markdown_list(items: list[str]) -> str:
    return "\n".join(f"- `{item}`" for item in items) if items else "- _None detected_"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root (default: current directory)")
    parser.add_argument("--output", help="Write report to this path instead of stdout")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")

    lines = ["# Maintainer Snapshot", "", f"- **Repository root:** `{root}`", f"- **Git branch:** `{git(root, 'branch', '--show-current')}`", f"- **HEAD:** `{git(root, 'rev-parse', '--short', 'HEAD')}`", "", "## Working tree", "", "```text", git(root, "status", "--short"), "```", "", "## Repository signals", ""]
    for heading, names in PATTERNS.items():
        lines.extend([f"### {heading}", "", markdown_list(find_named(root, names)), ""])
    workflow_dir = root / ".github" / "workflows"
    workflow_files = sorted(str(p.relative_to(root)) for p in workflow_dir.glob("*.y*ml")) if workflow_dir.is_dir() else []
    lines.extend(["### CI workflows", "", markdown_list(workflow_files), "", "## Recent commits", "", "```text", git(root, "log", "--oneline", "-5"), "```", "", "## Use this snapshot", "", "Read the detected instructions before changing code. Copy only relevant facts into a maintenance casefile; this inventory does not prove test success or ownership.", ""])
    report = "\n".join(lines)
    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
