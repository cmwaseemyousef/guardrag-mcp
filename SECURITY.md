# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.x     | :white_check_mark: |

## Reporting a Vulnerability

If you discover a security vulnerability in **GuardRAG MCP** (such as a prompt injection bypass, PII leakage, or API exposure), please **do not** open a public issue.

Instead, please report it responsibly by emailing the maintainer or using GitHub's private vulnerability reporting feature (Security tab → Report a vulnerability).

Please include:
1. A clear description of the vulnerability.
2. Steps or payload to reproduce the issue.
3. Expected vs. actual behavior.

## Known Limitations
- Current input guardrails use deterministic regex/heuristic patterns and may not catch heavily obfuscated or indirect prompt injections.
- For production deployments, combine GuardRAG MCP with an ML-based classifier, API rate limiting, and authenticated endpoints.
