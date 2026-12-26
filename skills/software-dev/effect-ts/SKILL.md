---
name: effect-ts
description: Design, integrate, or debug Effect-TS workflows for typed failure, asynchronous resource lifetimes, bounded retries, dependency injection, and observability in TypeScript games, tools, or services. Use when an existing project uses Effect or the user specifically evaluates it; not a particle, animation, graphics, or game engine.
license: MIT
compatibility: "Open Agent Skills format. Requires a compatible TypeScript toolchain and the project's chosen Effect major version. Effect 4 upstream documents TypeScript 5.9+ with strict mode and Node 22.19+ for Node targets. Browser targets require suitable bundling and platform services."
metadata:
  author: Broville
  version: "1.0.0"
  platforms: '["linux","macos","windows"]'
  triggers: '["User asks to use Effect-TS for TypeScript game tooling, client services, or backend workflows","Project already uses Effect and needs typed errors, scoped cleanup, cancellation, retries, or service layers"]'
  inputs: '[{"name":"project_context","description":"Runtime, package manifest/lockfile, Effect version, side-effect boundary and failure model","required":true}]'
  outputs: '[{"name":"workflow","description":"Minimal compatible Effect integration with executable success/failure/lifecycle checks"}]'
  tags: '["typescript","game-development","effect","resource-management","concurrency"]'
  related-skills: '["api-and-interface-design","systematic-debugging","test-driven-development","performance-optimization"]'
  source: "Original Broville skill informed by the Effect-TS/effect MIT project and version-matched official documentation; runnable probe verified against effect@4.2.2 and TypeScript 5.9.3."
  source-url: "https://github.com/Effect-TS/effect"
  display-name: "Effect-TS"
---
# Effect-TS Application Workflows

## Description

Effect models asynchronous and fallible application work as `Effect<A, E, R>`: a success type, expected error type, and required service context. It can structure scene asset loading, persistence, matchmaking client requests, offline processing and development tooling around explicit failures and bounded lifetimes. It does **not** produce GPU particles, explosions, spells, visual effects, character rigs or meshes. Use the target engine's rendering and VFX facilities for those tasks. Do not migrate a functioning JS or game engine merely because a library was suggested.

## Prerequisites

- Inspect the project's manifest and locked versions, TypeScript configuration, runtime (Node/browser/worker), existing error model and tests. Use the existing package manager and installed Effect APIs; v3 and v4 docs differ in service tags, context, and integrations.
- Keep pure simulation, deterministic combat and the render/update loop separate from asynchronous I/O. Only introduce an Effect dependency if that change is within the user's scope; installing this skill itself does not install Effect.

## Steps

1. Locate the actual effect boundary and choose the compatible documentation before editing.

   ```bash
   node --version
   npm ls effect typescript --depth=0
   ```

   Expected: the target toolchain and installed major are identified (or the package manager reports missing dependencies). For non-npm projects, inspect the equivalent lockfile. Select the matching v3/v4 docs, do not substitute a different major to make an example compile. Classify expected failures (invalid data, unavailable resource, transient network error), interruption and unexpected defects separately.

2. Wrap the smallest external operation lazily. Use `Effect.try` for throwing synchronous parsing and `Effect.tryPromise` for promises that can reject; accept the provided `AbortSignal` when the underlying API supports it. Keep valid domain-state changes explicit after the result is known. For example, a scene asset manifest should be validated into known data before it is consumed; it does not trigger network fetches or directly change the scene while being parsed. Preserve stable error categories and avoid exposing credentials or payloads in UI diagnostics.

3. Compose operations using `Effect.gen` / `yield*` (or `pipe`) rather than starting an untracked `runPromise` inside every helper. Run only at a real boundary such as a scene loader, request handler, or CLI command. Provide required services before executing. Use the installed major's `Context`, `Layer`, runtime and `Scope` documentation to establish lifecycle; do not create a new runtime on every frame. Pair `Effect.acquireRelease` with `Effect.scoped` or an explicitly managed application scope so subscriptions, sockets, temporary handles and in-flight work are released when the scene/session closes. Test both success and failure cleanup.

