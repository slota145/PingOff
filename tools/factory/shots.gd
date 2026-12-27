extends SceneTree
## Pictures of the factory: tools/factory/shots.gd -- <folder> [what: some of "start built big range windows"] [seed].
## xvfb-run -a -s "-screen 0 1600x720x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/factory/shots.gd -- build/f

var _out := ""
var _game: Node


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	var what := args[1] if args.size() > 1 else "start built big range windows"
	DirAccess.make_dir_recursive_absolute(_out)
	seed(int(args[2]) if args.size() > 2 else 4)
	var save := root.get_node("Save")
	save.path = "user://screenshot_factory.json"
	save.penguins.assign(["kaniek", "chef", "blue", "viking", "robot", "king"])
	save.coins = 900
	if "start" in what:
		save.factory = save._known_factory(null)
		await _open()
		await _shot("01_start", 140)
		_game.hud.choose_tool("belt")
		await _shot("02_belt", 60)
		var path: Array[Vector2i] = [Vector2i(3, 3), Vector2i(4, 3), Vector2i(5, 3), Vector2i(6, 3)]
		_game._path.assign(path)
		_game._build_path()
		_game.hud.choose_tool("")
		await _shot("03_works", 420)
	if "built" in what:
		save.factory = save._known_factory({"stars": 12, "hall": 1, "things": _line(), "made": {"blower": 2}, "seen": true})
		await _open()
		await _shot("10_built", 500)
		_game._goal_wide = 11.0
		_game._goal_center = Vector2(6, 5)
		await _shot("11_near", 60)
		_game._select(_game.works.thing_at(Vector2i(9, 4)))
		await _shot("12_ring", 20)
		if "windows" in what:
			_game._choose_recipe()
			await _shot("13_choice", 20)
			_game.hud.open_recipe("glove")
			await _shot("14_recipe", 20)
			_game.hud.open_grow(1, 12, 900)
			await _shot("15_grow", 20)
			_game.hud.open_news(["lab", "blower"] as Array[String])
			await _shot("16_news", 20)
			_game.hud.close_window()
	if "plan" in what:
		var some := _line().filter(func(one: Array) -> bool: return not one[0] in ["press", "ball"] and not (one[0] == "belt" and one[1] < 6))
		save.factory = save._known_factory({"stars": 4, "hall": 1, "things": some, "seen": true, "orders": [{"what": "blower", "need": 1, "have": 0, "coins": 45, "who": "king"}]})
		await _open()
		await _shot("40_plan", 90)
		_game.hud.choose_tool("press")
		await _shot("41_info", 10)
		_game.hud.choose_tool("tunnel")
		_game._path.assign([Vector2i(3, 8), Vector2i(4, 8), Vector2i(5, 8), Vector2i(6, 8), Vector2i(7, 8)])
		_game._show_path()
		await _shot("42_tunnel", 5)
		_game._dig()
		for one: Array in [["fish", Vector2i(0, 8), 0], ["arm", Vector2i(2, 8), 0], ["belt", Vector2i(8, 8), 0], ["belt", Vector2i(9, 8), 0], ["fork", Vector2i(10, 8), 0], ["belt", Vector2i(10, 7), 3], ["belt", Vector2i(11, 8), 0], ["belt", Vector2i(10, 9), 1],
				["belt", Vector2i(5, 7), 1], ["belt", Vector2i(5, 8), 1], ["belt", Vector2i(5, 9), 1]]:
			_game.works.put(one[0], one[1], one[2])
		_game.hud.choose_tool("fork")
		_game._goal_wide = 13.0
		_game._goal_center = Vector2(6, 7)
		await _shot("43_works", 260)
	if "big" in what:
		save.factory = save._known_factory({"stars": 40, "hall": 3, "things": [], "made": {"blower": 2}, "seen": true})
		await _open()
		await _shot("20_big", 60)
	if "busy" in what:
		var things := _line()
		things.append_array([["fish", 12, 0, 0, ""], ["arm", 12, 2, 1, ""], ["bridge", 12, 4, 0, ""]].slice(0, 2))
		things = things.filter(func(one: Array) -> bool: return not (one[0] == "belt" and one[1] == 8 and one[2] == 0))
		things.append(["fork", 8, 0, 0, ""])
		for y in range(1, 4):
			things.append(["belt", 8, y, 1, ""])
		save.factory = save._known_factory({"stars": 14, "hall": 1, "things": things, "made": {"blower": 2}, "seen": true, "orders": [{"what": "blower", "need": 3, "have": 1, "coins": 16, "who": "king"},
			{"what": "can", "need": 5, "have": 2, "coins": 14, "who": "chef"}, {"what": "snowball", "need": 6, "have": 4, "coins": 16, "who": "viking"}]})
		await _open()
		await _shot("25_busy", 160)
		_game._goal_wide = 15.0
		_game._goal_center = Vector2(17, 5)
		await _shot("26_guests", 10)
	if "range" in what:
		var book: GDScript = load("res://scripts/world/factory/factory_book.gd")
		var made := {}
		for id: String in book.INVENTIONS:
			made[id] = 1
		save.factory = save._known_factory({"stars": 40, "hall": 1, "things": _line(), "made": made, "seen": true})
		await _open()
		_game.open_range()
		await _shot("30_range", 60)
		var i := 31
		for id: String in ["glove", "trumpet", "rainbow", "tickler"] if "late" in what else book.INVENTIONS.keys():
			_game._choose_invention(id)
			for k in 24:
				await process_frame
			_game.field.stand_up()
			for k in 20:
				await process_frame
			_game.field.shoot(Vector3(1.0, 1.4, -7.0))
			await _shot("%d_%s" % [i, id], 9)
			await _shot("%d_%s_b" % [i, id], 14)
			i += 1
	quit()


