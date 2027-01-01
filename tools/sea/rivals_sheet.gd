extends SceneTree
## The rivals, their crews and the creatures of the sea, side by side:
## tools/sea/rivals_sheet.gd -- <picture.png> <way> <name> [name ...]
## way: "row" = one row in true size next to a penguin, "each" = every model fills its field, "up" = like "each" with lifted arms,
## "front" = like "each", seen from straight ahead, "near" = the bow and the deck of one ship from near,
## "ships" = ships with their crews on board, "snow" = the same under all their snow, "back" = ships from behind.

const CREW := {"rival_gull": "gull", "rival_walrus": "walrus", "rival_crab": "crab", "rival_fox": "fox", "rival_bear": "bear", "rival_octopus": "gull",
	"rival_ghost": "ghost", "rival_cake": "mouse", "rival_turtle": "frog", "rival_tub": "hippo", "rival_pumpkin": "raccoon", "rival_shark": "mole"}


func _initialize() -> void:
	_go.call_deferred()


func _model(named: String) -> Node3D:
	var model: Node3D = (load("res://assets/models/sea/%s.glb" % named) as PackedScene).instantiate()
	(load("res://scripts/world/football/football_stadium.gd") as GDScript).call("painted", model)
	return model


func _pose(model: Node3D, lift: float, off := 0.0) -> void:
	for side: String in ["L", "R"]:
		var arm := model.find_child("Arm" + side, true, false) as Node3D
		if arm:
			arm.rotation.x = -lift * (1.0 if side == "L" else off)


func _box(model: Node3D) -> AABB:
	var box := AABB()
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if part.visible:
			var one := part.global_transform * part.get_aabb()
			box = one if box.size == Vector3.ZERO else box.merge(one)
	return box


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var way := args[1]
	var names := args.slice(2)
	root.size = Vector2i(1000, 500)
	root.msaa_3d = Viewport.MSAA_4X
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#d9dde4")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#c4dcfa")
	world.environment.ambient_light_energy = 0.62
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.6, 0)
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.72
	root.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 25
	camera.far = 600
	root.add_child(camera)
	if way == "row":
		await _row(names, camera)
		root.get_texture().get_image().save_png(args[0])
		quit()
		return
	var ships := {}
	if FileAccess.file_exists("res://assets/models/sea/rivals.json"):
		ships = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/sea/rivals.json"))
	var columns := mini(4 if way in ["each", "up", "front"] else 2 if way != "near" else 1, names.size())
	var one := Vector2i(480, 480) if way in ["each", "up", "front"] else Vector2i(1000 if way == "near" else 700, 500)
	var sheet := Image.create(one.x * columns, one.y * ceili(names.size() / float(columns)), false, Image.FORMAT_RGB8)
	for i in names.size():
		var model := _model(names[i])
		root.add_child(model)
		if way == "up":
			_pose(model, 2.5, 0.6)
		for snow: Node3D in model.find_children("Snow*", "", true, false):
			snow.visible = way == "snow"
		var box := _box(model)
		if ships.has(names[i]):
			var number := 0
			for spot: Array in ships[names[i]].spots.crew:
				var sailor := _model("crew_" + CREW[names[i]])
				model.add_child(sailor)
				sailor.position = Vector3(spot[0], spot[1], spot[2])
				sailor.rotation.y = spot[3]
				_pose(sailor, 2.4 if number % 2 else 0.5)
				number += 1
		model.rotation.y = -0.65 + PI * float(way == "back")
		var middle := box.get_center()
		var far := box.size.length() * (2.35 if way in ["each", "up", "front"] else 1.42)
		camera.position = middle + Vector3(0, 0.36, 1).normalized() * far
		camera.look_at(middle)
		if way == "front":
			model.rotation.y = -0.12
		if way == "near":
			camera.position = Vector3(-3.0, 7.0, 19.0)
			camera.look_at(Vector3(0, 3.0, 0))
		for k in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(picture, Rect2i((picture.get_size() - one) / 2, one), Vector2i(i % columns, i / columns) * one)
		print("%s: %s" % [names[i], box])
		model.free()
	sheet.save_png(args[0])
	quit()


func _row(names: PackedStringArray, camera: Camera3D) -> void:
	var penguin: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
	penguin.set("species", "kaniek")
	root.add_child(penguin)
	var x := 1.4
	for named in names:
		var model := _model(named)
		root.add_child(model)
		for snow: Node3D in model.find_children("Snow*", "", true, false):
			snow.visible = false
		model.rotation.y = -0.5
		var box := _box(model)
		model.position.x = x - box.position.x
		x += box.size.x + 0.5
	var middle := Vector3(x / 2.0 - 0.7, x * 0.1, 0)
	camera.position = middle + Vector3(0, 0.25, 1).normalized() * (x + 1.4) * 1.35
	camera.look_at(middle)
	for k in 4:
		await process_frame
	await RenderingServer.frame_post_draw
