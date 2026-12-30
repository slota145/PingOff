extends "res://tests/test_base.gd"
## The interface: every window opens, fits the screen in every shape of a phone, closes with its cross and with the back button;
## the list of games, the way home and to the menu, and the red dots.

const SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(1600, 720), Vector2i(1280, 960)]


func run() -> void:
	seed(4)
	_seen()
	save.sorry = true
	save.coins = 900
	save.bay = 4
	save.penguins.assign(["kaniek", "king", "blue", "ola", "olek", "chef"])
	save.out.assign(["kaniek", "blue"])
	save.things.assign(catalog().THINGS.keys())
	save.toys.assign(["radio"])
	for language: String in ["pl", "en"]:
		game.set_language(language)
		await _bay_windows(language)
	game.set_language("pl")
	await _house_windows()
	await _slide_windows()
	await _race_windows()
	await _menu_windows()
	await _ways()
	await _games()
	await _dots()
	await _secret()
	await _music()


func catalog() -> GDScript:
	return load("res://scripts/core/catalog.gd")


func _go(scene: String) -> Node:
	change_scene_to_file(scene)
	await wait_frames(4)
	return current_scene


func _shape(size: Vector2i) -> void:
	root.size = size
	await wait_frames(3)


## Everything of a window that can be seen, outside of the screen. What can be scrolled counts as its scroll container.
func _outside(window: Node) -> String:
	var screen := root.get_visible_rect().grow(1.0)
	for part: Control in window.find_children("*", "Control", true, false):
		if not part.is_visible_in_tree() or part.size.x < 1.0 or _scrolled(part, window):
			continue
		if not screen.encloses(part.get_global_rect()) and not part is TextureRect or part is BaseButton and not screen.encloses(part.get_global_rect()):
			return "%s %s" % [window.get_path_to(part), part.get_global_rect()]
	return ""


func _scrolled(part: Node, until: Node) -> bool:
	var above := part.get_parent()
	while above and above != until:
		if above is ScrollContainer or above is RichTextLabel:
			return true
		above = above.get_parent()
	return false


## No button of a window is smaller than a finger of a child.
func _small(window: Node) -> String:
	for button: BaseButton in window.find_children("*", "BaseButton", true, false):
		var least := 66.0 if button is Button and (button as Button).text != "" else 90.0  # wide ones with a word are long
		if button.is_visible_in_tree() and (button.size.y < least or button.size.x < 90.0):
			return "%s %s" % [button.name, button.size]
	return ""


func _tap(at: Vector2) -> void:
	for pressed: bool in [true, false]:
		var touch := InputEventMouseButton.new()
		touch.button_index = MOUSE_BUTTON_LEFT
		touch.pressed = pressed
		touch.position = at
		root.push_input(touch, true)
		await wait_frames(2)


func _middle(button: Control) -> Vector2:
	return button.get_global_rect().get_center()


## Opens a window with its real button in every shape of the screen, looks at it and closes it with the cross.
func _look(hud: Node, button: String, pages: Array, what: String) -> void:
	for size in SIZES:
		await _shape(size)
		await _tap(_middle(hud.get(button)))
		var window: Node = hud._window
		if not is_instance_valid(window):
			check(false, "%s opens at %s" % [what, size])
			continue
		await wait_frames(2)
		var bad := _outside(window) + _small(window)
		for page: String in pages:
			window.page = page
			window._fill()
			await wait_frames(2)
			bad += _outside(window) + _small(window)
		check(bad == "", "%s fits %s %s" % [what, size, bad])
		await _tap(_middle(window.find_child("Close", true, false)))
		check(not is_instance_valid(window), "%s: the cross closes it" % what)


