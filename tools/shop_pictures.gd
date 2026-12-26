extends SceneTree
## Pictures for the shop (assets/ui/shop_*.png).
## Run after changing the toys or the bay: xvfb-run godot --path . -s res://tools/shop_pictures.gd

var _view: SubViewport
var _camera: Camera3D


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var only := OS.get_cmdline_user_args()  # -- places: only the pictures of the big island
	_view = SubViewport.new()
	_view.size = Vector2i(1200, 640)
	_view.transparent_bg = true
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.65
	_view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.8, -0.5, 0)
	sun.light_energy = 0.8
	sun.shadow_enabled = true
	_view.add_child(sun)
	_camera = Camera3D.new()
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_view.add_child(_camera)
	if "things" in only:
		await _things(only)
		quit()
		return
	if "house" in only:
		await _house()
		quit()
		return
	if "battle" in only or "night" in only:
		await _night()
	if "battle" in only:
		await _battle()
		quit()
		return
	if "places" in only:
		await _places()
		quit()
		return
	var toys: Node3D = (load("res://assets/models/toys.glb") as PackedScene).instantiate()
	_view.add_child(toys)
	for toy: Node3D in toys.get_children():
		toy.hide()
	(toys.find_child("CannonBarrel") as Node3D).rotation.x = 0.72
	for what: Array in [["Trampoline", 1.5, 0.3, 0.3], ["Radio", 1.75, 0.76, 0.35], ["Bubbles", 1.35, 0.55, 0.3], ["Carousel", 4.0, 1.65, 0.5], ["Cannon", 2.35, 0.85, 1.0]]:
		var toy := toys.find_child(what[0]) as Node3D
		toy.show()
		toy.rotation.y = what[3]
		await _take(Vector3(0, what[2], 0), what[1], 0.38, "res://assets/ui/shop_%s.png" % str(what[0]).to_lower())
		toy.hide()
	toys.queue_free()
	await _powers()
	await _treasures()
	for size: int in [1, 2]:
		var land: Node3D = (load("res://assets/models/enclosure_%d.glb" % size) as PackedScene).instantiate()
		for mesh: MeshInstance3D in land.find_children("*", "MeshInstance3D"):
			if mesh.name == "Island":
				(mesh.mesh.surface_get_material(0) as StandardMaterial3D).vertex_color_use_as_albedo = true
		_view.add_child(land)
		await _take(Vector3(11.6 if size == 1 else -11.6, 0.5, -0.6), 8.2, 0.75, "res://assets/ui/shop_bay_%d.png" % size)
		land.queue_free()
		_view.remove_child(land)
	quit()


## Clothes, animals and decorations from eggs: assets/ui/thing_<id>.png (then tools/ui/make_ui.py for the button of the wardrobe).
## only = "things" and the ids of some of them, or alone: all.
func _things(only: PackedStringArray) -> void:
	var egg: GDScript = load("res://scripts/world/egg_show.gd")
	var things: Dictionary = load("res://scripts/core/catalog.gd").THINGS
	for id: String in things:
		if only.size() > 1 and not id in only:
			continue
		var model: Node3D = egg.thing_model(id)
		var box: AABB = egg.box_of(model)
		var turn := Node3D.new()
		turn.add_child(model)
		model.position = -box.get_center()
		_view.add_child(turn)
		var back: bool = things[id].get("slot", "") == "back"
		turn.rotation.y = PI + 0.4 if back else 0.4
		var wide := maxf(box.size.y * 1.1, Vector2(box.size.x, box.size.z * 0.5).length() * 1.08)
		await _take(Vector3.ZERO, wide, 0.25, "res://assets/ui/thing_%s.png" % id, true)
		turn.queue_free()
		_view.remove_child(turn)


## Furniture of the ice house: assets/ui/house_<id>.png (then tools/ui/make_ui.py house for the buttons).
func _house() -> void:
	var furniture: GDScript = load("res://scripts/world/house/furniture.gd")
	for file in DirAccess.get_files_at("res://assets/models/house"):
		if not file.ends_with(".glb") or file == "room.glb":
			continue
		var model: Node3D = furniture.load_model(file.get_basename())
		for hidden: Node3D in model.find_children("QuiltUp*", "Node3D"):
			hidden.hide()
		for mesh: MeshInstance3D in model.find_children("Water*", "MeshInstance3D"):
			mesh.hide()
		for other: String in ["Art1", "Art2"]:  # the easel shows one picture
			if model.find_child(other, true, false):
				(model.find_child(other, true, false) as Node3D).hide()
		_view.add_child(model)
		model.rotation.y = 0.55
		var box := AABB()
		for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
			if mesh.visible:
				box = mesh.global_transform * mesh.get_aabb() if box.size == Vector3.ZERO else box.merge(mesh.global_transform * mesh.get_aabb())
		await _take(box.get_center(), maxf(box.size.y * 0.92 + box.size.z * 0.42, box.size.x * 0.98) * 1.04, 0.42, "res://assets/ui/house_%s.png" % file.get_basename(), true)
		model.queue_free()
		_view.remove_child(model)


