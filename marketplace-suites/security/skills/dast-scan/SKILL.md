---
name: "dast-scan"
description: "Run Dynamic Application Security Testing on a running app to find runtime issues like XSS, SQLi, and bad headers."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\",\"macos\"]"
  triggers: "[\"User asks to scan a running application for security vulnerabilities\",\"User mentions DAST, dynamic scanning, OWASP ZAP, or Nuclei\",\"CI pipeline needs dynamic security testing\",\"User wants to test authentication, session management, or input validation of a live endpoint\"]"
  inputs: "[{\"name\":\"target_url\",\"description\":\"URL of the running application (must be staging or test)\",\"required\":true},{\"name\":\"scan_type\",\"description\":\"baseline, full, or api\",\"required\":false},{\"name\":\"auth_config\",\"description\":\"Path to authentication config (form, bearer, cookie) for authenticated scans\",\"required\":false},{\"name\":\"output_format\",\"description\":\"Report format (sarif, json, markdown)\",\"required\":false}]"
  outputs: "[{\"name\":\"scan_results\",\"description\":\"SARIF/JSON/Markdown report of dynamic findings\"},{\"name\":\"report_file\",\"description\":\"Path to the written report\"}]"
  tags: "[\"security\",\"dast\",\"dynamic-analysis\",\"owasp-zap\",\"nuclei\",\"devops\"]"
  related-skills: "[\"sast-scan\",\"api-security-best-practices\",\"vulnerability-triage\",\"ci-security-pipeline\"]"
---

# dast-scan

## Description

Run Dynamic Application Security Testing (DAST) against a running application to find runtime vulnerabilities such as cross-site scripting, SQL injection, and missing security headers. The skill refuses to scan production URLs without an explicit override, throttles requests, and normalizes output to SARIF 2.1.0.

## Prerequisites

- A running target application reachable at `target_url`.
- `zap-baseline.py` / `zap-full-scan.py` or `nuclei` installed, or available as a Docker image.
- For authenticated scans, a valid `auth_config` file and a sample authenticated request path.

## Steps

1. First verify ownership or explicit authorization for the exact target, environments, scan methods, access windows, rate and data mutation constraints. Prefer a local disposable/staging fixture; no live target request until scope is confirmed. Validate that the authorized target is reachable:
   ```bash
   curl -fsS -o /dev/null -w "%{http_code}\n" <target_url>
   ```
2. Without a separately approved and reviewed plan for a live environment, stop. No fictional CLI flag conveys permission or enforces target scope; test the actual scanner scope configuration and deny out-of-scope redirects.
3. Choose the scanner by `scan_type`:
   - `baseline` → `zap-baseline.py -t <target_url> -r report.html -J report.json`
   - Full/active scan only on an explicitly approved disposable target, selecting actual version-documented scanner options and blocked side-effect endpoints.
   - API scan only with reviewed, bounded templates and exact allowlist; never execute unreviewed templates or run an unrestricted vulnerabilities directory.
4. For authenticated scans, generate the auth context from `auth_config` (ZAP context file or Nuclei `auth.yaml`) and verify that a sample authenticated request returns HTTP 200 before proceeding.
5. Configure and verify the actual scanner request limit and scope, start with a conservative approved rate. An environment variable has no effect unless the reviewed wrapper/scanner implements it; stop if limits cannot be enforced.
6. Parse and deduplicate results; collapse repeated alerts on the same URL+parameter pair.
7. Normalize to the common SARIF 2.1.0 shape. DAST findings rarely have CVEs; set `properties.cvss_v4` to `null` when unavailable.
8. Write a Markdown report with: finding, URL, evidence, severity, and remediation.

## Pitfalls

- DAST requires a running instance. Do not invoke on unbuildable or un-deployed code.
- Active scans can mutate data in non-test environments. Refuse to scan URLs that resolve to a known production host without explicit confirmation.
- Authenticated scans need careful credential handling. Credentials in `auth_config` MUST be sourced from environment variables or a vault reference, never embedded in plaintext.
- DAST catches runtime issues but misses code-level patterns that SAST catches. Always run both.
- Throttle defaults are a safety mechanism; raising them without need can overwhelm the target.

## Verification

1. SARIF output is valid JSON:
   ```bash
   python -c "import json; json.load(open('dast.sarif')); print('SARIF ok')"
   ```
2. Use a controlled fixture to verify the actual configured target allowlist blocks out-of-scope requests and the caller stops before unauthorized live scanning.
3. Request rate stays at or below 10 rps by default (verifiable from target access logs).
4. For authenticated scans, a sample request to a protected endpoint returns HTTP 200 before the scan proceeds; without auth, the scan produces only unauthenticated findings.

## Cross-References

- Complements `sast-scan` to cover runtime attack surface.
- Works with `api-security-best-practices` for API-specific checks.
- Results feed into `vulnerability-triage` and `ci-security-pipeline` (staging gate).
