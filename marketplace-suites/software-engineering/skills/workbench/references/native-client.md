# Native Client And Workspace Identity

Use the exact authorized, authoritative workspace. The macOS SwiftUI/AppKit client is a viewer and owner API client, not a second database or an agent execution host. Check the current product's [native README](https://github.com/Broville/workbench/blob/main/mac/README.md) and [managed Site identity boundary](https://github.com/Broville/workbench/blob/main/docs/native-managed-site-auth.md) before connecting.

## Choose The Supported Connection

| Authoritative service | Supported route |
| --- | --- |
| Existing owner-private managed ChatGPT Site (`.chatgpt.site`, or independently identified custom managed domain) | Browser Access Only: open the exact existing HTTPS origin in the system browser, complete the supported owner sign-in there. The native client does **not** become Connected; native owner identity for this managed Site is unsupported. The Site MCP is scoped agent reporting/reads, not a general native owner API. |
| Existing standalone loopback service | Connect to its exact loopback origin (default `http://127.0.0.1:8765`); identify its existing private state and SQLite companion before starting anything. Use HTTP only on loopback. Never create an empty workspace to impersonate an existing one. |
| Independently operated HTTPS Cloudflare Access service | Connect to the exact configured HTTPS origin with the actual owner identity and authorized Access policy. Use the native **Sign in with Cloudflare** button only with the supported installed official cloudflared executable; the user completes the system-browser flow. For supported services only, an authorized correctly scoped token may be entered in the native SecureField; not a managed Site credential. |

The managed Site UI disables manual token and Cloudflare sign-in controls for known managed Site origins. A custom hostname alone cannot identify the hosting contract; verify actual hosting before choosing a route. A Sites service bearer clears dispatch only, does not supply the visitor's owner identity. Never extract browser cookies, reuse platform identity headers, paste service credentials into a client, put tokens in URLs/logs/source, relax ACL, expose loopback or copy data to a shadow workspace. A true native managed Site connection requires a supported platform-native owner identity contract or explicitly authorized and verified bridge not provisioned by this skill.

## Install Or Update The Native App

Use [Trusted Native Release And Update](native-update.md) for the owner-initiated in-app updater only when the actual existing trusted distribution prerequisites are met. Ordinary ad-hoc source build is a separate explicit authorized path; it cannot enable the secure updater merely by changing a plist.

1. Confirm authorized macOS 14+ host, Xcode command-line tools, exact approved canonical main SHA/tree, existing known-good app path and configured authoritative service. Do not upgrade on an unrelated PM candidate or unsupported release. The new app should retain the existing user preferences and same server records. No implicit OS update, credential or service installation.
2. In an isolated approved source checkout (not a mutable existing bundle), run the documented build and actual local checks:

   ```sh
   git rev-parse HEAD
   zsh mac/build.sh
   codesign --verify --strict --verbose=2 mac/build/Workbench.app
   mac/build/Workbench.app/Contents/MacOS/Workbench --self-test
   mac/build/Workbench.app/Contents/MacOS/Workbench --access-test
   ```

   Require the expected source and successful exits. The current local build is ad-hoc signed; this does not establish a trusted signed updater or distribution provenance. Record exact source, bundle version/build and binary digest; the version number alone can be unchanged. Use an authorized disposable service for `--hidden-smoke` and `--live-test` (see native README), never owner data.
3. After explicit authorized install/update, quit the actual running native app, preserve the prior verified bundle in an owner-approved backup location, place the verified built bundle at the exact intended app path (do not remove or reset user data), verify installed binary/signature matches, and launch that bundle. Retain the known-good rollback. If replacement/launch fails, preserve or restore the previous bundle without changing the workspace storage. Do not claim a built bundle is installed or launch a new service merely to make Connected green.

## Verify Connection, Session And PM

- On a managed Site, open Connection with the real origin; verify Browser Access Only, exact browser link and no native requests or token controls. Cancel retains previous configuration. An unsupported programmatic attempt clears stale native records/token and remains disconnected. Confirm the system browser displays the existing owner-backed workspace, never claim native connection.
- On a supported independent service, verify the exact origin, owner-authorized principal, expected current server revision and known stable project/provider IDs via authorized readback; a green indicator or matching display name alone is insufficient. Perform any write probe only in a disposable authorized fixture. Agent report credentials cannot read owner state or approve changes. Keep owner/API permissions and release scope separate.
- The native client stores only the base URL in preferences, keeps token in session memory, sends it only to the configured origin and refuses HTTP redirects. Cloudflared uses a private temporary cache with cleanup on normal completion/cancel/timeout; a crash may leave a restricted cache. Login attempt expires after three minutes, not necessarily the Access token lifetime. Follow actual server expiry/revocation and official owner sign-in; do not infer token validity or preserve it in logs. Disconnected data is stale read-only, writes disabled; reconnect through the supported flow. Cancel or quit ends helper/session; browser sign-in and server-side revocation remain their own mechanisms.
- Include exact approved candidate/PR, supported and rejected routes, fixtures, actual checks and limitations in the private PM Showcase. Browser fallback is a truthful limitation, not delivered native identity. Skills validation is Linux-only package/documentation fixtures, not actual macOS/remote login proof.