## The places of the big island, like in the pictures of the author: from the front and the left.
func _places() -> void:
	var bay: Node3D = (load("res://assets/models/enclosure_2.glb") as PackedScene).instantiate()
	for mesh: MeshInstance3D in bay.find_children("*", "MeshInstance3D"):
		for i in mesh.mesh.get_surface_count():
			var look := mesh.mesh.surface_get_material(i) as StandardMaterial3D
			if look.resource_name.begins_with("paint") or look.resource_name.begins_with("island"):
				look.vertex_color_use_as_albedo = true
	_view.add_child(bay)
	await _take(Vector3(0, 0, 0.3), 18.0, 0.6, "res://assets/ui/shop_map_bay.png")
	bay.queue_free()
	_view.remove_child(bay)
	for file in DirAccess.get_files_at("res://assets/models/places"):
		if not file.ends_with(".glb") or file == "bridge.glb":
			continue
		var land: Node3D = (load("res://assets/models/places/" + file) as PackedScene).instantiate()
		for mesh: MeshInstance3D in land.find_children("*", "MeshInstance3D"):
			for i in mesh.mesh.get_surface_count():
				var look := mesh.mesh.surface_get_material(i) as StandardMaterial3D
				if look.resource_name.begins_with("paint") or look.resource_name.begins_with("island"):
					look.vertex_color_use_as_albedo = true
		_view.add_child(land)
		land.rotation.y = 0.3
		var chute := land.find_child("Chute") as Node3D
		if chute:
			chute.hide()  # it opens only in the air
		var bow := land.find_child("Rainbow") as MeshInstance3D
		if bow:
			var colors := ShaderMaterial.new()
			colors.shader = load("res://assets/shaders/rainbow.gdshader")
			bow.material_override = colors
		var box := AABB()
		for mesh: MeshInstance3D in land.find_children("*", "MeshInstance3D"):
			box = box.merge(mesh.global_transform * mesh.get_aabb())
		var top := box.end.y
		await _take(Vector3(0, top * 0.36, -0.2), maxf(6.9, 4.7 + top * 0.86), 0.55, "res://assets/ui/shop_%s.png" % file.get_basename())
		land.queue_free()
		_view.remove_child(land)


## Snowballs of the vampire, the viking and the bee.
func _night() -> void:
	var model: GDScript = load("res://scripts/world/battle/battle_model.gd")
	for one: Array in [["snowbat", "bat", 0.15, 0.0, 0.86], ["snowshield", "disc", 0.0, 1.05, 1.06], ["honeyball", "honey", 0.3, 0.1, 0.47]]:
		var ball: Node3D = model.make(one[0])
		ball.rotation = Vector3(one[3], one[2], 0)
		_view.add_child(ball)
		await _take(Vector3(0, 0.03 if one[1] == "bat" else 0.0, 0), one[4], 0.25, "res://assets/ui/throw_%s.png" % one[1], true)
		ball.queue_free()
		_view.remove_child(ball)


