extends SceneTree
## Pictures of the game of the heroes (under Vulkan): tools/hero/shots.gd -- <folder> [who=<penguin>] [fish=<how many found>] <what> ...
## choose, card:<hero>, or a ride: <hero>:<frames>[:<x,y,z,turn in degrees>][:<word>,...]   words: hold, still, left, right, power (pressed at the end), stand, down,
## swing (lets go and pulls by itself), row (a picture every 12 frames), fast (already at full speed), side (seen from the side), weigh (triangles and draws)

var scene: Node
var folder := ""
var number := 0
var fish := 12
var who := "kaniek"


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
	save.set("hero", {"found": names.slice(names.size() - fish), "hero": hero, "stars": {}})
	save.set("penguins", ["kaniek", "king", "chef", who])
	(load("res://scripts/world/hero.gd") as GDScript).set("favourite", who)
	scene = (load("res://scenes/hero.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	current_scene = scene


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
		if what.begins_with("fish="):
			fish = int(what.substr(5))
			continue
		var parts := what.split(":")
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
		await _ride(what, parts)
	quit()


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
	if "fast" in words:
		body.set("speed", (body.call("front") as Vector3) * 50.0)
		body.set("_eager", 3.0)
	var swinging := "swing" in words
	pad.set("stick", Vector2.ZERO if "stand" in words else Vector2(-0.8 if "left" in words else 0.8 if "right" in words else 0.0, -0.8 if "left" in words or "right" in words else -1.0))
	if not "stand" in words:
		scene.call("_see", 1.0)
		body.call("tap")
	pad.set("holding", "hold" in words or swinging)
	pad.set("down", "down" in words)
	for k in int(parts[1]):
		if swinging and body.get("state") == "air" and float((body.get("speed") as Vector3).y) < 4.0:
			body.call("tap")
		if "side" in words:
			scene.set("around", float(body.get("turn")) + 1.9)
			pad.set("idle", 0.0)
		await process_frame
		if "row" in words and k % 12 == 11:
			await _shot("%s_%03d" % [parts[0], k])
	if "power" in words:
		scene.call("_power")
		await _wait(8)
	await _shot(what)
	if "weigh" in words:
		print(what, " triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
