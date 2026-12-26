extends SceneTree
## Pictures of every window of the interface, for checking the look without a phone:
## xvfb-run ... godot --path . --resolution 1280x720 --fixed-fps 30 -s res://tools/windows.gd -- <folder> <pl|en> [bay|house|slide|menu ...]

var _out := ""


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	DirAccess.make_dir_recursive_absolute(_out)
	var game: Node = root.get_node("Game")
	game.settings_path = "user://windows.cfg"
	game.set_language(args[1])
	game.set_quality("low")
	_player(root.get_node("Save"))
	for part: String in (args.slice(2) if args.size() > 2 else PackedStringArray(["menu", "bay", "house", "slide"])):
		await call("_" + part, game)
	quit()


## Somebody who has played for a while.
func _player(save: Node) -> void:
	seed(5)
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	save.path = "user://windows.json"
	save.sorry = true
	save.coins = 640
	save.eggs = 12
	save.bay = 5
	save.toys.assign(["trampoline", "radio"])
	save.powers.assign({"magnet": 3, "turbo": 1})
	save.penguins.assign(catalog.RARITY.keys().slice(0, 22))
	save.out.assign(["kaniek", "king", "emperor", "ola", "blue"].filter(func(who: String) -> bool: return who in save.penguins))
	save.things.assign(catalog.THINGS.keys().slice(0, 48))
	save.dress.assign({"kaniek": [catalog.things("wear")[0]]})
	save.finds.assign(["shell", "boot", "teddy", "crown", "gem"])
	save.records["slide"] = 1284
	save._load_house({})
	save.daily = {"day": save.date(), "bonus": false, "treasure": false, "tasks": [{"kind": "brush", "goal": 2, "done": 2, "taken": false},
		{"kind": "fish", "goal": 3, "done": 1, "taken": false}, {"kind": "metres", "goal": 300, "done": 300, "taken": true}]}


func _menu(game: Node) -> void:
	await _go(game.MAIN_MENU)
	var menu := current_scene
	menu.get_node("%UpdateBar").show()
	menu.get_node("%UpdateNote").text = "UPDATE_AVAILABLE"
	menu.get_node("%UpdateButton").text = "UPDATE_DOWNLOAD"
	menu.get_node("%UpdateProgress").hide()
	await _shot("menu", 10)
	for step: Array in [["%Options", "menu_options"], ["%Changelog", "menu_changelog"]]:
		menu.get_node(step[0]).pressed.emit()
		await _shot(step[1], 4)
		menu.go_back()
		await process_frame


func _bay(game: Node) -> void:
	await _go(game.ENCLOSURE)
	var bay := current_scene
	bay._next_wish = 999.0
	bay._next_prank = 999.0
	await _shot("bay", 40)
	for window: String in ["games", "daily", "shop", "map", "options", "album"]:
		if not bay.hud.has_method("_open_" + window):
			continue
		bay.hud.call("_open_" + window)
		await _shot("bay_" + window, 12)
		for page: String in {"shop": ["slide"], "album": ["things", "finds"]}.get(window, []):
			bay.hud._window.page = page
			bay.hud._window._fill()
			await _shot("bay_%s_%s" % [window, page], 5)
		bay.hud.close_window()
		await process_frame
	var kaniek: Node = bay.residents[0]
	bay.start_care(kaniek, "hand")
	await _shot("bay_care", 45)
	bay.hud.open_wardrobe(true)
	await _shot("bay_wardrobe", 5)
	bay.go_back()
	bay.hud.set_show(true)
	bay.hud.show_card("king", 3, true, bay.hud.set_show.bind(false))
	await _shot("bay_card", 45)


func _house(game: Node) -> void:
	await _go(game.HOUSE)
	var house := current_scene
	await _shot("house", 20)
	house.hud._open_shop()
	await _shot("house_shop", 8)
	for page: String in ["kitchen", "bathroom", "playroom", "wall", "floor"]:
		house.hud._window.turn_to(page)
		await _shot("house_shop_" + page, 5)
	house.hud.close_window()
	for id: String in ["sofa", "fridge", "bath", "teddy", "piano", "arcade", "tent", "cake", "clock", "aquarium"]:
		root.get_node("Save").furniture[id] = {"room": "", "x": 0.0, "z": 0.0, "turn": 0}
	house.furnish.start()
	house.furnish.choose("bedside")
	house.furnish.put_away()
	house.furnish.choose("bed")
	await _shot("house_furnish", 40)
	house.furnish.stop()
	house.furnish.attempt("wall_fish")
	await _shot("house_offer", 40)
	house.furnish.refuse()
	house.go_to("kitchen")
	await _shot("house_locked", 40)


func _slide(game: Node) -> void:
	await _go(game.SLIDE)
	var ride := current_scene
	await _shot("slide", 20)
	ride._hud.set_running(3)
	ride._hud.show_card(57, 2, 1284, true, root.get_visible_rect().size / 2.0)
	await _shot("slide_card", 60)


func _go(scene: String) -> void:
	change_scene_to_file(scene)
	for i in 3:
		await process_frame


func _shot(shot: String, frames: int) -> void:
	RenderingServer.render_loop_enabled = false  # frames nobody sees are not drawn
	for i in frames:
		await process_frame
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(_out.path_join(shot + ".png"))
	print("saved %s" % shot)
