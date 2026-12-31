extends "res://tests/test_base.gd"
## The building site: the ground, the blocks, every machine, orders, the saved site; the scene with its windows.


func run() -> void:
	_plans()
	_earth()
	_falls()
	_machines()
	_orders()
	_file()
	_toys()
	_town()
	_water()
	_magnet()
	_crazy()
	_flat_towns()
	await _scene()
	await _town_scene()
	await _own_town()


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


## Robot, vacuum cleaner, snowball, monster truck.
func _crazy() -> void:
	for kind: String in SiteCrazy.KINDS:  # each of them alone brings a house down
		var game_ := SiteGame.new(1)
		game_.open()
		var m := game_.machine
		var lot := game_.lots[1]
		m.change(kind)
		m.at = lot.at + Vector2(0, 8.0)
		m.yaw = PI
		var used := 0.0
		while lot.state == "old" and used < 100.0:
			match kind:
				"robot", "vacuum":
					m.held = true
					var off := lot.at - m.at
					m.stick = off.normalized() if fmod(used, 3.0) < 0.7 else Vector2.ZERO
				"snowball":
					if m.act == "" and fmod(used, 3.0) < 0.1:  # one ball every three seconds
						m.at = lot.at + Vector2(randf_range(-2, 2), 11.0)
						m.yaw = PI
						m.snow = 1.3
						m.press()
				"monster":
					m.held = fmod(used, 4.0) > 3.0
					m.stick = Vector2(0, 1) if fmod(used, 4.0) < 1.4 else (lot.at - m.at).normalized()
			_drive(game_, 0.1)
			used += 0.1
		check(lot.state == "down", "%s brings a house down in %.0f s (%d blocks stand)" % [kind, used, lot.house.standing.size()])
	var game_ := SiteGame.new(0)
	game_.open()
	var m := game_.machine
	var toys := game_.toys
	# the robot: left, right, both; a ball flies from its fist
	m.change("robot")
	m.at = Vector2(0, 12)
	m.yaw = 0.0
	var told := {"punched": 0, "pounded": 0, "swallowed": 0, "spit": 0, "snowed": 0, "piled": 0, "jumped": 0, "flipped": 0, "squashed": 0}
	for what: String in told:
		var count := func(_a: Variant = null, _b: Variant = null) -> void: told[what] += 1
		m.connect(what, count)
	var ball := toys.add("ball", Vector2(0, 15.5), 0.0)
	m.press()
	_drive(game_, 0.6)
	check(ball.move.length() > 5.0 and told.punched == 1 and told.pounded == 0, "one press, one blow: the ball flies (%.1f m/s)" % ball.move.length())
	for i in 2:
		m.press()
		_drive(game_, 0.6)
	_drive(game_, 0.6)
	check(told.punched == 2 and told.pounded == 1 and m.act == "", "the third blow is the big one (%s)" % told)
	toys.remove(ball)
	# the vacuum cleaner: in and out again, nothing is lost
	var lot := game_.lots[0]
	game_.blocks.blast(Vector3(lot.at.x, 1.0, lot.at.y), 3.0, 4, 6.0)
	_drive(game_, 4.0)
	m.change("vacuum")
	var bench := toys.add("bench", Vector2(12, 16), 0.0)
	m.at = Vector2(12, 11)
	m.yaw = 0.0
	m.held = true
	_drive(game_, 1.5)
	check(m.bag == ["bench"] and not bench in toys.all, "it swallows a bench (%s)" % [m.bag])
	m.held = false
	_drive(game_, 1.0)
	check(m.spits and m.act == "", "nothing else there: the button shoots now")
	m.press()
	_drive(game_, 0.5)
	check(m.bag.is_empty() and told.spit == 1 and toys.all.any(func(one: SiteToys.Toy) -> bool: return one.kind == "bench" and one.loose), "and out it flies")
	m.at = lot.at + Vector2(0, 7.5)
	m.yaw = PI
	told.swallowed = 0
	told.spit = 0
	m.held = true
	var most := 0
	for i in 60:
		_drive(game_, 0.1)
		most = maxi(most, m.bag.size())
	m.held = false
	check(told.swallowed >= SiteCrazy.ROOM and most <= SiteCrazy.ROOM and told.spit > 0, "held: swallows until it is full, then shoots (%d in, %d out)" % [told.swallowed, told.spit])
	_drive(game_, 2.0)
	var twice := {}
	for block in game_.blocks.all:
		twice[block.number] = true
	check(twice.size() == game_.blocks.all.size(), "no block is there twice")
	var some := SiteBlocks.Block.new()
	some.number = 99999
	some.house = lot.house
	some.piece = "b_brick"
	some.state = SiteBlocks.GONE
	m.bag = [some]
	m.change("snowball")
	check(m.bag.is_empty() and some in game_.blocks.all and some.state == SiteBlocks.FALL, "another machine: the tank is emptied")
	# the snowball grows, rolls away, two make a snowman; it melts in water
	toys.clear(true)
	m.at = Vector2(-20, 12)
	m.yaw = PI / 2
	m.stick = Vector2(1, 0)
	_drive(game_, 2.5)
	check(m.snow > 1.1 and m.snow <= SiteCrazy.BIG, "it grows on the way (%.2f m)" % m.snow)
	m.stick = Vector2.ZERO
	m.at = Vector2(-20, 12)
	m.speed = 0.0
	m.press()
	_drive(game_, 0.5)
	check(m.balls.size() == 1 and m.balls[0].move.length() > 6.0 and m.snow < 0.6, "off it rolls")
	m.balls[0].move = Vector2.ZERO
	m.balls[0].at = Vector2(-8, 12)
	m.snow = 1.4
	m.press()
	_drive(game_, 2.5)
	check(m.balls.is_empty() and told.piled == 1 and toys.all.any(func(one: SiteToys.Toy) -> bool: return one.kind == "snowman"), "two balls: a snowman")
	# the monster truck: a jump, a somersault, flat blocks
	m.change("monster")
	toys.clear(true)
	m.at = Vector2(-10, 12)
	m.speed = 0.0
	some.at = Vector3(-10, 1, 12)
	some.state = SiteBlocks.REST
	m.press()
	var high := 0.0
	for i in 60:
		if i == 12:
			m.press()
		game_.step(1.0 / 30)
		high = maxf(high, m.high)
	check(told.jumped == 1 and told.flipped == 1 and not m.air and m.flip == 0.0 and high > 3.0, "it jumps, turns over and lands (%.1f m high)" % high)
	check(some.rolled, "what was below is flat")