## Snowball blowers from the snow and the ore to the plate.
func _line() -> Array:
	var out: Array = []
	for one: Array in [["snow", 0, 0], ["ball", 3, 0], ["ore", 0, 4], ["press", 4, 4], ["ore", 0, 7], ["spring", 4, 7], ["lab", 9, 4]]:
		out.append([one[0], one[1], one[2], 0, "blower" if one[0] == "lab" else ""])
	for one: Array in [["arm", 2, 0, 0], ["arm", 5, 0, 0], ["arm", 2, 4, 0], ["belt", 3, 4, 0], ["arm", 6, 4, 0], ["arm", 2, 7, 0], ["belt", 3, 7, 0], ["arm", 6, 7, 0], ["arm", 11, 4, 0], ["belt", 12, 4, 0], ["belt", 13, 4, 0]]:
		out.append([one[0], one[1], one[2], one[3], ""])
	for x in range(6, 9):
		out.append(["belt", x, 0, 0, ""])
	for y in range(0, 3):
		out.append(["belt", 9, y, 1, ""])
	out.append(["belt", 9, 3, 1, ""])
	for x in range(7, 9):
		out.append(["belt", x, 4, 0, ""])
		out.append(["belt", x, 7, 0, ""])
	out.append(["belt", 9, 7, 3, ""])
	out.append(["belt", 9, 6, 3, ""])
	return out


func _open() -> void:
	change_scene_to_file("res://scenes/factory.tscn")
	await process_frame
	await process_frame
	await process_frame
	_game = current_scene


func _shot(name_: String, frames: int) -> void:
	# time goes by without drawing: only the rules and the penguins
	if _game.state == "build":
		for i in frames - 4:
			_game.works.step(1.0 / 30.0)
			_game.yard.frame(1.0 / 30.0)
		for i in 40:
			_game._marks(1.0 / 30.0)
			_game._center = _game._goal_center
			_game._wide = _game._goal_wide
		frames = 4
	for i in frames:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [_out, name_])
	print(name_)
