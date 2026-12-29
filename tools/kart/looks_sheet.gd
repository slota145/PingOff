extends SceneTree
## Pictures of what the player puts on his kart: tools/kart/looks_sheet.gd -- <picture.png> <what> [id ...]
## what: wheels (alone, like docs/references/kart_wheels.jpg), tread (alone, from behind), cars_front, cars_back (wheels on two karts), tails (alone),
## tails_front, tails_back (on the red kart), swing (their Sway* and Spin* turned), shop, shop_wide (20:9), shop_empty, mechanic.
## The models are read straight from their files, so they need no import.

const FOLDER := "res://assets/models/kart/"
const WHEELS: Array[String] = ["donut", "melon", "star", "daisy", "snow", "orange", "neon", "cookie"]
const TAILS: Array[String] = ["wing", "wings", "fish", "dino", "jets", "key", "rainbow", "balloons"]
const CARS: Array[String] = ["red", "monster"]
const DECK := Vector3(0, 0.80, -1.08)  # where a tail stands on the red kart

var _world: Node3D
var _camera: Camera3D


func _initialize() -> void:
	_go.call_deferred()


static func rider(species: String) -> Node3D:
	var script: GDScript = load("res://scripts/world/penguin.gd")
	var who: Node3D = script.new()
	who.set("species", species)
	who.set("playful", false)
	var shape: Dictionary = script.get("SHAPES")[species]
	who.scale = Vector3.ONE * (1.5 / (float(shape.head_z) + float(shape.head)))
	who.set("wings", 0.35)
	return who


## A model with the materials the game gives it.
static func model(name: String) -> Node3D:
	var state := GLTFState.new()
	var file := GLTFDocument.new()
	file.append_from_file(ProjectSettings.globalize_path(FOLDER + name + ".glb"), state)
	var whole := file.generate_scene(state) as Node3D
	for node: Node in whole.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		for i in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(i) as BaseMaterial3D
			look.vertex_color_use_as_albedo = true
			if String(part.name).begins_with("Glow"):
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif part.name == &"Beam":
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
				look.cull_mode = BaseMaterial3D.CULL_DISABLED
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return whole


func _light(front: bool) -> void:
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#d3dfec")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#c4dcfa")
	world.environment.ambient_light_energy = 0.62
	_world.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.6 if front else 2.5, 0)
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.85
	sun.shadow_enabled = true
	_world.add_child(sun)


func _floor() -> void:
	var ground := MeshInstance3D.new()
	ground.mesh = PlaneMesh.new()
	(ground.mesh as PlaneMesh).size = Vector2(300, 300)
	var white := StandardMaterial3D.new()
	white.albedo_color = Color("#dde6f1")
	ground.material_override = white
	_world.add_child(ground)


func _look_from(from: Vector3, to: Vector3, fov: float) -> void:
	_camera.fov = fov
	_camera.position = from
	_camera.look_at(to)


