# OSS Maintainer Casefile

> Turn every open-source maintenance task into evidence a reviewer can trust.

`oss-maintainer-casefile` is a Codex Skill for maintainers handling bug reports, regressions, dependency upgrades, CI failures, and release work. It replaces hand-wavy status updates with a review-ready casefile: reproduction evidence, tight scope, compatibility risks, actual verification results, and a clear maintainer handoff.

## Why it exists

Maintainers repeatedly answer the same questions:

- Can someone reproduce this, or is it still only a report?
- What public behavior, compatibility, and release surface could change?
- Which commands actually passed, and which still need to run?
- Is this ready for a fix, a design decision, or maintainer escalation?

This Skill gives Codex an explicit, evidence-first workflow for those decisions. It is designed for public repositories where accuracy, auditability, and respectful reviewer time matter.

## What you get

- A **read-only repository snapshot** that discovers contribution rules, CI, tests, release signals, and local Git context.
- A compact **triage standard** with five clear dispositions instead of ambiguous “looks good” comments.
- A portable **JSON-to-Markdown casefile renderer** that validates status values and keeps PR evidence consistent.
- An **evidence-state contract**: every claim is `observed`, `inferred`, or `unverified`, so handoffs cannot quietly turn assumptions into facts.
- Guardrails against a common maintenance failure: a completed check needs its exit code, commit SHA, environment, and UTC timestamp before it can be described as verified.

## Install

Copy or clone this repository into a directory Codex scans for Skills, then invoke it explicitly:

```text
Use $oss-maintainer-casefile to triage this issue and prepare a review-ready casefile.
```

The Skill itself lives at the repository root. See [SKILL.md](SKILL.md) for the workflow and [references/casefile-schema.md](references/casefile-schema.md) for the portable input contract.

## Quick start

From the project you maintain, create a snapshot before editing:

```sh
python3 /path/to/oss-maintainer-casefile/scripts/maintainer_snapshot.py \
  --root . --output maintainer-snapshot.md
```

Then save your facts in `casefile.json` and render the review artifact:

```sh
python3 /path/to/oss-maintainer-casefile/scripts/render_casefile.py \
  --input casefile.json --output MAINTENANCE_CASEFILE.md
```

The renderer accepts only explicit kinds, dispositions, risk levels, evidence states, and verification states. A completed check must include a matching exit code and execution metadata; an invalid or unsupported claim fails rather than silently producing a misleading report.

## Example result

```md
# Maintenance Casefile: Reject malformed cache-control directives

- **Kind:** `bug`
- **Disposition:** `ready-to-fix`

## Evidence

- **Observed:** Focused regression test fails on main.
- **Expected:** Invalid directives return a validation error.
```

## Contributing

Issues and pull requests are welcome. Prefer a small, testable change. For a behavior change, include a casefile or enough reproduction and verification evidence for a maintainer to make the same decision independently.

## Safety and privacy

Do not place API keys, private issue links, customer data, or private stack traces in a casefile. Generated reports are only as trustworthy as their recorded evidence—`passed` must mean the command actually exited successfully in the relevant worktree.

## License

[MIT](LICENSE)
