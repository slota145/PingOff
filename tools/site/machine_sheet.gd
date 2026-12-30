extends SceneTree
## Pictures of the machines of the building site with a penguin in the seat:
## tools/site/machine_sheet.gd -- <picture.png> <front|side|chase|turned|all> [machine ...]
## front, side: like the reference sheets. chase: the camera of the game (14 m behind, 12 m above). turned: joints turned like in play. all: these four, one row for each machine.

const IDS: Array[String] = ["excavator", "dozer", "truck", "crane", "jaws", "roller", "mixer", "drill", "tank"]
const RIDERS: Array[String] = ["kaniek", "chubby", "king", "chick", "firefighter", "emperor", "pirate", "rockhopper", "robot"]
const FILE := "res://assets/models/site/%s.glb"
const SIZE := Vector2i(560, 420)
## Turned joints in degrees round x (y for Cab and Turret): plus = the front goes down.
const TURNED := {
	"excavator": {"Cab": 0.0, "Boom": 38.0, "Arm": -6.0, "Bucket": -46.0},
	"dozer": {"Blade": -16.0},
	"truck": {"Bed": -50.0},
	"crane": {"Cab": 60.0, "Boom": -8.0},
	"jaws": {"Cab": -40.0, "Boom": 22.0, "Arm": -20.0, "Jaw": 10.0, "JawLow": -32.0},
	"roller": {"WheelDrum": 60.0},
	"mixer": {"SpinDrum": 70.0},
	"drill": {"Boom": 34.0, "Arm": -22.0, "Drill": -6.0},
	"tank": {"Turret": 50.0, "Barrel": -14.0},
}

var _numbers: Dictionary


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


static func dress(model: Node) -> void:
	for node: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for k in node.mesh.get_surface_count():
			var look := StandardMaterial3D.new()
			var kind := (node.mesh.surface_get_material(k) as Material).resource_name
			look.vertex_color_use_as_albedo = true
			look.vertex_color_is_srgb = false
			look.roughness = 0.42 if kind == "paint_shine" else 0.85
			if kind == "paint_glow":
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			node.set_surface_override_material(k, look)


## The links along the path of both tracks.
static func lay_links(machine: Node3D, track: Dictionary) -> void:
	var mesh := (load(FILE % "link") as PackedScene).instantiate()
	dress(mesh)
	var one := mesh.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var half: float = track.half
	var r: float = track.r
	var around := 4.0 * half + TAU * r
	var count := roundi(around / 0.26)
	for side: float in [-1.0, 1.0]:
		for k in count:
			var s := around * k / count
			var at := Vector2.ZERO  # along the machine, up
			var turn := 0.0
			if s < 2.0 * half:
				at = Vector2(-half + s, r)
			elif s < 2.0 * half + PI * r:
				turn = (s - 2.0 * half) / r
				at = Vector2(half + r * sin(turn), r * cos(turn))
			elif s < 4.0 * half + PI * r:
				turn = PI
				at = Vector2(half - (s - 2.0 * half - PI * r), -r)
			else:
				turn = PI + (s - 4.0 * half - PI * r) / r
				at = Vector2(-half + r * sin(turn), r * cos(turn))
			var plate := one.duplicate() as MeshInstance3D
			machine.add_child(plate)
			plate.transform = Transform3D(Basis(Vector3.RIGHT, turn) * Basis.from_scale(Vector3(track.wide, 1, 1)), Vector3(side * float(track.x), float(track.z) + at.y, float(track.y) + at.x))
	mesh.free()


## Turns every pipe and its rod at each other: after every move of the joints.
static func join_rams(machine: Node3D, names: Array) -> void:
	for title: String in names:
		var pipe := machine.find_child("Ram" + title, true, false) as Node3D
		var rod := machine.find_child("Rod" + title, true, false) as Node3D
		var x := (pipe.get_parent() as Node3D).global_basis.x.normalized()
		var z := (rod.global_position - pipe.global_position).normalized()
		pipe.global_basis = Basis(x, z.cross(x), z)
		rod.global_basis = Basis(x, (-z).cross(x), -z)


