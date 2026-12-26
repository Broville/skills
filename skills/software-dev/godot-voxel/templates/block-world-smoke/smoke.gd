extends SceneTree
## Original Broville fixture. Run in a disposable project with matching Voxel Tools.

const EDITS = [Vector3i(-1, -2, 0), Vector3i(0, -2, 0)]
const AREA = AABB(Vector3(-2, -3, -1), Vector3(4, 3, 3))
const DB = "res://fixture.sqlite"
var terrain
var viewer
var tool
var channel: int

func _initialize() -> void:
    call_deferred("_run")

func _fail(message: String) -> void:
    push_error("FAIL: " + message)
    quit(1)

func _wait_until(predicate: Callable, limit_ms: int = 15000) -> bool:
    var deadline = Time.get_ticks_msec() + limit_ms
    while Time.get_ticks_msec() < deadline:
        if predicate.call():
            return true
        await process_frame
    return false

func _make_mesher():
    var library = ClassDB.instantiate("VoxelBlockyLibrary")
    var cube = ClassDB.instantiate("VoxelBlockyModelCube")
    library.add_model(ClassDB.instantiate("VoxelBlockyModelEmpty"))
    library.add_model(cube)
    library.bake()
    var mesher = ClassDB.instantiate("VoxelMesherBlocky")
    mesher.library = library
    return mesher

func _check_mesh(mesher) -> bool:
    var buffer = ClassDB.instantiate("VoxelBuffer")
    buffer.create(6, 6, 6)
    buffer.fill(0, channel)
    buffer.set_voxel(1, 2, 2, 2, channel)
    var materials: Array[Material] = [StandardMaterial3D.new()]
    var single = mesher.build_mesh(buffer, materials)
    if single == null or single.get_surface_count() == 0:
        return false
    var first_count: int = single.get_faces().size()
    if first_count <= 0:
        return false
    buffer.set_voxel(1, 3, 2, 2, channel)
    var pair = mesher.build_mesh(buffer, materials)
    if pair == null:
        return false
    var pair_count: int = pair.get_faces().size()
    # Adjacent blocks must not produce two separate closed cubes.
    if pair_count <= 0 or pair_count >= first_count * 2:
        return false
    buffer.set_voxel(0, 3, 2, 2, channel)
    var restored = mesher.build_mesh(buffer, materials)
    if restored == null or restored.get_faces().size() != first_count:
        return false
    print("PASS mesh: one cube ", first_count, ", adjacent pair ", pair_count, ", restored ", first_count, " face vertices")
    return true

func _check_generator(generator) -> bool:
    var left = ClassDB.instantiate("VoxelBuffer")
    var right = ClassDB.instantiate("VoxelBuffer")
    left.create(17, 4, 4)
    right.create(17, 4, 4)
    generator.generate_block(left, Vector3(-16, -2, 0), 0)
    generator.generate_block(right, Vector3(0, -2, 0), 0)
    var solid_count = 0
    var air_count = 0
    for y in range(4):
        for z in range(4):
            var v: int = left.get_voxel(16, y, z, channel)
            if v != right.get_voxel(0, y, z, channel):
                return false
            if v == 1:
                solid_count += 1
            elif v == 0:
                air_count += 1
    if solid_count == 0 or air_count == 0:
        return false
    generator.generate_block(left, Vector3(-16, -2, 0), 0)
    for y in range(4):
        for z in range(4):
            if left.get_voxel(16, y, z, channel) != right.get_voxel(0, y, z, channel):
                return false
    print("PASS generation: shared global boundary and repeatable solid/air samples")
    return true