func _bay_windows(language: String) -> void:
	var bay := await _go(game.ENCLOSURE)
	bay._next_wish = 9999.0
	for size in SIZES:
		await _shape(size)
		check(_outside(bay.hud._root) == "", "the bay fits %s %s" % [size, _outside(bay.hud._root)])
		var buttons: Array = [bay.hud._games, bay.hud._back, bay.hud._album, bay.hud._daily, bay.hud._gear, bay.hud._shop, bay.hud._map, bay.hud._egg, bay.hud._coin_bar] + bay.hud._tools.values()
		var touching := ""
		for i in buttons.size():
			for k in i:
				if buttons[i].get_global_rect().grow(-4).intersects(buttons[k].get_global_rect().grow(-4)):
					touching += "%d-%d " % [i, k]
		check(touching == "", "no button lies on another one %s" % touching)
	await _look(bay.hud, "_album", ["things", "finds"], "album " + language)
	await _look(bay.hud, "_daily", [], "tasks " + language)
	await _look(bay.hud, "_shop", ["slide"], "shop " + language)
	await _look(bay.hud, "_map", [], "map " + language)
	await _look(bay.hud, "_gear", [], "settings " + language)
	await _look(bay.hud, "_games", [], "games " + language)
	# the wardrobe
	bay.start_care(bay.residents[0], "hand")
	await wait_frames(3)
	for size in SIZES:
		await _shape(size)
		bay.hud.open_wardrobe(true)
		await wait_frames(2)
		check(_outside(bay.hud._root) + _small(bay.hud._wardrobe) == "", "the wardrobe fits %s %s" % [size, _outside(bay.hud._root)])
		bay.hud.open_wardrobe(false)
	bay.go_back()
	await _shape(SIZES[0])
	# the back button of the phone
	for open: String in ["_open_album", "_open_daily", "_open_shop", "_open_map", "_open_options", "_open_games"]:
		bay.hud.call(open)
		await wait_frames(2)
		var window: Node = bay.hud._window
		bay._notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
		await wait_frames(2)
		check(not is_instance_valid(window) and current_scene == bay, "back key: %s" % open)


func _house_windows() -> void:
	var house := await _go(game.HOUSE)
	await _look(house.hud, "_shop", ["wall", "floor", "kitchen"], "furniture")
	house.hud._open_shop()
	await wait_frames(2)
	house._notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(2)
	check(not is_instance_valid(house.hud._window) and current_scene == house, "back key: furniture")
	for size in SIZES:
		await _shape(size)
		house.furnish.start()
		await wait_frames(2)
		check(_outside(house.hud._root) == "", "furnishing fits %s %s" % [size, _outside(house.hud._root)])
		house.furnish.stop()
	await _shape(SIZES[0])


func _slide_windows() -> void:
	var ride := await _go(game.SLIDE)
	for size in SIZES:
		await _shape(size)
		ride._hud.open_shop()
		await wait_frames(2)
		check(_outside(ride._hud._shop) + _small(ride._hud._shop) == "", "powers fit %s %s" % [size, _outside(ride._hud._shop)])
		ride._hud.close_window()
		await wait_frames(2)
		for page: String in ["gear", "parts"]:
			ride._hud.open_workshop()
			var work: Control = ride._hud._window
			work.page = page
			work._on_gear("sledge")
			await wait_frames(2)
			check(_outside(work.panel) + _small(work) + _outside(work._title) + _outside(work._buy) == "", "the workshop (%s) fits %s %s" % [page, size, _outside(work.panel) + _small(work) + _outside(work._title) + _outside(work._buy)])
			check(not work.panel.get_global_rect().intersects(work._buy.get_global_rect()) and not work._title.get_global_rect().intersects(work._coins.get_global_rect()), "nothing lies on anything in the workshop %s" % size)
			work.go_back()
			await wait_frames(2)
	ride._hud.set_running(3)
	ride._hud.show_card(120, 3, 12840, true, Vector2(600, 300))
	for size in SIZES:
		await _shape(size)
		check(_outside(ride._hud._area) == "", "the end of the slide fits %s %s" % [size, _outside(ride._hud._area)])
	await _shape(SIZES[0])


func _race_windows() -> void:
	save.penguins.append("astronaut")
	var race := await _go(game.RACE)
	race.choose_track("candy")
	for size in SIZES:
		await _shape(size)
		var tracks: Control = race.hud._choose.get_node("Tracks")
		check(_outside(race.hud._area) + _small(race.hud._choose) == "", "choosing the race fits %s %s" % [size, _outside(race.hud._area)])
		check(not tracks.get_global_rect().intersects(race.hud._go.get_global_rect()), "the tracks leave room for the button %s" % size)
	race.hud.set_running(race.actors)
	race.hud.show_way()
	race.hud.show_race(race.race)
	for size in SIZES:
		await _shape(size)
		check(_outside(race.hud._area) == "", "racing fits %s %s" % [size, _outside(race.hud._area)])
	race.hud.white()
	race.hud.show_card(1, {"coins": 145, "best": true}, Vector2(600, 300))
	await wait_frames(20)
	for size in SIZES:
		await _shape(size)
		check(_outside(race.hud._area) == "", "the end of the race fits %s %s" % [size, _outside(race.hud._area)])
	await _shape(SIZES[0])