func _toys() -> void:
	var game_ := SiteGame.new(1)
	game_.open()
	var toys := game_.toys
	var m := game_.machine
	# a chain of barrels at a house, set off by a finger; the golden button sets off what the chain has not reached
	var lot := game_.lots[1]
	m.at = Vector2(-20, 20)
	for i in 4:
		toys.add("barrel", lot.at + Vector2(0, 3.4 + i * 3.0), 0.0)
	var far := toys.add("barrel", Vector2(20, 20), 0.0)
	var burst := [0]
	toys.boomed.connect(func(_toy: SiteToys.Toy, _at: Vector3) -> void: burst[0] += 1)
	var before := lot.house.standing.size()
	toys.light(toys.all[3], 0.2)
	_drive(game_, 3.0)
	check(burst[0] == 4 and far in toys.all and lot.house.standing.size() < before - 3, "barrels set each other off and hurt the house (%d bangs, %d of %d blocks stand)" % [burst[0], lot.house.standing.size(), before])
	var knob := toys.add("button", Vector2(-20, 14), 0.0)
	toys.add("box", Vector2(16, 20), 0.0)
	m.at = Vector2(-20, 19)
	m.yaw = PI
	m.stick = Vector2(0, -1)
	_drive(game_, 1.4)
	m.stick = Vector2.ZERO
	_drive(game_, 5.0)
	check(toys.all == [knob], "driving onto the golden button sets everything off (%d left)" % (toys.all.size() - 1))
	toys.clear()
	# the rocket finds a house
	before = game_.lots[2].house.standing.size()
	toys.add("rocket", game_.lots[2].at + Vector2(0, 11), PI)
	toys.light(toys.all[0], 0.1)
	_drive(game_, 3.0)
	check(toys.all.is_empty() and game_.lots[2].house.standing.size() < before, "the rocket flies into a house")
	# jumps: every machine, over both ramps, onto a cushion; the back of a ramp is a wall
	var leaps := {}
	m.touched_down.connect(func(metres: float, _how: float, soft: int) -> void: leaps["last"] = [metres, soft])
	for kind: String in SiteMachine.KINDS:
		m.change(kind)
		for ramp: String in ["ramp", "jump"]:
			toys.clear()
			leaps["last"] = [0.0, 0]
			game_.ground.high.fill(0.0)
			toys.add(ramp, Vector2(-14, 19), PI / 2)
			toys.add("cushion", Vector2(-3.5 if ramp == "ramp" else -2.0, 19), 0.0)
			m.at = Vector2(-25, 19)
			m.yaw = PI / 2
			m.speed = 0.0
			m.held = false
			m.stick = Vector2(1, 0)
			var top := 0.0
			for i in 110:
				game_.step(1.0 / 30.0)
				top = maxf(top, m.high)
				if m.at.x > -8.0:
					m.stick = Vector2.ZERO
			m.stick = Vector2.ZERO
			_drive(game_, 1.0)
			leaps[kind + " " + ramp] = snappedf(leaps["last"][0], 0.1)
			check(leaps["last"][0] > 2.0 and top > 1.1 and not m.air, "%s flies over the %s (%.1f m, %.1f m high, cushion %d)" % [kind, ramp, leaps["last"][0], top, leaps["last"][1]])
	m.change("excavator")
	toys.clear()
	toys.add("jump", Vector2(-14, 19), PI / 2)
	m.at = Vector2(-5, 19)
	m.yaw = -PI / 2
	m.stick = Vector2(-1, 0)
	_drive(game_, 2.0)
	check(m.at.x > -12.5 and m.high < 0.3, "nobody drives into the back of a ramp")
	m.stick = Vector2(1, 0.3)
	_drive(game_, 2.5)
	check(m.at.x > -8.0, "and one gets away from it")
	# the trampoline
	toys.clear()
	toys.add("trampoline", Vector2(0, 19), 0.0)
	m.at = Vector2(0, 19)
	m.stick = Vector2.ZERO
	m.speed = 0.0
	var high := 0.0
	for i in 90:
		game_.step(1.0 / 30.0)
		high = maxf(high, m.high)
	check(high > 2.0, "the trampoline throws the machine up (%.1f m)" % high)
	# dominoes and the ball
	toys.clear()
	m.at = Vector2(-20, 5)
	_drive(game_, 2.0)
	for i in 12:
		toys.add("domino", Vector2(-12 + i * 1.9, 19), PI / 2)
	toys.add("barrel", Vector2(-12 + 12 * 1.9 + 0.4, 19), 0.0)
	burst[0] = 0
	toys.topple(toys.all[0], Vector2(1, 0))
	var time := 0.0
	while burst[0] == 0 and time < 12.0:
		_drive(game_, 0.1)
		time += 0.1
	var down := toys.all.filter(func(one: SiteToys.Toy) -> bool: return absf(one.lean) > 0.6).size()
	check(burst[0] == 1 and down >= 11, "a row of dominoes falls and sets off the barrel at its end (%d of 12 in %.1f s)" % [down, time])
	_drive(game_, 9.0)
	check(toys.all.size() == 12 and toys.all.all(func(one: SiteToys.Toy) -> bool: return one.lean == 0.0), "and gets up again")
	toys.clear()
	before = game_.lots[0].house.standing.size()
	toys.add("ball", game_.lots[0].at + Vector2(0, 11), 0.0).move = Vector2(0, -16)
	_drive(game_, 3.0)
	check(game_.lots[0].house.standing.size() < before - 2, "the big ball breaks into a house (%d of %d stand)" % [game_.lots[0].house.standing.size(), before])
	# what may be put, the file
	toys.clear()
	check(not toys.fits("ramp", game_.lots[3].at) and not toys.fits("barrel", Vector2(33, 0)) and toys.fits("barrel", Vector2(2, 19)), "nothing is put into a house or the fence")
	for i in 40:
		toys.add("barrel", Vector2(-20 + i, 12), 0.0)
	check(toys.all.size() == 30, "not too many at once")
	var twin := SiteGame.new(1)
	var file: Dictionary = bytes_to_var(var_to_bytes(game_.to_save()))
	twin.open(file)
	check(twin.toys.all.size() == 30 and twin.toys.all[3].at == toys.all[3].at, "toys are in the file")
	file.toys = [["cheese", 1, 2], 7, ["barrel", Vector2(900, 0), 0.0], ["ball", Vector2(1, 1), 0.5]]
	twin = SiteGame.new(1)
	twin.open(file)
	check(twin.toys.all.size() == 1, "a broken file does no harm")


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
		check(game_.lots[i].state == "gone" and game_.has_room(house.at) and game_.ground.dig(house.at, 1.0, 0.4) > 0.0, "the place of house %d is free snow again" % i)
	for i in 3:  # new ones stand somewhere else
		game_.built(game_.add_lot("t_castle", Vector2(-20 + i * 10, -4)), 2)
	check(seen.all and (seen.orders as Array).size() == 4, "all orders done (%d coins)" % seen.coins)
	check(seen.coins > 250 and seen.coins < 500, "worth it")


