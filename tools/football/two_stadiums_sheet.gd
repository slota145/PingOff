extends SceneTree
## Football stadiums as the game shows them, with players, a ball and simple fans on their places, to compare with docs/references/football_stadiums.jpg:
## tools/football/two_stadiums_sheet.gd -- <folder> [candy pirate] [noshadow] [views: middle left right low_left low_right goal front picture]

const PLAYERS: Array[String] = ["kaniek", "king", "rockhopper", "chick", "emperor"]
## Where the camera stands and where it looks. The first three are those of the match (the ball at x = 0, -10, 10), the low ones fly to a goal.
const VIEWS: Dictionary[String, Array] = {
	"middle": [Vector3(0, 11.5, 13.5), Vector3(0, 0, -0.5)],
	"left": [Vector3(-6, 11.5, 13.5), Vector3(-6, 0, -0.5)],
	"right": [Vector3(6, 11.5, 13.5), Vector3(6, 0, -0.5)],
	"low_left": [Vector3(2, 2.5, 3), Vector3(-10, 1.2, -0.5)],
	"low_right": [Vector3(-2, 2.5, 3), Vector3(10, 1.2, -0.5)],
	"goal": [Vector3(6.5, 4.0, 6.5), Vector3(10.6, 0.9, 0)],
	"front": [Vector3(0, 2.5, -5), Vector3(0, 1.8, 8)],
	"picture": [Vector3(-9, 15, 18), Vector3(1, 0, -1.5)],
}


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := Array(OS.get_cmdline_user_args())
	var folder: String = args.pop_front()
	var names := args.filter(func(a: String) -> bool: return a in ["candy", "pirate"])
	var views := args.filter(func(a: String) -> bool: return VIEWS.has(a))
	if names.is_empty():
		names = ["candy", "pirate"]
	if views.is_empty():
		views = ["middle", "left", "right", "low_left", "low_right", "goal"]
	root.msaa_3d = Viewport.MSAA_2X
	var camera := Camera3D.new()
	camera.fov = 40
	root.add_child(camera)
	for title: String in names:
		var stage := _stage(title)
		root.add_child(stage)
		for view: String in views:
			camera.position = VIEWS[view][0]
			camera.look_at(VIEWS[view][1])
			camera.fov = 40.0 if not view.begins_with("low") else 55.0
			for k in 4:
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("%s/%s_%s.jpg" % [folder, title, view], 0.92)
			print("%s %s: %d draws, %d triangles in all" % [title, view, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		stage.queue_free()
		await process_frame
	quit()


func _stage(title: String) -> Node3D:
	var stage := Node3D.new()
	var file := "res://assets/models/football/stadium_%s" % title
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file + ".json"))
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color(str(data.sky.top))
	sky.sky_horizon_color = Color(str(data.sky.horizon))
	sky.ground_horizon_color = Color(str(data.sky.horizon))
	sky.ground_bottom_color = Color(str(data.sky.ground))
	sky.sun_angle_max = 0.0
	world.environment.background_mode = Environment.BG_SKY
	world.environment.sky = Sky.new()
	world.environment.sky.sky_material = sky
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(str(data.ambient.color))
	world.environment.ambient_light_energy = data.ambient.energy
	world.environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	stage.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(data.sun.pitch, data.sun.yaw, 0)
	sun.light_color = Color(str(data.sun.color))
	sun.light_energy = data.sun.energy
	sun.shadow_enabled = not "noshadow" in OS.get_cmdline_user_args()
	sun.directional_shadow_max_distance = 45.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	stage.add_child(sun)
	var model: Node3D = (load(file + ".glb") as PackedScene).instantiate()
	stage.add_child(model)
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var piece := node as MeshInstance3D
		if piece.name in ["Ground", "Far", "Sea"]:
			piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if piece.name == "Sea":
			var water := ShaderMaterial.new()
			water.shader = load("res://assets/shaders/water.gdshader")
			var colors: Dictionary = data.get("sea", {})
			for key: String in colors:
				water.set_shader_parameter(key, Color(str(colors[key])))
			piece.material_override = water
		print("  %s at %s, box %s" % [piece.name, piece.position, piece.get_aabb()])
	colors(model)
	_people(stage)
	_fans(stage, data.seats)
	for at: Array in data.cannons:
		assert(at.size() == 4)
	return stage


## Painted points: the import switches them on only for materials that are not the first surface of a mesh, so do it for all. The compatibility renderer
## shades in sRGB and takes the points as they are, so there they have to be sRGB too.
static func colors(model: Node) -> void:
	var plain := RenderingServer.get_current_rendering_method() == "gl_compatibility"
	var done: Dictionary[Mesh, ArrayMesh] = {}
	for piece: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := piece.mesh as ArrayMesh
		if not done.has(mesh):
			var out := ArrayMesh.new() if plain else mesh
			for i in mesh.get_surface_count():
				(mesh.surface_get_material(i) as BaseMaterial3D).vertex_color_use_as_albedo = true
				if plain:
					var arrays := mesh.surface_get_arrays(i)
					var points: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
					for k in points.size():
						points[k] = points[k].linear_to_srgb()
					arrays[Mesh.ARRAY_COLOR] = points
					out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
					out.surface_set_material(i, mesh.surface_get_material(i))
			done[mesh] = out
		piece.mesh = done[mesh]


func _people(stage: Node3D) -> void:
	var places: Array[Vector3] = [Vector3(-2.2, 0, 1.6), Vector3(-5.8, 0, -1.8), Vector3(3.2, 0, -2.6), Vector3(5.4, 0, 2.4), Vector3(0.6, 0, -4.3)]
	var script: GDScript = load("res://scripts/world/penguin.gd")  # not by its class: it needs the autoloads, which come after this script
	for i in places.size():
		if not ResourceLoader.exists("res://assets/models/penguin_%s.glb" % PLAYERS[i]):
			continue
		var who: Node3D = script.new()
		who.set("species", PLAYERS[i])
		who.set("playful", false)
		stage.add_child(who)
		who.position = places[i]
		who.rotation.y = i * 0.9 - 1.6
	for at: Vector3 in [Vector3(-0.8, 0.33, 0.9), Vector3(9.4, 0.33, 0.5)]:
		var ball := MeshInstance3D.new()
		var round_ := SphereMesh.new()
		round_.radius = 0.33
		round_.height = 0.66
		var look := StandardMaterial3D.new()
		look.albedo_color = Color("#f4f8ff")
		round_.material = look
		ball.mesh = round_
		ball.position = at
		stage.add_child(ball)


func _fans(stage: Node3D, seats: Array) -> void:
	for part in 2:  # a dark back and a white belly
		var many := MultiMeshInstance3D.new()
		many.multimesh = MultiMesh.new()
		many.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		var shape := CapsuleMesh.new()
		shape.radius = 0.24 if part == 0 else 0.18
		shape.height = 0.8 if part == 0 else 0.56
		shape.radial_segments = 10
		shape.rings = 3
		var look := StandardMaterial3D.new()
		look.albedo_color = Color("#39405c") if part == 0 else Color("#ffffff")
		shape.material = look
		many.multimesh.mesh = shape
		many.multimesh.instance_count = seats.size()
		for i in seats.size():
			var turn := Basis(Vector3.UP, seats[i][3])
			many.multimesh.set_instance_transform(i, Transform3D(turn, Vector3(seats[i][0], seats[i][1], seats[i][2]) + turn * (Vector3(0, 0.4, 0) if part == 0 else Vector3(0, 0.32, 0.1))))
		stage.add_child(many)
