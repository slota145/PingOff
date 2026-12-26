extends SceneTree
## Screenshots of the menu for checking the look without a phone. Run through tools/screenshot.sh.
## Arguments after "--": <output folder> [language].


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	var game: Node = root.get_node("Game")
	game.settings_path = "user://screenshot_settings.cfg"
	game.set_language(args[1] if args.size() > 1 else "pl")
	game.set_quality("high")
	change_scene_to_file(game.MAIN_MENU)
	await process_frame
	await process_frame
	var menu := current_scene
	await _shot(out, "1_menu", 20)
	menu.get_node("%UpdateBar").show()
	menu.get_node("%UpdateNote").text = "UPDATE_AVAILABLE"
	menu.get_node("%UpdateButton").text = "UPDATE_DOWNLOAD"
	menu.get_node("%UpdateProgress").hide()
	menu.get_node("%Play").pressed.emit()
	await _shot(out, "2_menu_bubble", 40)
	for penguin: Node in menu.get_node("%Bay").penguins():
		penguin.poke()
	await _shot(out, "3_tricks", 12)
	for step: Array in [["%Options", "4_options"], ["%Changelog", "5_changelog"]]:
		menu.get_node(step[0]).pressed.emit()
		await _shot(out, step[1], 4)
		menu.go_back()
		await process_frame
	quit()


func _shot(out: String, shot: String, frames: int) -> void:
	# Frames nobody sees are not drawn (software rendering is slow). Needs --fixed-fps, and would have to go
	# if the menu got GPU particles: they move only on drawn frames.
	RenderingServer.render_loop_enabled = false
	for i in frames:
		await process_frame
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))
	print("saved %s" % shot)
