extends SceneTree
## Cards of the smokes that have no picture by the author (assets/ui/smoke_<id>.png), drawn like docs/references/trail_trails.jpg: a snowball below, its tail
## and the bits. Needs Vulkan like tools/floe/pictures.gd: ... -s res://tools/trail/smoke_pictures.gd

const WHAT: Array[String] = ["smoke_snow", "smoke_notes", "smoke_flowers", "smoke_candy", "smoke_paws", "smoke_leaves", "smoke_gold"]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var sparks: GDScript = load("res://scripts/world/floe/floe_sparks.gd")
	var view := SubViewport.new()
	view.size = Vector2i(768, 768)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 10.0
	camera.position.z = 20.0
	view.add_child(camera)
	var film: StandardMaterial3D = sparks._film(true)
	for id in WHAT:
		var look: Dictionary = sparks.SMOKES[id]
		var stage := Node3D.new()
		view.add_child(stage)
		var tail := Color(look.tail as String)
		# a ribbon with a darker rim and a light heart
		for layer in 3:
			var tool := SurfaceTool.new()
			tool.begin(Mesh.PRIMITIVE_TRIANGLES)
			var tint: Color = [tail.darkened(0.25), tail, tail.lerp(Color.WHITE, 0.65)][layer]
			for i in 30:
				for one: Array in [[i, -1], [i, 1], [i + 1, 1], [i, -1], [i + 1, 1], [i + 1, -1]]:
					var t: float = one[0] / 30.0
					var side := (_way(t + 0.01) - _way(t - 0.01)).normalized().orthogonal()
					var wide: float = lerpf(1.0, 0.35, t) * ([1.12, 0.95, 0.38] as Array[float])[layer]
					var p := _way(t) + side * wide * float(one[1])
					tool.set_color(Color(tint, ([0.9, 0.95, 0.9] as Array[float])[layer] * lerpf(1.0, 0.55, t)))
					tool.add_vertex(Vector3(p.x, p.y, 0.1 * layer))
			_put(stage, tool.commit(), film)
		var luck := RandomNumberGenerator.new()
		luck.seed = 12
		var shape: ArrayMesh = sparks.outlined(look.shapes[0])
		var tints: Array = look.tints
		for i in 20:
			var t := 0.18 + 0.82 * minf(1.0, i / 11.0)
			var away := Vector2.from_angle(i * 2.4) * (luck.randf_range(0.5, 1.5) if i < 12 else luck.randf_range(1.0, 2.1))
			var p := (_way(t) + away).clamp(Vector2(-4.2, -4.2), Vector2(4.2, 4.2))
			var node := _put(stage, shape, _tinted(film, Color(tints[i % tints.size()] as String)))
			node.position = Vector3(p.x, p.y, 1.0 + i * 0.1)
			node.rotation.z = luck.randf_range(-0.5, 0.5)
			node.scale = Vector3.ONE * luck.randf_range(0.62, 0.95)
		var ball := SphereMesh.new()
		for layer in 3:
			var node := _put(stage, ball, _tinted(film, [Color("#7fa3c4"), Color("#e6f1fa"), Color.WHITE][layer]))
			node.scale = Vector3.ONE * ([2.55, 2.3, 1.6] as Array[float])[layer]
			node.position = Vector3(-2.7 - 0.18 * maxi(0, layer - 1), -3.0 + 0.2 * maxi(0, layer - 1), 4.0 + layer * 2.0)
		for i in 5:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := view.get_texture().get_image()
		picture.resize(256, 256, Image.INTERPOLATE_LANCZOS)
		picture.save_png("res://assets/ui/%s.png" % id)
		stage.queue_free()
	quit()


static func _way(t: float) -> Vector2:
	return Vector2(-2.7, -3.0).bezier_interpolate(Vector2(0.6, -2.2), Vector2(-0.6, 1.6), Vector2(2.3, 2.6), t)


static func _tinted(film: StandardMaterial3D, tint: Color) -> StandardMaterial3D:
	var look := film.duplicate() as StandardMaterial3D
	look.albedo_color = tint
	return look


func _put(to: Node3D, mesh: Mesh, look: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = look
	to.add_child(node)
	return node
