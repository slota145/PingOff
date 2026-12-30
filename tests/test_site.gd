extends "res://tests/test_base.gd"
## The building site: the ground, the blocks, every machine, orders, the saved site; the scene with its windows.


func run() -> void:
	_plans()
	_earth()
	_falls()
	_machines()
	_orders()
	_file()
	await _scene()


func _plans() -> void:
	var plans: GDScript = load("res://scripts/world/site/site_plans.gd")
	var ok := true
	var most := 0
	for id: String in plans.HOUSES:
		var some: Array = plans.blocks(id)
		most = maxi(most, some.size())
		var cells := {}
		for one: Dictionary in some:
			cells[one.cell] = true
		var size: Vector3i = plans.size_of(id)
		ok = ok and size.x * 1.6 <= 9.0 and size.z * 1.6 <= 7.6 and cells.size() == some.size()
	check(ok and most <= 75, "every old house fits its lot (at most %d blocks)" % most)


func _earth() -> void:
	var ground := SiteGround.new()
	var out := ground.dig(Vector2(0, 0), 1.5, 0.6)
	check(out > 1.0 and ground.height(Vector2.ZERO) < -0.5, "a scoop leaves a hole (%.1f m3)" % out)
	ground.heap(Vector2(5, 0), out)
	check(ground.height(Vector2(5, 0)) > 0.3, "and makes a heap")
	for i in 12:
		ground.dig(Vector2(0, 0), 1.2, 0.6)
	for i in 200:
		ground.settle()
	var steep := 0.0
	for x in range(-8, 8):
		steep = maxf(steep, absf(ground.height(Vector2(x * 0.5, 0)) - ground.height(Vector2(x * 0.5 + 0.5, 0))))
	check(steep < 0.62 and ground.height(Vector2.ZERO) >= SiteGround.DEEP, "steep walls slide down (%.2f)" % steep)
	var before := ground.hole(Vector2.ZERO, 5.0)
	for i in 60:
		ground.pour(Vector2.ZERO, 0.8)
	check(ground.hole(Vector2.ZERO, 2.4) < 0.6 and before > 4.0, "concrete fills it")
	var level := 6.0
	for i in 40:
		level = ground.push(Vector2(3.0 + i * 0.1, 0), Vector2.RIGHT, 3.0, level)
	check(ground.height(Vector2(5, 0)) < 0.05 and level > 5.9, "the blade takes the heap away")
	var twin := SiteGround.new()
	check(twin.from_bytes(ground.to_bytes()) and absf(twin.height(Vector2(1, 1)) - ground.height(Vector2(1, 1))) < 0.03 and ground.to_bytes().size() < 20000, "written down small (%d bytes)" % ground.to_bytes().size())


func _falls() -> void:
	for id: String in SitePlans.HOUSES:
		var ground := SiteGround.new()
		var blocks := SiteBlocks.new(ground)
		var house := blocks.raise(id, 0, Vector2.ZERO)
		for i in 60:
			blocks.step(1.0 / 30)
		var quiet: bool = house.standing.size() == house.total
		for i in 40:
			for block in blocks.all:
				if block.state == SiteBlocks.STAND and block.cell.y == 0:
					blocks.hit(block, 2, Vector3(2, 1, 0))
					break
			for k in 6:
				blocks.step(1.0 / 30)
		for i in 400:
			blocks.step(1.0 / 30)
		var still := blocks.all.filter(func(one: SiteBlocks.Block) -> bool: return one.state == SiteBlocks.FALL).size()
		var sunk := blocks.all.filter(func(one: SiteBlocks.Block) -> bool: return one.at.y < 0.6).size()
		check(quiet and house.done and still <= 3 and sunk == 0, "%s stands, falls as a whole and comes to rest (%d still moving, %d sunk)" % [id, still, sunk])


func _drive(game_: SiteGame, seconds: float) -> void:
	for i in int(seconds * 30):
		game_.step(1.0 / 30)


