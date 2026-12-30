extends SceneTree
## Screenshots of the menu and the enclosure for checking the look without a phone. Run through tools/screenshot.sh.
## Arguments after "--": <output folder> <language> <menu|enclosure|care|egg_<rarity>|album|shop0|shop1|shop2>.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	var game: Node = root.get_node("Game")
	game.settings_path = "user://screenshot_settings_%s.cfg" % args[2]
	game.set_language(args[1])
	game.set_quality("high")
	if args[2].begins_with("egg_") or args[2] == "album":
		await _eggs(out, game, args[2])
		quit()
		return
	if args[2].begins_with("place_"):
		await _place(out, game, args[2].trim_prefix("place_"))
		quit()
		return
	if args[2] == "island":
		await _island(out, game)
		quit()
		return
	if args[2] == "house":
		await _house(out, game)
		quit()
		return
	if args[2] == "things":
		await _things(out, game)
		quit()
		return
	if args[2] == "snow":
		await _snow(out, game)
		quit()
		return
	if args[2] == "daily":
		await _daily(out, game)
		quit()
		return
	if args[2] == "powers":
		await _powers(out, game)
		quit()
		return
	if args[2].begins_with("battle"):
		await _battle(out, game, args[2].trim_prefix("battle").trim_prefix("_"))
		quit()
		return
	if args[2].begins_with("race"):
		await _race(out, game, args[2].trim_prefix("race").trim_prefix("_"))
		quit()
		return
	if args[2].begins_with("slide"):
		await _slide(out, game, args[2].trim_prefix("slide").trim_prefix("_"))
		quit()
		return
	if args[2].begins_with("shop"):
		await _shop(out, game, int(args[2].trim_prefix("shop")))
		quit()
		return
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


## shop0, shop1, shop2: the shop and all the toys in a bay of this size; shop1 and shop2 also show it growing.
func _shop(out: String, game: Node, size: int) -> void:
	seed(5)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_shop%d.json" % size
	save.coins = 1250
	save.bay = maxi(0, size - 1)
	for who: String in ["blue", "beanie", "pirate", "king", "chubby", "hawaii", "rainbow", "ice", "gentoo", "astronaut"]:
		save.penguins.append(who)
		save.let_out(who)
	change_scene_to_file(game.ENCLOSURE)
	await process_frame
	await process_frame
	var place := current_scene
	root.disable_3d = true  # only the pictures are drawn
	if size == 0:
		place.hud._open_shop()
		await _ride_shot(out, "20_shop", 6)
		place.hud._window.go_back()
	else:
		save.buy_bay()
		place.grow()
		await _ride_shot(out, "21_grow_%d" % size, 95)
		await _ride_shot(out, "21_grow_%d_done" % size, 60)
		while place.building:
			await process_frame
		await _ride_shot(out, "21_grow_%d_later" % size, 60)
	var toys: Array = [["trampoline", "radio", "bubbles"], ["carousel"], ["cannon"]][size]
	for toy: String in toys:
		save.buy_toy(toy)
		place.new_toy(toy)
		while place.building:
			await process_frame
		await _ride_shot(out, "22_%s" % toy, {"carousel": 130, "cannon": 74, "trampoline": 100}.get(toy, 80))
		if toy == "cannon":
			await _ride_shot(out, "22_cannon_flight", 24)
			for who: Node in place.residents:
				who.stop()
			place._pan_goal = -7.6
			place.toys.play("spring")
			await _ride_shot(out, "22_spring", 110)
		for who: Node in place.residents:
			who.stop()


