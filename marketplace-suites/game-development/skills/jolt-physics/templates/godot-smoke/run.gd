# Original Broville MIT-licensed headless test fixture.
extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func fail(message: String) -> void:
	printerr("FAIL: ", message)
	quit(1)

func run() -> void:
	var backend = str(ProjectSettings.get_setting("physics/3d/physics_engine"))
	if backend != "Jolt Physics":
		fail("backend configuration mismatch: " + backend)
		return
	var floor_body := StaticBody3D.new()
	var floor_collider := CollisionShape3D.new()
	var floor_shape := BoxShape3D.new()
	floor_shape.size = Vector3(8, 1, 8)
	floor_collider.shape = floor_shape
	floor_body.add_child(floor_collider)
	root.add_child(floor_body)
	floor_body.position = Vector3(0, -0.5, 0)
	var ball := RigidBody3D.new()
	var ball_collider := CollisionShape3D.new()
	var ball_shape := SphereShape3D.new()
	ball_shape.radius = 0.5
	ball_collider.shape = ball_shape
	ball.add_child(ball_collider)
	root.add_child(ball)
	ball.position = Vector3(0, 3, 0)
	for i in range(180):
		await physics_frame
	var h = ball.global_position.y
	if absf(h - 0.5) > 0.15:
		fail("sphere failed to rest on floor: " + str(h))
		return
	print("PASS Jolt backend=", backend, " sphere resting_y=", h, " ticks=180")
	quit(0)