func _machines() -> void:
	for kind: String in SiteMachine.KINDS:
		var game_ := SiteGame.new(1)
		game_.open()
		var m := game_.machine
		m.change(kind)
		m.stick = Vector2(1, 0)
		_drive(game_, 1.5)
		var went := m.at.x > 3.0
		var worked := true
		var lot := game_.lots[1]
		match kind:
			"dozer":
				m.held = true
				m.at = Vector2(1.0, 18.5)
				_drive(game_, 1.6)
				worked = game_.ground.height(Vector2(6.0, 18.5)) < 0.4
			"truck":
				m.at = SiteGame.SILO
				m.stick = Vector2.ZERO
				_drive(game_, 1.5)
				worked = m.load > 6.0
				m.at = Vector2(5, 5)
				m.press()
				_drive(game_, 3.0)
				worked = worked and m.load == 0.0 and game_.ground.high.slice(0).duplicate().size() > 0
			"roller":
				m.held = true
				_drive(game_, 1.0)
				worked = game_.ground.look.count(255) > 0
			"mixer":
				game_.ground.dig(Vector2(0, 5), 2.0, 1.5)
				m.at = Vector2(4.4, 5)
				m.speed = 0.0
				m.yaw = PI / 2
				m.stick = Vector2.ZERO
				m.held = true
				_drive(game_, 3.0)
				worked = game_.ground.hole(Vector2(0, 5), 2.0) < 1.5
			"excavator", "drill":
				m.stick = Vector2.ZERO
				m.at = Vector2(0, 5)
				m.yaw = 0.0
				m.press()
				_drive(game_, 1.2)
				worked = game_.ground.hole(m.front(4.5), 2.5) > 0.8
		check(went and worked, kind + " drives and does its work on the ground")
		if kind in ["excavator", "dozer", "crane", "jaws", "drill", "tank"]:
			m.act = ""
			m.at = lot.at + Vector2(0, 11.0 if kind == "tank" else 8.6)
			m.yaw = PI
			m.speed = 0.0
			m.held = true
			var used := 0.0
			while lot.state == "old" and used < 100.0:
				if kind in ["dozer"]:
					m.stick = (lot.at - m.at).normalized() if fmod(used, 3.0) < 1.8 else Vector2(0.2, 1)
				else:
					m.stick = Vector2.ZERO
					if fmod(used, 2.0) > 1.85:
						m.stick = Vector2(0, -1)
				_drive(game_, 0.1)
				used += 0.1
			check(lot.state == "down", "%s brings a house down in %.0f s (at %s, load %.1f, high %.1f, standing %d)" % [kind, used, m.at - lot.at, m.load, m.high, lot.house.standing.size()])


