---
name: luanti
description: Build or extend voxel games using the Luanti (formerly Minetest) engine and server-side Lua mod API. Use for custom standalone games, node and item registration, world generation, inventories, crafting, game saves, and isolated server/client acceptance; not an existing survival game's game-specific API.
license: MIT
compatibility: Open Agent Skills format. Separately authorized Luanti server or client and a compatible game package; reference 5.18.1. Lua supplied by Luanti. Bash examples require a POSIX shell; use equivalent PowerShell operations on Windows. No engine included.
metadata:
  author: Broville
  version: "1.0.0"
  display-name: "Luanti Voxel Engine"
  platforms: '["linux","macos","windows"]'
  triggers: '["User chooses Luanti for a new voxel game or explicitly requests engine-level mod development","Implement voxel nodes, items, recipes, map generation, persistent world state, or server-side Lua gameplay in Luanti","Verify an existing Luanti game or custom standalone game through local isolated headless tests"]'
  inputs: '[{"name":"engine","description":"Authorized installed Luanti version and executable","required":true},{"name":"game","description":"New or existing selected game ID, scoped source and gameplay requirements","required":true},{"name":"test_workspace","description":"Disposable path and locally available test port, separate from player worlds","required":true}]'
  outputs: '[{"name":"game_or_mod","description":"Original game or mod source and reproducible world configuration"},{"name":"verification","description":"Registration, craft, map and persistence receipts plus any client or multiplayer limitations"}]'
  tags: '["luanti","minetest","voxel","game-engine","lua","worldgen","mods","server","persistence"]'
  related-skills: '["voxelibre","godot-voxel","fastnoise2","systematic-debugging"]'
  source: "Original Broville workflow and tiny test game informed by luanti-org/luanti release 5.18.1 (d4692a50d06084b2ad422a8c6b050693563225af; engine LGPL-2.1-or-later, distributed media separately licensed). No upstream code, assets or binaries bundled."
  source-url: "https://github.com/luanti-org/luanti/tree/5.18.1"
---

# Luanti Voxel Game Development

## Description

Luanti (formerly Minetest) is an open-source voxel engine and game-creation platform, not a complete survival game by itself. Use it to create independently branded games with Lua, or extend a specifically selected existing Luanti game. It supplies server-authoritative worlds, lighting, block persistence, networking and mod registration. For extending the existing VoxeLibre survival game, use the separate `voxelibre` skill for its game-specific systems. Do not migrate an established project from Godot or another engine because this skill is available.

## Prerequisites

- Explicitly selected engine and game, isolated authorized workspace, identified save ownership and original or properly licensed source/media.
- A separately approved Luanti 5.18.1 installation (Linux dedicated `luantiserver`; on other setups, documented client `luanti --server` if supported). The reference test used the official Linux amd64 container image pinned by manifest digest, extracted and executed in an isolated read-only root filesystem; no install, credentials, or outside server required. Do not automatically fetch binary packages, run setup scripts, enable new mod trust, or deploy a public service.
- A local loopback port not used by another service. Server fixtures can validate logic without a client; graphical/input and actual multiplayer behavior require their own tests.

## Steps

1. **Identify the runtime and game.** Inspect the installed dedicated executable and selected game IDs:

   ```bash
   luantiserver --version
   luantiserver --help
   luantiserver --gameid list
   ```

   Expect version 5.18.1 for the pinned reference. A release can have different API support, names or setting defaults; match its own `doc/lua_api.md`. The `core` Lua namespace is canonical in current Luanti; legacy `minetest` remains an alias. Confirm game directory/ID and compatible version before using any game-specific namespace. Never assume a survival game is bundled in the engine.

2. **Design and register the smallest game slice.** A standalone game has a `game.conf` and `mods/<mod-name>/mod.conf`, `init.lua` plus original, appropriately licensed textures/audio. For an existing game use a scoped addon mod instead of copying the game or changing engine source. Declare dependencies in `mod.conf` and load definitions before dependent recipes. Namespaced itemstrings (for example `prototype:brick`) are permanent save identifiers; distinguish internal IDs from player-facing description strings. Register nodes, craftitems and recipes with `core.register_node`, `core.register_craftitem` and `core.register_craft`; use explicit groups and guard changes with small tests. Reserve `core.register_alias` for an intentional, tested compatibility migration; do not overwrite a different registered node with force aliases.

3. **Exercise the bundled original minimal game in a new world.** From a copy of this skill's directory in an authorized POSIX shell, use a uniquely created scratch root. Substitute your approved runtime name and choose a different unused local port in the copied configuration if 31991 is occupied. Keep `LUANTI_USER_PATH` set only for this test (older releases use `MINETEST_USER_PATH`).

   ```bash
   set -euo pipefail
   TEST=$(mktemp -d)
   mkdir -p "$TEST/user/games" "$TEST/world"
   cp -R templates/broville_luanti_smoke "$TEST/user/games/"
   cp templates/loopback.conf "$TEST/loopback.conf"
   cat > "$TEST/world/world.mt" <<'WORLD'
   gameid = broville_luanti_smoke
   backend = sqlite3
   player_backend = sqlite3
   auth_backend = sqlite3
   mod_storage_backend = sqlite3
   WORLD
   (
     export LUANTI_USER_PATH="$TEST/user"
     luantiserver --gameid list
     luantiserver --world "$TEST/world" --gameid broville_luanti_smoke \
       --config "$TEST/loopback.conf" --logfile "$TEST/engine.log" 2>&1 | tee "$TEST/first.log"
     grep -F 'PASS LUANTI WRITE' "$TEST/first.log"
     luantiserver --world "$TEST/world" --gameid broville_luanti_smoke \
       --config "$TEST/loopback.conf" --logfile "$TEST/engine.log" 2>&1 | tee "$TEST/second.log"
     grep -F 'PASS LUANTI RELOAD' "$TEST/second.log"
   )
   ```

   Use a 90-second process timeout or bounded supervisor on each start. Expect a loopback-only listener and clean self-shutdown on both passes. The fixture registers an original node and craftitem, checks a recipe, writes the node plus metadata/inventory and mod storage in an emerged mapblock, then verifies them after a complete process restart. A server exit without the matching PASS is not sufficient. Retain the two log files and the scratch world for inspection; never copy it over a live player's data. Do not rerun the write test on an existing world; create another separate scratch directory.

