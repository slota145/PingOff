extends SceneTree
## A land of the snowy trail as the game shows it: stones, mounds with prizes, the gate and a penguin; and its triangles.
## tools/trail/sheet.gd -- <picture.png> <forest|park|volcano|space> [x of the camera] [over|gate]    "gate": near the gate, "over": from above, to compare with docs/references/trail_lands.jpg
## tools/trail/sheet.gd -- <picture.png> <model> [model ...]     small models of assets/models/trail/ side by side

const FILE := "res://assets/models/trail/%s.glb"
## Sky above, sky at the horizon, sunlight, light from everywhere, stones.
const LANDS := {
	"forest": ["#7fb4e6", "#dcecfa", "#fff2dc", "#9ec7ff", ["#b4e2ff"]],
	"park": ["#8cc3ee", "#e6f1fb", "#fff2dc", "#a6caff", ["#ffd3e6", "#c5f3df", "#dccfff"]],
	"volcano": ["#3b2230", "#b8583a", "#ffe0bd", "#c9a6b4", ["#b9a59b", "#ffc48e", "#a99a98"]],
	"space": ["#120d33", "#4b3a92", "#f6f1ff", "#a6aef0", ["#7fe3ff", "#8fd0ff"]],
}
const GOLD := "#ffcf55"

var _meshes := {}
var _look: ShaderMaterial


func _initialize() -> void:
	_go.call_deferred()


func _way(x: float) -> float:
	return 2.4 * sin(TAU * x / 20.0)


func _mesh(kind: String) -> Mesh:
	if not _meshes.has(kind):
		var scene: Node = (load(FILE % kind) as PackedScene).instantiate()
		var mesh: Mesh = (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		scene.free()
		mesh.surface_set_material(0, _look)
		_meshes[kind] = mesh
		print("%s: %d triangles, %d surfaces, from %s to %s" % [kind, mesh.surface_get_array_index_len(0) / 3, mesh.get_surface_count(), mesh.get_aabb().position, mesh.get_aabb().end])
	return _meshes[kind]


func _put(kind: String, at: Vector3, turn := 0.0, tint := Color.WHITE) -> MultiMeshInstance3D:
	var one := MultiMeshInstance3D.new()
	one.multimesh = MultiMesh.new()
	one.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	one.multimesh.use_custom_data = true
	one.multimesh.mesh = _mesh(kind)
	one.multimesh.instance_count = 1
	one.multimesh.set_instance_transform(0, Transform3D())
	one.multimesh.set_instance_custom_data(0, tint.srgb_to_linear())
	one.position = at
	one.rotation.y = turn
	root.add_child(one)
	return one


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_look = ShaderMaterial.new()
	_look.shader = load("res://assets/shaders/floe_paint.gdshader")
	root.disable_3d = false
	var alone: bool = not LANDS.has(args[1])
	var about: Array = LANDS["forest" if alone else args[1]]
	var world := WorldEnvironment.new()
	var air := Environment.new()
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color(about[0])
	sky.sky_horizon_color = Color(about[1])
	sky.ground_horizon_color = Color(about[1])
	sky.ground_bottom_color = Color(about[1])
	sky.sky_curve = 0.35
	sky.sun_angle_max = 0.0
	air.background_mode = Environment.BG_SKY
	air.sky = Sky.new()
	air.sky.sky_material = sky
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color(about[3])
	air.ambient_light_energy = 0.62
	world.environment = air
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.55, 0)
	sun.light_color = Color(about[2])
	sun.light_energy = 0.78
	root.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 45
	camera.far = 200
	root.add_child(camera)
	if alone:
		_side_by_side(args.slice(1), camera)
	else:
		_land(args, about, camera)
	for k in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	picture.save_png(args[0])
	quit()