func _file() -> void:
	var game_ := SiteGame.new(2)
	game_.open()
	game_.ground.dig(Vector2(3, 3), 2.0, 1.0)
	var house := game_.lots[0].house
	game_.blocks.take(house.standing.values()[-1], "test")
	game_.save_site()
	var saved := SiteGame.load_site(2)
	var twin := SiteGame.new(2)
	twin.open(saved)
	check(absf(twin.ground.height(Vector2(3, 3)) + 1.0) < 0.1 and twin.lots[0].house.standing.size() == house.standing.size() and twin.lots[1].id == game_.lots[1].id, "the site stays as it was left")
	_old_file()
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
	await _nights(site)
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
	check(m.kind == SiteMachine.KINDS.keys()[-1], "all machines on the screen")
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
		await wait_frames(130)
		check(lot.state == "gone", "nothing waits where a house was")
		(site.hud._orders["build"] as Control).pressed.emit()
		await wait_frames(2)
		(site.hud._window.find_child(["t_pizza", "t_wheel", "t_castle"][i], true, false) as Button).pressed.emit()
		await wait_frames(3)
		check(site.state == "plan" and site.hud._plan.visible and site.planner.good, "the plan from above")
		site.planner.move(lot.at)
		var here: Vector2 = site.planner.at
		site.hud.plan_yes.emit()
		await wait_frames(3)
		check(site.state == "build" and lot.at == here and lot.id == ["t_pizza", "t_wheel", "t_castle"][i], "the crane comes to house %d" % i)
		site.go_back()
		for turn in 300:
			if site.crane:
				site.crane.drop()
			await wait_frames(1)
			if site.state == "work":
				break
		check(site.state == "work" and lot.state == "built", "a new house stands")
	await _look_round(site)
	await _bag(current_scene)
	await _build_town(current_scene)
	for kind: String in ["excavator", "dozer", "crane", "drill", "jaws", "tank"]:
		var road: Dictionary = load("res://scripts/world/site/site_model.gd").numbers("machines", kind).tracks
		var box := AABB(load("res://scripts/world/site/site_machine_actor.gd").link(road, 0, 0.0).origin, Vector3.ZERO)
		for i in 60:
			box = box.expand(load("res://scripts/world/site/site_machine_actor.gd").link(road, 0, i * load("res://scripts/world/site/site_machine_actor.gd").around(road) / 60.0).origin)
		check(absf(box.get_center().z) < 0.05 and absf(box.position.y - 0.09) < 0.02, "the tracks of the %s lie under it on the ground (%s)" % [kind, box])
	for id: String in SitePlans.TOWN:
		var some: Dictionary = load("res://scripts/world/site/site_model.gd").meshes("c_" + id.trim_prefix("t_"))
		var far := 0.0
		for one: Mesh in some.values():
			far = maxf(far, one.get_aabb().get_center().length())
		check(some.size() == SitePlans.blocks(id).filter(func(one: Dictionary) -> bool: return one.piece != SitePlans.STUFF).size() and far < 1.6, "every block of %s sits in its own cell (%.2f)" % [id, far])
		check(load("res://scripts/world/site/site_model.gd").has("i_" + id.trim_prefix("t_")), "%s has walls and floors for the crane" % id)
	var old_save: Array = SitePlans.blocks("t_windmill").filter(func(one: Dictionary) -> bool: return one.piece != SitePlans.STUFF).map(func(one: Dictionary) -> Vector3i: return one.cell)
	var some_blocks := SiteBlocks.new(SiteGround.new())
	check(old_save.size() < SitePlans.blocks("t_windmill").size() and some_blocks.raise("t_windmill", 0, Vector2.ZERO, 0, old_save).whole, "a whole house of an older save stays whole")
	check(not some_blocks.raise("t_windmill", 1, Vector2(12, 0), 0, old_save.slice(3)).whole, "a damaged one stays damaged")
	for i in 3:  # new houses can be knocked down too, again and again
		var lot: Object = site.game.lots[i]
		var was: String = lot.id
		for block: Object in site.game.blocks.all.duplicate():  # flying ruins may have cracked it: a fresh one
			if block.state == SiteBlocks.FALL or block.state == SiteBlocks.REST:
				site.game.blocks.take(block, "cleared")
		site.view.open_house(i)
		site.game.blocks.remove_house(lot.house)
		lot.house = site.game.blocks.raise(was, i, lot.at)
		lot.state = "built"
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
		check(again.lots.any(func(one: Object) -> bool: return one.at == lot.at and one.id == was and one.house.standing.size() == lot.house.standing.size() and not one.house.whole), "half a house is kept")
		for turn in 90:
			site.game.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.0, lot.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
			await wait_frames(2)
			if lot.state == "down":
				break
		check(lot.state == "down" and site.game.order("build")[0] == 3.0 and site.game.order("knock")[0] == 3.0, "%s is down, the orders stay done" % was)
	check(save.site.down >= 3 and save.coins > before + 100, "it brings coins (%d houses, %d coins)" % [save.site.down, save.coins - before])
	site.hud.open_bag("old")
	await wait_frames(2)
	(site.hud._window.find_child("flats", true, false) as Button).pressed.emit()
	await wait_frames(2)
	site.go_back()
	check(site.state == "work" and site.hud._area.visible and not site.hud._plan.visible, "back = rather not")
	site.plan("flats")
	site.hud.plan_yes.emit()
	await wait_frames(3)
	check(site.state == "work" and site.game.lots.any(func(one: Object) -> bool: return one.id == "flats" and one.state == "old" and one.house.standing.size() == one.house.total), "an old house to knock down")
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
	check(save._known_site({"machines": ["tank", "x", 3], "now": "crane", "bones": -4}) == {"number": 0, "down": 0, "bones": 0, "earned": 0, "machines": ["tank"], "now": "excavator", "seen": false, "looked": false, "night": false, "leap": 0.0, "mode": "site", "town": 0, "paid": 0}, "a broken save is mended")


