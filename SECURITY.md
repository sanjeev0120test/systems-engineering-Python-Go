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

Pull requests merge only after checks succeed. Auto-merge waits for `ci` and `gitleaks` (and any other reported checks) to finish and pass. A failing check holds the merge.

Dependabot security fixes merge only after checks succeed. Non-security major updates stay open. Draft and fork pull requests are not auto-merged.
