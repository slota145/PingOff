extends "res://tests/test_base.gd"
## The menu: penguins react to touch, windows open and close, the update bar follows the Updater.


func run() -> void:
	change_scene_to_file(game.MAIN_MENU)
	await wait_frames(4)
	var menu := current_scene
	var bay: Node3D = menu.get_node("%Bay")
	check(bay.penguins().size() == 4, "four penguins in the menu")
	check(bay.kaniek.species == "kaniek", "Kaniek is there")

	var touch := InputEventMouseButton.new()
	touch.button_index = MOUSE_BUTTON_LEFT
	touch.pressed = true
	touch.position = bay.camera.unproject_position(bay.kaniek.global_position + Vector3(0, 0.7, 0))
	var touched := [false]
	bay.kaniek.tapped.connect(func() -> void: touched[0] = true)
	root.push_input(touch, true)
	await wait_frames(2)
	check(touched[0] and bay.kaniek.busy, "a touched penguin does a trick")
	touched[0] = false
	touch.position = Vector2(root.get_visible_rect().size.x * 0.55, 5)
	root.push_input(touch, true)
	await wait_frames(2)
	check(not touched[0], "touching the sky does nothing")

	bay.kaniek.playful = false
	for what: String in bay.kaniek.TRICKS:
		bay.kaniek.trick(what)
		await create_timer(0.1).timeout
		check(bay.kaniek.busy, "trick %s starts" % what)
	await create_timer(2.5).timeout
	check(not bay.kaniek.busy, "tricks end")

	for button: String in ["%Options", "%Changelog"]:
		menu.get_node(button).pressed.emit()
		await wait_frames(2)
		check(not menu.get_node("%Ui").visible and is_instance_valid(menu._overlay), "%s opens" % button)
		menu.go_back()
		await wait_frames(2)
		check(menu.get_node("%Ui").visible and menu._overlay == null, "%s closes with the back button" % button)

	var bar: Control = menu.get_node("%UpdateBar")
	updater.enabled = true
	for state: String in ["checking", "up_to_date"]:
		game.fetch._set_state(state)
		check(not bar.visible, "no update bar: %s" % state)
	for state: String in ["available", "downloading", "ready", "need_full", "error"]:
		game.fetch._set_state(state)
		check(bar.visible and menu.get_node("%UpdateButton").visible == (state != "downloading"), "update bar: %s" % state)
	game.fetch.state = "idle"

	game.set_volume(0.35)
	game.save_settings()
	game.set_volume(1.0)
	game.load_settings()
	check(is_equal_approx(game.volume(), 0.35), "settings survive a restart")

	menu.get_node("%Play").pressed.emit()
	await wait_frames(4)
	check(current_scene.scene_file_path == game.ENCLOSURE, "Play opens the enclosure")
