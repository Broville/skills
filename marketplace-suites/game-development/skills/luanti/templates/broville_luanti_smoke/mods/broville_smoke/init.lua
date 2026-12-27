-- Original Broville fixture, MIT. Intentionally has no game/asset dependencies.
local storage = core.get_mod_storage()
local pos = {x = 8, y = 8, z = 8}
local node = "broville_smoke:sample_block"
local token = "broville_smoke:sample_token"

core.register_node(node, {
    description = "Sample block",
    tiles = {"[fill:16x16:#547d91"},
    groups = {cracky = 3},
})
core.register_craftitem(token, {
    description = "Sample token",
    inventory_image = "[fill:16x16:#dbb75d",
})
core.register_craft({
    type = "shapeless",
    output = token,
    recipe = {node, node},
})

local function verify_craft()
    assert(core.registered_nodes[node] and core.registered_items[token],
        "Registration missing")
    local crafted = core.get_craft_result({
        method = "normal", width = 2,
        items = {ItemStack(node), ItemStack(node)},
    })
    assert(crafted.item:get_name() == token, "Shapeless craft failed")
end

local function verify_world()
    verify_craft()
    local phase = storage:get_int("phase")
    if phase == 0 then
        assert(core.get_node(pos).name == "air", "Fixture is not a fresh empty world")
        core.set_node(pos, {name = node})
        local meta = core.get_meta(pos)
        meta:set_string("receipt", "first-boot")
        local inv = meta:get_inventory()
        inv:set_size("main", 2)
        inv:set_stack("main", 1, ItemStack(token .. " 3"))
        assert(core.get_node(pos).name == node and inv:get_stack("main", 1):get_count() == 3)
        storage:set_int("phase", 1)
        core.log("action", "PASS LUANTI WRITE registration craft node metadata inventory storage")
    elseif phase == 1 then
        assert(core.get_node(pos).name == node, "Persisted node missing after restart")
        local meta = core.get_meta(pos)
        assert(meta:get_string("receipt") == "first-boot", "Persisted metadata missing")
        local item = meta:get_inventory():get_stack("main", 1)
        assert(item:get_name() == token and item:get_count() == 3, "Persisted inventory mismatch")
        core.log("action", "PASS LUANTI RELOAD persisted node metadata inventory storage")
    else
        error("Unexpected fixture state")
    end
    core.request_shutdown("Broville smoke complete", false, 0)
end

-- Emerge the exact mapblock and wait until generation/loading has finished.
core.register_on_mods_loaded(function()
    core.after(0, function()
        core.emerge_area(pos, pos, function(_, action, remaining)
            assert(action ~= core.EMERGE_CANCELLED and action ~= core.EMERGE_ERRORED,
                "Fixture mapblock did not emerge")
            if remaining == 0 then
                core.after(0, verify_world)
            end
        end)
    end)
end)