## Things from eggs: the card, the wardrobe, everything in the bay, the album.
func _things(out: String, game: Node) -> void:
	seed(8)
	var save: Node = root.get_node("Save")
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	save.path = "user://screenshot_save_things.json"
	save.coins = 640
	save.bay = 2
	save.things.assign(catalog.THINGS.keys())
	save.penguins.assign(catalog.RARITY.keys())
	save.out.assign(["kaniek", "king", "emperor", "lava", "ola", "rainbow", "husky", "blue", "chick"])
	save.dress.assign({"kaniek": ["starglasses", "partyhat", "jetpack"], "emperor": ["tophat", "bowtie"], "blue": ["glasses", "backpack"], "chick": ["bow", "wings"],
		"rainbow": ["goggles", "scarf"], "husky": ["headphones", "lei"]})
	change_scene_to_file(game.ENCLOSURE)
	await process_frame
	await process_frame
	var place := current_scene
	place._next_wish = 999.0
	place._next_prank = 999.0
	await _shot(out, "41_bay", 150)
	for side: int in [-1, 1]:
		place._pan_goal = side * 7.6
		await _shot(out, "41_bay_%d" % side, 90)
	place._pan_goal = 0.0
	for id: String in ["wings", "seal", "campfire"]:
		place.hud.set_show(true)
		place.egg.start({"thing": id, "rarity": catalog.THINGS[id].rarity})
		RenderingServer.render_loop_enabled = false
		while not place.egg.done:
			await process_frame
			if place.egg.ready_to_tap:
				place.egg.tap()
		await _shot(out, "42_card_" + id, 24)
		place.egg.finish()
		await _shot(out, "42_after_" + id, 70)
		while place.building:
			await process_frame
		if place.care.who:
			place.go_back()
	place.hud._open_album()
	place.hud._window.page = "things"
	place.hud._window._fill()
	await _shot(out, "43_album", 6)


## Snow stars: tracks, tiny ones, a big number, and the card of a friend found again.
func _snow(out: String, game: Node) -> void:
	seed(8)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_snow.json"
	save.coins = 640
	save.bay = 2
	save.penguins.assign(load("res://scripts/core/catalog.gd").RARITY.keys())
	save.out.assign(["kaniek", "king", "emperor", "lava", "ola", "rainbow", "husky", "blue"])
	save.again.assign({"kaniek": 6, "king": 6, "emperor": 3, "lava": 3, "ola": 6, "rainbow": 6, "husky": 1, "blue": 1, "pirate": 2})
	change_scene_to_file(game.ENCLOSURE)
	await process_frame
	await process_frame
	var place := current_scene
	place._next_wish = 999.0
	place._next_prank = 999.0
	for i in place.residents.size():
		var who: Node3D = place.residents[i]
		who.position = place.map.free_near(Vector3(-5.0 + i * 1.5, 0, 2.4 if i % 2 == 0 else -1.4))
		for k in 3:
			place._walk_to(who, place.map.free_near(Vector3([4.0, -5.0, 2.0][k] - i * 0.4, 0, [-1.0, 2.6, 1.0][k] + i * 0.2)), "stand", 1.2)
	await _shot(out, "40_tracks", 230)
	var star: Node3D = place.resident("lava")
	star.stop()
	star.held = true
	star.trick("signature")
	await _shot(out, "40_number", 50)
	star.held = false
	place.hud._open_album()
	await _shot(out, "40_album", 6)
	place.hud._window.go_back()
	place.hud.set_show(true)
	place.egg.start({"species": "king", "rarity": 0, "new": false, "again": 6, "up": true})
	RenderingServer.render_loop_enabled = false
	while not place.egg.done:
		await process_frame
		if place.egg.ready_to_tap:
			place.egg.tap()
	await _shot(out, "40_card", 32)
	place.egg.finish()
	place.hud.set_show(true)
	place.egg.start({"species": "husky", "rarity": 1, "new": false, "again": 1, "up": true})
	RenderingServer.render_loop_enabled = false
	while not place.egg.done:
		await process_frame
		if place.egg.ready_to_tap:
			place.egg.tap()
	await _shot(out, "40_card_tracks", 38)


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
	print("saved %s  %d triangles, %d draws" % [shot, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])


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


