extends SceneTree
## Screenshots of the menu and the enclosure for checking the look without a phone. Run through tools/screenshot.sh.
## Arguments after "--": <output folder> <language> <menu|enclosure|care>.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	var game: Node = root.get_node("Game")
	game.settings_path = "user://screenshot_settings_%s.cfg" % args[2]
	game.set_language(args[1])
	game.set_quality("high")
	if args[2] != "menu":
		await _enclosure(out, game, args[2] == "care")
		quit()
		return
	change_scene_to_file(game.MAIN_MENU)
	await process_frame
	await process_frame
	var menu := current_scene
	await _shot(out, "1_menu", 20)
	menu.get_node("%UpdateBar").show()
	menu.get_node("%UpdateNote").text = "UPDATE_AVAILABLE"
	menu.get_node("%UpdateButton").text = "UPDATE_DOWNLOAD"
	menu.get_node("%UpdateProgress").hide()
	for penguin: Node in menu.get_node("%Bay").penguins():
		penguin.poke()
	await _shot(out, "2_tricks", 12)
	for step: Array in [["%Options", "3_options"], ["%Changelog", "4_changelog"]]:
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


func _enclosure(out: String, game: Node, care_only: bool) -> void:
	seed(5)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_%s.json" % care_only
	save.coins = 1250
	save.love.clear()
	change_scene_to_file(game.ENCLOSURE)
	await process_frame
	await process_frame
	var place := current_scene
	if not care_only:
		await _shot(out, "5_enclosure", 200)
		place.chase()
		await _shot(out, "6_enclosure_chase", 60)
		place._slide_user = null
		place.residents[1].stop()
		place._slide_down(place.residents[1])
		await _shot(out, "7_enclosure_later", 330)
		return
	for care: Array in [[0, "hand"], [2, "sponge"], [0, "brush"], [3, "fish"]]:
		var who: Node = place.residents[care[0]]
		who.make_wish(care[1])
		place.start_care(who, care[1])
		await _shot(out, "8_care_%s_start" % care[1], 45)
		var middle: Vector2 = place.camera.unproject_position(who.global_position + Vector3(0, who.tall() * 0.55, 0))
		RenderingServer.render_loop_enabled = false
		for i in 34:
			place.care._finger = middle + Vector2(sin(i * 0.9) * 100.0, cos(i * 0.37) * 110.0)
			place.care._rub()
			await process_frame
		if care[1] == "fish":
			for i in 3:
				place.care._finger = place.camera.unproject_position(who.beak_position())
				place.care._rub()
		await _shot(out, "8_care_%s_work" % care[1], 1)
		if place.care._finishing:
			await _shot(out, "8_care_%s_done" % care[1], 24)
		place.go_back()
		RenderingServer.render_loop_enabled = false
		for i in 40:
			await process_frame
