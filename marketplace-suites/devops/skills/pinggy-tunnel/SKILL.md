---
name: "pinggy-tunnel"
description: "Expose a specifically authorized non-sensitive local service through a time-limited Pinggy SSH tunnel, with verified relay identity, limited audience and deliberate teardown. Use only when a public third-party relay is appropriate."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\"]"
  triggers: "[\"User asks to expose a local port, share a dev server, or get a public URL\",\"User needs to receive webhook callbacks during local development\",\"User wants to tunnel a local service without installing cloudflared or ngrok\",\"User asks for a quick public URL for testing or demonstration\"]"
  inputs: "[{\"name\":\"tunnel_scope\",\"description\":\"Approved loopback service/port, audience and exposure duration\",\"required\":true}]"
  outputs: "[{\"name\":\"tunnel_receipt\",\"description\":\"Verified permitted URL and owned-session teardown state\"}]"
  tags: "[\"ssh\",\"tunnel\",\"temporary-exposure\"]"
  related-skills: "[\"deployment-procedures\",\"watchers\"]"
---

# Pinggy Tunnel

## Description

Use an SSH reverse tunnel for a deliberately approved temporary demo of a non-sensitive service or webhook. Traffic traverses a third-party relay. Prefer an existing private access method when the audience is private; never tunnel admin interfaces, databases, credentials, private data, or a broad filesystem root.

## Prerequisites

- Existing SSH client and independently verified Pinggy endpoint/host key from official documentation or trusted administrator.
- Exact local origin, port, authorized audience, whether relay/access fees apply, duration and teardown. Verify the upstream service is listening on loopback and serves only intended content.

## Steps

1. Inspect the local service identity and safe response. Use a dedicated synthetic directory if demonstrating a test web server: do not expose current working directory, home, or production state.
2. Obtain explicit authorization for the third-party relay, public destination and duration. Check current [Pinggy documentation](https://pinggy.io/docs/) for exact authentication, host key, rate limits and access mode. Do not guess current free-tier limits.
3. Use normal SSH host-key verification with independently verified key; never disable verification or write credentials into process arguments. Example for deliberately non-sensitive loopback port 8000, after approval:
   ```sh
   ssh -p 443 -o StrictHostKeyChecking=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -R0:127.0.0.1:8000 free@a.pinggy.io
   ```
   Run in an owned foreground session; read its actual public URL. For a limited audience, use an approved access-controlled method and verify unauthorized callers are denied before sharing. Do not automatically enable wildcard CORS or use basic-auth passwords on command lines.
4. Test the exact generated URL with a harmless known response, ensuring only intended content is available. Do not publish or send URL to anyone else without approval.
5. End the owned session at the agreed deadline or request. If background execution was explicitly authorized, track exact process and cleanup; do not use broad process-kill patterns, restart loops, or alter existing tunnels.

## Pitfalls

- Public tunnel URLs are not secrets or access control. Anyone holding the URL may access an ungated origin.
- A lost connection or challenge is not permission to disable host verification or protections.
- 502 or wrong content is an origin/forwarding problem; recheck loopback process and port without exposing more services.
- Pricing, TTL and limits can change; check primary source rather than hardcoding.

## Verification

- Local synthetic origin returns exact harmless fixture; confirm no other file or route is exposed.
- If authorized to open a tunnel, test approved audience and denial of unauthenticated/disallowed requests as appropriate. Exact public URL, duration and session ownership recorded.
- After teardown, confirm owned session ended and URL no longer serves the origin. Do not claim a real tunnel was created on fixture-only tests.

## Cross-References

[Pinggy documentation](https://pinggy.io/docs/), [OpenSSH manual](https://man.openbsd.org/ssh), `deployment-procedures`, `watchers`.