## Steps of the egg show for one rarity, or the album.
func _eggs(out: String, game: Node, part: String) -> void:
	seed(5)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_%s.json" % part
	save.coins = 1250
	save.eggs = 3
	var species: String = {"egg_common": "chubby", "egg_rare": "hawaii", "egg_epic": "pirate", "egg_legendary": "rainbow", "egg_cosmic": "king"}.get(part, "ice")
	for friend: String in ["blue", "beanie", "astronaut"] + ([species, "gentoo"] if part == "album" else []):
		save.penguins.append(friend)
		save.let_out(friend)
	change_scene_to_file(game.ENCLOSURE)
	await process_frame
	await process_frame
	var place := current_scene
	if part == "album":
		await _shot(out, "9_eight_penguins", 260)
		place.hud._open_album()
		await _shot(out, "9_album", 6)
		save.penguins.assign(load("res://scripts/core/catalog.gd").RARITY.keys())
		place.hud._window._fill()
		for part_ in 3:
			(place.hud._window._grid.get_parent() as ScrollContainer).scroll_vertical = part_ * 490
			await _shot(out, "9_album_%d" % part_, 6)
		return
	var rarity: int = ["egg_common", "egg_rare", "egg_epic", "egg_legendary", "egg_cosmic"].find(part)
	save.penguins.append(species)
	save.let_out(species)
	place.hud.set_show(true)
	place.egg.start({"species": species, "rarity": rarity, "new": true, "again": 0, "up": false})
	var number := 0
	var frame := 0
	var shots := [90] if rarity < 4 else []
	RenderingServer.render_loop_enabled = false
	var burst_at := -1
	var after := [6, 30] if rarity < 4 else [92, 120, 134, 185, 275]
	while not place.egg.done or not after.is_empty():
		await process_frame
		frame += 1
		if place.egg.ready_to_tap and place.egg._time > 0.0 and frame > 95:
			place.egg.tap()
		if burst_at < 0 and rarity < 4 and place.egg._speeds.size() > 0:
			burst_at = frame + 22  # the penguin peeps first
			shots.append(frame + 14)
		if burst_at < 0 and rarity == 4 and place.egg._rarity == 4:
			burst_at = frame
		var now := frame in shots
		if burst_at >= 0 and not after.is_empty() and frame >= burst_at + after[0]:
			after.pop_front()
			now = true
		if now:
			number += 1
			await _shot(out, "%s_%d" % [part, number], 0)
			RenderingServer.render_loop_enabled = false
	await _shot(out, part + "_card", 40)


## The belly race, played by the computer; "race_cave" shows this track.
func _race(out: String, game: Node, id: String) -> void:
	seed(9)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_race_%s.json" % id
	save.coins = 180
	save.penguins.append_array(["blue", "king", "chick"])
	save.race.tracks.append_array(["pirate", "candy"] if id != "" else [])
	save.race.best = {"mountain": 1, "cave": 2}
	change_scene_to_file(game.RACE)
	await process_frame
	await process_frame
	var race := current_scene
	if id == "":
		race.choose_track("pirate")
		await _shot(out, "12_race_closed", 30)
		id = "mountain"
	race.choose_track(id)
	await _shot(out, "12_race_%s_choose" % id, 30)
	race._lay_track(9)
	race.start()
	root.disable_3d = true
	await _ride_shot(out, "12_race_%s_lamps" % id, 56)
	root.disable_3d = true
	var island: float = race.track.islands[0]
	var wanted: Array = [["start", 34.0], ["gifts", 60.0], ["crowd", 150.0], ["island", island - 9.0], ["inside", island + 24.0], ["middle", 520.0]]
	var powers: Array = ["rocket", "bubble", "slime", "ball", "wings", "magnet"]
	while race.state != "card":
		if race.state == "run":
			RaceBrain.think(race.race, race.me, 1.0 / 30.0)
			var next := float(wanted[0][1]) if not wanted.is_empty() else RaceTrack.FINISH - 5.0
			if next - race.me.s > 30.0:  # everybody jumps ahead: no need to wait
				for who in race.race.racers:
					who.s += next - race.me.s - (25.0 if who != race.me else 0.0)
				race.me.s = next - 25.0
		await process_frame
		if not wanted.is_empty() and race.me.s > float(wanted[0][1]):
			race.me.power = powers.pop_front()
			if race.me.power != "magnet":
				race.race.use(race.me)
			for k in 8:
				await process_frame
			await _ride_shot(out, "12_race_%s_%s" % [id, wanted[0][0]], 0)
			wanted.pop_front()
		if race.state == "finish" and race.hud._run.visible and race._age > 0.8 and race._age < 0.84:
			await _ride_shot(out, "12_race_%s_finish" % id, 0)
	await _ride_shot(out, "12_race_%s_podium" % id, 75)


