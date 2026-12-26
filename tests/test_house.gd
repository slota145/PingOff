extends "res://tests/test_base.gd"
## The ice house: buying, furnishing with the finger, saving, penguins on the furniture, and a child tapping everywhere.

var catalog: GDScript
var plan_script: GDScript


func run() -> void:
	seed(int(OS.get_environment("SEED")) if OS.has_environment("SEED") else 11)
	root.size = Vector2i(1280, 720)  # as on a phone
	catalog = load("res://scripts/core/catalog.gd")
	plan_script = load("res://scripts/world/house_plan.gd")
	_saving()
	_lists()
	_planning()
	save.penguins.assign(["kaniek", "king", "chick", "pirate", "gentoo", "ola", "chubby", "wizard", "dragon"])
	save.out.assign(["ola", "wizard"])
	save.dress["kaniek"] = ["scarf"]
	save.dress["king"] = ["backpack"]
	save.things.assign(["scarf", "backpack"])
	await _coming_in()
	await _shopping()
	await _furnishing()
	await _rooms()
	await _using()
	await _childs_play()
	await _leaving()


func _saving() -> void:
	save.load_game()
	check(save.rooms == ["living"] and save.furniture.size() == 3 and save.furniture["bed"].room == "living", "a new player has the first room with a bed, a lamp and a rug")
	save.coins = 100
	check(not save.buy_room("kitchen") and save.coins == 100, "100 coins are too few for the kitchen")
	save.coins = 1000
	check(save.buy_room("kitchen") and not save.buy_room("kitchen") and save.coins == 800, "the kitchen is paid once")
	check("floor_checker" in save.patterns and save.look_of("kitchen").floor == "checker", "the kitchen comes with its floor")
	check(save.buy_furniture("sofa", {"room": "living", "x": 2.0, "z": 0.0, "turn": 7}) and not save.buy_furniture("sofa", {"room": ""}) and save.coins == 700, "a sofa is paid once")
	check(save.buy_pattern("wall_fish") and not save.buy_pattern("wall_fish") and save.coins == 670, "a pattern is paid once")
	save.use_pattern("kitchen", "wall_fish")
	save.use_pattern("living", "wall_stars")
	check(save.look_of("kitchen").wall == "fish" and save.look_of("living").wall == "ice", "a pattern for one room, and only an own one")
	save.rooms.assign(["living"])
	save.furniture.clear()
	save.patterns.clear()
	save.looks.clear()
	save.load_game()
	check(save.rooms == ["living", "kitchen"] and save.furniture["sofa"].turn == 7 and is_equal_approx(save.furniture["sofa"].x, 2.0) and save.look_of("kitchen").wall == "fish", "the house is in the saved game")
	# an old save, and a broken one
	var file := FileAccess.open(save.path, FileAccess.READ)
	var data: Dictionary = JSON.parse_string(file.get_as_text())
	file.close()
	data.erase("house")
	_write(data)
	save.load_game()
	check(save.coins == 670 and save.furniture.size() == 3, "a save from before the house loads, with the first furniture")
	data["house"] = {"rooms": ["living", 5, "castle", "bathroom"], "furniture": {"sofa": {"room": "castle", "x": 1, "z": 1, "turn": 1}, "bath": "x", "fridge": {"room": "bathroom", "x": 1.0, "z": 0.0, "turn": 9},
		"ufo": {}}, "patterns": ["wall_fish", "wall_ufo", 7], "looks": {"living": {"wall": "ufo", "floor": "wood"}}, "now": "castle"}
	_write(data)
	save.load_game()
	check(save.rooms == ["living", "bathroom"] and save.furniture["sofa"].room == "" and save.furniture["bath"].room == "" and save.furniture["fridge"].turn == 1 and not save.furniture.has("ufo") and save.room_now == "",
		"nonsense in the save: every piece is kept, in the box when its place is wrong")
	check(save.patterns == ["wall_ice", "floor_wood", "wall_fish"] and save.look_of("living").wall == "ice", "only known patterns")
	save.rooms.assign(["living"])
	save._load_house({})