func _orders() -> void:
	var game_ := SiteGame.new(0)
	game_.open()
	var seen := {"all": false, "coins": 0, "orders": []}
	game_.all_done.connect(func() -> void: seen.all = true)
	game_.coins_came.connect(func(_at: Vector3, much: int) -> void: seen.coins += much)
	game_.order_done.connect(func(which: String) -> void: seen.orders.append(which))
	for one in game_.finds:
		for i in 5:
			game_.ground.dig(one.at, 1.5, 0.6)
			_drive(game_, 0.1)
	check(game_.order("find") == [4.0, 4.0], "all treasures come out of the ground")
	for i in 40:
		game_.ground.dig(SiteGame.POOL + Vector2.from_angle(i) * 1.8, 1.5, 0.6)
		_drive(game_, 0.1)
	check(game_.pool, "a pool")
	for i in 3:
		var house := game_.lots[i].house
		for turn in 60:
			game_.blocks.blast(Vector3(house.at.x + randf_range(-3, 3), 1.0, house.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
			_drive(game_, 0.1)
			if game_.lots[i].state == "down":
				break
		_drive(game_, 2.5)
		check(game_.waits(i), "lot %d waits for something new" % i)
		game_.clear(i)
		game_.built(i, 2)
	check(seen.all and (seen.orders as Array).size() == 4, "all orders done (%d coins)" % seen.coins)
	check(seen.coins > 250 and seen.coins < 500, "worth it")


func _file() -> void:
	var game_ := SiteGame.new(2)
	game_.open()
	game_.ground.dig(Vector2(3, 3), 2.0, 1.0)
	var house := game_.lots[0].house
	game_.blocks.take(house.standing.values()[-1], "test")
	game_.lots[1].state = "built"
	game_.save_site()
	var saved := SiteGame.load_site(2)
	var twin := SiteGame.new(2)
	twin.open(saved)
	check(absf(twin.ground.height(Vector2(3, 3)) + 1.0) < 0.1 and twin.lots[0].house.standing.size() == house.standing.size() and twin.lots[1].state == "built", "the site stays as it was left")
	check(SiteGame.load_site(3).is_empty(), "the next site begins fresh")


func _touch(site: Node, at: Vector2, down: bool, finger := 0) -> void:
	var event := InputEventScreenTouch.new()
	event.index = finger
	event.position = at
	event.pressed = down
	site.get_viewport().push_input(event, true)


func _scene() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://site.dat"))
	save.coins = 1000
	save.penguins.assign(["kaniek", "king"])
	save.site = save._known_site(null)
	change_scene_to_file("res://scenes/site.tscn")
	await wait_frames(6)
	var site: Node = current_scene
	var m: Object = site.game.machine
	check(site.hud.pad.call_stick, "the first time the stick calls")
	var view: Vector2 = site.hud.pad.size
	_touch(site, Vector2(200, view.y - 150), true)
	var drag := InputEventScreenDrag.new()
	drag.position = Vector2(290, view.y - 150)
	site.get_viewport().push_input(drag, true)
	var from: Vector2 = m.at
	await wait_frames(30)
	check(m.at.x > from.x + 2.0, "the thumb drives")
	_touch(site, drag.position, false)
	_touch(site, site.hud.pad.button_at(), true, 1)
	await wait_frames(20)
	check(site.game.ground.hole(m.at, 7.0) > 0.4, "the button digs")
	_touch(site, site.hud.pad.button_at(), false, 1)
	await wait_frames(45)
	check(not m.held and m.stick == Vector2.ZERO and save.site.seen, "and the thumbs are gone")
	site.hud.open_garage()
	await wait_frames(3)
	(site.hud._window.find_child("tank", true, false) as Button).pressed.emit()
	await wait_frames(3)
	check(save.coins == 400 and m.kind == "tank" and save.has_machine("tank") and not site.hud.is_open(), "a tank for 600")
	for kind: String in SiteMachine.KINDS:
		save.site.machines.append(kind)
		site.change_machine(kind)
		m.press()
		m.held = true
		await wait_frames(12)
		m.at = Vector2(0, 5)
	check(m.kind == "tank", "all machines on the screen")
	site.change_driver("king")
	site.hud.open_list()
	await wait_frames(4)
	check(site.hud.is_open() and not site.hud.pad.visible, "a window hides the thumbs")
	site.go_back()
	await wait_frames(3)
	check(site.hud.pad.visible and site.actor.driver.species == "king", "another driver")
	var before: int = save.coins
	for i in 3:
		var lot: Object = site.game.lots[i]
		for turn in 90:
			site.game.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.0, lot.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
			await wait_frames(2)
			if lot.state == "down":
				break
		lot.since = 9.0
		site._on_lot_pressed(i)
		await wait_frames(3)
		check(site.state == "build", "the crane comes to lot %d" % i)
		site.go_back()
		for turn in 300:
			if site.crane:
				site.crane.drop()
			await wait_frames(1)
			if site.state == "work":
				break
		check(site.state == "work" and lot.state == "built", "a new house stands")
	await _look_round(site)
	for kind: String in ["excavator", "dozer", "crane", "drill", "jaws", "tank"]:
		var road: Dictionary = load("res://scripts/world/site/site_model.gd").numbers("machines", kind).tracks
		var box := AABB(load("res://scripts/world/site/site_machine_actor.gd").link(road, 0, 0.0).origin, Vector3.ZERO)
		for i in 60:
			box = box.expand(load("res://scripts/world/site/site_machine_actor.gd").link(road, 0, i * load("res://scripts/world/site/site_machine_actor.gd").around(road) / 60.0).origin)
		check(absf(box.get_center().z) < 0.05 and absf(box.position.y - 0.09) < 0.02, "the tracks of the %s lie under it on the ground (%s)" % [kind, box])
	for id: String in ["t_flats", "t_icecream", "t_pool", "t_play", "t_museum", "t_fountain"]:
		var some: Dictionary = load("res://scripts/world/site/site_model.gd").meshes("c_" + id.trim_prefix("t_"))
		var far := 0.0
		for one: Mesh in some.values():
			far = maxf(far, one.get_aabb().get_center().length())
		check(some.size() == SitePlans.blocks(id).size() and far < 1.6, "every block of %s sits in its own cell (%.2f)" % [id, far])
	for i in 3:  # new houses can be knocked down too, again and again
		var lot: Object = site.game.lots[i]
		var was: String = lot.new
		for block: Object in site.game.blocks.all.duplicate():  # flying ruins may have cracked it: a fresh one
			if block.state == SiteBlocks.FALL or block.state == SiteBlocks.REST:
				site.game.blocks.take(block, "cleared")
		site.view.open_house(i)
		site.game.blocks.remove_house(lot.house)
		lot.house = site.game.blocks.raise(was, i, lot.at)
		site.view.show_new(i)
		check(lot.house.whole and site.view.news.has(i), "a new house in one piece")
		var one: Object = lot.house.standing.values()[0]
		site.game.blocks.hit(one, 1, Vector3.ZERO)
		await wait_frames(2)
		check(not lot.house.whole and not site.view.news.has(i) and lot.house.standing.size() == lot.house.total, "%s: the first knock opens it, nothing falls by itself" % was)
		await wait_frames(20)
		check(lot.house.standing.size() == lot.house.total, "%s stands (%d of %d, %s)" % [was, lot.house.standing.size(), lot.house.total, (site.game.machine.at - lot.at)])
		site.game.blocks.hit(one, 1, Vector3(0, 1, 2))
		await wait_frames(10)
		check(lot.house.standing.size() >= lot.house.total * 0.6, "%s: a block or a few are gone, not the house (%d of %d)" % [was, lot.house.standing.size(), lot.house.total])
		var saved: Dictionary = site.game.to_save()
		var again := SiteGame.new(site.game.number)
		again.open(saved)
		check(again.lots[i].new == was and again.lots[i].house.standing.size() == lot.house.standing.size() and not again.lots[i].house.whole, "half a house is kept")
		for turn in 90:
			site.game.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.0, lot.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
			await wait_frames(2)
			if lot.state == "down":
				break
		check(lot.state == "down" and lot.new != was and site.game.order("build")[0] == 3.0 and site.game.order("knock")[0] == 3.0, "%s is down, the orders stay done, %s comes next" % [was, lot.new])
	check(save.site.down >= 3 and save.coins > before + 100, "it brings coins (%d houses, %d coins)" % [save.site.down, save.coins - before])
	site.game.lots[3].house.standing.clear()
	site.game.lots[3].state = "down"
	site.game.lots[3].since = 9.0
	site._on_lot_pressed(3)
	await wait_frames(3)
	check(site.game.lots[3].state == "old" and not site.game.lots[3].house.standing.is_empty(), "an old house again")
	for i in 40:
		site.game.ground.dig(SiteGame.POOL + Vector2.from_angle(i) * 1.8, 1.5, 0.6)
	for one: Object in site.game.finds:
		site.game.ground.dig(one.at, 1.6, 2.2)
	await wait_frames(150)
	check(site.game.pool and range(12).all(func(i: int) -> bool: return site.game.ground.height(SiteGame.POOL + Vector2.from_angle(i) * 3.2) < -0.9), "water everywhere in the pool")
	check(site.game.finished and save.site.bones == 1 and site.hud.is_open(), "everything done: the card")
	(site.hud._window.find_child("Next", true, false) as Button).pressed.emit()
	await wait_frames(8)
	check(current_scene != site and current_scene.game.number == 1 and save.site.number == 1, "the next site")
	current_scene.game.ground.dig(Vector2(2, 2), 2.0, 1.0)
	current_scene.go_back()
	await wait_frames(4)
	change_scene_to_file("res://scenes/site.tscn")
	await wait_frames(4)
	check(current_scene.game.ground.height(Vector2(2, 2)) < -0.8, "the hole is still there")
	current_scene.go_back()
	await wait_frames(4)
	check(save._known_site({"machines": ["tank", "x", 3], "now": "crane", "bones": -4}) == {"number": 0, "down": 0, "bones": 0, "earned": 0, "machines": ["tank"], "now": "excavator", "seen": false, "looked": false}, "a broken save is mended")


## The camera and the upper half turn, and every tool works exactly where its mark is.
func _look_round(site: Node) -> void:
	var m: Object = site.game.machine
	var pad: Object = site.hud.pad
	site.still = false
	site.change_machine("excavator")
	m.at = Vector2(0, 4)
	m.yaw = PI
	m.load = 0.0
	await wait_frames(20)
	check(not m.looks() and absf(angle_difference(m.yaw + m.cab, PI)) < 0.1, "nobody has turned it: straight ahead")
	site._on_looked(Vector2(-253, 0))  # a quarter to the left... of the picture
	pad.looking = true
	await wait_frames(30)
	pad.looking = false
	var ahead: Vector2 = site._ahead()
	check(absf(absf(ahead.x) - 1.0) < 0.05 and m.looks() and SiteMachine.way(m.yaw + m.cab).dot(ahead) > 0.98, "the cab looks where the camera looks (%s)" % ahead)
	check(absf(angle_difference(m.yaw, PI)) < 0.05, "the tracks stay")
	var before: Vector2 = m.at
	pad.stick = Vector2(0, -1)
	await wait_frames(30)
	pad.stick = Vector2.ZERO
	check((m.at - before).normalized().dot(ahead) > 0.8, "up on the stick is away from the camera")
	await wait_frames(20)
	for kind: String in ["excavator", "drill"]:
		site.change_machine(kind)
		m.at = Vector2(4, 4)
		m.look = PI + site._turn
		m.load = 0.0
		await wait_frames(40)
		var spot := Vector2(m.mark.x, m.mark.z)
		check(m.mark_block == null and (spot - m.at).normalized().dot(ahead) > 0.95, "%s: a mark on the ground ahead" % kind)
		var high: float = site.game.ground.height(spot)
		m.press()
		await wait_frames(40)
		check(site.game.ground.height(spot) < high - 0.2, "%s digs where the mark was (%.2f -> %.2f)" % [kind, high, site.game.ground.height(spot)])
	site.change_machine("tank")
	for way: float in [0.0, 1.3, PI, -1.3]:
		for rise: float in [0.0, 0.35, 0.8]:
			m.at = Vector2(0, 2)
			m.look = way
			m.rise = rise
			site._rise = rise
			m.press()
			var hit := [Vector3.INF]
			var hear := func(at: Vector3) -> void: hit[0] = at
			m.burst.connect(hear)
			var goal := Vector3.INF
			for i in 75:
				await wait_frames(1)
				m.look = way
				if m.act == "load" and goal == Vector3.INF:
					goal = m.shells()[0].to if not m.shells().is_empty() else hit[0]
				if hit[0] != Vector3.INF:
					break
			m.burst.disconnect(hear)
			var off: Vector2 = Vector2(goal.x, goal.z) - m.at
			check(hit[0] != Vector3.INF and hit[0].distance_to(goal) < 0.1 and off.normalized().dot(SiteMachine.way(way)) > 0.9, "the shot goes where the gun looks (%.1f, %.2f: %.1f m)" % [way, rise, off.length()])
	m.look = 1.0
	pad.stick = Vector2(1, 0)
	await wait_frames(110)
	pad.stick = Vector2.ZERO
	check(not m.looks(), "driving on, the turret comes back to the front")
	for kind: String in ["dozer", "truck"]:
		site.change_machine(kind)
		await wait_frames(3)
		check(site.hud.aim.what == 0, "no mark for the %s" % kind)
	site._turn = 0.0
	await wait_frames(5)
	# a real thumb: over the picture, then from the big button
	site.change_machine("tank")
	site._turn = 0.0
	await wait_frames(3)
	for from: Vector2 in [Vector2(pad.size.x * 0.65, pad.size.y * 0.4), pad.get_global_transform_with_canvas() * pad.button_at()]:
		var was: float = site._turn
		var touch := InputEventScreenTouch.new()
		touch.index = 3
		touch.position = from
		touch.pressed = true
		root.push_input(touch, true)
		await wait_frames(2)
		check(pad.held == (from.x > pad.size.x * 0.7) and not pad.looking, "a thumb is down")
		for i in 12:
			var drag := InputEventScreenDrag.new()
			drag.index = 3
			drag.position = from - Vector2(12, 0) * (i + 1)
			drag.relative = Vector2(-12, 0)
			root.push_input(drag, true)
			await wait_frames(1)
		check(pad.looking and site._turn > was + 0.4 and m.looks(), "it looks round (%.2f)" % site._turn)
		touch = touch.duplicate()
		touch.pressed = false
		root.push_input(touch, true)
		await wait_frames(2)
		check(not pad.looking and not pad.held, "and lets go")
	site._turn = 0.0