func _menu_windows() -> void:
	var menu := await _go(game.MAIN_MENU)
	for button: String in ["%Options", "%Changelog"]:
		for size in SIZES:
			await _shape(size)
			menu.get_node(button).pressed.emit()
			await wait_frames(3)
			check(_outside(menu._overlay) + _small(menu._overlay) == "", "%s fits %s %s" % [button, size, _outside(menu._overlay) + _small(menu._overlay)])
			if button == "%Options":
				check(not menu._overlay.get_node("%Menu").visible, "no way to the menu in the menu")
			await _tap(_middle(menu._overlay.find_child("Close", true, false)))
			check(menu._overlay == null and menu.get_node("%Ui").visible, "%s: the cross closes it" % button)
	await _shape(SIZES[0])


## The igloo leads home, the settings lead to the menu.
func _ways() -> void:
	var bay := await _go(game.ENCLOSURE)
	await _tap(_middle(bay.hud._back))
	await wait_frames(30)
	check(current_scene.scene_file_path == game.HOUSE, "the igloo button goes to the ice house")
	bay = await _go(game.ENCLOSURE)
	bay.start_care(bay.residents[0], "hand")
	await wait_frames(4)
	await _tap(_middle(bay.hud._back))
	check(current_scene == bay and bay.care.who == null, "in the close-up it is the way back")
	bay.hud._open_options()
	await wait_frames(3)
	var menu: Button = bay.hud._window.get_node("%Menu")
	check(menu.is_visible_in_tree(), "the settings in the bay have a way to the menu")
	await _tap(_middle(menu))
	await wait_frames(3)
	check(current_scene.scene_file_path == game.MAIN_MENU, "and it leads there")


func _games() -> void:
	save.records["slide"] = 777
	var bay := await _go(game.ENCLOSURE)
	bay.hud._open_games()
	await wait_frames(3)
	var row: Node = bay.hud._window.find_child("Row", true, false)
	check(row.get_children().map(func(card: Node) -> String: return card.name) == catalog().GAMES.keys(), "every game has its card")
	for id: String in catalog().GAMES:
		var open: bool = catalog().game_open(id)
		var words: Array = row.get_node(id).get_node("Plate").find_children("*", "Label", true, false)
		check(words.size() == int(open), "%s: %s" % [id, words[0].text if open else "frozen"])
		if not open:
			await _tap(_middle(row.get_node(id).get_node("Card")))
			check(current_scene == bay and is_instance_valid(bay.hud._window), "%s only shakes" % id)
	check(row.get_node("slide").get_node("Plate").find_children("*", "Label", true, false)[0].text == "777 m", "the record of the slide")
	check(not catalog().game_open("hockey") and catalog().game_open("slide"), "the slide is open, hockey is not")
	await _tap(_middle(row.get_node("slide").get_node("Card")))
	await wait_frames(4)
	check(current_scene.scene_file_path == game.SLIDE and current_scene.state == "choose", "the slide begins with the choice")


func _dots() -> void:
	save.daily = {}
	save.seen = {"album": save._album_size(), "games": catalog().GAMES.keys()}
	save.room_now = ""
	var bay := await _go(game.ENCLOSURE)
	bay._next_wish = 9999.0
	await wait_frames(12)
	check(not bay.hud._badge.visible and not bay.hud._album_badge.visible and not bay.hud._games_badge.visible, "nothing new: no dots")
	check(bay.hud._house_badge.visible, "nobody has been in the house: a dot")
	save.penguins.append("robot")
	await wait_frames(12)
	check(bay.hud._album_badge.visible, "a new penguin: a dot on the album")
	await wait_frames(20)
	check(bay.hud._album_badge.scale.is_equal_approx(Vector2.ONE), "it has jumped out and stays quiet")
	bay.hud._open_album()
	await wait_frames(2)
	bay.hud.close_window()
	await wait_frames(12)
	check(not bay.hud._album_badge.visible, "seen: no dot")
	var task: Dictionary = save.daily.tasks[0]
	task.done = task.goal
	await wait_frames(12)
	check(bay.hud._badge.visible, "a finished task: a dot")
	save.take_reward(0)
	await wait_frames(12)
	check(not bay.hud._badge.visible, "taken: no dot")
	bay.start_care(bay.residents[0], "hand")
	await wait_frames(12)
	check(not bay.hud._house_badge.visible, "no dot on the arrow in the close-up")
	save.seen.games = []
	check(save.games_news(), "a game not seen yet")
	save.see_games()
	check(not save.games_news(), "seen")
	save.room_now = "living"
	check(not save.house_news(), "somebody has been in the house")


