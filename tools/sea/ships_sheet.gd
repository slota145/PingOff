extends SceneTree
## Pictures of a ship: tools/sea/ships_sheet.gd -- <folder> <glb name, e.g. ship_galleon> [view ...] [crew] [calm] [snow0..snow4]
## Views: side, back, front, top (as in docs/references/sea_galleon.jpg), stern, bow, chase (the camera of the game), deck, helm, nest. calm: flat sails. crew: penguins on their places.
## The entry in ships.json (or rivals.json) has the name without the first word.

const FOLDER := "res://assets/models/sea/"
const CREW: Array[String] = ["kaniek", "king", "rockhopper", "adelie", "emperor"]
const VIEWS: Dictionary[String, Array] = {
	"side": [Vector3(1, 0.10, 0.0), 1.0], "back": [Vector3(0.75, 0.62, -0.9), 1.02], "front": [Vector3(0.95, 0.42, 0.75), 1.0], "top": [Vector3(0.0001, 1, 0), 0.8],
	"stern": [Vector3(0.25, 0.2, -1), 1.0],
}


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0]
	var name_ := args[1]
	var views := Array(args.slice(2))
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
	sun.rotation = Vector3(-0.95, 0.7, 0)
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.8
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 80.0
	root.add_child(sun)
	var camera := Camera3D.new()
	root.add_child(camera)
	var model: Node3D = (load(FOLDER + name_ + ".glb") as PackedScene).instantiate()
	(load("res://scripts/world/football/football_stadium.gd") as GDScript).call("painted", model)
	root.add_child(model)
	for sail: GeometryInstance3D in model.find_children("Sail*", "GeometryInstance3D", true, false):
		sail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if "calm" in views:  # no wind
			sail.scale.z = 0.15
	var snow := 0
	for view: String in views:
		if view.begins_with("snow"):
			snow = int(view.trim_prefix("snow"))
	for k in 4:
		var layer := model.find_child("Snow%d" % k, true, false) as Node3D
		if layer:
			layer.visible = k < snow
	var data: Dictionary = {}
	for book: String in ["ships.json", "rivals.json"]:
		if FileAccess.file_exists(FOLDER + book):
			data.merge(JSON.parse_string(FileAccess.get_file_as_string(FOLDER + book)))
	var entry: Dictionary = data[name_.get_slice("_", 1)]
	if "crew" in views:
		_crew(entry)
	var high := float(entry.height) + 1.5
	var size := maxf(high * 1.15, float(entry.length) * 0.72)
	for view: String in views:
		if view.begins_with("snow") or view in ["crew", "calm"]:
			continue
		if view in ["side", "back", "front", "top", "stern"]:
			var middle := Vector3(0, high * 0.36 if view != "top" else 0.0, 0.8)
			camera.fov = 25
			camera.position = middle + (VIEWS[view][0] as Vector3).normalized() * size * 2.5 * float(VIEWS[view][1])
			camera.look_at(middle, Vector3.UP if view != "top" else Vector3.RIGHT)
		elif view == "nest":
			var p := _vector(entry.spots.nest)
			camera.fov = 50
			camera.position = p + Vector3(3.5, 2.5, -4.0)
			camera.look_at(p + Vector3.UP * 0.7)
		elif view == "deck":
			camera.fov = 60
			camera.position = Vector3(float(entry.beam) * 0.9, float(entry.eye) + 6.0, -1.0)
			camera.look_at(Vector3(0, float(entry.eye), 0.5))
		elif view == "bow":
			camera.fov = 45
			camera.position = Vector3(6, float(entry.eye) + 2.5, float(entry.length) / 2 + 7)
			camera.look_at(Vector3(0, float(entry.eye), float(entry.length) / 2 - 1))
		elif view == "helm":
			camera.fov = 60
			camera.position = _vector(entry.spots.helm) + Vector3(2.6, 2.8, -3.6)
			camera.look_at(_vector(entry.spots.helm) + Vector3(0, 0.5, 1.5))
		else:
			camera.fov = 60
			camera.position = Vector3(0, 10, -18)
			camera.look_at(Vector3(0, 3.6, 4))
		if view == "chase":
			_sea(true)
		for k in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s_%s%s.png" % [folder, name_, view, "_snow%d" % snow if snow else ""])
		_sea(false)
	quit()


func _sea(on: bool) -> void:
	var sea := root.get_node_or_null("Sea") as MeshInstance3D
	if sea == null:
		sea = MeshInstance3D.new()
		sea.name = "Sea"
		sea.mesh = PlaneMesh.new()
		(sea.mesh as PlaneMesh).size = Vector2(600, 600)
		var look := StandardMaterial3D.new()
		look.albedo_color = Color("#2f9fc4")
		sea.material_override = look
		root.add_child(sea)
	sea.visible = on


func _vector(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func _crew(entry: Dictionary) -> void:
	var spots: Dictionary = entry.spots
	var places: Array = [spots.helm]
	if spots.get("nest"):
		places.append(spots.nest)
	places.append_array(spots.guns_l)
	places.append_array(spots.guns_r)
	places.append(spots.bow)
	for p: Array in spots.stand:
		var near := false
		for q: Array in places:
			near = near or _vector(p).distance_to(_vector(q)) < 1.05
		if not near:
			places.append(p)
	for i in places.size():
		var rig := PenguinRig.new(CREW[i % CREW.size()], true)
		rig.model.position = _vector(places[i])
		rig.model.rotation.y = float(places[i][3])
		root.add_child(rig.model)