## The belly slide steered by the computer; "slide_king" puts another penguin on the ice.
func _slide(out: String, game: Node, species: String) -> void:
	seed(4)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_slide.json"
	save.coins = 120
	change_scene_to_file(game.SLIDE)
	await process_frame
	await process_frame
	var ride := current_scene
	if species != "":
		save.penguins.append_array(["blue", "beanie", "rainbow", species])
		ride._dress(species)
	await _shot(out, "10_slide_start", 30)
	root.disable_3d = true  # not drawing at all would choke on the snow particles
	ride.start()
	# things to meet on the way, then the gates of the next levels
	var wanted := {"ramp": -9.0, "boost": -1.0, "snowman": 6.0}
	while not wanted.is_empty():
		for item: Dictionary in ride.track.items:
			if item.s > ride.s + 0.5 and (item.kind in ["coin", "ramp", "boost"] or item.kind == "snowman" and item.s < ride.s + 8.0):
				ride.goal = item.u
				break
		await process_frame
		for item: Dictionary in ride.track.items:
			if wanted.has(item.kind) and absf(item.u - ride.u) < 1.3 and ride.s > item.s - wanted[item.kind] and ride.s < item.s - wanted[item.kind] + 2.0:
				wanted.erase(item.kind)
				await _ride_shot(out, "10_slide_" + item.kind, 0)
	for level in [1, 2, 3]:
		if ride.s > ride.track.gate(level) - 40.0:
			continue  # there is no track behind the penguin
		ride.level = level - 1
		ride.s = ride.track.gate(level) - 40.0
		ride.goal = 0.0
		ride._safe = 9.0
		while ride.s < ride.track.gate(level) - 9.0:
			await process_frame
		await _ride_shot(out, "10_slide_gate_%d" % level, 0)
		while ride.s < ride.track.gate(level) + 60.0:
			ride._safe = 9.0
			await process_frame
		await _ride_shot(out, "10_slide_level_%d" % (level + 1), 0)
	ride.hearts = 1
	ride._safe = 0.0
	while ride.state != "card":
		for item: Dictionary in ride.track.items:
			if item.s > ride.s + 0.5 and item.kind == "snowman":
				ride.goal = item.u
				break
		await process_frame
	await _ride_shot(out, "10_slide_card", 50)


## One place of the big island: as the player sees it, close up, and four moments of the fun after a tap.
func _place(out: String, game: Node, id: String) -> void:
	seed(6)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_place_%s.json" % id
	save.bay = 2
	for who: String in ["blue", "beanie", "pirate", "king", "chubby", "hawaii", "rainbow", "olek", "chef"]:
		save.penguins.append(who)
		save.let_out(who)
	change_scene_to_file(game.ENCLOSURE)
	await process_frame
	await process_frame
	var bay := current_scene
	var place: Node3D = bay.island.add(id)
	bay.island.refresh_ways()
	bay._show_shore()
	bay.show_place(id)
	for i in bay.residents.size():
		var who: Node3D = bay.residents[i]
		who.stop()
		who.position = place.map.random_place(0) if i < 7 else bay.map.random_place(0)
	await _shot(out, "place_%s" % id, 60)
	bay.hud.hide()
	place.play()
	for moment in 4:
		await _shot(out, "place_%s_play%d" % [id, moment + 1], [50, 60, 80, 90][moment])
	# close up, like in the picture of the author: from the left (the right side of the land looks at us) and from above
	bay.set_process(false)
	bay.camera.fov = 30.0
	var back := maxf(1.0, place.tall / 5.0)
	bay.camera.look_at_from_position(place.position + Vector3(-9.5, 11.0, 14.5) * back, place.position + Vector3(0, back, 0))
	await _shot(out, "place_%s_model" % id, 2)


## Everything there is so far, from the player's eyes, from far above, and the map.
func _island(out: String, game: Node) -> void:
	seed(6)
	var save: Node = root.get_node("Save")
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	save.path = "user://screenshot_save_island.json"
	save.coins = 4000
	save.toys.assign(catalog.TOYS.keys())
	save.bay = 2
	for id: String in catalog.PLACES:
		if not ResourceLoader.exists("res://scripts/world/places/%s.gd" % id):
			break
		save.bay += 1
	for who: String in catalog.RARITY:
		if not who in save.penguins:
			save.penguins.append(who)
			if save.out.size() < save.room():
				save.out.append(who)
	change_scene_to_file(game.ENCLOSURE)
	await process_frame
	await process_frame
	var bay := current_scene
	await _shot(out, "30_island_bay", 40)
	bay.hud._open_map()
	await _shot(out, "30_island_map", 6)
	bay.hud.close_window()
	bay.hud.hide()
	for place: Node3D in bay.island.places.values():
		place.set_process(false)
		place._model.show()
	bay.set_process(false)
	bay.camera.fov = 40.0
	bay.camera.look_at_from_position(Vector3(0, 46, 62), Vector3(0, 0, 3))
	await _shot(out, "30_island_all", 4)


