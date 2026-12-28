extends SceneTree
## Pictures of what is new on the bigger island: fun_shots.gd -- <folder> <what ...>
## choose2, choose3, solo, or places: wheel carousel tower chute bouncy gate volcano geyser spring crater space service rocket tunnel sledge drive swim map

## [where one stands, where one looks (degrees, 0 = +z), up and down]
const SPOTS: Dictionary[String, Array] = {"park": [-80, -9, 265, -0.1], "wheel": [-100, -8, 190, 0.22], "carousel": [-103, -7, 250, 0.0], "tower": [-90, -17, 146, 0.1], "bouncy": [-93, 11, 190, 0.0], "ride": [-109, -6, 60, 0.0],
	"volcano": [64, 47, 110, 0.1], "geyser": [70, 53, 60, 0.0], "spring": [66, 46, 235, -0.1], "crater": [88, 43, 180, -0.3], "hut": [78, 52, 250, 0.0], "space": [78, -37, 130, 0.1], "service": [92, -46, 120, 0.15], "tunnel": [79, -40.5, 110, 0.0], "pad": [100, -40, 200, 0.05],
	"bridge": [-61, -6, 262, 0.0], "wide": [40, 30, 80, 0.05]}

var out_ := ""
var floe: Node


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	out_ = args[0]
	DirAccess.make_dir_recursive_absolute(out_)
	var save := root.get_node("Save")
	save.path = "user://screenshot_floe_fun.json"
	for one: String in ["kaniek", "chick", "king", "ninja", "viking"]:
		if not one in save.penguins:
			save.penguins.append(one)
	for what in args.slice(1):
		save.floe.pals = 2 if what == "choose2" else 3
		save.floe.mode = "solo" if what == "solo" else "last"
		root.disable_3d = true
		change_scene_to_file("res://scenes/floe.tscn")
		await process_frame
		await process_frame
		await process_frame
		floe = current_scene
		if what in ["choose2", "choose3", "solo"]:
			await _shot(what, 30)
			continue
		floe.start(5)
		await process_frame
		var game: FloeRound = floe.game
		for i in game.fighters.size():  # the others are far away
			var who := game.fighters[i]
			who.state = "play"
			who.at = Vector3(-10 + i, 0, 20)
			who.floor = true
			who.at.y = game.land.ground(who.ground_at(), 30.0)
		game.whale = game.whale_long + 45.0
		if what in SPOTS:
			var spot: Array = SPOTS[what]
			_put(Vector2(spot[0], spot[1]), spot[2], spot[3])
			await _shot(what, 25)
		elif what == "chute":
			game.me.at = game.land.lifts[0].to
			game.me.floor = true
			for i in 4:
				await _shot("chute_%d" % i, 18)
		elif what == "spout":
			_put(Vector2(68, 34.4), 180, -0.1)
			Input.action_press("ui_up")
			for i in 4:
				await _shot("spout_%d" % i, 22)
			Input.action_release("ui_up")
		elif what == "rocket":
			_put(Vector2(84, -38), 155, 0.15)
			game.rocket = 0.0
			game.rocket_started.emit()
			for i in 4:
				await _shot("rocket_%d" % i, 38)
		elif what == "sledge":
			var one := game.sledges[1]
			_put(Vector2(one.at.x - 1.5, one.at.z - 1.8), 30, -0.15)
			for i in [1, 2]:
				game.fighters[i].at = game.me.at + Vector3(-1.0 - i, 0, -1.5)
			await _shot("sledge_0", 25)
			floe._on_ride()
			for i in 3:
				Input.action_press("ui_up")
				await _shot("sledge_%d" % (i + 1), 28)
			Input.action_release("ui_up")
		elif what == "glow":  # friends blue, foes red: near, in the middle, far
			_put(Vector2(16, -26), 100, -0.05)
			var from: Vector3 = game.me.at
			var places: Array[Vector3] = [Vector3(5, 0, -1.6), Vector3(9, 0, 2.2), Vector3(7, 0, 0.6), Vector3(13, 0, -1.0), Vector3(21, 0, 2.5), Vector3(30, 0, -1.5)]
			for i in places.size():
				var one: FloeFighter = game.fighters[i + 1]
				one.at = from + places[i]
				one.at.y = game.land.ground(Vector2(one.at.x, one.at.z), 60.0)
				one.state = "play"
				one.yaw = -1.2 if i > 1 else 1.4
			await _shot("glow", 4)
		elif what == "catfish":
			_put(Vector2(16, -26), 100, -0.05)
			game.me.bag = [{"kind": "catfish", "rarity": 2, "load": 5.0}]
			game.me.hand = 0
			game.fighters[5].at = game.me.at + Vector3(11, 0.5, 1.5)
			for i in 3:
				floe.hud.pad.firing = true
				await _shot("catfish_%d" % i, 16)
	quit()


func _put(at: Vector2, turn: float, lift: float) -> void:
	var me: FloeFighter = floe.game.me
	me.at = Vector3(at.x, floe.game.land.ground(at, 60.0), at.y)
	me.floor = true
	me.move = Vector3.ZERO
	floe.look = deg_to_rad(turn)
	me.yaw = floe.look
	floe.lift = lift
	floe._camera(1.0)


func _shot(name: String, frames: int) -> void:
	for i in frames:
		root.disable_3d = i < frames - 1
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_ + "/" + name + ".png")
	root.disable_3d = true
	print("%s: %d triangles, %d draws" % [name, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