## The snowball battle: ways of throwing that are not in the picture of the author, and the arenas of the cup road.
func _battle() -> void:
	var model: GDScript = load("res://scripts/world/battle/battle_model.gd")
	var drone: Node3D = model.make("drone")
	drone.rotation.y = 0.35
	_view.add_child(drone)
	await _take(Vector3(0, 0.05, 0), 0.72, 0.25, "res://assets/ui/throw_drone.png", true)
	drone.queue_free()
	_view.remove_child(drone)
	var lob := Node3D.new()  # over a wall, into a ring
	_view.add_child(lob)
	for i in 4:
		var ball: Node3D = model.make("snowball")
		ball.position = Vector3(-0.75 + i * 0.36, 0.45 + sin((i + 0.5) / 4.5 * PI) * 0.75, 0)
		ball.scale = Vector3.ONE * (0.5 + 0.28 * i)
		lob.add_child(ball)
	for ring: Array in [[0.55, Color("#ff8420")], [0.38, Color.WHITE], [0.2, Color("#ff8420")]]:
		var disc := MeshInstance3D.new()
		var flat := CylinderMesh.new()
		flat.top_radius = ring[0]
		flat.bottom_radius = ring[0]
		flat.height = 0.05 + 0.1 * (0.55 - float(ring[0]))
		var look := StandardMaterial3D.new()
		look.albedo_color = ring[1]
		flat.material = look
		disc.mesh = flat
		disc.position = Vector3(0.45, 0, 0)
		lob.add_child(disc)
	await _take(Vector3(0, 0.55, 0), 2.1, 0.55, "res://assets/ui/throw_lob.png", true)
	lob.queue_free()
	_view.remove_child(lob)
	var who: Node3D = (load("res://assets/models/penguin_ola.glb") as PackedScene).instantiate()
	_view.add_child(who)
	var mop := who.find_children("Hold*", "", true, false)[0] as Node3D
	var turn := Node3D.new()
	_view.add_child(turn)
	mop.reparent(turn)
	who.queue_free()
	_view.remove_child(who)
	var box := AABB()
	for part: MeshInstance3D in turn.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			(part.mesh.surface_get_material(i) as StandardMaterial3D).vertex_color_use_as_albedo = true
		var one := part.global_transform * part.get_aabb()
		box = one if box.size == Vector3.ZERO else box.merge(one)
	mop.position -= box.get_center()
	turn.rotation.z = -0.7
	await _take(Vector3.ZERO, box.size.y * 0.95, 0.1, "res://assets/ui/throw_mop.png", true)
	turn.queue_free()
	_view.remove_child(turn)
	await _battle_forest()
	for one: Array in [["heartwing", "winged", 1.02, 0.0, 0.25], ["chili", "pepper", 0.78, 0.0, 0.3], ["bigshield", "bash", 1.42, 0.0, 0.35]]:
		var thing: Node3D = model.make(one[0])
		thing.rotation = Vector3(0, one[4], 0.12)
		_view.add_child(thing)
		await _take(Vector3(0, one[3], 0), one[2], 0.1, "res://assets/ui/throw_%s.png" % one[1], true)
		thing.queue_free()
		_view.remove_child(thing)
	for i in range(1, 10):
		if not ResourceLoader.exists("res://assets/models/battle/arena_%d.glb" % i):
			break
		var land: Node3D = model.make("arena_%d" % i)
		_view.add_child(land)
		await _take(Vector3(-7.0, 0.5, -1.5), 14.5, 0.75, "res://assets/ui/battle_arena_%d.png" % i)
		land.queue_free()
		_view.remove_child(land)


## Antlers with snow, a bow with an ice arrow, a star with its dust.
func _battle_forest() -> void:
	var meshes: GDScript = load("res://scripts/world/battle/battle_meshes.gd")
	var set_ := Node3D.new()
	_view.add_child(set_)
	var who: Node3D = (load("res://assets/models/penguin_daniel.glb") as PackedScene).instantiate()
	set_.add_child(who)
	for part: MeshInstance3D in who.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			(part.mesh.surface_get_material(i) as StandardMaterial3D).vertex_color_use_as_albedo = true
	var head := who.find_child("Head", true, false) as Node3D
	head.reparent(set_)
	who.queue_free()
	head.position = Vector3.ZERO
	head.rotation = Vector3(0.55, 0.45, 0.0)
	for one: Array in [[0.62, 0.05, 0.15], [0.80, 0.34, 0.11], [0.74, -0.24, 0.12], [-0.66, -0.12, 0.10], [0.52, 0.62, 0.08]]:
		var ball := _battle_part(set_, meshes.of("snow"), Vector3(one[0], one[1], 0.4))
		ball.scale = Vector3.ONE * float(one[2]) / 0.25
	await _take(Vector3(0.06, 0.36, 0), 1.75, 0.15, "res://assets/ui/throw_antlers.png", true)
	set_.queue_free()
	_view.remove_child(set_)
	var bow := Node3D.new()
	_view.add_child(bow)
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("#8a5a30")
	var string_ := StandardMaterial3D.new()
	string_.albedo_color = Color("#e8f4ff")
	for i in 14:  # a bent bow in the X-Y plane, open to the left
		var a := lerpf(-1.15, 1.15, i / 13.0)
		var piece := _battle_part(bow, SphereMesh.new(), Vector3(cos(a) * 0.62 - 0.32, sin(a) * 0.66, 0))
		piece.scale = Vector3(0.13, 0.19, 0.13) * (1.15 - 0.35 * absf(a))
		piece.rotation.z = a
		piece.material_override = wood
	for side: float in [-1.0, 1.0]:
		var end := Vector3(cos(1.15) * 0.62 - 0.32, sin(1.15) * 0.66 * side, 0)
		var hand := Vector3(-0.55, 0, 0)
		var line := CylinderMesh.new()
		line.top_radius = 0.018
		line.bottom_radius = 0.018
		line.height = end.distance_to(hand)
		var thread := _battle_part(bow, line, (end + hand) / 2.0)
		thread.rotation.z = Vector2(end.x - hand.x, end.y - hand.y).angle() - PI / 2.0
		thread.material_override = string_
	var arrow := _battle_part(bow, meshes.of("icearrow"), Vector3(0.05, 0, 0.05))
	arrow.rotation.y = PI / 2.0 - 0.45
	arrow.scale = Vector3.ONE * 1.25
	bow.rotation.z = 0.6
	await _take(Vector3.ZERO, 1.75, 0.1, "res://assets/ui/throw_bow.png", true)
	bow.queue_free()
	_view.remove_child(bow)
	var stars := Node3D.new()
	_view.add_child(stars)
	for one: Array in [[0.28, 0.22, 1.45, "#ffd54f"], [-0.30, -0.12, 0.62, "#ff9dbd"], [-0.52, -0.42, 0.48, "#7fbcff"], [-0.18, -0.50, 0.42, "#7fe0ae"], [-0.66, -0.08, 0.36, "#c39bff"]]:
		var star := _battle_part(stars, meshes.star_shape(0.42, 0.13), Vector3(one[0], one[1], 0))
		star.scale = Vector3.ONE * float(one[2])
		star.rotation.z = float(one[0]) * 1.2
		var paint := StandardMaterial3D.new()
		paint.vertex_color_use_as_albedo = true
		paint.albedo_color = Color(one[3] as String)
		paint.cull_mode = BaseMaterial3D.CULL_DISABLED
		paint.emission_enabled = true
		paint.emission = paint.albedo_color * 0.45
		star.material_override = paint
	await _take(Vector3(0.0, 0.02, 0), 1.75, 0.1, "res://assets/ui/throw_stardust.png", true)
	stars.queue_free()
	_view.remove_child(stars)