## Up to 0.64.0 four places had an old and a new house each.
func _old_file() -> void:
	var game_ := SiteGame.new(1)
	game_.open()
	var saved := game_.to_save()
	saved.erase("knocked")
	saved.erase("raised")
	saved.erase("bulk")
	saved.lots = [{"state": "built", "old": "shed", "new": "t_castle", "broke": true, "made": true, "at": SiteGame.RUINS[0], "cells": [], "coat": 0},
		{"state": "down", "old": "brick", "new": "t_pizza", "broke": true, "made": false, "at": SiteGame.RUINS[1], "cells": [], "coat": 0},
		{"state": "old", "old": "water", "new": "t_wheel", "broke": false, "made": false, "at": SiteGame.RUINS[2], "cells": [], "coat": 1}, {"state": "old", "old": "flats", "new": ""},
		{"state": "gone", "old": "", "new": "t_toys", "at": Vector2(0, 14)}, {"state": "built", "old": "", "new": "t_rocket", "broke": true, "made": true, "at": Vector2(2, 14), "cells": [], "coat": 0}]
	var twin := SiteGame.new(1)
	twin.open(saved)
	var stand := twin.lots.filter(func(lot: SiteGame.Lot) -> bool: return lot.stands()).map(func(lot: SiteGame.Lot) -> String: return lot.id)
	check(stand == ["t_castle", "water", "flats", "t_rocket"] and twin.order("knock")[0] == 2.0 and twin.order("build")[0] == 1.0, "a site of an older version opens (%s)" % [stand])
	check(twin.has_room(SiteGame.RUINS[1]), "and its empty places are snow")


## The other mode: a whole town, flat to the ground.
func _flat_towns() -> void:
	for number in 14:
		var some := SiteTowns.houses(number)
		var ids := some.map(func(one: Array) -> String: return one[0])
		check(some.size() == SiteTowns.many(number) and ids.all(func(id: String) -> bool: return ids.count(id) == 1), "town %d has %d different houses" % [number, some.size()])
	var game_ := SiteGame.new(8, 0, true)
	game_.open()
	check(game_.lots.size() == SiteTowns.MOST and game_.lots.all(func(lot: SiteGame.Lot) -> bool: return lot.house.whole) and game_.flat() == 0.0, "all stand")
	check(game_.finds.is_empty() and game_.toys.all.size() > 15, "trees and lamps along the streets (%d)" % game_.toys.all.size())
	check(not game_.lots.any(func(lot: SiteGame.Lot) -> bool: return Rect2(lot.at - SiteGame.LOT / 2.0, SiteGame.LOT).grow(1.0).has_point(game_.machine.at)), "the machine stands in the street")
	var done := {"n": 0}
	game_.all_done.connect(func() -> void: done.n += 1)
	for lot in game_.lots:
		if lot == game_.lots[6]:
			var saved := game_.to_save()
			var twin := SiteGame.new(8, 0, true)
			twin.open(saved)
			check(absf(twin.flat() - game_.flat()) < 0.001 and twin.flat() > 0.3 and twin.lots.filter(func(one: SiteGame.Lot) -> bool: return one.stands()).size() == 6, "half a town is kept (%.2f)" % twin.flat())
		for turn in 90:
			game_.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.5, lot.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
			_drive(game_, 0.1)
			if lot.state != "built":
				break
	check(done.n == 1 and game_.finished and game_.flat() == 1.0, "the town is flat, once")


func _town_scene() -> void:
	save_town("town")
	change_scene_to_file("res://scenes/site.tscn")
	await wait_frames(6)
	var site: Node = current_scene
	var save := root.get_node("Save")
	check(site.town and site.hud._town.visible and not site.hud._orders["pool"].visible, "a town with one goal")
	site.hud.open_bag("house")
	await wait_frames(2)
	check(site.hud._window.find_child("barrel", true, false) != null and site.hud._window.find_child("Tab_house", true, false) == null, "only toys in the bag")
	site.go_back()
	site.hud._town.pressed.emit()
	check(site.view.arrow_place() != Vector3.INF, "the arrow shows a house that stands")
	for lot: Object in site.game.lots:
		for turn in 90:
			site.game.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.5, lot.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
			await wait_frames(2)
			if lot.state != "built":
				break
	await wait_frames(150)
	check(site.game.finished and site.hud.is_open() and site.hud._window.find_child("Houses", true, false).get_child_count() == 6, "the card with six houses")
	check(site.hud._town.percent() == 100 and save.site.paid > 200, "100 percent, %d coins" % save.site.paid)
	(site.hud._window.find_child("Next", true, false) as Button).pressed.emit()
	await wait_frames(8)
	check(current_scene != site and save.site.town == 1 and save.site.paid == 0 and current_scene.game.lots.size() == 7, "a bigger town")
	current_scene.go_back()
	await wait_frames(4)
	var window: Control = load("res://scripts/ui/games_window.gd").new()
	root.add_child(window)
	var got: Array = []
	window.chosen.connect(func(id: String) -> void: got.append(id))
	(window.find_child("site", true, false).find_child("Card", true, false) as Button).pressed.emit()
	await wait_frames(2)
	check(got.is_empty(), "first: what shall we do?")
	(window.get_child(-1).find_child("site", true, false) as Button).pressed.emit()
	await wait_frames(2)
	check(got == ["site"] and save.site.mode == "site", "building it is")
	window.queue_free()
	await wait_frames(2)