func make(id: String, turned: bool) -> Node3D:
	var machine := (load(FILE % id) as PackedScene).instantiate() as Node3D
	dress(machine)
	root.add_child(machine)
	var numbers: Dictionary = _numbers[id]
	if turned:
		for joint: String in TURNED[id]:
			var node := machine.find_child(joint, true, false) as Node3D
			var angle := deg_to_rad(TURNED[id][joint])
			if joint in ["Cab", "Turret"]:
				node.rotate_object_local(Vector3.UP, angle)
			elif joint == "SpinDrum":
				node.rotate_object_local(Vector3.UP, angle)
			else:
				node.rotate_object_local(Vector3.RIGHT, angle)
	if numbers.has("rams"):
		join_rams(machine, numbers.rams)
	if numbers.has("tracks"):
		lay_links(machine, numbers.tracks)
	if id == "crane":
		var tip := (machine.find_child("Tip", true, false) as Node3D).global_position
		for k in 7:
			var chain := (load(FILE % "chain") as PackedScene).instantiate() as Node3D
			dress(chain)
			machine.add_child(chain)
			chain.global_position = tip + Vector3.DOWN * 0.25 * k
			chain.rotation.y = PI / 2 * (k % 2)
		var weight := (load(FILE % "wreckball") as PackedScene).instantiate() as Node3D
		dress(weight)
		machine.add_child(weight)
		weight.global_position = tip + Vector3.DOWN * (0.25 * 7 + 1.12)
	var who := rider(RIDERS[IDS.find(id)])
	(machine.find_child("Seat", true, false) as Node3D).add_child(who)
	if turned and machine.find_child("Tip", true, false):
		print("draws ", id, " turned: tip at ", (machine.find_child("Tip", true, false) as Node3D).global_position.snappedf(0.01))
	return machine


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_numbers = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/site/machines.json"))
	var names: Array[String] = []
	names.assign(args.slice(2))
	if names.is_empty():
		names = IDS.duplicate()
	var views: Array[String] = ["front", "side", "chase", "turned"]
	if args[1] != "all":
		views = [args[1]]
	var size := SIZE if views.size() > 1 or names.size() > 1 else SIZE * 2
	if OS.has_environment("CLOSE"):
		size = Vector2i(900, 675)
	root.size = size
	root.msaa_3d = Viewport.MSAA_4X
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#dfe5ec")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#d3e0f2")
	world.environment.ambient_light_energy = 0.62
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.85
	sun.shadow_enabled = true
	root.add_child(sun)
	var ground := MeshInstance3D.new()
	ground.mesh = PlaneMesh.new()
	(ground.mesh as PlaneMesh).size = Vector2(300, 300)
	var white := StandardMaterial3D.new()
	white.albedo_color = Color("#e4e8ee")
	ground.material_override = white
	root.add_child(ground)
	var camera := Camera3D.new()
	root.add_child(camera)
	var across := views.size() if views.size() > 1 else mini(3, names.size())
	var shots: Array[Image] = []
	for id in names:
		for view in views:
			var machine := make(id, view == "turned")
			ground.visible = view != "turned"
			sun.rotation = Vector3(-0.95, 0.75, 0) if view in ["front", "turned"] else (Vector3(-0.8, 1.2, 0) if view == "side" else Vector3(-0.95, 2.6, 0))
			camera.projection = Camera3D.PROJECTION_PERSPECTIVE
			match view:
				"front", "turned":
					camera.fov = 24
					camera.position = Vector3(12.0, 9.6, 14.5) + Vector3(0, 0, 0.8)
					camera.look_at(Vector3(0, 1.75 if view == "front" else 1.2, 0.8))
				"side":
					camera.projection = Camera3D.PROJECTION_ORTHOGONAL
					camera.size = 6.2
					camera.position = Vector3(20, 2.3, 0.9)
					camera.look_at(Vector3(0, 2.3, 0.9))
				"chase":
					camera.fov = 30
					camera.position = Vector3(0, 12, -14)
					camera.look_at(Vector3(0, 1.4, 0.6))
			for k in 3:
				await process_frame
			await RenderingServer.frame_post_draw
			var picture := root.get_texture().get_image()
			picture.convert(Image.FORMAT_RGB8)
			shots.append(picture)
			machine.free()
	var sheet := Image.create(size.x * across, size.y * ceili(shots.size() / float(across)), false, Image.FORMAT_RGB8)
	for k in shots.size():
		sheet.blit_rect(shots[k], Rect2i(Vector2i.ZERO, size), Vector2i(k % across * size.x, k / across * size.y))
	sheet.save_png(args[0])
	print("saved ", args[0])
	quit()