func _write(data: Dictionary) -> void:
	var file := FileAccess.open(save.path, FileAccess.WRITE)
	file.store_string(JSON.stringify(data))
	file.close()


func _lists() -> void:
	var good := true
	for id: String in catalog.FURNITURE:
		var piece: Dictionary = catalog.FURNITURE[id]
		good = good and catalog.ROOMS.has(piece.room) and piece.on in ["floor", "rug", "wall"] and piece.price >= 15 and piece.price <= 160
	check(good and catalog.FURNITURE.size() == 55, "55 pieces with prices")
	for id: String in catalog.furniture():
		check(ResourceLoader.exists("res://assets/ui/house_%s.png" % id), "%s has its picture" % id)
	for pattern: String in catalog.WALLS:
		good = good and ResourceLoader.exists("res://assets/house/wall_%s.jpg" % pattern)
	for pattern: String in catalog.FLOORS:
		good = good and ResourceLoader.exists("res://assets/house/floor_%s.jpg" % pattern)
	check(good, "every pattern has its picture")
	check(tr("ROOM_KITCHEN") != "ROOM_KITCHEN", "rooms have names")


func _planning() -> void:
	var plan: RefCounted = plan_script.new()
	for id: String in catalog.FIRST_FURNITURE:
		plan.tall[id] = 1.4
		check(plan.fits(id, catalog.FIRST_FURNITURE[id]), "the first %s stands well" % id)
		plan.places[id] = catalog.FIRST_FURNITURE[id]
	var bad := 0
	var none := 0
	for i in 300:  # pieces thrown anywhere, all kinds
		var id: String = catalog.FURNITURE.keys().pick_random()
		plan.places.erase(id)
		plan.tall[id] = 1.5
		var wall: bool = catalog.FURNITURE[id].on == "wall"
		var place: Dictionary = plan.nearest(id, {"room": "living", "x": randf_range(-9, 9) if not wall else randf_range(-3, 3), "z": randf_range(-9, 9), "turn": randi() % 8})
		if place.is_empty():
			none += 1
		else:
			bad += 0 if plan.fits(id, place) else 1
			plan.places[id] = place
		if plan.places.size() > 12:
			plan.places.erase(plan.places.keys().pick_random())
	check(bad == 0 and none < 220, "300 times the nearest free place (%d did not fit in a full room)" % none)
	plan.refresh()
	var lost := 0
	for i in 60:
		var from: Vector3 = plan.random_place()
		var to: Vector3 = plan.random_place()
		var way: PackedVector3Array = plan.way(from, to)
		if way.is_empty() or way[-1].distance_to(to) > 0.01 or not plan.is_free(from):
			lost += 1
	check(lost == 0, "penguins find every way between the furniture")
	check(plan.way(Vector3(0, 0, 30), Vector3.ZERO).is_empty(), "no way from outside")


func _coming_in() -> void:
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(4)
	var bay := current_scene
	check(bay._invitation != null, "the igloo invites those who have not been inside")
	bay.tap(bay.camera.unproject_position(bay.IGLOO))
	await wait_frames(25)
	check(current_scene.scene_file_path == game.HOUSE, "a tap on the igloo goes inside")
	var house := current_scene
	check(house.residents.size() == 6 and house.residents.all(func(who: Node) -> bool: return not who.species in save.out), "six penguins that are not in the bay are at home")
	check(house.pieces.size() == 3 and house.room == "living", "with the first furniture")
	house._notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(4)
	check(current_scene.scene_file_path == game.ENCLOSURE and current_scene._invitation == null, "and back to the bay")
	save.penguins.assign(["kaniek", "king"])
	save.out.assign(["kaniek", "king"])
	change_scene_to_file(game.HOUSE)
	await wait_frames(3)
	check(current_scene.residents.size() == 2, "when all are out, some come for a visit")
	save.penguins.assign(["kaniek", "king", "chick", "pirate", "gentoo", "ola", "chubby", "wizard", "dragon"])
	save.out.assign(["ola", "wizard"])
	change_scene_to_file(game.HOUSE)
	await wait_frames(3)