## The third mode: a copy of the player's own town; the real one stays as it is.
func _own_town() -> void:
	var save := root.get_node("Save")
	for file: String in ["site.dat", "town.dat", "mytown.dat"]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path("user://" + file))
	check(SiteGame.own_town().is_empty(), "nothing built, no town")
	save.site.number = 0
	var real := SiteGame.new(0)
	real.open()
	real.save_site()
	check(SiteGame.own_town().is_empty(), "old houses alone are no town")
	var i := real.add_lot("t_castle", Vector2(0, 14))
	real.built(i, 0)
	real.blocks.take(real.lots[i].house.standing.values()[-1], "test")
	real.toys.add("tree", Vector2(9, 14), 0.0)
	real.save_site()
	var before := FileAccess.get_file_as_bytes("user://site.dat")
	save.site.mode = "own"
	change_scene_to_file("res://scenes/site.tscn")
	await wait_frames(6)
	var site: Node = current_scene
	var game_: SiteGame = site.game
	var castle: SiteGame.Lot = game_.lots.filter(func(lot: SiteGame.Lot) -> bool: return lot.id == "t_castle")[0]
	check(site.own and site.hud._town.visible and game_.flat() == 0.0 and castle.at == Vector2(0, 14) and castle.house.whole and game_.toys.all.size() == 1, "the copy is whole, with its tree")
	var earned: int = save.site.earned
	for lot in game_.lots:
		for turn in 90:
			game_.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.5, lot.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
			await wait_frames(2)
			if not lot.stands():
				break
	site.keep()
	await wait_frames(150)
	check(game_.finished and site.hud.is_open() and site.hud._window.find_child("Houses", true, false).get_child_count() == 5 and site._own_paid > 80, "flat: five houses, %d coins" % site._own_paid)
	check(save.site.earned == earned and FileAccess.get_file_as_bytes("user://site.dat") == before, "the real town has not been touched")
	(site.hud._window.find_child("Next", true, false) as Button).pressed.emit()
	await wait_frames(8)
	check(current_scene != site and current_scene.own and current_scene.game.flat() == 0.0 and save.site.number == 0, "once more")
	save.site.mode = "site"
	change_scene_to_file("res://scenes/site.tscn")
	await wait_frames(6)
	site = current_scene
	check(not site.town and site.game.lots.any(func(lot: SiteGame.Lot) -> bool: return lot.id == "t_castle" and not lot.house.whole), "the real one is as it was, with its hole")
	site.game.finished = true
	site.next_site()
	await wait_frames(8)
	check(save.site.number == 1 and SiteGame.houses_of(SiteGame.own_town()) == 5, "a new site: the last town is kept")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://mytown.dat"))
	save.site.mode = "own"
	change_scene_to_file("res://scenes/site.tscn")
	await wait_frames(6)
	check(not current_scene.town, "without a town: the building site")
	save.site.mode = "site"


func save_town(mode: String) -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://town.dat"))
	root.get_node("Save").site.mode = mode


## The camera and the upper half turn, and every tool works exactly where its mark is.
## The bag: choose, put with the button, put with a finger, light with a finger, tidy up, back to the tool.
## The moon button: lamps and windows shine, a fire and a lamp from the bag too, and the morning puts everything out.
func _nights(site: Node) -> void:
	var save := root.get_node("Save")
	var night: Object = site.night
	var models: Object = load("res://scripts/world/site/site_model.gd")
	check(not night.on and night._stars.visible == false and night._beam.visible == false, "it is day")
	var day: float = site.view.sun.light_energy
	site.hud._night.pressed.emit()
	check(save.site.night, "the night is kept")
	await wait_frames(100)
	check(night.dark == 1.0 and night._stars.visible and night._beam.visible and site.view.sun.light_energy < day * 0.5, "night has come")
	check(night._halos.multimesh.visible_instance_count == night.STREET.size(), "all street lamps shine")
	check(models.paint().get_shader_parameter("night") == 1.0, "the windows are lit")
	site.game.toys.add("lamp", Vector2(6, 12), 0.0)
	site.game.toys.add("fire", Vector2(-6, 14), 0.0)
	await wait_frames(20)
	check(night._halos.multimesh.visible_instance_count == night.STREET.size() + 2 and night._lights.size() <= 7, "a lamp and a fire shine, too")
	var fire: Object = site.game.toys.all.back()
	fire.down = 1.0
	await wait_frames(12)
	check(night._halos.multimesh.visible_instance_count == night.STREET.size() + 1, "a fire that is out does not")
	night.flash(Vector3(0, 5, 0), Color.RED)
	check(night._flash.visible, "fireworks light the snow")
	site.game.toys.clear()
	site.game.toys.clear(true)
	site.hud._night.pressed.emit()
	await wait_frames(100)
	check(not save.site.night and night.dark == 0.0 and not night._stars.visible and not night._halos.visible and not night._flash.visible and site.view.sun.light_energy == day, "and the morning")
	save.site.machines.append("mixer")
	site.change_machine("mixer")
	await wait_frames(2)
	var drum: Node3D = site.actor._parts["SpinDrum"]
	var long := drum.basis.y
	var side := drum.basis.x
	await wait_frames(20)
	check(drum.basis.y.is_equal_approx(long) and not drum.basis.x.is_equal_approx(side), "the drum of the mixer turns round its own long axis")
	site.change_machine("excavator")
	save.site.machines.erase("mixer")
	for id: String in ["t_flats", "c_flats", "house_0", "t_rocket", "c_rocket"]:
		var glass := false
		for mesh: Mesh in models.meshes(id).values():
			for k in mesh.get_surface_count():
				for color: Color in mesh.surface_get_arrays(k)[Mesh.ARRAY_COLOR]:
					glass = glass or color.a < 0.5
		check(glass, "%s has windows" % id)


func _hole(game_: SiteGame, at: Vector2, wide := 2.5) -> void:
	for i in 40:
		game_.ground.dig(at + Vector2.from_angle(i * 2.4) * wide * sqrt(i / 40.0), 1.5, 0.45)
	_drive(game_, 1.5)


