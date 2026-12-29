extends SceneTree
## Pictures of the shows that tell what a penguin can do in the snowball battle (battle_demo.gd, battle_about.gd):
##   godot --path . --fixed-fps 30 --resolution 1600x720 -s res://tools/battle_about.gd -- <folder> <species>[:throw|star|gadget][@seconds] ... [choose]

func _initialize() -> void:
	_run()


func _run() -> void:
	RenderingServer.render_loop_enabled = false  # only what is saved is drawn; run it with --fixed-fps 30
	await process_frame
	var words := OS.get_cmdline_user_args()
	var save := root.get_node("Save")
	save.open_everything()
	save.coins = 5000
	DirAccess.make_dir_recursive_absolute(words[0])
	var scene: Node = (load("res://scenes/battle.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	await process_frame
	for word in words.slice(1):
		var moment := word.get_slice("@", 1).to_float() if "@" in word else 1.6
		var who := word.get_slice("@", 0)
		if scene.state != "choose":
			scene._told()
			await _until(scene, "choose")
		if who == "choose":
			await _wait(1.0)
			await _shot(words[0] + "/choose.png")
			continue
		var kinds: Array[String] = ["throw", "star", "gadget"]
		if ":" in who:
			kinds = [who.get_slice(":", 1)]
			who = who.get_slice(":", 0)
		var others: Array = (load("res://scripts/core/catalog.gd").RARITY as Dictionary).keys().filter(func(id: String) -> bool: return id != who)
		scene.team = [who, others[0], others[1]] as Array[String]
		scene.tell(kinds[0])
		await _until(scene, "show")
		await _wait(0.6)
		for kind in kinds:
			scene.hud.about.turn(kind)
			scene.demo.show(kind)
			while scene.demo.age < moment + (0.7 if who == "ninja" and kind == "gadget" else 0.0):
				await process_frame
			await _shot("%s/%s_%s.png" % [words[0], who, kind])
	quit()


func _until(scene: Node, state: String) -> void:
	while scene.state != state:
		await process_frame


func _wait(seconds: float) -> void:
	await create_timer(seconds).timeout


func _shot(path: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	root.get_texture().get_image().save_png(path)
