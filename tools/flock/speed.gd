extends SceneTree
## Where the time of a frame goes (without drawing): tools/flock/speed.gd
## godot --headless --path . --fixed-fps 30 -s res://tools/flock/speed.gd


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	await process_frame
	(root.get_node("Save") as Node).set("path", "user://flock_speed.save")
	var scene: Node3D = (load("res://scenes/flock.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	await process_frame
	scene.call("start")
	scene.set_process(false)
	var run: RefCounted = scene.get("run")
	var brain: RefCounted = scene.get("brain")
	var parts := {"brain": 0, "rules": 0, "view": 0, "world": 0}
	var most := {"brain": 0, "rules": 0, "view": 0, "world": 0}
	var n := 0
	while float(run.get("time")) < 60.0:
		for what: String in parts:
			var from := Time.get_ticks_usec()
			match what:
				"brain":
					brain.call("lead", run, 0.0333)
				"rules":
					run.call("step", 0.0333)
				"view":
					scene.get("view").call("frame", 0.0333)
				"world":
					scene.get("world").call("frame", run.get("s"), 0.0333)
			var took := Time.get_ticks_usec() - from
			parts[what] += took
			most[what] = maxi(most[what], took)
		n += 1
		if n % 450 == 0:
			var all := ""
			for what: String in parts:
				all += "%s %.2f ms (most %.1f)  " % [what, parts[what] / 450.0 / 1000.0, most[what] / 1000.0]
				parts[what] = 0
				most[what] = 0
			print("%d penguins: %s" % [run.call("count"), all])
	quit()
