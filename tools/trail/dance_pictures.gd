extends SceneTree
## Cards of the victory dances: assets/ui/dance_<id>.png, Kaniek in the best moment of each, 256 x 256, transparent:
## xvfb-run godot --path . --fixed-fps 30 -s res://tools/trail/dance_pictures.gd
## With "-- belly" the button of the slide: assets/ui/floe_belly.png.
## With "-- <output.png> <species,species...> [dance,dance...]" it draws a sheet instead: one row for each, the pose on every beat.

## Dance -> second, turn of the penguin.
const BEST: Dictionary[String, Array] = {
	"top": [1.70, 0.0], "hips": [0.52, 0.0], "juggle": [1.80, 0.0], "star": [1.52, 0.0], "robot": [0.64, 0.12], "guitar": [1.47, 0.18], "wave": [1.30, 0.0], "head": [1.70, 0.0],
}
const MOMENTS: Array[float] = [0.36, 0.5, 1.0, 1.5, 1.75, 2.0, 2.5, 3.0, 3.25, 3.5]
const CELL := Vector2i(200, 210)
const SIDE := 1024

var _view: SubViewport
var _camera: Camera3D


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	RenderingServer.render_loop_enabled = false  # (drawn by hand)
	_view = SubViewport.new()
	_view.transparent_bg = true
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	# the light of tools/portraits.gd
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.65
	_view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.7, -0.5, 0)
	sun.light_energy = 0.75
	_view.add_child(sun)
	_camera = Camera3D.new()
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_view.add_child(_camera)
	var args := OS.get_cmdline_user_args()
	if args.size() == 1:
		_view.size = Vector2i(SIDE, SIDE)
		_look(3.4, 0.4)
		var who := _penguin("kaniek", 0.85)
		who.stance = "belly"
		who.eyes = "happy"
		_steps(who, 1.2)
		_card(await _picture(), "floe_belly")
	elif args.size() >= 2:
		sun.shadow_enabled = true
		await _sheet(args[0], args[1].split(","), args[2].split(",") if args.size() > 2 else PackedStringArray(BEST.keys()))
	else:
		await _cards()
	quit()


func _cards() -> void:
	_view.size = Vector2i(SIDE, SIDE)
	_look(3.4, 0.95)
	for id: String in BEST:
		var who := _penguin("kaniek", BEST[id][1])
		_dance(who, id, BEST[id][0])
		var picture := await _picture()
		who.free()
		_card(picture, "dance_" + id)
	print("cards: %d" % BEST.size())


## A square around what is seen, with a small edge.
func _card(picture: Image, name_: String) -> void:
	var used := picture.get_used_rect()
	var wide := ceili(maxi(used.size.x, used.size.y) * 1.06)
	var card := Image.create_empty(wide, wide, false, Image.FORMAT_RGBA8)
	card.blit_rect(picture, used, (Vector2i(wide, wide) - used.size) / 2)
	card.resize(256, 256, Image.INTERPOLATE_LANCZOS)
	card.save_png("res://assets/ui/%s.png" % name_)


func _sheet(file: String, all: PackedStringArray, dances: PackedStringArray) -> void:
	_view.size = CELL
	_view.transparent_bg = false
	RenderingServer.set_default_clear_color(Color("#cfe6fb"))
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(30, 30)
	var snow := StandardMaterial3D.new()
	snow.albedo_color = Color("#b9cbd8")
	plane.material = snow
	ground.mesh = plane
	_view.add_child(ground)
	var sheet := Image.create_empty(CELL.x * MOMENTS.size(), CELL.y * all.size() * dances.size(), false, Image.FORMAT_RGBA8)
	var row := 0
	for species in all:
		for id in dances:
			var who := _penguin(species, 0.0)
			_look(maxf(who.tall(), 1.2) * 1.62, maxf(who.tall(), 1.2) * 0.62)
			who.trick("dance_" + id)
			var now := 0.0
			for i in MOMENTS.size():
				_steps(who, MOMENTS[i] - now)
				now = MOMENTS[i]
				sheet.blit_rect(await _picture(), Rect2i(Vector2i.ZERO, CELL), Vector2i(i * CELL.x, row * CELL.y))
			who.free()
			row += 1
	DirAccess.make_dir_recursive_absolute(file.get_base_dir())
	sheet.save_png(file)
	print("saved %s" % file)


func _look(size: float, middle: float) -> void:
	_camera.size = size
	_camera.position = Vector3(0, middle + 0.9, 8)
	_camera.look_at(Vector3(0, middle, 0))


func _penguin(species: String, turn: float) -> Node3D:
	seed(3)
	var who: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
	who.species = species
	who.playful = false
	_view.add_child(who)
	who.rotation.y = turn
	who.set_process(false)
	who._next_blink = 100.0
	_steps(who, 0.5)
	return who


func _dance(who: Node3D, id: String, until: float) -> void:
	who.trick("dance_" + id)
	_steps(who, until)


## Time goes by for the penguin alone; its sparks are not in the picture.
func _steps(who: Node3D, seconds: float) -> void:
	var count := maxi(1, roundi(seconds * 60.0))
	for i in count:
		who._process(seconds / count)
	for puff in who.find_children("*", "CPUParticles3D", true, false):
		puff.free()


func _picture() -> Image:
	await process_frame
	RenderingServer.force_draw()
	RenderingServer.force_draw()
	var out := _view.get_texture().get_image()
	out.convert(Image.FORMAT_RGBA8)
	return out
