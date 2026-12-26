import { Effect, Exit, Schedule } from "effect"

type Manifest = { readonly assets: readonly string[] }
const parseManifest = (raw: string) => Effect.try({
  try: (): Manifest => {
    const value: unknown = JSON.parse(raw)
    if (typeof value !== "object" || value === null || !("assets" in value)) throw new Error("Invalid manifest")
    const assets = value.assets
    if (!Array.isArray(assets) || !assets.every((v): v is string => typeof v === "string")) throw new Error("Invalid assets")
    return { assets }
  },
  catch: () => new Error("Invalid manifest")
})
const loadManifest = (read: (signal: AbortSignal) => Promise<string>) =>
  Effect.gen(function* () {
    const raw = yield* Effect.tryPromise({ try: read, catch: () => new Error("Read failed") })
    return yield* parseManifest(raw)
  })

let released = 0
const withResource = (raw: string) => Effect.scoped(Effect.gen(function* () {
  yield* Effect.acquireRelease(Effect.succeed({ handle: "fixture" }), () => Effect.sync(() => { released++ }))
  return yield* loadManifest(async () => raw)
}))
const good = await Effect.runPromise(withResource('{"assets":["atlas.png","scene.glb"]}'))
if (good.assets.length !== 2) throw new Error("Unexpected manifest")
const bad = await Effect.runPromiseExit(withResource('{"assets":3}'))
if (!Exit.isFailure(bad) || released !== 2) throw new Error("Resource/failure invariant broken")
let attempts = 0
const request = Effect.suspend(() => ++attempts < 3 ? Effect.fail("transient") : Effect.succeed("ok"))
if (await Effect.runPromise(Effect.retry(request, Schedule.recurs(2))) !== "ok" || attempts !== 3) throw new Error("Retry invariant broken")
const controller = new AbortController()
let started!: () => void
const ready = new Promise<void>((resolve) => { started = resolve })
let aborted = false
const canceled = Effect.runPromiseExit(loadManifest((signal) => new Promise<string>((_resolve, reject) => {
  signal.addEventListener("abort", () => { aborted = true; reject(new Error("Aborted")) }, { once: true })
  started()
})), { signal: controller.signal })
await ready
controller.abort()
if (!Exit.isFailure(await canceled) || !aborted) throw new Error("Abort invariant broken")
console.log("PASS manifest, expected failure, scoped cleanup, bounded retry, cancellation")