func _water() -> void:
	var game_ := SiteGame.new(0)
	game_.open()
	var w := game_.water
	var here := Vector2(-3, 6)
	check(w.pour(Vector2(12, 14), 5.0) == 0.0 and w.pools.is_empty(), "no water stays on flat snow")
	_hole(game_, here)
	check(w.thirsty(here) and w.pour(here, 3.0) == 3.0 and w.pools.size() == 1, "a hole takes water")
	_drive(game_, 1.0)
	var pool := w.pools[0]
	var low := pool.goal
	check(w.depth(pool.at) > 0.3 and absf(pool.level - pool.goal) < 0.05, "it stands %.1f m deep" % w.depth(pool.at))
	w.pour(here, 4.0)
	check(pool.goal > low, "more water stands higher")
	var duck := game_.toys.add("duck", pool.at, 0.0)
	_drive(game_, 2.0)
	check(duck.high > game_.ground.height(duck.at) + 0.1 and absf(duck.high - pool.level + SiteToys.SWIMS.duck) < 0.1, "the duck swims")
	var stays: float = w.pour(here, 900.0)
	check(stays < 900.0 and pool.full() and pool.goal <= SiteWater.BRIM + 0.001, "never over the brim (%.1f m3)" % pool.room)
	var twin := SiteGame.new(0)
	game_.save_site()
	twin.open(SiteGame.load_site(0))
	check(twin.water.pools.size() == 1 and absf(twin.water.pools[0].volume - pool.volume) < pool.volume * 0.1, "the water is still there next time")
	var room := pool.room
	game_.ground.heap(pool.at, 5.0, SiteGround.Look.EARTH, 1.8)
	_drive(game_, 1.5)
	check(w.pools.size() == 1 and w.pools[0].room < room - 2.0 and w.pools[0].volume <= w.pools[0].room, "earth takes the place of the water")
	_hole(game_, here + Vector2(8, 0), 1.6)
	w.pour(here + Vector2(8, 0), 1.5)
	check(w.pools.size() == 2, "two holes, two pools")
	for i in 14:
		game_.ground.dig(here + Vector2(i * 0.6, 0), 1.5, 0.9)
	_drive(game_, 1.5)
	check(w.pools.size() == 1, "a ditch makes one of them")
	for i in 60:
		game_.ground.heap(here + Vector2(randf_range(-4, 11), randf_range(-3, 3)), 4.0, SiteGround.Look.EARTH, 2.0)
	_drive(game_, 2.0)
	check(w.pools.is_empty() or w.pools.all(func(one: SiteWater.Pool) -> bool: return one.volume <= one.room + 0.01), "filled up again")
	# the pump
	game_ = SiteGame.new(0)
	game_.open()
	_hole(game_, here)
	var pump := game_.toys.add("pump", here + Vector2(5.2, 0), 0.0)
	_drive(game_, 3.0)
	check(pump.flows and game_.water.pools.size() == 1 and absf(angle_difference(pump.yaw, -PI / 2.0)) < 0.7, "a pump turns to the hole and fills it")
	_drive(game_, 35.0)
	check(not pump.flows and game_.water.pools[0].full(), "it stops at the brim")
	var m := game_.machine
	m.change("excavator")
	m.at = here
	_drive(game_, 2.0)
	check(m.high > game_.water.pools[0].level - 1.3, "a machine does not go under")
	# the fire engine
	game_ = SiteGame.new(0)
	game_.open()
	m = game_.machine
	m.change("firetruck")
	m.at = Vector2(0, 14)
	m.yaw = PI
	var fire := game_.toys.add("fire", Vector2(1.5, 6), 0.0)
	var put_out: Array[String] = []
	game_.toys.doused.connect(func(toy: SiteToys.Toy) -> void: put_out.append(toy.kind))
	_drive(game_, 0.3)
	check(m.mark_toy == fire, "it aims at the fire by itself")
	m.held = true
	_drive(game_, 2.0)
	check(put_out == ["fire"] and fire.down > 0.75, "the fire is out")
	m.held = false
	_drive(game_, SiteToys.COLD + 1.5)
	check(fire.down == 0.0 and m.jet == 0.0, "after a while it burns again")
	game_.toys.remove(fire)
	var barrel := game_.toys.add("barrel", Vector2(0, 5), 0.0)
	game_.toys.light(barrel, 3.0)
	m.press()
	_drive(game_, 1.6)
	check(barrel in game_.toys.all and barrel.fuse == INF, "a fuse can be put out, too")
	game_.toys.remove(barrel)
	var tree := game_.toys.add("tree", m.at + SiteMachine.way(m.facing()) * 10.0, 0.0)
	m.held = true
	_drive(game_, 3.5)
	m.held = false
	check(tree.grown == 1.0 and not tree.loose, "a tree grows when it gets water")
	game_.save_site()
	twin = SiteGame.new(0)
	twin.open(SiteGame.load_site(0))
	check(twin.toys.all.size() == 1 and twin.toys.all[0].grown == 1.0, "and stays big")
	game_.toys.remove(tree)
	_hole(game_, Vector2(0, 4))
	m.at = Vector2(0, 14)
	m.yaw = PI
	m.held = true
	_drive(game_, 3.0)
	m.held = false
	check(game_.water.pools.size() == 1 and game_.water.pools[0].volume > 1.5, "the jet fills a hole")
	m.at = game_.lots[1].at + Vector2(0, 11.0)
	m.yaw = PI
	m.look = PI
	m.rise = 0.6
	m.held = true
	_drive(game_, 9.0)
	m.held = false
	check(game_.lots[1].house.part_down() > 0.0, "even a wall gives way at last (%.2f)" % game_.lots[1].house.part_down())