## The tasks of the day, the treasure in the bay and the page of treasures in the album.
func _daily(out: String, game: Node) -> void:
	seed(4)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_daily.json"
	save.coins = 310
	save.finds.assign(["shell", "boot", "teddy", "crown", "gem"])
	save.daily = {"day": save.date(), "bonus": false, "treasure": false, "tasks": [{"kind": "brush", "goal": 2, "done": 2, "taken": false},
		{"kind": "fish", "goal": 3, "done": 1, "taken": false}, {"kind": "metres", "goal": 300, "done": 300, "taken": true}]}
	change_scene_to_file(game.ENCLOSURE)
	for i in 3:
		await process_frame
	var bay := current_scene
	await _shot(out, "12_daily_bay", 40)
	bay.hud._open_daily()
	await _shot(out, "12_daily_window", 10)
	bay.hud.close_window()
	bay.hud._on_task_done("brush")
	await _shot(out, "12_daily_ready", 25)
	bay.treasure.dig()
	await _shot(out, "12_daily_dig_0", 50)
	var middle: Vector2 = bay.camera.unproject_position(bay.treasure.global_position + Vector3(0, 0.3, 0))
	for i in 9:
		bay.treasure.rub(middle + Vector2(-150 + i * 20, 40 - i * 12), 20.0)
	await _shot(out, "12_daily_dig_1", 4)
	for i in 200:
		if not bay.treasure.prize.is_empty():
			break
		bay.treasure.rub(middle + Vector2(sin(i * 0.31) * 190.0, cos(i * 0.13) * 130.0), 20.0)
	await _shot(out, "12_daily_open_1", 54)
	await _shot(out, "12_daily_open_2", 40)
	bay.treasure.finish()
	bay.hud._open_album()
	bay.hud._window.page = "finds"
	bay.hud._window._fill()
	await _shot(out, "12_daily_album", 30)


## Powers on the belly slide, the page of the shop and the sea under the ice.
func _powers(out: String, game: Node) -> void:
	seed(4)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_powers.json"
	save.coins = 640
	save.powers.assign({"magnet": 3, "turbo": 1, "hole": 2})
	change_scene_to_file(game.SLIDE)
	for i in 3:
		await process_frame
	var ride := current_scene
	await _shot(out, "11_powers_start", 20)
	ride._hud.open_shop()
	await _shot(out, "11_powers_shop", 10)
	ride._hud.close_window()
	root.disable_3d = true
	ride.start()
	var left := ["magnet", "turbo", "hole"]
	while not left.is_empty():
		ride._safe = 1.0
		for item: Dictionary in ride.track.items:
			if item.kind in left and item.s > ride.s + 0.3:
				ride.goal = item.u
				if item.s < ride.s + 7.5 and not item.has("shot"):
					item["shot"] = true
					await _ride_shot(out, "11_powers_%s_ahead" % item.kind, 0)
				break
		await process_frame
		for what: String in left.duplicate():
			if ride.powers[what] > 0.0:
				left.erase(what)
				await _ride_shot(out, "11_powers_%s_1" % what, 14 if what != "hole" else 6)
				await _ride_shot(out, "11_powers_%s_2" % what, 45)
	while ride.deep != null:
		await process_frame
	await _ride_shot(out, "11_powers_up", 9)


func _ride_shot(out: String, shot: String, frames: int) -> void:
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))
	root.disable_3d = true
	print("saved %s  %d triangles, %d draws" % [shot, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])


