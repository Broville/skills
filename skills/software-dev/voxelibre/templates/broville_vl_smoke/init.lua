-- Original Broville fixture, MIT; do not enable in a live survival world.
local swatch = "broville_vl_smoke:swatch"
local marker = "broville_vl_smoke:catalog_marker"
local stone = "mcl_core:stone"

assert(core.get_modpath("mcl_core"), "VoxeLibre core game mod unavailable")
assert(core.registered_nodes[stone], "VoxeLibre stone is not registered")

core.register_craftitem(swatch, {
    description = "Broville test swatch",
    inventory_image = "[fill:16x16:#d3c17b",
})
core.register_node(marker, {
    description = "Broville catalog marker",
    tiles = {"[fill:16x16:#597881"},
    groups = {pickaxey = 1, handy = 1},
    _mcl_hardness = 1,
    _mcl_blast_resistance = 2,
    sounds = mcl_sounds.node_sound_stone_defaults(),
})
core.register_craft({
    type = "shapeless",
    output = marker,
    recipe = {stone, swatch},
})

core.register_on_mods_loaded(function()
    core.after(0, function()
        assert(core.get_modpath("mcl_autogroup"), "Expected game digging framework missing")
        local def = assert(core.registered_nodes[marker], "Marker registration failed")
        assert(def._mcl_hardness == 1 and core.get_item_group(marker, "pickaxey") > 0,
            "VoxeLibre node fields missing")
        local craft = core.get_craft_result({
            method = "normal", width = 2,
            items = {ItemStack(stone), ItemStack(swatch)},
        })
        assert(craft.item:get_name() == marker, "VoxeLibre-dependent craft failed")
        core.log("action", "PASS VOXELIBRE full game initialization registration and game-dependent craft")
        core.request_shutdown("Broville VoxeLibre smoke complete", false, 0)
    end)
end)