4. **World generation and state.** Luanti internal node coordinates use +Y up (+X east and +Z north); keep mapblock coordinates distinct from node positions. Use a selected mapgen and fixed seed for reproducible terrain tests, then test new chunks and a known pre-existing chunk separately. Wait for `core.emerge_area` callbacks before manipulating unloaded mapblocks; a cancelled or errored callback does not prove data loaded. For dense batch edits use the documented VoxelManip/mapgen APIs instead of large per-node loops; measure generation cost and avoid unbounded globalsteps or ABMs. For small state use namespaced node metadata, inventories and mod storage; acquire `core.get_mod_storage()` during mod load. Save important state periodically and after meaningful operations; shutdown-only hooks cannot guarantee recovery from a crash. Test data after clean restart and, where requested, interrupted-run recovery on a copy.

5. **Add server-authoritative play behavior and validate with real clients as needed.** Keep inventory, crafting, privileges, placement and protected-region checks on the server. Check actor identity, ownership, null-player cases, item limits and repeated operations before mutations; validate player-submitted formspec fields as untrusted input. Luanti's mod Lua filesystem security is not a substitute for host sandboxing, especially for third-party mods. Use explicit loopback bind, no announcement, no remote media, default security, empty trusted and HTTP mod lists. Keep secrets and world data inaccessible to the test runtime. For actual gameplay validate rendering, controls, collisions, world traversal and selected platform device; for requested co-op use two isolated test identities and verify join, reconnect, server-controlled inventory and restart. Public deployment and external network access require separate scope.

## Pitfalls

- Changing game ID or removing a registered itemstring can turn existing map nodes/inventories into unknown items. Verify intentional migration on a separately backed-up copy; never open a live world using a different selected game.
- A mapgen test without fresh chunks and a fixed seed cannot distinguish world generation changes from old saved terrain.
- A mod can load before another mod is ready unless dependencies and startup hooks are correct. Explicit `depends` is safer than assuming folder iteration order.
- A client rendering correctly does not prove server authority, persistence, reconnect behavior, or performance under multiple players.
- Never disable `secure.enable_security`, grant blanket trusted/http mod access, enable announcement, or bind publicly just to make a fixture pass. Investigate the actual missing dependency instead.
- Luanti source is LGPL-2.1-or-later; bundled media have separate licenses including CC BY-SA and other stated exceptions. The MIT Broville fixture is independently authored, not a relicense of engine/game/media. Audit redistribution and attribution requirements for the selected artifacts.

## Verification

- Both isolated engine fixture logs contain the precise PASS markers and explicit loopback listener; dedicated server quits successfully. Confirm the persisted node's name, metadata string, three-item inventory, recipe output and mod-storage phase after restart.
- For feature work, observe actual mod/game startup plus intended behavior in the target engine version; preserve failure logs and stop on assertion failure. Inspect client UI and multiplayer only if those runtimes were actually exercised.
- Tested reference: official Luanti 5.18.1 Linux amd64 manifest `sha256:5ef07ba2a2d7dec887d1b8bc23952d4df365425b8472f0296e02b6255041605b`, verified image layers, read-only isolated runtime, actual 127.0.0.1 server and two fresh-session runs. This establishes headless registration/craft/persistence, not GPU, client controls or multiplayer acceptance.

## Cross-References

- [Pinned engine source](https://github.com/luanti-org/luanti/tree/d4692a50d06084b2ad422a8c6b050693563225af), [release](https://github.com/luanti-org/luanti/releases/tag/5.18.1), [Lua modding API](https://github.com/luanti-org/luanti/blob/d4692a50d06084b2ad422a8c6b050693563225af/doc/lua_api.md), [configuration reference](https://github.com/luanti-org/luanti/blob/d4692a50d06084b2ad422a8c6b050693563225af/minetest.conf.example) and [official documentation](https://docs.luanti.org/).
- [Minimal game definition](templates/broville_luanti_smoke/game.conf), [mod metadata](templates/broville_luanti_smoke/mods/broville_smoke/mod.conf), [original two-pass fixture](templates/broville_luanti_smoke/mods/broville_smoke/init.lua), [local-only configuration](templates/loopback.conf).
- `voxelibre` adds game-specific survival APIs only when that game is selected. `godot-voxel` is an alternative Godot terrain extension, not a Luanti dependency. `fastnoise2` is optional separate tooling, not required for default Luanti mapgen.