## The snowball battle: choosing, a round played by the computer, the star shows, the card. "battle_king": this penguin only; "battle_lobby": only choosing, "battle_arena2": the second arena.
func _battle(out: String, game: Node, what: String) -> void:
	seed(5)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_battle_%s.json" % what
	save.coins = 95
	for who: String in ["blue", "beanie", "pirate", "king", "chubby", "rainbow", "olek", "ola", "chef", "robot"]:
		save.penguins.append(who)
	save.battle.seen = what != ""
	save.battle.cups = 8
	save.battle.steps = 24
	save.battle.taken = [0, 1, 2, 3, 4]
	save.battle.looks = ["melon"]
	save.battle.look = "melon"
	save.battle.penguins = {"olek": [5, 3, 3], "kaniek": [9, 7, 5], "blue": [2, 1, 1]}
	change_scene_to_file(game.BATTLE)
	await process_frame
	await process_frame
	var scene := current_scene
	if what in ["choose", "lobby"]:
		await _ride_shot(out, "11_battle_choose", 50)
		scene.choose("king")
		scene.lobby._turn = 1
		await _ride_shot(out, "11_battle_choose_star", 60)
		scene.hud._open("all")
		await _ride_shot(out, "11_battle_all", 8)
		scene.hud.close_window()
		scene.hud._open("road")
		await _ride_shot(out, "11_battle_season", 12)
		scene.hud.close_window()
		if what == "lobby":
			return
	var arena := int(what.trim_prefix("arena")) if what.begins_with("arena") else 1
	var species := what if what != "" and not what.begins_with("arena") else "ola" if arena > 1 else "olek"
	scene.choose(species)
	await process_frame
	scene.start(7, arena)
	if what == "":
		await _ride_shot(out, "11_battle_start", 56)
	else:
		scene._age = 9.0
	var me: Object = scene.battle.fighters[0]
	var helper: Object = load("res://scripts/world/battle/battle_bot.gd").new(scene.battle, me, 0.5)
	var number := 0
	for i in 700:
		root.disable_3d = true  # as on the slide: only the pictures are drawn
		helper.step(1.0 / 30.0)
		scene.hud.pad.stick = me.want
		await process_frame
		if scene.state != "play":
			break
		if i in [90, 240, 420] and what == "":
			number += 1
			await _ride_shot(out, "11_battle_play_%d" % number, 0)
		if arena > 1 and i in [100, 400]:
			await _ride_shot(out, "11_battle_%s_%d" % [what, i], 0)
			if i == 400:
				return
		if i == 150 and arena == 1:
			me.star = 1.0
			me.snowman = 0.0
			scene.battle.use_star(me, scene.battle.easy_aim(me, true), 4.0)
			for k in 4:
				await _ride_shot(out, "11_battle_star_%s_%d" % [species, k + 1], 14)
			if what != "":
				return
	scene.hud.pad.aiming = true
	scene.hud.pad.aim = Vector2(0.7, -0.3)
	scene.hud.pad.stick = Vector2(0.4, 0.5)
	await _ride_shot(out, "11_battle_aim", 2)
	scene.hud.pad.let_go()
	if scene.state == "play":
		scene.battle.fighters[1].fish = 12
	await _ride_shot(out, "11_battle_over", 36)
	await _ride_shot(out, "11_battle_card", 60)


## Inside the igloo: living, furnishing, the shop, trying a piece and a room not bought yet.
func _house(out: String, game: Node) -> void:
	seed(5)
	var save: Node = root.get_node("Save")
	save.path = "user://screenshot_save_house.json"
	save.penguins.assign(["kaniek", "king", "chick", "pirate", "gentoo", "ola", "chubby", "wizard"])
	save.out.assign(["ola", "wizard"])
	save.coins = 950
	save.things.assign(["tophat", "scarf", "backpack"])
	save.dress["kaniek"] = ["scarf"]
	save.dress["king"] = ["backpack"]
	save._load_house({})
	change_scene_to_file(game.HOUSE)  # as a new player sees it
	await process_frame
	await process_frame
	await _shot(out, "20_house_first", 40)
	for piece: Array in [["sofa", 2.5, -1.7, 7], ["coffeetable", 0.8, 0.5, 0], ["plant", 1.5, -3.6, 0], ["coatrack", -3.3, -1.9, 0], ["shelf", 0.72, 2.2, 0], ["fridge", 3.9, 0.55, 7], ["bath", -2.7, 1.1, 7]]:
		save.furniture[piece[0]] = {"room": "living", "x": piece[1], "z": piece[2], "turn": piece[3]}
	change_scene_to_file(game.HOUSE)
	await process_frame
	await process_frame
	var house := current_scene
	await _shot(out, "20_house", 20)
	for id: String in ["bed", "sofa", "bath", "fridge", "rug"]:
		house.pieces[id].play()
	await _shot(out, "20_house_playing", 75)
	house.evening = true
	await _shot(out, "20_house_evening", 60)
	house.evening = false
	house.furnish.start()
	house.furnish.choose("plant")
	house.furnish.put_away()
	house.furnish.choose("sofa")
	await _shot(out, "20_house_furnish", 60)
	house.furnish.stop()
	house.hud._open_shop()
	await _shot(out, "20_house_shop", 10)
	house.hud._window.turn_to("wall")
	await _shot(out, "20_house_walls", 10)
	house.hud.close_window()
	house.furnish.attempt("wall_fish")
	await _shot(out, "20_house_try", 60)
	house.furnish.refuse()
	house.go_to("kitchen")
	await _shot(out, "20_house_locked", 40)