func _pick(house: Node, what: String, page: String) -> void:
	house.hud._open_shop()
	await wait_frames(2)
	house.hud._window.turn_to(page)
	await wait_frames(2)
	house.hud._window._grid.get_node(what).pressed.emit()
	await wait_frames(4)


func _shopping() -> void:
	var house := current_scene
	save.coins = 50
	await _pick(house, "sofa", "living")
	check(house.furnish.trying == "" and is_instance_valid(house.hud._window), "too poor for the sofa: the shop shakes its head")
	house.hud.close_window()
	save.coins = 2000
	await _pick(house, "sofa", "living")
	check(house.furnish.trying == "sofa" and house.pieces.has("sofa") and not save.furniture.has("sofa") and house.hud._offer.visible, "the sofa can be tried")
	house.furnish.refuse()
	await wait_frames(3)
	check(save.coins == 2000 and not house.pieces.has("sofa") and not house.furnish.active and not save.furniture.has("sofa"), "no: everything as before")
	await _pick(house, "sofa", "living")
	house.furnish.buy()
	await wait_frames(3)
	check(save.coins == 1900 and house.pieces.has("sofa") and save.furniture["sofa"].room == "living" and not house.furnish.active, "yes: the sofa is here")
	for id: String in catalog.furniture():
		if save.furniture.has(id):
			continue
		save.coins = 300
		await _pick(house, id, catalog.FURNITURE[id].room)
		house.furnish.buy()
		await wait_frames(2)
		check(house.pieces.has(id) and house.plan.fits(id, house.plan.places[id]), "%s is bought and has its place" % id)
		if house.pieces.size() > 10:  # all of them would not fit in one room
			save.furniture.erase(id)
			house._fill_room()
	save.coins = 300
	await _pick(house, "wall_fish", "wall")
	check(house._paper.wall.albedo_texture.resource_path.ends_with("wall_fish.jpg") and save.look_of("living").wall == "ice", "a pattern can be tried")
	house.go_back()
	await wait_frames(2)
	check(house._paper.wall.albedo_texture.resource_path.ends_with("wall_ice.jpg") and not house.furnish.active and current_scene == house, "the back button is a no")
	await _pick(house, "wall_fish", "wall")
	house.furnish.buy()
	check(save.look_of("living").wall == "fish", "the pattern is on the wall")
	await _pick(house, "wall_ice", "wall")
	check(save.look_of("living").wall == "ice", "an own pattern is put on at once")
	for id: String in save.furniture:  # nothing may be lost
		check(save.furniture[id].room == "living", "%s stands in the room" % id)


func _press(at: Vector2, pressed: bool) -> void:
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = pressed
	click.position = at
	click.global_position = at
	current_scene._unhandled_input(click)


func _move(at: Vector2) -> void:
	var move := InputEventMouseMotion.new()
	move.position = at
	move.global_position = at
	current_scene._unhandled_input(move)


func _good_places(house: Node) -> String:
	for id: String in house.pieces:
		if not house.plan.fits(id, house.plan.places[id]):
			return id + " does not fit"
		if house.furnish.trying == "" and (save.furniture[id].room != house.room or not is_equal_approx(save.furniture[id].x, house.plan.places[id].x)):
			return id + " is somewhere else in the save"
	return ""


