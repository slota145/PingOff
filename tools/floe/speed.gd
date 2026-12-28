extends SceneTree
## How long one frame of the big island takes without drawing, in parts of the round: tools/floe/speed.gd [-- seed]
## godot --headless --path . --fixed-fps 30 -s res://tools/floe/speed.gd

const PART := 8.0


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var seed_ := int(args[0]) if args.size() > 0 else 3
	root.get_node("Save").set("path", "user://floe_speed.json")
	root.get_node("Save").floe.mode = "last"
	seed(seed_)
	change_scene_to_file("res://scenes/floe.tscn")
	await process_frame
	await process_frame
	var floe: Node = current_scene
	floe.start(seed_)
	floe.robot = true
	var next := PART
	var frames := 0
	var most := 0
	var begun := Time.get_ticks_usec()
	var last := begun
	while not floe.game.over and floe.game.time < 80.0:
		await process_frame
		var now := Time.get_ticks_usec()
		most = maxi(most, now - last)
		last = now
		frames += 1
		if floe.game.time > next:
			var seen: int = floe.actors.filter(func(one: Node3D) -> bool: return one.visible).size()
			print("%3d s: %.2f ms a frame (most %.1f), %d penguins there, %d seen" % [next, (now - begun) / 1000.0 / frames, most / 1000.0, floe.game.people_left(), seen])
			next += PART
			frames = 0
			most = 0
			begun = now
	quit()