func _side_by_side(names: PackedStringArray, camera: Camera3D) -> void:
	var x := 0.0
	var tall := 0.0
	for kind in names:
		var box := _mesh(kind).get_aabb()
		_put(kind, Vector3(x - box.position.x, 0, 0), 0.0, Color("#b4e2ff") if kind == "stone" else Color(GOLD))
		x += box.size.x + 0.25
		tall = maxf(tall, box.size.y)
	var middle := Vector3(x / 2 - 0.12, tall * 0.42, 0)
	camera.fov = 30
	camera.position = middle + Vector3(0.10, 0.50, 1.0).normalized() * maxf(x * 1.05, tall * 2.6)
	camera.look_at(middle)


func _land(args: PackedStringArray, about: Array, camera: Camera3D) -> void:
	var land := args[1]
	var x := float(args[2]) if args.size() > 2 else 10.0
	var over: bool = args.size() > 3 and args[3] == "over"
	for k: int in ([0] if over else [-1, 0, 1]):  # the neighbours are other lands in the game
		_put("land_" + land, Vector3(40.0 * k, 0, 0))
		_put("gate_" + land, Vector3(40.0 * k + 39.6, 0, _way(39.6)))
	var stones: Array = about[4]
	for i in 20:
		var at := 1.5 + 1.9 * i
		var done := not over and at < x + 0.5
		_put("stone_steps" if done else "stone", Vector3(at, 0, _way(at)), 0.0, Color(GOLD) if done else Color(stones[i % stones.size()]))
	for i in 5:
		var at := 4.4 + 6.4 * i
		var side := -1.0 if i % 2 == 0 else 1.0
		var place := Vector3(at, 0, _way(at) + 2.9 * side)
		_put("mound", place)
		_put(["coins", "gift"][i % 2], place + Vector3(0, 0.44, 0))
	var file := FileAccess.open("res://assets/models/trail/lands.json", FileAccess.READ)
	var plan: Dictionary = JSON.parse_string(file.get_as_text())
	for thing: Dictionary in plan.get(land, []):
		var middle := Vector3(thing.at[0], thing.at[1], thing.at[2])
		var turn: float = thing.get("turn", 0.0)
		_put(thing.model, middle, turn)
		if thing.has("seats"):
			for k in int(thing.seats.count):
				var a := TAU * k / float(thing.seats.count)
				_put(thing.seats.model, middle + Basis(Vector3.UP, turn) * (Vector3(cos(a), sin(a), 0) * float(thing.seats.radius)), turn, FloeScenery.TINTS[k % 6])
	for spot: Array in plan.get("steam", {}).get(land, []):  # a few soft balls instead of the particles of the game
		for k in 5:
			var ball := MeshInstance3D.new()
			ball.mesh = SphereMesh.new()
			var mist := StandardMaterial3D.new()
			mist.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			mist.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mist.albedo_color = Color(1, 1, 1, 0.22 - 0.035 * k)
			ball.mesh.surface_set_material(0, mist)
			ball.scale = Vector3.ONE * (0.5 + 0.22 * k)
			ball.position = Vector3(spot[0] + 0.12 * sin(k * 2.0), spot[1] + 0.25 + 0.42 * k, spot[2])
			root.add_child(ball)
	var penguin: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
	penguin.set("species", "kaniek")
	penguin.set("playful", false)
	penguin.position = Vector3(1.5 + 1.9 * roundf((x - 1.5) / 1.9), 0.25, 0)
	penguin.position.z = _way(penguin.position.x)
	penguin.rotation.y = 0.5
	root.add_child(penguin)
	if over:
		camera.position = Vector3(x, 21, 25)
		camera.look_at(Vector3(x, 0, -2.2))
	else:
		camera.position = Vector3(x, 6.5, 11)
		camera.look_at(Vector3(x + 2.0, 1.2, -2.5))
	if args.size() > 3 and args[3] == "gate":
		camera.position = Vector3(35.0, 4.5, 8.5)
		camera.look_at(Vector3(39.4, 1.9, 0))