func _battle_part(to: Node3D, mesh: Mesh, at: Vector3) -> MeshInstance3D:
	var one := MeshInstance3D.new()
	one.mesh = mesh
	one.position = at
	to.add_child(one)
	return one


func _powers() -> void:
	var things: Node3D = (load("res://assets/models/slide.glb") as PackedScene).instantiate()
	_view.add_child(things)
	for thing: Node3D in things.get_children():
		thing.hide()
	for what: Array in [["Magnet", 0.95, 0.0, 0.0, 0.1], ["Turbo", 1.25, -0.02, 0.25, 0.1], ["Hole", 2.1, 0.0, 0.2, 0.62]]:
		var thing := things.find_child(what[0]) as Node3D
		thing.show()
		thing.rotation.y = what[3]
		await _take(Vector3(0, what[2], 0), what[1], what[4], "res://assets/ui/shop_%s.png" % str(what[0]).to_lower())
		thing.hide()
	things.queue_free()


func _treasures() -> void:
	var things: Node3D = (load("res://assets/models/treasure.glb") as PackedScene).instantiate()
	_view.add_child(things)
	var lid := things.find_child("ChestLid") as Node3D
	for thing: Node3D in things.get_children():
		thing.hide()
	for thing: Node3D in things.get_children():
		if not thing.name.begins_with("Find"):
			continue
		thing.show()
		thing.rotation.y = 0.3
		await _take(Vector3(0, 0.27, 0), 0.72, 0.25, "res://assets/ui/find_%s.png" % str(thing.name).trim_prefix("Find").to_lower(), true)
		thing.hide()
	var chest := things.find_child("Chest") as Node3D
	chest.show()
	lid.show()
	lid.rotation.x = -0.75
	things.rotation.y = 0.4
	await _take(Vector3(0, 0.46, 0), 1.45, 0.3, "res://assets/ui/chest.png", true)
	things.queue_free()


func _take(at: Vector3, tall: float, tilt: float, file: String, square := false) -> void:
	_camera.size = tall
	_camera.position = at + Vector3(0, sin(tilt), cos(tilt)) * 20.0
	_camera.look_at(at)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture := _view.get_texture().get_image()
	if square:
		picture = picture.get_region(Rect2i(280, 0, 640, 640))
		picture.resize(256, 256, Image.INTERPOLATE_LANCZOS)
	else:
		picture.resize(600, 320, Image.INTERPOLATE_LANCZOS)
	picture.save_png(file)
	print("picture %s" % file)
