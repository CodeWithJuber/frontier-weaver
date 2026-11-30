# Security policy

## Supported versions

Security fixes are applied to the latest release and `main`. Older releases are not guaranteed to receive backports.

## Report a vulnerability

Use a [private GitHub security advisory](https://github.com/CodeWithJuber/frontier-weaver/security/advisories/new). Include the affected version, reproduction steps, impact, and a minimal proof of concept. Do not include credentials, private research data, or exploit details in a public issue.

## Scope and trust boundaries

The project generates instruction files and archives; it does not sandbox an AI agent. Relevant security issues include path traversal, symlink escapes, unsafe overwrites, archive corruption, workflow privilege escalation, secret exposure, and release-asset substitution. Unexpected behavior in a third-party agent should also be reported to that client’s maintainers.

The builder requires no network access or third-party Python packages. GitHub Actions receives read-only repository access for CI; only the release workflow receives contents-write permission. No personal access tokens or long-lived publishing secrets are required.

Review generated files before installation. Do not grant blanket script approval, place secrets in prompts or plugin manifests, or execute research code without checking its source and environment. Verify release assets against `SHA256SUMS.txt`.
