extends SceneTree
## Pictures of the hug game while the computer plays: tools/hugs/shots.gd -- <folder> [land:<id>] [who:<species>] [friend:<species>] [all:<level>] <picture ...>
## A picture: start, a second of the round (12, 60, 140 ...), cards, super, giant:<seconds after it came>, won, end, lands, parts. all: every power at this level.
## xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/hugs/shots.gd -- /tmp/p start 20 60 cards

var _folder := ""


func _initialize() -> void:
	_go.call_deferred()


func _shot(name_: String) -> void:
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [_folder, name_])
	print(name_, ": draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), ", triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))


func _skip(scene: Node3D, until: float) -> void:
	var play: RefCounted = scene.get("play")
	var brain: RefCounted = scene.get("brain")
	while float(play.get("time")) < until and not play.get("over") and scene.get("state") == "run":
		brain.call("lead", play, 1.0 / 30.0)
		play.set("hearts", play.get("most_hearts"))
		play.call("step", 1.0 / 30.0)
	scene.get_node("Hud").call("show_powers", play)


func _frames(count: int) -> void:
	for i in count:
		await process_frame


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_folder = args[0]
	DirAccess.make_dir_recursive_absolute(_folder)
	root.size = Vector2i(1280, 720)
	await _frames(3)
	var save: Node = root.get_node("Save")
	save.set("path", "user://hugs_shots.save")
	save.set("penguins", (load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map().RARITY.keys() as Array[String])
	save.set("coins", 640)
	var record: Dictionary = save.get("hugs")
	record.best = 312
	record.wins = {"meadow": 3}
	record.lands = ["meadow", "fair", "candy", "beach", "room", "moon"]
	record.parts = {"strong": 2, "heart": 1}
	var script: GDScript = load("res://scripts/world/hugs.gd")
	var all := 0
	var wishes: Array[String] = []
	for wish: String in args.slice(1):
		if wish.begins_with("land:"):
			record.land = wish.substr(5)
		elif wish.begins_with("who:"):
			script.set("favourite", wish.substr(4))
		elif wish.begins_with("friend:"):
			record.friend = true
			record.buddy = wish.substr(7)
		elif wish.begins_with("all:"):
			all = int(wish.substr(4))
		else:
			wishes.append(wish)
	record.wins = {}
	seed(5)
	var scene: Node3D = (load("res://scenes/hugs.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	await _frames(12)
	var hud: Node = scene.get_node("Hud")
	var play: RefCounted = scene.get("play")
	for wish in wishes:
		if wish == "start":
			await _shot("start")
			continue
		if wish in ["lands", "parts"]:
			hud.call("open_" + wish)
			await _frames(12)
			await _shot(wish)
			hud.call("close_window")
			await _frames(2)
			continue
		scene.set("robot", true)
		if scene.get("state") == "choose":
			scene.call("start")
		if all > 0:
			for id: String in (load("res://scripts/world/hugs/hugs_book.gd") as GDScript).get_script_constant_map().POWERS:
				play.get("powers")[id] = all
			hud.call("show_powers", play)
		if wish in ["cards", "super"]:
			_skip(scene, 25.0)
			scene.set("robot", false)
			if wish == "super":
				play.get("powers")["orbit"] = 5
				play.get("boosts")["speed"] = 1
			play.set("waiting", 1)
			await _frames(30)
			await _shot(wish)
			hud.call("close_cards")
			play.set("waiting", 0)
		elif wish.begins_with("chest:"):  # chest:<how many powers, 4 = the golden one>:<frame>,<frame> ...
			_skip(scene, 40.0)
			scene.set("robot", false)
			var many := int(wish.get_slice(":", 1))
			play.set("_poor", 0)
			play.set("chests", 5)
			while true:  # until there are so many in it
				play.set("prize", {})
				play.call("_draw_prize", many == 4, 9)
				if many == 4 or (play.get("prize").cards as Array).size() == many:
					break
			var frame := 0
			for at: String in wish.get_slice(":", 2).split(","):
				await _frames(int(at) - frame)
				frame = int(at) + 4
				await _shot("chest_%d_%s" % [many, at])
			play.call("prize_over")
			hud.call("close_prize")
		elif wish.begins_with("row:"):  # row:<second>:<how many>: one picture after another, to see how things move
			_skip(scene, float(wish.get_slice(":", 1)) - 0.5)
			await _frames(15)
			for i in int(wish.get_slice(":", 2)):
				await _shot("row_%02d" % i)
		elif wish.begins_with("giant:"):
			_skip(scene, 150.2)
			for i in int(float(wish.substr(6)) * 30.0):
				play.set("hearts", play.get("most_hearts"))
				await process_frame
			await _shot(wish.replace(":", "_"))
		elif wish == "won":
			_skip(scene, 151.5)
			var giant: RefCounted = play.get("giant")
			await _frames(20)
			play.call("hurt", giant, 99999.0, Vector2.ZERO)
			for i in 6:
				await _frames(26)
				await _shot("won_%d" % i)
		elif wish == "end":
			_skip(scene, maxf(70.0, play.get("time") + 1.0))
			await _frames(10)
			play.set("hearts", 1)
			play.set("safe", 0.0)
			scene.set("robot", false)
			for i in 7:
				await _frames(28)
				await _shot("end_%d" % i)
		else:
			_skip(scene, float(wish) - 1.2)
			while float(play.get("time")) < float(wish) and scene.get("state") == "run":
				await process_frame
			print(wish, " s: ", (play.get("foes") as Array).size(), " snowmen, level ", play.get("level"))
			await _shot("t_%03d" % int(wish))
	quit()
