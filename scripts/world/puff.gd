class_name Puff
extends RefCounted
## A handful of drops, snow or confetti thrown into the air once.


static func burst(parent: Node, at: Vector3, amount: int, spread := 40.0, speed := 3.4, color := Color("#dff8ff"), size := 0.05, time := 0.8,
		way := Vector3.UP, fall := -9.0) -> void:
	var drops := CPUParticles3D.new()
	drops.mesh = ball(color, size)
	drops.amount = amount
	drops.one_shot = true
	drops.explosiveness = 0.95
	drops.lifetime = time
	drops.direction = way
	drops.spread = spread
	drops.initial_velocity_min = speed * 0.5
	drops.initial_velocity_max = speed
	drops.gravity = Vector3(0, fall, 0)
	drops.scale_amount_min = 0.5
	drops.scale_amount_max = 1.3
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drops.position = at  # before it enters the scene: the drops start at once
	parent.add_child(drops)
	drops.emitting = true
	drops.finished.connect(drops.queue_free)


static func ball(color: Color, radius: float) -> SphereMesh:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 8
	mesh.rings = 4
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mesh.material = look
	return mesh