func _furnishing() -> void:
	var house := current_scene
	house.furnish.start()
	await wait_frames(50)
	check(house.furnish.active and house.residents.all(func(who: Node) -> bool: return Vector2(who.position.x, who.position.z).length() > 5.8), "penguins look on from outside")
	var wrong := ""
	var moved := 0
	for i in 60:
		var id: String = house.pieces.keys().pick_random()
		var piece: Node3D = house.pieces[id]
		var from: Vector2 = house.camera.unproject_position(piece.global_position + Vector3(0, piece.box.end.y * 0.5, 0))
		var before: Dictionary = house.plan.places[id].duplicate()
		house.furnish.choose("")
		_press(from, true)
		var to := Vector2(randf_range(0, 1280), randf_range(0, 560))
		for k in 5:
			_move(from.lerp(to, (k + 1) / 5.0))
			await process_frame
		var held: String = house.furnish.chosen
		_press(to, false)
		if held == id and house.plan.places[id] != before:
			moved += 1
		if i % 3 == 0:
			house.furnish.turn()
		await wait_frames(2)
		wrong = wrong if wrong != "" else _good_places(house)
	check(wrong == "" and moved > 15, "60 drags: nothing overlaps or leaves the room (%d pieces moved) %s" % [moved, wrong])
	await wait_frames(12)
	var stray: Array = house.pieces.keys().filter(func(id: String) -> bool: return house.pieces[id].position.distance_to(plan_script.spot(id, house.plan.places[id]).origin) > 0.02)
	check(stray.is_empty(), "every piece has landed on its place %s" % str(stray))
	house.furnish.choose("plant")
	house.furnish.put_away()
	await wait_frames(2)
	check(not house.pieces.has("plant") and save.furniture["plant"].room == "" and house.hud._row.has_node("plant"), "the plant is in the box")
	house.hud._row.get_node("plant").pressed.emit()
	await wait_frames(2)
	check(house.pieces.has("plant") and not house.hud._row.has_node("plant") and _good_places(house) == "", "and out again")
	var on := Vector2.ZERO
	for id: String in house.pieces:  # one that is not hidden behind another
		if not house.furnish._held:
			on = house.camera.unproject_position(house.pieces[id].global_position + Vector3(0, house.pieces[id].box.end.y * 0.6, 0))
			house.furnish.grab(on)
	for k in 6:
		house.furnish.drag(on.lerp(Vector2(640, 700), (k + 1) / 6.0))
	house.furnish.drop(Vector2(640, 700))
	await wait_frames(2)
	check(save.pieces_in("").size() == 1, "a piece dragged down goes into the box")
	house.furnish.pull_out(_boxed(), Vector2(640, 500))
	house.furnish.drag(Vector2(700, 420))
	house.furnish.drop(Vector2(700, 420))
	await wait_frames(10)
	check(save.pieces_in("").is_empty() and _good_places(house) == "", "a piece pulled out of the box with the finger stands in the room")
	house.furnish.stop()
	await wait_frames(60)
	check(house.residents.all(func(who: Node) -> bool: return Vector2(who.position.x, who.position.z).length() < 5.5), "penguins are back in the room")
	var layout: Dictionary = save.furniture.duplicate(true)
	change_scene_to_file(game.HOUSE)
	await wait_frames(4)
	var same := true
	for id: String in layout:
		same = same and layout[id].room == save.furniture[id].room and is_equal_approx(layout[id].x, save.furniture[id].x) and layout[id].turn == save.furniture[id].turn
	check(same and current_scene.pieces.size() == layout.size(), "after coming back everything stands where it stood")


func _boxed() -> String:
	var all: Array = save.pieces_in("")
	return all[0] if not all.is_empty() else "bed"


func _rooms() -> void:
	var house := current_scene
	save.coins = 250
	house.go_to("kitchen")
	await wait_frames(20)
	check(house.room == "kitchen" and not house.is_open() and house.pieces.is_empty() and house.hud._lock.visible and not house.hud._shop.visible, "the kitchen is locked, but it can be seen")
	_press(Vector2(640, 400), true)
	_press(Vector2(640, 400), false)
	house.furnish.start()
	check(not house.furnish.active and save.room_now == "living", "nothing to do in a locked room")
	house.hud._lock.pressed.emit()
	await wait_frames(5)
	check("kitchen" in save.rooms and save.coins == 50 and house.residents.all(func(who: Node) -> bool: return who.visible), "bought: penguins come in")
	check(not house.buy_room(), "a room is paid once")
	for i in 5:
		house._on_arrow(1)
		house._on_arrow(1)
		await wait_frames(9)
	await wait_frames(20)
	house.go_to("living")
	await wait_frames(20)
	check(house.room == "living" and house.pieces.size() == save.pieces_in("living").size() and not house.changing, "through all the rooms and back")