4. Limit concurrency to resource budget; only retry classified transient **idempotent** operations, with finite attempts, backoff and timeout. In particular, do not retry a save, purchase or one-time reward write unless the server already supports idempotency and the same key is reused. Keep render loop and input processing responsive while async operations progress; never block a frame with `runSync` on potentially asynchronous work. Model cancellation and cleanup when leaving a scene rather than silently ignoring stale completions.

5. Test an original isolated fixture against the project's actual locked version. The bundled [smoke test](scripts/smoke.ts) is compatible with verified `effect@4.2.2`, `typescript@5.9.3`, Node 24; use it as a model, not as a production dependency change. Copy it into an isolated test directory with those exact packages if the user authorizes a new dependency sandbox, or adapt it to the existing test runner. The probe performs no remote requests or filesystem mutations and checks validation, failure, release, finite retry and interruption of underlying I/O. In the approved directory where Effect and TypeScript are installed, run:

   ```bash
   npm exec --no -- tsc --strict --noEmit --target ES2022 --module NodeNext --moduleResolution NodeNext --skipLibCheck smoke.ts
   node smoke.ts
   ```

   Expected: type checking exits 0 and prints `PASS manifest, expected failure, scoped cleanup, bounded retry, cancellation`. Node's direct TypeScript execution requires a compatible Node release; otherwise compile using the project's TypeScript compiler/test runner. Verify missing package errors rather than silently fetching a tool.

6. Integrate only the validated boundary into the selected project. Run its normal locked install/build/test workflow when authorized; exercise a real scene load, cancellation, failure feedback and subsequent retry. Measure frame-time distribution and actual allocation/worker cost before making performance claims.

## Pitfalls

- Effect-TS is not Effekseer or a particle-rendering SDK. Visual effects belong to the chosen engine.
- Creating an Effect describes work; it does not run it. Conversely, `runPromise` inside a pure helper or frame loop hides lifecycle and failures.
- `Effect.tryPromise` catches rejection; cancellation of underlying I/O still requires an abort-aware implementation. Do not leak pending tasks across scene lifetimes.
- Never copy a v3 `Context.Tag` or v4-specific service API into the opposite major without verifying compatibility. Browser bundles must omit Node-only dependencies.
- A retry schedule is not a transaction. Retrying side effects can double-charge or double-save; permanent validation errors should not retry.
- Test beyond a happy-path Promise: expected failure, resource release after failure, cancellation, finite timeout and stale result handling. A type-checked example does not prove real hardware or server performance.

## Verification

- `npm ls effect typescript --depth=0` or lockfile inspection matches the intended major and runtime; no unrelated dependency or lockfile changes.
- The bundled probe prints its PASS line; project tests additionally assert the same invariants for real asset/API adapters, including cancellation and no duplicate mutation on retry.
- An actual scene/session transition closes owned resources and prevents late state changes. Production integration and target-device profiling are separate from the offline probe.
- `git diff --check` exits zero; report which native runtime checks ran and which remain pending.

## Cross-References

- [Effect project](https://github.com/Effect-TS/effect) — MIT upstream library; independently inspect release and license before reuse.
- [v4 Effect type](https://effect.website/docs/v4/getting-started/the-effect-type), [running effects](https://effect.website/docs/v4/getting-started/running-effects), [scope](https://effect.website/docs/v4/resource-management/scope), [retrying](https://effect.website/docs/v4/error-management/retrying), [runtime](https://effect.website/docs/v4/runtime).
- [v3 running effects](https://effect.website/docs/v3/getting-started/running-effects), [v3 scope](https://effect.website/docs/v3/resource-management/scope) for v3 projects.
- Related Broville skills: `api-and-interface-design`, `systematic-debugging`, `test-driven-development`, `performance-optimization`.
