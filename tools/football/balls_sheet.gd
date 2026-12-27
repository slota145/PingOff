extends SceneTree
## The usual ball and the eight super shots flying over pale ice and over dark ground, seen by a camera as in the game.
## tools/football/balls_sheet.gd -- <folder> [pale|dark|near|big|pop|all] [look ...]   ("near": bodies from close, "" is written as plain)
## <folder>/balls_<what>.png

const PLAIN := "plain"

var _camera: Camera3D
var _ground: StandardMaterial3D


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var folder := "build"
	var whats: Array[String] = []
	var looks: Array[String] = []
	for word in OS.get_cmdline_user_args():
		if word in ["pale", "dark", "near", "big", "pop"]:
			whats.append(word)
		elif word == PLAIN or FootballBall.LOOKS.has(word):
			looks.append(word)
		elif word != "all":
			folder = word
	if whats.is_empty():
		whats = ["pale", "dark", "near", "big", "pop"]
	if looks.is_empty():
		looks.assign([PLAIN] + FootballBall.LOOKS)
	root.disable_3d = false
	(load("res://tools/football/keepers_sheet.gd") as GDScript).light(root)
	for node in root.get_children():
		if node is MeshInstance3D:
			_ground = node.material_override
	_camera = Camera3D.new()
	root.add_child(_camera)
	for what in whats:
		_ground.albedo_color = Color("#26305a") if what == "dark" else Color("#bfe0f4")
		var pictures: Array[Image] = []
		for one in (["", "", "", "", "", ""] if what == "pop" else looks):
			pictures.append(await _fly("" if one == PLAIN else one, what, pictures.size()))
		var one_size := pictures[0].get_size()
		var sheet := Image.create(one_size.x * 3, one_size.y * ceili(pictures.size() / 3.0), false, Image.FORMAT_RGB8)
		for i in pictures.size():
			sheet.blit_rect(pictures[i], Rect2i(Vector2i.ZERO, one_size), Vector2i(i % 3, i / 3) * one_size)
		sheet.save_png("%s/balls_%s.png" % [folder, what])
		print("%s/balls_%s.png" % [folder, what])
	quit()


func _fly(look: String, what: String, number: int) -> Image:
	var ball := FootballBall.new()
	root.add_child(ball)
	_camera.fov = 40
	_camera.position = Vector3(0, 11.5, 13.5)
	_camera.look_at(Vector3(0, 0, -0.5))
	if what == "near":
		_camera.fov = 16
		_camera.position = Vector3(3.0, 4.6, 5.6)
		_camera.look_at(Vector3(2.6, 0.45, 0))
	ball.look = look
	ball.big = 2.4 if what == "big" else 1.0
	var at := Vector3(-6.0, FootballBall.R, 1.6)
	var speed := Vector3(19.0, 5.0, -5.0)
	if what == "near":
		at = Vector3(-6.0, FootballBall.R, 0)
		speed = Vector3(17.0, 0, 0)
	if what == "pop":
		speed = Vector3(12, 0, 0)
	var frames := 15
	if what == "pop":
		at = Vector3(0, FootballBall.R, 0)
		frames = 1 + number * 2
		ball.show_at(at, speed, 0.0)
		ball.pop(Color("#ff7a1a"))
	for i in frames:
		at += speed / 30.0
		if what != "near" and what != "pop":
			speed.y -= 10.0 / 30.0
		at.y = maxf(at.y, FootballBall.R)
		ball.show_at(at, speed, 1.0 / 30.0)
		if i == frames - 1:
			var mesh := (ball.get_children().filter(func(n: Node) -> bool: return n is MeshInstance3D and n.mesh is ArrayMesh and n.top_level)[1] as MeshInstance3D).mesh as ArrayMesh
			print("%s: trail of %d triangles" % [look, (mesh.surface_get_array_len(0) if mesh.get_surface_count() else 0) / 3])
		await process_frame
	await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	var size := picture.get_size()
	ball.free()
	return picture.get_region(Rect2i(size.x / 2 - size.y * 2 / 3, 0, size.y * 4 / 3, size.y))