func _using() -> void:
	var house := current_scene
	save.furniture.clear()
	save._load_house({})
	for id: String in catalog.furniture():
		save.furniture[id] = {"room": "", "x": 0.0, "z": 0.0, "turn": 0}
	house._fill_room()
	for id: String in catalog.furniture():  # one after another, in the middle of the room
		save.furniture[id] = {"room": "living", "x": 0.0, "z": 0.0 if catalog.FURNITURE[id].on != "wall" else 2.0, "turn": randi() % 8}
		house._fill_room()
		var piece: Node3D = house.pieces[id]
		for who in house.residents:
			who.stop()
		piece.press()
		piece.play()
		var came := false
		for i in 90:
			await process_frame
			came = came or not piece.guests().is_empty()
		check(came or piece.slots().is_empty(), "%s: somebody uses it" % id)
		for i in 40:  # impatient
			piece.play()
			await wait_frames(3)
		for i in 500:
			await process_frame
		check(house.residents.all(func(who: Node) -> bool: return Vector2(who.position.x, who.position.z).length() < 5.6 and who.position.y < 3.0), "%s: nobody is lost" % id)
		save.furniture[id].room = ""
		house._fill_room()
	check(house.residents.all(func(who: Node) -> bool: return who.toy == ""), "no penguin remembers a piece that is gone")


func _childs_play() -> void:
	var house := current_scene
	save._load_house({})
	save.rooms.assign(["living", "kitchen", "bathroom"])
	save.coins = 700
	house.room = "living"
	house._fill_room()
	var wrong := ""
	for i in 700:
		if current_scene != house:
			break
		var buttons: Array = house.hud._root.find_children("*", "BaseButton", true, false).filter(func(button: BaseButton) -> bool:
			return button.is_visible_in_tree() and button != house.hud._back)
		var roll := randf()
		if roll < 0.35 and not buttons.is_empty():
			(buttons.pick_random() as BaseButton).pressed.emit()
		elif roll < 0.75:
			var at := Vector2(randf_range(150, 1130), randf_range(40, 700))
			_press(at, true)
			if randf() < 0.5:
				at = Vector2(randf_range(150, 1130), randf_range(40, 700))
				_move(at)
				await process_frame
				_move(at + Vector2(9, 5))
			_press(at, false)
		elif roll < 0.78:
			house.hud.close_window()
		elif roll < 0.80 and house.furnish.active:
			house.go_back()
		await wait_frames(randi_range(1, 5))
		if not house.changing and house.is_open() and not house.furnish._held:
			wrong = wrong if wrong != "" else _good_places(house)
	house.furnish.stop()
	check(wrong == "", "a minute of tapping everywhere: the room is in order %s" % wrong)
	var known: Array = catalog.FIRST_FURNITURE.keys()
	check(known.all(func(id: String) -> bool: return save.furniture.has(id)) and save.coins >= 0, "nothing is lost (%d coins left, %d pieces)" % [save.coins, save.furniture.size()])


func _leaving() -> void:
	for moment in 6:  # in the middle of everything
		change_scene_to_file(game.HOUSE)
		await wait_frames(4)
		var house := current_scene
		if moment == 0:
			for id: String in house.pieces:
				house.pieces[id].play()
			await wait_frames(20)
		elif moment == 1:
			house.furnish.start()
			house.furnish.choose("bed")
			house.furnish._held = true
			house.furnish.drag(Vector2(500, 300))
			house.furnish.drag(Vector2(700, 300))
			await wait_frames(3)
		elif moment == 2:
			house.go_to("kitchen")
			await wait_frames(2)
		elif moment == 3:
			save.coins = 500
			house.furnish.attempt("bath" if not save.furniture.has("bath") else "wall_stars")
			await wait_frames(5)
		elif moment == 4:
			house.hud._open_shop()
			await wait_frames(2)
		house.hud.back_pressed.emit()
		house.hud.back_pressed.emit()
		for i in 4:
			if current_scene == house:
				house.go_back()
				await wait_frames(3)
		await wait_frames(3)
		check(current_scene.scene_file_path == game.ENCLOSURE, "leaving in the middle, moment %d" % moment)
	await wait_frames(30)
	check(current_scene.hud._album.visible, "the album is still in the bay")
