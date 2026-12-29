extends SceneTree
## A picture of the ghost of the best drive: records a drive of the computer, then races against it.
## tools as usual: -- <folder> [track]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var where := args[1] if args.size() > 1 else "town"
	root.get_node("Save").path = "user://screenshot_kart_ghost.json"
	var kart: GDScript = load("res://scripts/world/kart.gd")
	kart.where = where
	var file := "user://kart_ghost_%s.dat" % where
	var track := KartTrack.new(where)
	var way := PackedVector3Array()
	for i in 700:
		var s := -8.0 + maxf(0.0, i * 0.1 - 0.6) * 28.0
		var at := track.at(s, 1.8)
		var along := track.way_at(s)
		way.append(at)
		way.append(Vector3(atan2(along.x, along.y), 0.0, 0.0))
	var ghost: Node3D = (load("res://scripts/world/kart/kart_ghost.gd") as GDScript).new()
	root.add_child(ghost)
	ghost.set_up(where)
	var who := Node3D.new()
	root.add_child(who)
	for i in range(0, way.size(), 2):
		who.position = way[i]
		who.rotation = way[i + 1]
		for k in 3:
			ghost.go((i / 2 * 3 + k) / 30.0, who, Vector3.ZERO)
	ghost.done(69.0, "king", "fish")
	ghost.free()
	who.free()
	change_scene_to_file("res://scenes/kart.tscn")
	for i in 4:
		await process_frame
	var game := current_scene
	game.robot = true
	await _shoot(args[0], "choose")
	game.start()
	for shot in 3:
		root.disable_3d = true
		for i in [210, 40, 60][shot]:
			await process_frame
		root.disable_3d = false
		for i in 4:
			await process_frame
		await _shoot(args[0], "ghost_%d" % shot)
	DirAccess.remove_absolute(file)
	quit()


func _shoot(folder: String, name_: String) -> void:
	await process_frame
	DirAccess.make_dir_recursive_absolute(folder)
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, name_])
