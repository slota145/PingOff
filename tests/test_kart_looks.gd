extends "res://tests/test_base.gd"
## The workshop: what a kart can wear, trying on, buying, saving; and the ghost of the player's best drive.


func run() -> void:
	(load("res://scripts/world/kart/kart_ghost.gd") as GDScript).set("where_", "user://looks_ghost_%s.dat")  # other tests drive at the same time
	DirAccess.remove_absolute("user://looks_ghost_town.dat")
	_things()
	_saved()
	_worn()
	await _workshop()
	_ghost()
	await _on_track()


func _things() -> void:
	var all := true
	for kind in KartLook.KINDS:
		for id: String in Catalog.KART_LOOKS[kind]:
			var there := true
			match kind:
				"wheel", "tail":
					there = (ResourceLoader.exists(KartLook.MODEL % [kind, id]) or KartLook.DYES.has(kind + "_" + id)) and ResourceLoader.exists("res://assets/ui/kart_%s_%s.png" % [kind, id])
				"sticker":
					there = ResourceLoader.exists("res://assets/ui/kart_sticker_%s.png" % id)
				"paint":
					there = KartLook.PAINTS.has(id)
				"smoke":
					there = KartLook.SMOKES.has(id)
			if not there:
				print("missing: ", kind, " ", id)
			all = all and there and int(Catalog.KART_LOOKS[kind][id]) != 0 and (Catalog.KART_LOOKS[kind][id] > 0 or kind + "_" + id in KartCareer.won(99))
	check(all, "everything in the workshop has a model or a picture and a price")
	all = true
	for car in KartCar.IDS:
		var at := KartLook.tail_place(car)
		all = all and tr("KART_" + car.to_upper()) != "KART_" + car.to_upper() and KartLook.OLD.has(car) and at.y > 0.3 and at.y < 1.3 and at.z < -0.9
		var skin := KartLook.sticker(car, "star")
		all = all and skin != null
		if skin:
			skin.free()
	check(all, "every kart has a name and a place for a tail and for a sticker")


func _saved() -> void:
	save.kart = save._known_kart(null)
	save.coins = 85
	check(save.kart_look("red").is_empty() and save.kart.ghost, "a new kart is as it was made")
	check(save.buy_look("wheel", "donut") and save.coins == 5 and not save.buy_look("wheel", "donut") and not save.buy_look("wheel", "neon"), "a thing is bought once, and only with enough coins")
	save.dress_kart("red", "wheel", "donut")
	save.dress_kart("red", "wheel", "neon")
	save.dress_kart("fish", "wheel", "donut")
	check(save.kart_look("red") == {"wheel": "donut"} and save.kart_look("fish") == {"wheel": "donut"}, "it fits every kart, what is not bought does not stay")
	var again: Dictionary = save._known_kart(JSON.parse_string(JSON.stringify(save.kart)))
	check(again.trims == ["wheel_donut"] and again.looks == {"red": {"wheel": "donut"}, "fish": {"wheel": "donut"}}, "looks are saved")
	again = save._known_kart({"trims": ["wheel_x", 5, "paint_red"], "looks": {"red": {"wheel": "x", "paint": "red", "tail": "wing"}, "nobody": {}, "egg": 3}, "ghost": 1})
	check(again.trims == ["paint_red"] and again.looks.red == {"paint": "red"} and again.ghost, "nonsense in the saved game does no harm")
	save.dress_kart("red", "wheel", "")
	check(save.kart_look("red").is_empty() and save.has_look("wheel", "donut"), "taken off, but still there")


func _worn() -> void:
	var all := true
	for car_id in KartCar.IDS:
		var plain := KartCar.make(car_id)
		var car := KartCar.make(car_id, {"wheel": "melon", "paint": "blue", "sticker": "star", "tail": "wings", "smoke": "hearts"})
		all = all and car._wheels.size() == plain._wheels.size() and car._puffs.size() == 1 and car._beats.size() == 2
		var body: MeshInstance3D = car._body.get_node("Body")
		var before: MeshInstance3D = plain._body.get_node("Body")
		var changed := 0
		var now: PackedColorArray = body.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
		var old: PackedColorArray = before.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
		for i in now.size():
			changed += int(not now[i].is_equal_approx(old[i]))
		if changed < now.size() * 0.08:
			print("hardly painted: ", car_id, " ", changed, " of ", now.size())
			all = false
		car.speed = 20.0
		car.boost = 1.0
		car._process(0.05)
		plain.free()
		car.free()
	check(all, "all karts can wear everything, the paint shows, the plain kart stays plain")
	var luck := RandomNumberGenerator.new()
	for i in 20:
		var look := KartLook.surprise(luck)
		all = all and KartLook.known(look) == look
	check(all, "rivals wear only what there is")


