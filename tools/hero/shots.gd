extends SceneTree
## Pictures of the game of the heroes (under Vulkan): tools/hero/shots.gd -- <folder> [who=<penguin>] [fish=<how many found>] <what> ...
## film:<robot>[:<frames between the pictures>[:<from>[:<to>[:weigh]]]], choose, card:<hero>, or a ride: <hero>:<frames>[:<x,y,z,turn in degrees>][:<word>,...]   words: robot-beast[-<robot>], robot-machine[-<robot>], robots (their faces), call (the robot comes), shift (changes its shape), quiet (no tap at first), hold, still, left, right, power (pressed at the end; soon: six more pictures right after it), stand, down,
## foe-<mors|frost|gull>[-<prank>|open[-<parts gone>]] (right in front of a great foe), foe:<id>:<come|end>[:<frames between the pictures>] = its films
## swing (lets go and pulls by itself), row (a picture every 12 frames), fast (already at full speed), side (seen from the side), weigh (triangles and draws)

var scene: Node
var folder := ""
var number := 0
var fish := 12
var helps := 9
var who := "kaniek"
var fame := 0
var medal := 1
var trail := ""
var gems := 5


func _initialize() -> void:
	_go.call_deferred()


func _wait(frames: int) -> void:
	for k in frames:
		await process_frame


func _shot(name: String) -> void:
	RenderingServer.render_loop_enabled = true
	await _wait(3)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg("%s/%02d_%s.jpg" % [folder, number, name.replace(":", "_").left(40)], 0.9)
	number += 1
	RenderingServer.render_loop_enabled = false


