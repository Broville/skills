# Original Broville MIT-licensed headless test fixture.
extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func fail(message: String) -> void:
	printerr("FAIL: ", message)
	quit(1)

func add_surface(g: NavigationMeshSourceGeometryData3D, x0: float, x1: float, z0: float, z1: float) -> void:
	var a = Vector3(x0, 0, z0)
	var b = Vector3(x1, 0, z0)
	var c = Vector3(x1, 0, z1)
	var d = Vector3(x0, 0, z1)
	# Godot uses clockwise front face convention.
	g.add_faces(PackedVector3Array([a, b, c, a, c, d]), Transform3D.IDENTITY)

func run() -> void:
	var source := NavigationMeshSourceGeometryData3D.new()
	# Connected U-shaped walkable surface with a central excluded gap and a separated island.
	add_surface(source, -6, -2, -6, 6)
	add_surface(source, 2, 6, -6, 6)
	add_surface(source, -2, 2, 2, 6)
	add_surface(source, 12, 16, -3, 3)
	var navmesh := NavigationMesh.new()
	navmesh.cell_size = 0.25
	navmesh.cell_height = 0.25
	navmesh.agent_radius = 0.5
	NavigationServer3D.bake_from_source_geometry_data(navmesh, source)
	if navmesh.get_polygon_count() <= 0:
		fail("Recast bake yielded no polygons")
		return
	var region := NavigationRegion3D.new()
	region.navigation_mesh = navmesh
	root.add_child(region)
	var map := region.get_navigation_map()
	for i in range(10):
		await physics_frame
	if NavigationServer3D.map_get_iteration_id(map) <= 0:
		fail("map never synchronized")
		return
	var start := Vector3(-4, 0, -4)
	var target := Vector3(4, 0, -4)
	var route := NavigationServer3D.map_get_path(map, start, target, true)
	var island := Vector3(14, 0, 0)
	var blocked := NavigationServer3D.map_get_path(map, start, island, true)
	if route.size() < 3 or route[-1].distance_to(target) > 0.5:
		fail("expected connected detour and target reached: " + str(route))
		return
	var detour_z = -INF
	for p in route:
		detour_z = maxf(detour_z, p.z)
	if detour_z < 1.75:
		fail("route crosses excluded gap")
		return
	if not blocked.is_empty() and blocked[-1].distance_to(island) < 1.0:
		fail("unreachable island became reachable")
		return
	print("PASS Recast baked polygons=", navmesh.get_polygon_count(), " detour_points=", route.size(), " route_max_z=", detour_z, " island_unreachable=true")
	quit(0)
