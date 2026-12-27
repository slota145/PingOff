extends SceneTree
## Pictures of choosing a penguin in every game, with the list closed and open.
## xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --fixed-fps 30 -s res://tools/lists.gd -- <folder>


func _initialize() -> void:
	_shoot.call_deferred()


func _wait(frames: int) -> void:
	root.disable_3d = true
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame


func _shoot() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	var save := root.get_node("Save")
	save.path = "user://lists.json"
	save.penguins.assign(load("res://scripts/core/catalog.gd").RARITY.keys())
	save.coins = 300
	for one: String in ["slide", "race", "battle", "floe", "football", "kart"]:
		change_scene_to_file("res://scenes/%s.tscn" % one)
		await _wait(50)
		root.get_texture().get_image().save_png("%s/%s_choose.png" % [out, one])
		var hud: Node = current_scene.get("_hud") if one == "slide" else current_scene.hud
		var pick: Node = hud._picks[1] if one in ["floe", "football"] else hud._pick
		(pick.get_node("Body") as Button).pressed.emit()
		await _wait(12)
		root.get_texture().get_image().save_png("%s/%s_list.png" % [out, one])
	quit()