func _open(hero: String) -> void:
	if is_instance_valid(scene):
		scene.free()
	var save := root.get_node("Save")
	var book := load("res://scripts/world/hero/hero_book.gd") as GDScript
	var names: Array = (book.get_script_constant_map()["FISH"] as Dictionary).keys()
	save.set("hero", {"found": names.slice(names.size() - fish), "hero": hero, "stars": {}, "helps": helps, "gems": (book.get_script_constant_map()["CRYSTALS"] as Dictionary).keys().slice(0, gems), "fame": fame, "medal": medal, "trail": trail})
	save.set("penguins", ["kaniek", "king", "chef", who])
	(load("res://scripts/world/hero.gd") as GDScript).set("favourite", who)
	scene = (load("res://scenes/hero.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	current_scene = scene


static func _place(text: String) -> Vector3:
	var n := text.split_floats(",")
	return Vector3(n[0], n[1], n[2])


static func parts_of(what: String, name_: String) -> bool:
	return what.begins_with(name_ + ":")


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	folder = args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	root.get_node("Save").set("path", "user://shots.json") if "path" in root.get_node("Save") else null
	RenderingServer.render_loop_enabled = false
	for what in args.slice(1):
		if what.begins_with("who="):
			who = what.substr(4)
			continue
		if what.begins_with("medal="):  # how many badges there are already
			medal = int(what.substr(6))
			fame = 0
			for k in range(1, medal):
				fame += (load("res://scripts/core/catalog.gd") as GDScript).call("sea_rank_need", k)
			continue
		if what.begins_with("trail="):
			trail = what.substr(6)
			continue
		if what == "fame":  # the window behind the badge
			_open("captain")
			await _wait(8)
			scene.get("hud").call("open_fame")
			await _wait(12)
			await _shot("fame")
			continue
		var parts := what.split(":")
		if parts_of(what, "see"):  # see:<hero>:<eye x,y,z>:<what to look at x,y,z>[:<the hero stands at x,y,z>]: the proud city from anywhere
			_open(parts[1])
			await _wait(4)
			var body: RefCounted = scene.get("game").get("body")
			if parts.size() > 4:
				body.set("at", _place(parts[4]))
			await _wait(110)
			scene.set_process(false)
			var camera: Camera3D = scene.get("camera")
			camera.look_at_from_position(_place(parts[2]), _place(parts[3]))
			for k in 20:
				scene.get("view").call("show_at", 0.033, camera.global_position)
			scene.get("town").call("follow", camera.global_position)
			scene.get("hud").hide()
			await _shot("see")
			continue
		if parts_of(what, "promote"):  # promote:<frames>: the next badge comes in the city
			_open("captain")
			await _wait(8)
			scene.call("start")
			root.get_node("Save").get("hero")["fame"] = fame + 40
			scene.set("_medals", 0.0)
			await _wait(int(what.split(":")[1]))
			await _shot(what)
			continue
		if what.begins_with("helps="):
			helps = int(what.substr(6))
			continue
		if what.begins_with("gems="):
			gems = int(what.substr(5))
			continue
		if what.begins_with("fish="):
			fish = int(what.substr(5))
			continue
		if parts[0] == "choose":
			_open("captain")
			await _wait(50)
			await _shot("choose")
			continue
		if parts[0] == "card":
			_open("captain")
			await _wait(20)
			scene.call("start")
			scene.set("_new", parts[1])
			scene.set("_rest", 0.1)
			await _wait(80)
			await _shot(what)
			continue
		if parts[0] == "film":  # film:<robot>[:<frames between the pictures>[:<from>[:<to>[:weigh]]]]
			await _film(parts)
			continue
		if parts[0] == "foe":
			await _foe(parts)
			continue
		await _ride(what, parts)
	quit()


func _foe(parts: PackedStringArray) -> void:
	_open("captain")
	await _wait(6)
	var foes: RefCounted = scene.get("game").get("villains")
	var body: RefCounted = scene.get("game").get("body")
	body.set("at", Vector3(56, 0.2, 100))
	scene.call("start")
	await _wait(4)
	foes.call("call_in", parts[1], Vector3(56, 0, 56))
	if parts[2] == "end":
		await _wait(3)
		scene.get("_film").call("skip")
		await _wait(30)
		for part: RefCounted in foes.get("now").get("parts"):
			part.set("health", 0.1)
			part.set("safe", 0.0)
			foes.call("hit", part, "dash")
	var every := int(parts[3]) if parts.size() > 3 else 12
	await _wait(2)
	var k := 0
	while scene.get("state") == "film":
		await process_frame
		k += 1
		if k % every == 0:
			await _shot("foe_%s_%03d" % [parts[1], k])
			k += 3
			if "weigh" in parts:
				print(k, " triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	await _wait(20)
	await _shot("after")


func _film(parts: PackedStringArray) -> void:
	_open("captain")
	await _wait(6)
	scene.call("start")
	await _wait(4)
	scene.call("_call", parts[1])
	var every := int(parts[2]) if parts.size() > 2 else 12
	var first := int(parts[3]) if parts.size() > 3 else 0
	var last := int(parts[4]) if parts.size() > 4 else 9999
	var k := 0
	while k < first and scene.get("state") == "film":  # quickly on to the first picture
		scene.get("_film").call("step", 1.0 / 30.0)
		k += 1
	while scene.get("state") == "film" and k < last:
		await process_frame
		k += 1
		if k % every == 0 and k >= first:
			await _shot("film_%03d" % k)
			k += 3
			if "weigh" in parts:
				print(k, " triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	if last == 9999:
		await _wait(20)
		await _shot("after")


func _ride(what: String, parts: PackedStringArray) -> void:
	_open(parts[0])
	await _wait(6)
	var body: RefCounted = scene.get("game").get("body")
	var pad: Control = scene.get("hud").get("pad")
	var words: PackedStringArray = []
	for part in parts.slice(2):
		if part.contains(",") and part.split(",")[0].is_valid_float():
			var n := part.split(",")
			body.set("at", Vector3(float(n[0]), float(n[1]), float(n[2])))
			body.set("turn", deg_to_rad(float(n[3])))
			body.set("_heading", deg_to_rad(float(n[3])))
		else:
			words = part.split(",")
	scene.call("start")
	var deeds: RefCounted = scene.get("game").get("deeds")
	for word in words:
		if word.begins_with("deed-"):  # deed-<kind>[-with]: right beside somebody who needs help
			deeds.set("_next", ["kitten", "gang", "balloon", "fire", "granny"].find(word.get_slice("-", 1)) + (5 if "crowd" in words else 0))
			deeds.call("_begin", 60.0, 200.0)
			for deed: RefCounted in (deeds.get("deeds") as Array).slice(-1):
				if deed.get("kind") != word.get_slice("-", 1):
					continue
				var to: Vector3 = (deed.get("gang")[0] as RefCounted).get("at") if deed.get("kind") == "gang" else deed.get("at")
				var side := Vector3(0, 0, 11)
				if deed.get("kind") == "gang":
					var pick := int(word.get_slice("-", 2)) if word.get_slice_count("-") > 2 else 0
					var first: RefCounted = deed.get("gang")[pick]
					to = first.get("at")
					side = to - (first.get("block") as Vector3)
					side = Vector3(side.x, 0, side.z).normalized() * 9.0
				body.set("at", to if word.ends_with("with") else to + side + Vector3(0, 1.0, 0))
				if "crowd" in words:  # behind all of them, in the street
					var last: RefCounted = (deed.get("gang") as Array)[1]
					var ahead_ := Vector3(sin(float(last.get("turn"))), 0, cos(float(last.get("turn"))))
					side = -ahead_ * 17.0 + Vector3(0, 0, 0)
					body.set("at", (last.get("at") as Vector3) + side + Vector3(0, 0.2, 0) + ((last.get("at") as Vector3) - (last.get("block") as Vector3)).slide(Vector3.UP).slide(ahead_).normalized() * 3.0)
				var turn := atan2(-side.x, -side.z)
				body.set("turn", turn)
				body.set("_heading", turn)
				scene.set("around", turn)
				break
	for word in words:
		if word.begins_with("foe-"):
			var foes: RefCounted = scene.get("game").get("villains")
			var id := word.get_slice("-", 1)
			(foes.get("wins") as Dictionary)[id] = 1
			foes.call("call_in", id, (body.get("at") as Vector3) + (body.call("front") as Vector3) * 45.0)
			var now: RefCounted = foes.get("now")
			now.set("turn", float(body.get("turn")) + PI)
			for k in 60:
				foes.call("step", 1.0 / 30.0)
			now.set("state", "walk")
			if word.count("-") > 2:
				for k in int(word.get_slice("-", 3)):
					var part: RefCounted = now.get("parts")[k]
					part.set("health", 0.1)
					part.set("safe", 0.0)
					foes.call("hit", part, "dash")
			if word.count("-") > 1:
				var what_ := word.get_slice("-", 2)
				for k in 12:
					foes.call("_go", "open" if what_ == "open" else "aim")
					if what_ in ["open", now.get("prank")]:
						break
					(foes.get("marks") as Array).clear()
	if "fast" in words:
		body.set("speed", (body.call("front") as Vector3) * 50.0)
		body.set("_eager", 3.0)
	for word in words:
		if word.begins_with("robot-"):  # robot-beast, robot-machine[-<robot>]: sits in the robot already
			var id := word.get_slice("-", 2) if word.count("-") > 1 else "spider"
			scene.get("view").get("actor").call("summon", id, 0.1)
			body.call("board", id)
			pad.set("robot", id)
			if bool(body.get("machine")) != word.begins_with("robot-machine"):
				body.call("shift")
			scene.get("view").get("actor").call("boarded")
			scene.get("view").get("actor").get("robot").set("shape", 1.0 if word.begins_with("robot-machine") else 0.0)
	if "call" in words:
		scene.get("game").call("call_robot", scene.get("hud").get("pad").get("robot"))
	if "robots" in words:  # the faces of all robots
		scene.call("_robot")
	var swinging := "swing" in words
	pad.set("stick", Vector2.ZERO if "stand" in words else Vector2(-0.8 if "left" in words else 0.8 if "right" in words else 0.0, -0.8 if "left" in words or "right" in words else -1.0))
	if "quiet" in words:
		scene.call("_see", 1.0)
	elif not "stand" in words:
		scene.call("_see", 1.0)
		body.set("wish", Vector2(sin(float(body.get("turn"))), cos(float(body.get("turn")))) if "stand" not in words else Vector2.ZERO)
		body.call("tap")
	for word in words:
		if word.begins_with("look"):  # look-0.6 = up, look0.6 = down
			scene.set("steep", float(word.substr(4)))
	pad.set("holding", "hold" in words or swinging)
	pad.set("down", "down" in words)
	for k in int(parts[1]):
		if swinging and body.get("state") == "air" and float((body.get("speed") as Vector3).y) < 4.0:
			body.call("tap")
		if "side" in words:
			scene.set("around", float(body.get("turn")) + 1.9)
			pad.set("idle", 0.0)
		if "shift" in words and k == 6:
			scene.call("_robot")
		await process_frame
		if "row" in words and k % 12 == 11:
			await _shot("%s_%03d" % [parts[0], k])
	for word in words:
		if word.begins_with("might"):  # might[<frames between shots>]: the button held down, then let go
			var gap := maxi(1, int(word.substr(5)))
			pad.call("_touch", 9, pad.call("power_at"))
			await _wait(44)
			await _shot(parts[0] + "_held")
			if pad.get("streaming"):
				await _wait(12)
				await _shot(parts[0] + "_stream")
			pad.call("_release", 9)
			for k in 5:
				await _wait(gap)
				await _shot("%s_%d" % [parts[0], k])
	if "power" in words:
		scene.call("_power")
		if "soon" in words:
			RenderingServer.render_loop_enabled = true
			for k in 6:
				await process_frame
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_jpg("%s/%02d_soon_%d.jpg" % [folder, number, k], 0.9)
		await _wait(8)
	await _shot(what)
	if "weigh" in words:
		print(what, " triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		for hide: String in ["folk", "surf", "actor"]:
			scene.get("view").get(hide).set("visible", false)
			await _wait(3)
			await RenderingServer.frame_post_draw
			print("  without ", hide, " ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
