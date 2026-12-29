extends SceneTree
## The screen of the snowball battle: choosing, the round with a full gadget, with a used one, the golden star ready.
## godot --path . --fixed-fps 30 -s res://tools/battle_shots.gd -- <folder> [species]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var species := args[1] if args.size() > 1 else "kaniek"
	root.size = Vector2i(1600, 720)
	seed(5)
	var save: Node = root.get_node("Save")
	save.path = "user://battle_shots.json"
	save.penguins.assign(load("res://scripts/core/catalog.gd").RARITY.keys())
	save.battle.seen = true
	save.battle.pressed = true
	save.coins = 300
	change_scene_to_file(root.get_node("Game").BATTLE)
	await _wait(5)
	var scene := current_scene
	scene.choose(species)
	await _wait(40)
	_save(args[0], "choose")
	scene.start(7, 1)
	scene._age = 1.4
	await _wait(45)
	_save(args[0], "ready")
	var me: Object = scene.battle.fighters[0]
	scene.battle.use_gadget(me, Vector2(3, 0))
	scene.battle.use_star(me, Vector2(3, 0), 3.0)
	await _wait(8)
	me.star = 0.6
	me.golden = 1
	await _wait(60)
	_save(args[0], "used")
	me.golden = 2
	me.star = 1.0
	save.battle.pressed = false
	me.gadget.charge = 1.0
	scene._threw = true
	scene.battle.fighters[3].at = me.at + Vector2(2.5, 0.2)
	await _wait(12)
	_save(args[0], "golden")
	quit()


func _wait(frames: int) -> void:
	root.disable_3d = true
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw


func _save(folder: String, what: String) -> void:
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, what])