func _workshop() -> void:
	save.kart = save._known_kart(null)
	save.coins = 100
	change_scene_to_file("res://scenes/kart_shop.tscn")
	await wait_frames(4)
	game = current_scene
	check(game.name == "KartShop" and game.car.id == "red" and game.hud._grid.get_child_count() == Catalog.KART_LOOKS.wheel.size() + 1, "the workshop shows the kart and the wheels")
	game.hud._grid.get_node("donut").pressed.emit()
	await wait_frames(2)
	check(game.tried == ["wheel", "donut"] and save.coins == 100 and game.hud._buy.visible and save.kart_look("red").is_empty(), "a tap only tries on")
	game.hud._tabs.get_node("paint").pressed.emit()
	await wait_frames(2)
	check(game.tried == ["", ""] and not game.hud._buy.visible, "another shelf: what was tried on is off again")
	game.hud._grid.get_node("rainbow").pressed.emit()
	game.hud._buy.pressed.emit()
	check(save.coins == 100 and game.tried == ["paint", "rainbow"], "too dear: nothing happens")
	game.hud._grid.get_node("pink").pressed.emit()
	game.hud._buy.pressed.emit()
	await wait_frames(2)
	check(save.coins == 70 and save.kart_look("red") == {"paint": "pink"} and not game.hud._buy.visible, "the big button buys it and it stays on")
	game.hud._grid.get_node("plain").pressed.emit()
	check(save.kart_look("red").is_empty(), "off")
	game.hud._grid.get_node("pink").pressed.emit()
	check(save.kart_look("red") == {"paint": "pink"} and save.coins == 70, "and on again for nothing")
	game.hud.open_garage()
	await wait_frames(2)
	game.hud._window._tap("sledge", null)
	await wait_frames(3)
	check(game.car.id == "sledge" and save.kart.car == "sledge", "another kart from the garage")
	for kind in KartLook.KINDS:
		game.hud.show_kind(kind)
		for id: String in Catalog.KART_LOOKS[kind]:
			game.try_on(kind, id)
			await wait_frames(1)
	await wait_frames(4)
	check(is_instance_valid(game.car) and game.car.is_inside_tree(), "everything tried on in a hurry")
	game.go_back()
	await wait_frames(6)
	check(current_scene.name == "Kart" and current_scene.actors[0].car.id == "sledge", "back to the race")


func _ghost() -> void:
	var file := "user://looks_ghost_town.dat"
	if FileAccess.file_exists(file):
		DirAccess.remove_absolute(file)
	var who := Node3D.new()
	root.add_child(who)
	var ghost: Node3D = (load("res://scripts/world/kart/kart_ghost.gd") as GDScript).new()
	root.add_child(ghost)
	ghost.set_up("town")
	for i in 100:
		who.position.x = i
		ghost.go(i / 30.0, who, Vector3.ZERO)
	check(not ghost.done(3.3, "kaniek", "red") and FileAccess.file_exists("user://looks_ghost_town.dat"), "the first drive becomes the ghost, nobody was beaten")
	ghost.free()
	ghost = (load("res://scripts/world/kart/kart_ghost.gd") as GDScript).new()
	root.add_child(ghost)
	ghost.set_up("town")
	ghost.go(1.55, who, Vector3(0, 0, 50))
	check(ghost.time == 3.3 and absf(ghost.where().x - 46.5) < 1.6, "it drives as the player did")
	ghost.go(9.0, who, Vector3.ZERO)
	check(ghost.where() == Vector3.INF, "and is gone at the end")
	check(not ghost.done(3.4, "kaniek", "red") and ghost.done(3.0, "kaniek", "red"), "only a quicker drive beats it")
	ghost.free()
	var bad := FileAccess.open(file, FileAccess.WRITE)
	bad.store_var({"time": 3.0, "way": "?"})
	bad.close()
	ghost = (load("res://scripts/world/kart/kart_ghost.gd") as GDScript).new()
	root.add_child(ghost)
	ghost.set_up("town")
	check(ghost.time == 0.0, "a broken file is no ghost")
	ghost.free()
	who.free()
	DirAccess.remove_absolute(file)


func _on_track() -> void:
	game = current_scene
	check(not game.hud._ghost.visible, "no switch before there is a ghost")
	game.robot = true
	game.start()
	for i in 200:
		await process_frame
		if game.state == "run" and game.race.time > 2.0:
			break
	game.me.s = game.race.finish() - 1.0
	game.me.speed = 20.0
	await wait_frames(20)
	check(game.state == "finish" and FileAccess.file_exists("user://looks_ghost_town.dat"), "a finished race leaves a ghost")
	change_scene_to_file("res://scenes/kart.tscn")
	await wait_frames(4)
	game = current_scene
	check(game.hud._ghost.visible and game._ghost._shape != null, "next time it is there")
	game.hud._ghost.pressed.emit()
	await wait_frames(2)
	check(not save.kart.ghost and game._ghost._shape == null, "and can be switched off")
	DirAccess.remove_absolute("user://looks_ghost_town.dat")