func _magnet() -> void:
	var game_ := SiteGame.new(0)
	game_.open()
	var m := game_.machine
	m.change("magnet")
	m.at = Vector2(0, 12)
	m.yaw = PI
	var reach := m.pivot() + SiteMachine.way(PI) * 6.0
	var toy := game_.toys.add("domino", reach, 0.0)
	_drive(game_, 1.0)
	check(m.mark_toy == toy, "it aims at the domino")
	m.press()
	m.held = true
	_drive(game_, 4.5)
	m.held = false
	check(m.grip_toy == toy and toy.held and toy.high > 0.4 and m.act == "", "it hangs on the magnet (%.1f m)" % toy.high)
	game_.step(1.0 / 30.0)
	m.at += Vector2(6, 0)
	_drive(game_, 1.5)
	m.press()
	_drive(game_, 3.0)
	check(m.grip_toy == null and not toy.held and toy.at.x > 4.0 and toy.high < 0.1, "and stands somewhere else")
	game_.toys.clear()
	# one block after another off a house, and a tower of them
	var lot := game_.lots[1]
	var many := lot.house.standing.size()
	var spot := lot.at + Vector2(0, 14.0)
	for turn in 3:
		m.at = lot.at + Vector2(0, 8.6)
		m.yaw = PI
		m.look = NAN
		_drive(game_, 0.8)
		m.press()
		_drive(game_, 2.6)
		check(m.grip.size() >= 1 and m.grip[0].state == SiteBlocks.HELD, "block %d hangs there" % turn)
		while m.grip.size() > 1:
			game_.blocks.let_go(m.grip.pop_back(), Vector3.ZERO)
		m.at = spot + Vector2(0, 6.0 + 1.06)
		m.at.y = spot.y - 6.0 * -1.0 - 1.06
		_drive(game_, 1.2)
		m.press()
		_drive(game_, 3.0)
	check(lot.house.standing.size() < many, "the house has fewer")
	var tall := game_.blocks.top(m.pivot() + SiteMachine.way(PI) * 6.3)
	check(tall > 2.8, "a tower of blocks (%.1f m)" % tall)
	m.at = lot.at + Vector2(0, 8.6)
	_drive(game_, 0.8)
	m.press()
	_drive(game_, 2.6)
	var held := m.grip.duplicate()
	m.change("dozer")
	check(not held.is_empty() and m.grip.is_empty() and held.all(func(one: SiteBlocks.Block) -> bool: return one.state == SiteBlocks.FALL), "another machine: all falls down")
	m.change("magnet")
	m.at = Vector2(0, 14)
	game_.toys.clear()
	var barrel := game_.toys.add("barrel", m.pivot() + SiteMachine.way(PI) * 6.0, 0.0)
	_drive(game_, 0.5)
	m.press()
	_drive(game_, 2.5)
	game_.toys.light(barrel, 0.4)
	_drive(game_, 1.0)
	check(not barrel in game_.toys.all and m.grip_toy == null, "a barrel may go off on the magnet")


func _town() -> void:
	var game_ := SiteGame.new(1)
	game_.open()
	check(SitePlans.TOWN.size() == 18, "eighteen houses to choose from")
	check(not game_.has_room(SiteGame.RUINS[0] + Vector2(3, 3)) and not game_.has_room(SiteGame.POOL) and not game_.has_room(Vector2(0, 40)), "no house on another one, on the pool or behind the fence")
	var hidden := game_.finds[3]
	var i := game_.add_lot("t_castle", hidden.at)
	var lot := game_.lots[i]
	check(i == 4 and hidden.at.distance_to(lot.at) > 3.5, "a treasure moves away from under a house")
	check(not game_.has_room(lot.at + Vector2(4, 0)), "the place is taken")
	game_.built(i, 1)
	check(lot.state == "built" and lot.house.whole and game_.ground.dig(lot.at, 1.0, 0.5) == 0.0, "the castle stands on firm ground")
	check(game_.order("build")[0] == 1.0, "a house anywhere counts")
	game_.toys.add("tree", lot.at + Vector2(0, 7), 0.0)
	game_.save_site()
	var twin := SiteGame.new(1)
	twin.open(SiteGame.load_site(1))
	check(twin.lots.size() == 5 and twin.lots[4].id == "t_castle" and twin.lots[4].at == lot.at and twin.lots[4].house.standing.size() == lot.house.standing.size() and twin.finds[3].at == hidden.at and twin.toys.all.size() == 1, "the town stays")
	for turn in 80:
		game_.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.0, lot.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
		_drive(game_, 0.1)
		if lot.state == "down":
			break
	_drive(game_, 2.5)
	check(game_.has_room(lot.at) and game_.ground.dig(lot.at, 1.0, 0.5) > 0.0, "and the place is snow again")
	var more := 0
	for x in range(-24, 25, 3):
		for z in range(-6, 22, 3):
			if game_.has_room(Vector2(x, z)):
				game_.add_lot("t_toys", Vector2(x, z))
				more += 1
	check(more >= 5 and game_.lots.filter(func(one: SiteGame.Lot) -> bool: return one.state != "gone").size() <= SiteGame.MOST, "room for %d houses more" % more)
	# little things: a machine runs into them, an explosion throws them, a fence stands in a row
	var yard := SiteGame.new(1)
	yard.open()
	var toys := yard.toys
	var m := yard.machine
	m.at = Vector2(-8, 4)
	m.yaw = PI / 2.0
	for kind: String in SiteToys.KINDS:
		check(ResourceLoader.exists("res://assets/models/site/%s.glb" % SiteToys.model_of(kind)), "a model of %s" % kind)
		if not SiteToys.is_decor(kind):
			continue
		toys.clear(true)
		m.at = Vector2(-8, 4)
		m.speed = 0.0
		var one := toys.add(kind, Vector2(0, 4), 0.0)
		_drive(yard, 0.3)
		check(not one.loose, "%s stands" % kind)
		m.stick = Vector2(0, -1)
		var flew := false
		for turn in 40:
			m.stick = Vector2(1, 0)
			_drive(yard, 0.1)
			flew = flew or one.loose
			if not one in toys.all:
				break
		m.stick = Vector2.ZERO
		check(flew and not one in toys.all, "%s flies off and is gone" % kind)
	m.at = Vector2(-8, 20)
	m.speed = 0.0
	var at := Vector2(-2, 6)
	toys.add("fence", at, PI / 2.0)
	check(toys.fits("fence", at + Vector2(2.4, 0)) and not toys.fits("fence", at + Vector2(1.2, 0)), "fences stand side by side")
	var flag := toys.add("flag", at + Vector2(0, 3), 0.0)
	toys.blow(Vector3(at.x, 0.5, at.y + 4.5), 4.0)
	check(flag.loose, "an explosion throws a flag")
	toys.add("barrel", Vector2(8, 16), 0.0)
	toys.clear()
	check(toys.all.any(func(one: SiteToys.Toy) -> bool: return one.kind == "fence") and not toys.all.any(func(one: SiteToys.Toy) -> bool: return one.kind == "barrel"), "toys and little things are tidied up each by itself")


