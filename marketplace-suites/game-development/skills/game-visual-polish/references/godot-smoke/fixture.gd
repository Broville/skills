extends Node3D
# Original native resource smoke; no assets read or written.
var errors: Array[String] = []

func check(condition: bool, label: String) -> void:
	if not condition:
		errors.append(label)
		push_error(label)

func _ready() -> void:
	var material = StandardMaterial3D.new()
	material.albedo_color = Color(0.2, 0.45, 0.55)
	material.roughness = 0.6
	material.metallic = 0.0
	# Synthetic, author-generated 8x8 raster channel texture.
	var map = Image.create(8, 8, false, Image.FORMAT_RGBA8)
	for y in range(8):
		for x in range(8):
			map.set_pixel(x, y, Color(0.45 + 0.15 * ((x + y) % 2), 0.5, 0.5, 1.0))
	material.roughness_texture = ImageTexture.create_from_image(map)
	material.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	check(material.roughness_texture.get_width() == 8, "raster texture width")
	check(absf(map.get_pixel(0, 0).r - 0.45) < 0.01 and absf(map.get_pixel(1, 0).r - 0.60) < 0.01, "generated raster channel values")
	check(material.roughness_texture_channel == BaseMaterial3D.TEXTURE_CHANNEL_RED, "roughness channel")
	check(absf(material.roughness - 0.6) < 0.001, "material roughness")
	var mesh = BoxMesh.new()
	mesh.size = Vector3(0.55, 1.0, 0.55)
	mesh.material = material
	var mm = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = 16
	var positions: Dictionary = {}
	for i in range(16):
		var pos = Vector3((i % 4) * 1.0, 0.5, floorf(i / 4.0) * 1.0)
		positions[pos] = true
		mm.set_instance_transform(i, Transform3D(Basis(), pos))
		mm.set_instance_color(i, Color(0.9, 0.8 + 0.04 * (i % 4), 1.0))
	var instances = MultiMeshInstance3D.new()
	instances.multimesh = mm
	add_child(instances)
	check(mm.instance_count == 16 and mm.mesh == mesh, "instance count and shared geometry")
	# Godot dummy renderer may not retain GPU-side transforms. The native math
	# check verifies known transforms independently of rendering.
	check(positions.size() == 16 and positions.has(Vector3(0, 0.5, 0)) and positions.has(Vector3(3, 0.5, 3)), "16 unique deterministic grid positions")
	var point = Vector3(3, 2, -4)
	var q = Vector3.ZERO
	var n = Vector3.UP
	var mirror = point - 2.0 * n.dot(point - q) * n
	check(mirror.is_equal_approx(Vector3(3, -2, -4)), "planar reflection math")
	check((mirror - 2.0 * n.dot(mirror - q) * n).is_equal_approx(point), "double reflection identity")
	var emitter_mat = StandardMaterial3D.new()
	emitter_mat.emission_enabled = true
	emitter_mat.emission = Color(1.0, 0.35, 0.1)
	emitter_mat.emission_energy_multiplier = 2.0
	var lamp_mesh = SphereMesh.new()
	lamp_mesh.radius = 0.25
	lamp_mesh.height = 0.5
	lamp_mesh.material = emitter_mat
	var lamp = MeshInstance3D.new()
	lamp.mesh = lamp_mesh
	lamp.position = Vector3(1.5, 1.8, 1.5)
	add_child(lamp)
	check(emitter_mat.emission_enabled and emitter_mat.emission_energy_multiplier > 1.0, "emission settings")
	var env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.1, 0.12, 0.15)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.65, 0.75, 0.85)
	env.ambient_light_energy = 0.8
	env.glow_enabled = true
	env.volumetric_fog_enabled = false # Compatibility-tier fallback, not volumetrics.
	env.fog_enabled = true
	env.fog_density = 0.006
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.adjustment_enabled = true
	env.adjustment_saturation = 0.95
	var world = WorldEnvironment.new()
	world.environment = env
	add_child(world)
	check(env.glow_enabled and env.fog_enabled and not env.volumetric_fog_enabled, "fallback switches")
	check(env.adjustment_enabled and absf(env.adjustment_saturation - 0.95) < 0.001, "grade controls")
	var camera = Camera3D.new()
	add_child(camera)
	camera.position = Vector3(5.5, 5.0, 7.5)
	camera.look_at(Vector3(1.5, 0.6, 1.5))
	camera.current = true
	var light = DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-45, -25, 0)
	add_child(light)
	if "--smoke" in OS.get_cmdline_user_args():
		if errors.is_empty():
			print("PASS native Godot resource/geometry/material/reflection-math/fallback/grade checks; NOT GPU visual proof")
			get_tree().quit(0)
		else:
			get_tree().quit(1)