## Another set of wheels, as the game does it.
static func change_wheels(car: KartCar, id: String) -> void:
	var radii: Array = KartCar.info(car.id).wheels
	for old: Node3D in car.get("_wheels") as Array[Node3D]:
		var r: float = radii[0] if String(old.name)[5] == "F" else radii[1]
		var wheel := model("wheel_" + id)
		wheel.position = old.position
		wheel.rotation.y = 0.0 if old.position.x > 0.0 else PI
		wheel.scale = Vector3.ONE * r
		wheel.get_child(0).rotation.x = randf() * TAU
		car.add_child(wheel)
		old.hide()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var what := args[1]
	var names: Array[String] = []
	names.assign(args.slice(2))
	if names.is_empty():
		names = TAILS.duplicate() if what.begins_with("tails") or what == "swing" else WHEELS.duplicate()
	root.size = Vector2i(1600, 720) if what == "shop_wide" else Vector2i(1280, 720)
	root.msaa_3d = Viewport.MSAA_4X
	seed(3)
	_world = Node3D.new()
	root.add_child(_world)
	_camera = Camera3D.new()
	_world.add_child(_camera)
	if what.begins_with("shop"):
		_shop(what, names)
	elif what == "mechanic":
		_light(true)
		_floor()
		for i in 3:
			var who := rider("mechanic")
			who.position = Vector3((i - 1) * 1.7, 0, 0)
			who.rotation.y = [0.0, -0.9, PI + 0.5][i]
			_world.add_child(who)
		_look_from(Vector3(0, 1.4, 6.2), Vector3(0, 0.75, 0), 26)
	else:
		_light(not what.ends_with("back") and what != "tread")
		_floor()
		var side := -1.0 if what.ends_with("back") or what == "tread" else 1.0
		var columns := 4 if names.size() > 2 else 2
		var step := {"wheels": Vector2(2.7, 4.2), "tread": Vector2(2.7, 4.2), "tails": Vector2(1.8, 1.8), "swing": Vector2(1.8, 1.8)}.get(what, Vector2(2.6, 3.9)) as Vector2
		for i in names.size():
			var thing: Node3D
			match what:
				"wheels", "tread":
					thing = model("wheel_" + names[i])
					thing.position.y = 1.0
					thing.rotation.y = -0.95 if what == "wheels" else -0.35
				"tails", "swing":
					thing = model("tail_" + names[i])
					thing.rotation.y = -0.7 if what == "tails" else PI - 0.5
					if what == "swing":
						for node: Node in thing.get_children():
							if String(node.name).begins_with("SwayWing"):
								(node as Node3D).rotate_z(0.5 if (node as Node3D).position.x > 0 else -0.5)
							elif String(node.name).begins_with("Sway") or String(node.name).begins_with("Spin"):
								(node as Node3D).rotate_y(0.5)
				_:
					var car := KartCar.make(CARS[i % 2] if what.begins_with("cars") else "red")
					thing = car
					_world.add_child(car)
					if what.begins_with("cars"):
						change_wheels(car, names[i])
					else:
						var tail := model("tail_" + names[i])
						tail.position = DECK
						car.add_child(tail)
					car.seat().add_child(rider("kaniek"))
					car.rotation.y = -0.62 if side > 0.0 else -0.42
			thing.position += Vector3((i % columns - (columns - 1) / 2.0) * step.x, 0, (i / columns) * step.y) * Vector3(side, 1, side)
			if not thing.get_parent():
				_world.add_child(thing)
		var rows := ceili(names.size() / float(columns))
		var back := step.y * (rows - 1) / 2.0 * side
		var far := step.x * columns * (1.0 if columns > 2 else 0.8) * (0.85 if step.x < 2.0 else 1.0)
		_look_from(Vector3(0, far * (0.72 if rows > 1 else 0.36), back + side * far * (1.45 if columns > 2 else 1.75)), Vector3(0, 0.62, back), 25)
	for k in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	print("draws %d, triangles %d" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	quit()


func _shop(what: String, names: Array[String]) -> void:
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color.MAGENTA  # a hole in the room would be seen
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#e6efff")
	world.environment.ambient_light_energy = 0.80
	_world.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-1.05, 0.45, 0)
	sun.light_color = Color("#fff0d8")
	sun.light_energy = 0.42
	sun.shadow_enabled = what != "shop_empty"
	sun.directional_shadow_max_distance = 30.0
	_world.add_child(sun)
	var shop := model("shop")
	_world.add_child(shop)
	(shop.find_child("Turntable") as Node3D).rotation.y = 0.3
	if what != "shop_empty":
		for node: Node in shop.find_children("*", "MeshInstance3D", true, false):
			(node as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var car := KartCar.make("red")
		_world.add_child(car)
		car.rotation.y = 0.7
		change_wheels(car, names[0])
		var tail := model("tail_wings")
		tail.position = DECK
		car.add_child(tail)
		car.seat().add_child(rider("kaniek"))
		var who := rider("mechanic")
		who.position = Vector3(4.0, -0.25, 1.2)
		who.rotation.y = -0.35
		_world.add_child(who)
	_look_from(Vector3(0, 3.2, 9.5), Vector3(0, 1.0, 0), 40)
