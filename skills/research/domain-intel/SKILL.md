---
name: "domain-intel"
description: "Inspect public domain registration, DNS, certificate transparency and TLS metadata with documented public sources and authorized bounded connections. Use for domain administration and availability research; do not perform intrusive reconnaissance or bypass network restrictions."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\"]"
  triggers: "[\"User asks about subdomains of a domain\",\"User wants to check SSL certificate details, expiry, or SANs\",\"User asks who registered a domain or when it expires\",\"User wants DNS records (A, AAAA, MX, NS, TXT, CNAME) for a domain\",\"User asks if a domain name is available for registration\"]"
  inputs: "[{\"name\":\"domain_scope\",\"description\":\"Exact authorized domain and requested public registration/DNS/TLS checks\",\"required\":true}]"
  outputs: "[{\"name\":\"domain_evidence\",\"description\":\"Timestamped records from primary sources with limitations\"}]"
  tags: "[\"dns\",\"rdap\",\"tls\"]"
  related-skills: "[\"osint-investigation\",\"security-best-practices\"]"
---

# Domain Intelligence

## Description

Gather domain-focused evidence for DNS, registration, certificate metadata, and public certificate-transparency entries. Use official registries, RDAP, resolver tools and user-authorized network checks. No bundled domain scanner is provided.

## Prerequisites

- Exact domain or explicit set of domains and approved purpose. Normalize IDNs safely; reject shell syntax or URL paths as domain inputs.
- Use an available authorized DNS/registry connector, `dig`/equivalent resolver and `openssl` for approved TLS checks. No unapproved scanning or network changes.

## Steps

1. Resolve apex and relevant DNS records, verifying queried name/server and timestamp:
   ```sh
   dig +noall +answer example.com A
   dig +noall +answer example.com MX
   dig +noall +answer example.com NS
   ```
   Substitute the authorized domain. Capture DNS failure vs empty answer distinctly.
2. Query the authoritative RDAP service using the IANA bootstrap registry and its documented endpoint. Record domain registration status, expiry if present, registrar and redaction. Avoid collecting or reproducing irrelevant personal registrant details.
3. Certificate transparency entries are public certificate claims, not proof of active hosts or ownership; use public source evidence and deduplicate names. Do not enumerate unrelated hosts or probe the list by default.
4. For a specifically authorized TLS check, connect only to the intended host and port using SNI, preserve certificate verification, and record validity dates/issuer/SAN. Do not disable TLS or change VPN/network restrictions to obtain results.
5. Domain availability requires an authoritative registry or registrar quote; missing DNS or certificate does not prove availability. Do not initiate purchases.

## Pitfalls

- NXDOMAIN, DNSSEC failure, timeout and empty answer are different states.
- RDAP redaction is not evidence that no owner exists.
- Certificate transparency can contain wildcard, expired or unresolvable names.
- Never infer security posture from absence of public records.

## Verification

- Confirm exact normalized domain, timestamp and source in every result.
- Check a controlled DNS fixture with known A/MX/NS records; parse response and preserve explicit failures.
- For real TLS, verify certificate belongs to selected hostname and distinguish public record results from active connections.

## Cross-References

[IANA RDAP bootstrap](https://www.iana.org/assignments/rdap-dns/rdap-dns.xhtml), [ICANN Lookup](https://lookup.icann.org/), [OpenSSL s_client](https://docs.openssl.org/master/man1/openssl-s_client/); `osint-investigation`.
