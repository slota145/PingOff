extends SceneTree
## Pictures of changing a launcher for one that lies on the snow: tools/floe/swap_shots.gd -- <folder>   (needs --fixed-fps 30)


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	var save := root.get_node("Save")
	save.path = "user://screenshot_swap.json"
	save.floe.mode = "team"
	save.floe.rounds = 5
	seed(5)
	change_scene_to_file("res://scenes/floe.tscn")
	await process_frame
	await process_frame
	var floe: Node = current_scene
	floe.map = "castle"
	floe.start(3)
	root.disable_3d = true
	for i in 130:
		await process_frame
	var game: Object = floe.game
	var me: Object = floe.me
	me.bag.clear()
	for one: Array in [["sling", 0], ["crank", 1]]:
		game.take(me, {"what": "gun", "kind": one[0], "rarity": one[1]})
	game.drop_loot({"what": "gun", "kind": "fish", "rarity": 0}, me.ground_at() + Vector2(sin(floe.look), cos(floe.look)) * 1.7, me.at.y)
	for k in 2:
		for i in 40:
			me.life = 100.0
			root.disable_3d = i < 34
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/swap_%d_%d.png" % [out, root.size.x, k])
		floe._on_swap()
	quit()
