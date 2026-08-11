# Casefile schema

Pass a JSON object to `render_casefile.py`. Required fields are `schema_version`, `title`, `kind`, `disposition`, `summary`, `user_impact`, `evidence`, `scope`, `risks`, `verification`, and `handoff`. Set `schema_version` to `2`.

```json
{
  "schema_version": 2,
  "title": "Reject malformed cache-control directives",
  "kind": "bug",
  "disposition": "ready-to-fix",
  "summary": "Malformed directives are accepted and produce inconsistent cache behavior.",
  "user_impact": "Clients can receive stale responses after a configuration typo.",
  "issue": "https://github.com/acme/widget/issues/42",
  "evidence": [
    {"state": "observed", "detail": "Focused parser test fails on main.", "source": "pytest tests/test_cache.py -k malformed"},
    {"state": "inferred", "detail": "The parser accepts an empty directive.", "basis": "Failure occurs before cache storage is reached."},
    {"state": "unverified", "detail": "Legacy client compatibility is unknown.", "next_action": "Run the compatibility suite before merge."}
  ],
  "scope": {
    "included": ["Directive parser validation", "Regression test"],
    "excluded": ["Cache eviction redesign"]
  },
  "risks": [
    {"level": "medium", "detail": "Stricter validation can reject previously tolerated input.", "mitigation": "Document the change and test valid legacy forms."}
  ],
  "verification": [
    {"command": "pytest tests/test_cache.py -k malformed", "status": "passed", "exit_code": 0, "commit_sha": "a1b2c3d", "environment": "Python 3.11 on Ubuntu 24.04", "run_at": "2026-08-11T09:30:00Z", "detail": "Focused regression test."},
    {"command": "pytest", "status": "not-run", "exit_code": null, "detail": "Run before merge."}
  ],
  "handoff": ["Review public compatibility impact.", "Add a release note if maintainers classify this as user-visible."]
}
```

Allowed `kind` values: `bug`, `regression`, `feature`, `dependency`, `security`, `documentation`, `ci`, `release`, `maintenance`.

Allowed `disposition` values: `ready-to-fix`, `needs-reproduction`, `needs-design`, `needs-maintainer`, `duplicate-or-support`.

Allowed evidence states are `observed`, `inferred`, and `unverified`.

- `observed` requires `source`: the command, log, report, or artifact that produced the fact.
- `inferred` requires `basis`: why the inference is reasonable. It is not a confirmed root cause.
- `unverified` requires `next_action`: the concrete work required to establish or reject the statement.

Allowed verification status values: `passed`, `failed`, `not-run`, `blocked`, `not-applicable`.

- `passed` requires `exit_code: 0` plus `commit_sha`, `environment`, and a UTC `run_at` timestamp.
- `failed` requires a non-zero `exit_code` plus the same execution metadata.
- `not-run`, `blocked`, and `not-applicable` require `exit_code: null` and must not claim execution metadata.

Use only recorded facts. Do not rewrite an `inferred` or `unverified` statement as an observation during PR review or maintainer handoff. The renderer escapes Markdown-sensitive strings and rejects invalid states, status values, and execution claims.