func _run() -> void:
    for type_name in ["VoxelBuffer", "VoxelGeneratorFlat", "VoxelTerrain", "VoxelViewer",
            "VoxelBlockyLibrary", "VoxelBlockyModelCube", "VoxelBlockyModelEmpty",
            "VoxelMesherBlocky", "VoxelStreamSQLite"]:
        if not ClassDB.class_exists(type_name):
            _fail("Missing native class: " + type_name)
            return
    var args = OS.get_cmdline_user_args()
    if args.size() != 1 or args[0] not in ["write", "read"]:
        _fail("Expected exactly one mode: write or read")
        return
    var write_mode: bool = args[0] == "write"
    if FileAccess.file_exists(DB) == write_mode:
        _fail("write requires a fresh fixture.sqlite; read requires the existing fixture.sqlite")
        return
    channel = ClassDB.class_get_integer_constant("VoxelBuffer", "CHANNEL_TYPE")
    var generator = ClassDB.instantiate("VoxelGeneratorFlat")
    generator.channel = channel
    generator.height = 0.0
    generator.voxel_type = 1
    var mesher = _make_mesher()
    if not _check_generator(generator) or not _check_mesh(mesher):
        _fail("deterministic generation or native mesh topology")
        return

    terrain = ClassDB.instantiate("VoxelTerrain")
    terrain.generator = generator
    terrain.mesher = mesher
    terrain.bounds = AABB(Vector3(-256, -32, -32), Vector3(512, 64, 64))
    terrain.max_view_distance = 32
    terrain.generate_collisions = false
    var stream = ClassDB.instantiate("VoxelStreamSQLite")
    stream.database_path = ProjectSettings.globalize_path(DB)
    terrain.stream = stream
    root.add_child(terrain)
    viewer = ClassDB.instantiate("VoxelViewer")
    viewer.view_distance = 32
    viewer.requires_collisions = false
    viewer.requires_visuals = true
    root.add_child(viewer)
    tool = terrain.get_voxel_tool()
    tool.channel = channel

    if not await _wait_until(func(): return tool.is_area_editable(AREA) and terrain.is_area_meshed(AREA)):
        _fail("streaming/meshing timed out")
        return
    var first_block = terrain.voxel_to_data_block(Vector3(EDITS[0]))
    var second_block = terrain.voxel_to_data_block(Vector3(EDITS[1]))
    if first_block == second_block:
        _fail("fixture does not span data blocks")
        return
    for position in EDITS:
        var expected = 1 if write_mode else 0
        if tool.get_voxel(position) != expected:
            _fail("unexpected baseline/persisted voxel at " + str(position))
            return
    if tool.get_voxel(Vector3i(-2, -2, 0)) != 1:
        _fail("unmodified solid control changed")
        return
    print("PASS native chunks: generated/meshed on both sides of x=0")
    if write_mode:
        for position in EDITS:
            tool.set_voxel(position, 0)
            if tool.get_voxel(position) != 0:
                _fail("native voxel edit failed")
                return
        var tracker = terrain.save_modified_blocks()
        if tracker == null or not await _wait_until(func(): return tracker.is_complete() or tracker.is_aborted()):
            _fail("save did not complete")
            return
        if tracker.is_aborted() or tracker.get_total_tasks() < 2:
            _fail("save aborted or did not cover the two modified chunks")
            return
        print("PASS async save: ", tracker.get_total_tasks(), " tasks")
    viewer.position = Vector3(192, 0, 0)
    if not await _wait_until(func(): return not terrain.has_data_block(first_block) and not terrain.has_data_block(second_block)):
        _fail("chunks did not unload")
        return
    viewer.position = Vector3.ZERO
    if not await _wait_until(func(): return tool.is_area_editable(AREA) and terrain.is_area_meshed(AREA)):
        _fail("chunks did not reload")
        return
    for position in EDITS:
        if tool.get_voxel(position) != 0:
            _fail("edited voxel was lost on reload")
            return
    if tool.get_voxel(Vector3i(-2, -2, 0)) != 1:
        _fail("unmodified solid control changed after reload")
        return
    print("PASS native chunk unload/reload; edited and control voxels preserved")
    print("PASS voxel block-world smoke phase=" + args[0])
    quit(0)