## The scene: a house from the bag, another one for a lot, the pages.
func _build_town(site: Node) -> void:
	var m: SiteMachine = site.game.machine
	var where := Vector2.INF
	for z in range(-6, 16):
		for x in range(-14, 15, 2):
			if where == Vector2.INF and site.game.has_room(Vector2(x, z)) and site.game.has_room(Vector2(x, z + 1)):
				where = Vector2(x, z)
	check(where != Vector2.INF, "there is room for a house of one's own")
	m.at = where + Vector2(0, float(m.spec.long) * 0.5 + 6.4)
	m.yaw = PI
	m.speed = 0.0
	await wait_frames(20)
	site.hud.open_bag("toy")
	await wait_frames(2)
	(site.hud._window.find_child("Tab_decor", true, false) as TextureButton).pressed.emit()
	await wait_frames(1)
	check(site.hud._window.find_child("snowman", true, false) != null and site.hud._window.find_child("barrel", true, false) == null, "the page with little things")
	(site.hud._window.find_child("Tab_house", true, false) as TextureButton).pressed.emit()
	await wait_frames(1)
	(site.hud._window.find_child("t_lighthouse", true, false) as Button).pressed.emit()
	await wait_frames(4)
	check(site.state == "plan", "the plan")
	await wait_frames(90)
	check(site.camera.position.y > 40.0, "from high above (%.0f m)" % site.camera.position.y)
	site._on_plan_touched(site._screen(Vector3(where.x, 0, where.y)), true)
	check(site.planner.at.distance_to(where) < 1.1 and site.planner.good, "a tap calls the house (%s, %s)" % [site.planner.at, where])
	var from: Vector2 = site.planner.at
	site._on_plan_touched(site._screen(Vector3(from.x + 2.0, 0, from.y)), true)
	check(site.planner.at.distance_to(from) < 0.6, "whoever takes it does not move it (%s)" % (site.planner.at - from))
	site._on_plan_touched(site._screen(Vector3(SiteGame.POOL.x + 2.0, 0, SiteGame.POOL.y)), false)
	var free: bool = site.planner.good
	check(not free or site.game.has_room(site.planner.at), "never on the pool")
	site.planner.move(where)
	var had := -1
	site.hud.plan_yes.emit()
	await wait_frames(3)
	for i in site.game.lots.size():
		if site.game.lots[i].id == "t_lighthouse":
			had = i
	check(site.state == "build" and had >= 0 and m.at.distance_to(where) > 5.0, "the crane builds it right here, the machine makes room")
	for turn in 400:
		if site.crane:
			site.crane.drop()
		await wait_frames(1)
		if site.state == "work":
			break
	var lot: Object = site.game.lots[had]
	check(lot.state == "built" and lot.id == "t_lighthouse" and site.view.news.has(had), "the lighthouse stands")
	for turn in 90:
		site.game.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.0, lot.at.y + randf_range(-2, 2)), 2.5, 4, 8.0)
		await wait_frames(2)
		if lot.state == "down":
			break
	await wait_frames(130)
	check(lot.state == "gone" and not site.hud.is_open(), "and nothing is left")
	site.choose_toy("bench")
	await wait_frames(3)
	site._put(true)
	await wait_frames(3)
	check(site.game.toys.all.any(func(one: SiteToys.Toy) -> bool: return one.kind == "bench"), "a bench")
	site.game.toys.clear(true)
	site.choose_toy("")


func _bag(site: Node) -> void:
	var m: SiteMachine = site.game.machine
	var toys: SiteToys = site.game.toys
	m.at = Vector2(0, 18)
	m.yaw = PI
	m.speed = 0.0
	await wait_frames(30)
	site.hud.open_bag()
	await wait_frames(3)
	check(str(site.hud._window.get_script().resource_path).ends_with("site_bag.gd") and site.hud._window.find_child("tidy", true, false) == null, "the bag opens, nothing to tidy up yet")
	(site.hud._window.find_child("Tab_toy", true, false) as TextureButton).pressed.emit()
	await wait_frames(1)
	(site.hud._window.find_child("barrel", true, false) as Button).pressed.emit()
	await wait_frames(4)
	_touch(site, site.hud.pad.button_at(), true, 1)
	await wait_frames(3)
	_touch(site, site.hud.pad.button_at(), false, 1)
	await wait_frames(3)
	check(site.putting == "barrel" and toys.all.size() == 1 and m.act == "", "the button puts a barrel and the bucket rests")
	var goal := Vector2(4, 12)
	for x in [4.0, 6.0, -4.0, -6.0, 5.0, -5.0]:  # where no rubble from before lies on the way of the finger
		goal = Vector2(x, 12)
		if toys.fits("barrel", goal) and not site.game.blocks.all.any(func(block: SiteBlocks.Block) -> bool: return block.state != SiteBlocks.GONE and Vector2(block.at.x, block.at.z).distance_to(goal) < 6.0):
			break
	var there: Vector2 = site._screen(Vector3(goal.x, site.game.ground.height(goal), goal.y))
	site.hud.pad.tapped.emit(there)
	await wait_frames(2)
	check(toys.all.size() == 2 and toys.all[1].at.distance_to(goal) < 0.8, "a finger puts one where it points (%s: %s)" % [goal, toys.all[-1].at])
	site.go_back()
	check(site.putting == "" and current_scene == site, "back = the tool again")
	site.hud.pad.tapped.emit(site._screen(toys.all[1].place() + Vector3(0, 0.6, 0)))
	await wait_frames(60)
	check(toys.all.size() < 2, "a finger lights it")
	site.choose_toy("domino")
	site.hud.pad.held = true
	for i in 60:
		site.hud.pad.stick = Vector2(0, -1)
		await wait_frames(1)
	site.hud.pad.let_go()
	check(toys.all.filter(func(one: SiteToys.Toy) -> bool: return one.kind == "domino").size() >= 4, "driving with the button held leaves a row of dominoes (%d)" % toys.all.size())
	site.hud.has_toys = true
	site.hud.open_bag()
	await wait_frames(2)
	(site.hud._window.find_child("tidy", true, false) as Button).pressed.emit()
	await wait_frames(4)
	check(toys.all.is_empty() and not site.hud.is_open(), "everything is tidied up")
	site.choose_toy("")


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