## Broken and old saves.
func _seen() -> void:
	save.penguins.assign(["kaniek", "king", "blue"])
	save.things.assign(["tophat", "scarf"])
	save.finds.assign(["boot"])
	save.save_game()
	var good: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(save.path))
	for what: Array in [["an old save", null, false], ["a save with a word", "x", false], ["broken values", {"album": "many", "games": [3, "chess", null]}, false],
			["too many", {"album": 999, "games": {}}, false], ["something new", {"album": 2.0, "games": ["slide", "hockey"]}, true]]:
		var data := good.duplicate(true)
		data.erase("seen")
		if what[1] != null:
			data["seen"] = what[1]
		var file := FileAccess.open(save.path, FileAccess.WRITE)
		file.store_string(JSON.stringify(data))
		file.close()
		save.load_game()
		check(save.album_news() == what[2] and save.penguins.size() >= 3 and "slide" in save.seen.games and not "chess" in save.seen.games, "%s: %s" % [what[0], save.seen])
	save.see_album()
	save.load_game()
	check(not save.album_news() and "hockey" in save.seen.games, "what has been seen is remembered")


## The secret word in the options opens everything; another word does nothing.
func _secret() -> void:
	save.penguins.assign(["kaniek", "blue"])
	save.things.assign([])
	save.finds.assign([])
	save.coins = 7
	var bay := await _go("res://scenes/enclosure.tscn")
	bay.hud._open_options()
	await wait_frames(4)
	var options: Control = bay.hud._window
	for i in 4:
		_tap(_middle(options._version))
		await wait_frames(2)
	check(options._secret == null, "four taps: nothing yet")
	_tap(_middle(options._version))
	await wait_frames(3)
	check(options._secret != null and options.get_viewport_rect().encloses(options._secret.get_global_rect()), "the fifth opens the field")
	options._secret.text = "Rynn"
	options._secret.text_changed.emit("Rynn")
	check(save.coins == 7 and save.penguins.size() == 2, "a wrong word does nothing")
	options._secret.text_changed.emit("Klatki")
	await wait_frames(2)
	check(game.smooth.counts() and save.coins == 7, "another word: only the counter of pictures")
	game.smooth.count(false)
	for i in 5:
		_tap(_middle(options._version))
		await wait_frames(2)
	options._secret.text_changed.emit("Rynna ")
	await wait_frames(40)
	check(save.coins == 10006 and save.penguins.size() == catalog().RARITY.size() and save.things.size() == catalog().THINGS.size()
			and save.finds.size() == catalog().FINDS.size(), "the right one: coins and the whole album")
	check(current_scene != bay and current_scene.scene_file_path.ends_with("enclosure.tscn"), "the bay is new, with everything in it")
	save.coins = 0
	save.load_game()
	check(save.coins == 10006 and save.penguins.size() == catalog().RARITY.size(), "it is saved")


## Every scene has its song, it is quieter next to a radio and has its own slider.
func _music() -> void:
	var music: Node = game.music
	for own: Array in [save.toys, save.things]:  # nobody plays a tune of their own meanwhile
		own.clear()
	for one: Array in [["main_menu", "menu_song"], ["enclosure", "island_song"], ["slide", "slide_song"], ["house", "home_song"], ["battle", "lobby_song"], ["race", "race_song"]]:
		await _go("res://scenes/%s.tscn" % one[0])
		await wait_frames(90)
		check(music.song == one[1] and music._players.size() == 1 and is_equal_approx(music._players[one[1]].volume_db, music.goal(one[1])) and music.goal(one[1]) > -30.0, "%s: %s" % [one[0], music._players.keys()])
	var bay := await _go("res://scenes/enclosure.tscn")
	await wait_frames(60)
	var player: AudioStreamPlayer = music._players.island_song
	var tune: AudioStreamPlayer = load("res://scripts/core/sounds.gd").loop(bay, "radio", -10.0)
	tune.play()
	await wait_frames(30)
	check(player.volume_db < music.SONGS.island_song - 13.0, "quieter next to a radio")
	tune.queue_free()
	music.hush = true
	await wait_frames(60)
	check(player.volume_db <= music.SILENT, "silence for an egg")
	music.hush = false
	bay.hud._open_options()
	await wait_frames(4)
	bay.hud._window._music.value = 0.0
	await wait_frames(60)
	check(player.volume_db <= music.SILENT and not AudioServer.is_bus_mute(0) and AudioServer.bus_count == 1, "music off, sounds on")
	bay.hud._window._music.value = 0.8
	await wait_frames(60)
	check(player.volume_db > -30.0, "music on")
	music.under_water(true)
	await wait_frames(30)
	check(player.pitch_scale < 0.8, "deep under water")
	music.under_water(false)
