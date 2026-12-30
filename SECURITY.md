# Security

## Supported versions

Security fixes are applied to the current `main` branch. This repository is a local practice lab; only the latest `main` tip is supported.

| Version | Supported |
| ------- | --------- |
| `main`  | Yes       |

## Reporting a vulnerability

Do not open a public issue for secrets, credential leaks, or exploitable defects. Report them privately:

https://github.com/sanjeev0120test/systems-engineering-Python-Go/security/advisories/new

## Merge gate

The `main` ruleset requires a pull request and green checks. Auto-merge waits for `python tests`, both Go test jobs, and `secrets scan`. The Python job runs Ruff on `python` and `scripts`, and Black on `python/common` and `scripts`. Lesson tests ignore the dynamic `load_solution` names instead of rewriting every lesson file. A failing check holds the merge. Direct pushes to `main` are blocked.

Dependabot security fixes merge only after checks succeed. Non-security major updates stay open. Draft and fork pull requests are not auto-merged.

## Response timeline and disclosure

We acknowledge a vulnerability report within 3 days and share a remediation plan within 14 days.
We follow coordinated disclosure: please keep the details private for up to 90 days, or until a fix
is released, before any public disclosure.
