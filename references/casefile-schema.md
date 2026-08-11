# Casefile schema

Pass a JSON object to `render_casefile.py`. Required fields are `title`, `kind`, `disposition`, `summary`, `user_impact`, `evidence`, `scope`, `risks`, `verification`, and `handoff`.

```json
{
  "title": "Reject malformed cache-control directives",
  "kind": "bug",
  "disposition": "ready-to-fix",
  "summary": "Malformed directives are accepted and produce inconsistent cache behavior.",
  "user_impact": "Clients can receive stale responses after a configuration typo.",
  "issue": "https://github.com/acme/widget/issues/42",
  "evidence": [
    {"label": "Observed", "detail": "`pytest tests/test_cache.py -k malformed` fails on main."},
    {"label": "Expected", "detail": "Invalid directives must return a validation error."}
  ],
  "scope": {
    "included": ["Directive parser validation", "Regression test"],
    "excluded": ["Cache eviction redesign"]
  },
  "risks": [
    {"level": "medium", "detail": "Stricter validation can reject previously tolerated input.", "mitigation": "Document the change and test valid legacy forms."}
  ],
  "verification": [
    {"command": "pytest tests/test_cache.py -k malformed", "status": "passed", "detail": "Focused regression test."},
    {"command": "pytest", "status": "not-run", "detail": "Run before merge."}
  ],
  "handoff": ["Review public compatibility impact.", "Add a release note if maintainers classify this as user-visible."]
}
```

Allowed `kind` values: `bug`, `regression`, `feature`, `dependency`, `security`, `documentation`, `ci`, `release`, `maintenance`.

Allowed `disposition` values: `ready-to-fix`, `needs-reproduction`, `needs-design`, `needs-maintainer`, `duplicate-or-support`.

Allowed verification status values: `passed`, `failed`, `not-run`, `blocked`, `not-applicable`. A `passed` status must reflect a command run in the current worktree.

Use only strings and arrays in optional fields. Omit optional fields rather than filling them with speculation. The renderer escapes Markdown-sensitive strings and rejects invalid enum values.
