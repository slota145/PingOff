extends SceneTree
## The goalkeepers beside each other: from the front, the side and the back, then frames of every move.
## tools/football/keepers_sheet.gd -- <folder> [turn|<move> ...] [walrus|bear|octopus ...]   moves: MOVES; without a name everything
## <folder>/keepers_turn.png, <folder>/keepers_<move>.png (a row for each keeper, COLUMNS frames in a row).

const KINDS: Array[String] = ["walrus", "bear", "octopus"]
## The length of a move in seconds; the frames are spread over it.
const MOVES: Dictionary[String, float] = {"idle": 2.4, "walk": 1.0, "alert": 1.0, "dive_high": 1.05, "dive_low": 1.05, "catch": 0.6, "throw": 0.7, "cheer": 1.6, "sad": 1.6,
	"bonk": 2.4, "asleep": 3.0, "game": 1.05}
const COLUMNS := 6

var _camera: Camera3D


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var folder := "build"
	var kinds: Array[String] = []
	var moves: Array[String] = []
	for word in OS.get_cmdline_user_args():
		if KINDS.has(word):
			kinds.append(word)
		elif word == "turn" or MOVES.has(word):
			moves.append(word)
		else:
			folder = word
	if kinds.is_empty():
		kinds = KINDS
	if moves.is_empty():
		moves.assign(["turn"] + MOVES.keys())
	root.disable_3d = false
	light(root)
	_camera = Camera3D.new()
	root.add_child(_camera)
	for move in moves:
		var rows: Array[Array] = []
		for kind in kinds:
			if move == "turn":
				rows.append(await _turn(kind))
			else:
				rows.append(await _frames(kind, move))
		_sheet(rows).save_png("%s/keepers_%s.png" % [folder, move])
		print("%s/keepers_%s.png" % [folder, move])
	quit()


static func light(to: Node) -> void:
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#cfe6f6")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.62, 0.78, 1.0)
	world.environment.ambient_light_energy = 0.62
	to.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.55, 0)
	sun.light_color = Color(1, 0.95, 0.86)
	sun.light_energy = 0.78
	sun.shadow_enabled = true
	to.add_child(sun)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(80, 80)
	ground.mesh = plane
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#bfe0f4")
	ground.material_override = look
	to.add_child(ground)


func _picture(wide: float) -> Image:
	await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	var size := picture.get_size()
	var w := int(size.y * wide)
	return picture.get_region(Rect2i((size.x - w) / 2, 0, w, size.y))


func _turn(kind: String) -> Array[Image]:
	var out: Array[Image] = []
	var keeper := FootballKeeper.make(kind)
	root.add_child(keeper)
	var triangles := 0
	var parts := 0
	for node: MeshInstance3D in keeper.find_children("*", "MeshInstance3D", true, false):
		if node.mesh is ArrayMesh and node.is_visible_in_tree():
			triangles += node.mesh.get_faces().size() / 3
			parts += 1
	print("%s: %d triangles, %d visible parts" % [kind, triangles, parts])
	_camera.fov = 24
	_camera.position = Vector3(0, 1.25, 6.4)
	_camera.look_at(Vector3(0, 1.0, 0))
	for angle: float in [0.0, 0.6, -PI / 2, PI]:
		keeper.rotation.y = angle
		await process_frame
		await process_frame
		out.append(await _picture(1.0))
	keeper.free()
	return out


func _frames(kind: String, move: String) -> Array[Image]:
	var out: Array[Image] = []
	var keeper := FootballKeeper.make(kind)
	root.add_child(keeper)
	_camera.fov = 32
	_camera.position = Vector3(1.2, 2.6, 7.0)
	_camera.look_at(Vector3(0, 1.0, 0))
	if move.begins_with("dive"):
		_camera.position = Vector3(0, 2.8, 10.5)
		_camera.look_at(Vector3(0, 1.0, 0))
	if move == "game":  # as in the game: in the goal on the left, seen from high at the side
		keeper.position = Vector3(-9.4, 0, 0)
		keeper.rotation.y = PI / 2
		_camera.fov = 40
		_camera.position = Vector3(-6, 11.5, 13.5)
		_camera.look_at(Vector3(-6, 0, -0.5))
	for i in 40:
		await process_frame
	match move:
		"walk": keeper.walk = 1.0
		"alert": keeper.alert = 1.0
		"dive_high": keeper.dive(1.0, 1.0)
		"dive_low", "game": keeper.dive(-1.0, 0.1)
		"catch": keeper.catch_ball()
		"throw":
			keeper.catch_ball()
			for i in 20:
				await process_frame
			keeper.throw_ball()
		"cheer": keeper.cheer()
		"sad": keeper.sad()
		"bonk": keeper.bonk()
		"asleep":
			keeper.asleep = true
			for i in 30:
				await process_frame
	var ball := MeshInstance3D.new()
	if move in ["catch", "throw"]:
		var round_ := SphereMesh.new()
		round_.radius = 0.33
		round_.height = 0.66
		ball.mesh = round_
		root.add_child(ball)
	var frames := int(MOVES[move] * 30.0)
	for i in frames + 1:
		if ball.mesh:
			ball.global_position = keeper.hands()
		if i % maxi(1, frames / (COLUMNS - 1)) == 0 and out.size() < COLUMNS:
			var picture := await _picture(1.0 if move != "game" else 1.2)
			out.append(picture)
		await process_frame
	ball.free()
	keeper.free()
	return out


func _sheet(rows: Array[Array]) -> Image:
	var one: Vector2i = (rows[0][0] as Image).get_size()
	var most := 0
	for row in rows:
		most = maxi(most, row.size())
	var sheet := Image.create(one.x * most, one.y * rows.size(), false, Image.FORMAT_RGB8)
	for j in rows.size():
		for i in (rows[j] as Array).size():
			sheet.blit_rect(rows[j][i], Rect2i(Vector2i.ZERO, one), Vector2i(i, j) * one)
	return sheet
