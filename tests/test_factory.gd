extends "res://tests/test_base.gd"
## The factory of inventions: belts, arms, machines, drawing lines, orders, stars, halls, the save and the thumbs on the screen.

const STEP := 1.0 / 30.0


func run() -> void:
	_book()
	_first_line()
	_lines()
	_belts()
	_arms()
	_machines()
	_orders()
	_halls()
	_saved()
	_tunnels()
	_plans()
	_advice()
	await _screen()


func _go(works: FactoryWorks, seconds: float) -> void:
	for i in int(seconds / STEP):
		works.step(STEP)


func _way(from: Vector2i, to: Vector2i, then := Vector2i(-1, -1)) -> Array[Vector2i]:
	var out: Array[Vector2i] = [from]
	for goal: Vector2i in [to, then]:
		while goal.x >= 0 and out[-1] != goal:
			out.append(out[-1] + (goal - out[-1]).sign())
	return out


func _empty(hall := 1) -> FactoryWorks:
	var works := FactoryWorks.new(5)
	works.open_hall(hall)
	works.calm = 9999.0
	return works


func _free() -> Callable:
	return func(_price: int) -> bool: return true


func _held(works: FactoryWorks) -> int:
	return works.things.reduce(func(sum: int, thing: FactoryThing) -> int: return sum + thing.load.size(), 0)


func _book() -> void:
	check(Catalog.game_open("factory"), "the factory is in the list of games")
	var fine := true
	for what: String in FactoryBook.WORTH:
		var maker := FactoryBook.maker_of(what)
		var stars: int = FactoryBook.INVENTIONS.get(what, FactoryBook.KINDS[maker].stars)
		for part: String in FactoryBook.RECIPES[what]:
			var all: Array[String] = [part]
			while not all.is_empty():
				var one: String = all.pop_back()
				all.append_array(FactoryBook.RECIPES[one].keys())
				if FactoryBook.maker_of(one) == "" or int(FactoryBook.KINDS[FactoryBook.maker_of(one)].stars) > stars:
					fine = false
					print(what, " needs ", one, " too early")
	check(fine, "everything that is ordered can be made by then")
	var wrong := false
	for i in FactoryBook.FIRST.size():
		wrong = wrong or not FactoryBook.FIRST[i][0] in FactoryBook.wanted(i)
	check(not wrong and FactoryBook.next_news(0) == 1 and FactoryBook.next_news(500) == 0, "the first orders come one after another")


func _first_line() -> void:
	var works := FactoryWorks.new(2)
	works.begin()
	_go(works, 12.0)
	check(works.stars == 0 and works.orders[0].what == "can" and int(works.orders[0].have) == 0, "the first customer wants cans, but the line is broken")
	var gap := works.missing_belt()
	check(gap.size() == 2, "the hand shows where the belt is missing")
	works.draw(_way(gap[0], gap[1]), _free())
	check(works.missing_belt().is_empty() and works.thing_at(Vector2i(4, 3)).kind == "belt", "one pull of the finger repairs it")
	var seconds := 0
	while works.stars == 0 and seconds < 60:
		_go(works, 1.0)
		seconds += 1
	check(works.stars == 1 and seconds < 30, "the first order after %d s" % seconds)
	_go(works, 8.0)
	check(works.orders[0].what == "snowball", "then snowballs are wanted")


func _lines() -> void:
	var works := _empty()
	works.put("fish", Vector2i(1, 1))
	works.put("can", Vector2i(8, 1))
	works.draw(_way(Vector2i(1, 1), Vector2i(8, 1)), _free())
	check(works.thing_at(Vector2i(3, 1)).kind == "arm" and works.thing_at(Vector2i(4, 1)).kind == "belt" and works.thing_at(Vector2i(7, 1)).kind == "belt", "from machine to machine: an arm and a belt")
	works.draw(_way(Vector2i(8, 1), Vector2i(12, 1), Vector2i(12, 7)), _free())
	check(works.thing_at(Vector2i(10, 1)).kind == "arm" and works.shape(works.thing_at(Vector2i(12, 1))) == 1, "round a corner")
	works.draw(_way(Vector2i(6, 4), Vector2i(14, 4)), _free())
	check(works.thing_at(Vector2i(12, 4)).kind == "bridge", "across another belt: a bridge")
	_go(works, 25.0)
	check(works.thing_at(Vector2i(12, 7)).load.size() >= 2 and works.thing_at(Vector2i(12, 7)).load[0][0] == "can" and works.thing_at(Vector2i(13, 4)).load.is_empty(), "cans go straight over it and stop at the end")
	var small := _empty()
	small.put("snow", Vector2i(1, 1))
	small.put("ball", Vector2i(4, 1))
	small.draw(_way(Vector2i(2, 1), Vector2i(4, 1)), _free())
	_go(small, 9.0)
	check(small.thing_at(Vector2i(3, 1)).kind == "arm" and small.thing_at(Vector2i(4, 1)).ready > 0, "one tile between machines: only an arm")
	var poor := small.draw(_way(Vector2i(4, 1), Vector2i(9, 1)), func(price: int) -> bool: return price == 0)
	check(poor.is_empty() and small.draw(_way(Vector2i(1, 6), Vector2i(9, 6)), func(price: int) -> bool: return price == 0).size() == 9, "without coins there are no arms, but belts are free")


func _belts() -> void:
	var works := _empty()
	works.put("snow", Vector2i(0, 0))
	works.draw(_way(Vector2i(0, 1), Vector2i(9, 1)), _free())
	works.put("fish", Vector2i(4, 4))
	works.draw(_way(Vector2i(5, 4), Vector2i(7, 4), Vector2i(7, 1)), _free())
	_go(works, 14.0)
	var kinds := {}
	for thing in works.things:
		for piece in thing.load:
			kinds[piece[0]] = true
	check(kinds.has("snow") and kinds.has("fish"), "belts flow together")
	var gap := true
	_go(works, 40.0)
	for thing in works.things:
		for i in range(1, thing.load.size()):
			gap = gap and float(thing.load[i - 1][1]) - float(thing.load[i][1]) > 0.35
	check(gap and _held(works) > 14, "things stand in a row and never in one another (%d)" % _held(works))
	var fork := _empty()
	fork.put("ore", Vector2i(0, 4))
	fork.draw(_way(Vector2i(0, 4), Vector2i(5, 4)), _free())
	fork.put("fork", Vector2i(6, 4))
	fork.draw(_way(Vector2i(6, 3), Vector2i(6, 0)), _free())
	fork.draw(_way(Vector2i(6, 5), Vector2i(6, 8)), _free())
	_go(fork, 16.0)
	var up := fork.things.filter(func(t: FactoryThing) -> bool: return t.at.x == 6 and t.at.y < 4 and not t.load.is_empty()).size()
	var down := fork.things.filter(func(t: FactoryThing) -> bool: return t.at.x == 6 and t.at.y > 4 and not t.load.is_empty()).size()
	check(up > 0 and down > 0, "a fork shares between two belts (%d, %d)" % [up, down])


func _arms() -> void:
	var works := _empty()
	works.put("snow", Vector2i(0, 0))
	works.draw(_way(Vector2i(0, 0), Vector2i(8, 0)), _free())
	works.put("ball", Vector2i(5, 2))
	check(works.best_way(Vector2i(5, 1), 1) == 1, "an arm by a belt with snow brings it to the snowball machine")
	works.put("arm", Vector2i(5, 1), 1)
	works.draw(_way(Vector2i(4, 5), Vector2i(9, 5)), _free())
	check(works.best_way(Vector2i(6, 4), 1) == 1, "an arm behind a machine takes out")
	check(works.best_way(Vector2i(5, 1), 2) >= 0, "a long arm, too")
	works.put("arm", Vector2i(6, 4), 1)
	_go(works, 15.0)
	check(works.thing_at(Vector2i(9, 5)).load.size() > 0 and works.thing_at(Vector2i(9, 5)).load[0][0] == "snowball", "snow -> snowballs -> belt")
	works.put("fish", Vector2i(12, 0))
	check(not works.fits("fish", Vector2i(11, 1)) and works.fits("fish", Vector2i(12, 2)) and not works.fits("fish", Vector2i(15, 7)), "nothing stands in another or outside")


func _machines() -> void:
	var works := _empty()
	var lab := works.put("lab", Vector2i(4, 4), 0, "glove")
	works.put("plate", Vector2i(8, 8))
	works.put("arm", Vector2i(6, 4), 0)
	works.put("chest", Vector2i(7, 4))
	check(lab.lacks() == "spring", "it says what it lacks")
	works._give(lab, "spring")
	works._give(lab, "board")
	_go(works, 5.0)
	check(lab.ready == 0 and lab.lacks() == "spring" and lab.idle > 4.0, "one spring is not enough for a glove")
	works._give(lab, "spring")
	_go(works, 8.0)
	check(works.thing_at(Vector2i(7, 4)).store.get("glove", 0) == 1 and works.made_all.glove == 1, "two are: the glove lies in the chest")
	check(not lab.wants("fish") and not works._give(lab, "fish"), "it takes only what it needs")
	works.choose(lab, "blower")
	check(lab.lacks() == "snowball" and lab.store.is_empty(), "now it makes something else")


func _orders() -> void:
	var works := _empty(3)
	works.calm = 0.0
	var paid: Array[int] = [0]
	var news: Array[String] = []
	works.order_done.connect(func(_place: int, coins: int) -> void: paid[0] += coins)
	works.unlocked.connect(func(what: Array[String]) -> void: news.append_array(what))
	var seen: Dictionary[String, bool] = {}
	var twice := false
	for i in 4000:
		_go(works, 1.0)
		for order in works.orders:
			if not order.is_empty():
				seen[order.what] = true
				if works.random.randf() < 0.4:
					works.made_all[order.what] = 1
					works._deliver(order.what)
		var now := works.orders.filter(func(order: Dictionary) -> bool: return not order.is_empty()).map(func(order: Dictionary) -> String: return order.what)
		twice = twice or now.size() == 3 and (now[0] == now[1] or now[1] == now[2] or now[0] == now[2])
		if works.stars > 90:
			break
	check(works.stars > 40 and seen.size() == FactoryBook.WORTH.size(), "customers want everything (%d kinds, %d coins for %d orders in %d min)" % [seen.size(), paid[0], works.stars, works.age / 60.0])
	check(not twice, "never the same thing twice at a time")
	check(FactoryBook.INVENTIONS.keys().all(func(what: String) -> bool: return what in news) and "arm_long" in news, "stars open machines and inventions")
	var store := _empty()
	for i in 30:
		store._deliver("can")
	check(store.store.can == FactoryBook.STORE, "what nobody wants waits in the store, but not too much")
	store.calm = 0.0
	_go(store, 4.0)
	check(store.stars == 1 and store.store.can == FactoryBook.STORE - 3, "and the next customer gets it at once")


func _halls() -> void:
	var works := FactoryWorks.new(3)
	works.begin()
	works.draw(_way(Vector2i(2, 3), Vector2i(6, 3)), _free())
	for hall in 3:
		var before := works.things.size()
		works.grow()
		var had := works.stars
		works.calm = 0.0
		works.orders.assign([{}, {}, {}])
		works.stars = 0
		_go(works, 40.0)
		check(works.things.size() == before and works.hall == hall + 1 and works.stars > 0, "hall %d: everything still works" % works.hall)
		works.stars = had


func _saved() -> void:
	var works := FactoryWorks.new(3)
	works.read(save.factory)
	works.draw(_way(Vector2i(2, 3), Vector2i(6, 3)), _free())
	works.stars = 5
	works.put("lab", Vector2i(3, 0), 0, "blower")
	works.made_all.blower = 2
	_go(works, 90.0)
	save.factory = works.written()
	save.save_game()
	save.load_game()
	var again := FactoryWorks.new(4)
	again.read(save.factory, 10.0)
	check(again.things.size() == works.things.size() and again.stars == works.stars and again.thing_at(Vector2i(3, 0)).gives == "blower" and again.made_all.blower == 2, "the factory stands as it was left")
	check(again.store.get("can", 0) > works.store.get("can", 0) or again.store.can == FactoryBook.STORE, "and has been working in the meantime")
	check(save.game_score("factory") == works.stars, "the card of the game shows the stars")
	save.factory = save._known_factory({"hall": 99, "things": [["belt", 1, 1, 7, ""], ["cat", 1, 1, 1, ""], "x"], "orders": [{"what": "cat"}, {"what": "can", "who": "kaniek", "need": 3}], "stars": "a", "store": {"can": 5.0, "cat": 3}})
	check(save.factory.hall == 3 and save.factory.things.size() == 1 and save.factory.orders[0].is_empty() and save.factory.orders[1].need == 3 and save.factory.store == {"can": 5}, "a broken save does no harm")
	save.factory = save._known_factory(null)


func _tunnels() -> void:
	var works := _empty()
	works.put("fish", Vector2i(0, 3))
	works.put("arm", Vector2i(2, 3), 0)
	works.put("belt", Vector2i(3, 3), 0)
	var paid: Array[int] = [0]
	var pay := func(price: int) -> bool:
		paid[0] += price
		return true
	check(works.dig(_way(Vector2i(4, 3), Vector2i(8, 3)), pay) and paid[0] == 4, "a tunnel is dug")
	works.put("can", Vector2i(5, 3))
	works.put("chest", Vector2i(9, 3))
	_go(works, 20.0)
	check(works.thing_at(Vector2i(9, 3)).store.get("fish", 0) > 3, "fish go under a machine")
	check(works.brings(works.thing_at(Vector2i(9, 3)), "fish"), "and it is known where they come from")
	check(works.tunnel_line(_way(Vector2i(3, 3), Vector2i(7, 3))).is_empty() and works.tunnel_line(_way(Vector2i(4, 5), Vector2i(20, 5))) == [Vector2i(4, 5), Vector2i(4 + FactoryWorks.DIG, 5), 0], "tunnels do not mix and are not too long")
	check(works.dig(_way(Vector2i(7, 1), Vector2i(7, 5)), pay), "but they may cross")
	works.take(works.thing_at(Vector2i(8, 3)))
	check(works.thing_at(Vector2i(4, 3)) == null, "both ends go together")
	var end := works.thing_at(Vector2i(7, 5))
	check(works.line([Vector2i(7, 5), Vector2i(7, 6), Vector2i(7, 7)] as Array[Vector2i]).size() == 2 and end.role == "tunnel_out", "a belt can be pulled out of a tunnel")
	var data := works.written()
	save.factory = save._known_factory(data)
	var again := FactoryWorks.new(4)
	again.read(save.factory)
	check(again.partner(again.thing_at(Vector2i(7, 1))) == again.thing_at(Vector2i(7, 5)), "tunnels are saved")


## The list of what is needed.
func _plans() -> void:
	var works := _empty(1)
	var states := func(what: String) -> Array:
		return works.plan(what).map(func(row: Dictionary) -> Array: return row.steps.map(func(step: Dictionary) -> int: return step.state))
	check(states.call("blower") == [[0, 0], [0, 0], [0, 0], [0]], "nothing for a snow blower yet")
	works.stars = 4
	works.put("snow", Vector2i(0, 3))
	check(states.call("blower")[0] == [1, 0], "the digger stands")
	check(works.advice_for(works.thing_at(Vector2i(0, 3))) == {"do": "build", "what": "ball"}, "its snow wants a machine for snowballs")
	works.put("ball", Vector2i(6, 3))
	var tip := works.advice_for(works.thing_at(Vector2i(6, 3)))
	check(tip.do == "link" and tip.path[0].x < 2 and tip.path[-1].x > 5, "that one asks for snow")
	works.draw(tip.path, _free())
	check(states.call("blower")[0] == [2, 1], "a tick for the snow")
	works.put("lab", Vector2i(6, 6))
	check(states.call("blower")[3] == [1] and works.advice_for(works.thing_at(Vector2i(6, 6))).do == "choose", "the inventor waits for a plan")
	check(FactoryBook.KINDS.tunnel.stars <= 4 and FactoryBook.KINDS.fork.stars <= 4, "tunnels and splitters come with the first invention")


## A player who does only what the hand shows gets all the inventions.
func _advice() -> void:
	var works := FactoryWorks.new(8)
	works.begin()
	works.open_hall(3)
	for thing: FactoryThing in works.things.duplicate():
		if thing.role != "plate":
			works.take(thing)
	var stuck := ""
	for what: String in FactoryBook.FIRST.map(func(one: Array) -> String: return one[0]) + FactoryBook.INVENTIONS.keys():
		works.calm = 9999.0
		for thing: FactoryThing in works.things.duplicate():
			if thing.role != "plate":
				works.take(thing)
		var tips := 0
		while tips < 60:
			var tip := works.advice(what)
			if tip.is_empty():
				break
			tips += 1
			match tip.do:
				"build":
					var room := false
					for x in range(1, works.size.x - 4, 5):
						for y in range(1, works.size.y - 2, 4):
							if not room and works.fits(tip.what, Vector2i(x, y)):
								works.put(tip.what, Vector2i(x, y))
								room = true
				"choose":
					works.choose(tip.thing, tip.what)
				"link":
					works.draw(tip.path, _free())
		works.store.clear()
		_go(works, 90.0)
		if works.store.get(what, 0) == 0:
			stuck += " %s(%d)" % [what, tips]
	check(stuck == "", "the advice always leads to the thing that is wanted" + stuck)


func _touch(at: Vector2, down: bool, finger := 0) -> void:
	var event := InputEventScreenTouch.new()
	event.index = finger
	event.pressed = down
	event.position = root.get_final_transform() * at
	Input.parse_input_event(event)
	await process_frame


func _pull(points: Array[Vector2], finger := 0) -> void:
	await _touch(points[0], true, finger)
	for i in range(1, points.size()):
		var event := InputEventScreenDrag.new()
		event.index = finger
		event.position = root.get_final_transform() * points[i]
		event.relative = event.position - root.get_final_transform() * points[i - 1]
		Input.parse_input_event(event)
		await process_frame
	await _touch(points[-1], false, finger)


## The real scene and a finger.
func _screen() -> void:
	save.factory = save._known_factory(null)
	save.coins = 300
	save.penguins.assign(["kaniek", "chef", "blue"])
	change_scene_to_file("res://scenes/factory.tscn")
	await wait_frames(5)
	var scene := current_scene
	var works: FactoryWorks = scene.works
	var spot := func(x: float, y: float) -> Vector2: return scene.camera.unproject_position(Vector3(x, 0.2, y))
	(scene.hud._cards["belt"] as Button).pressed.emit()
	await _pull([spot.call(3.5, 3.5), spot.call(4.5, 3.5), spot.call(5.5, 3.5), spot.call(6.5, 3.6)] as Array[Vector2])
	check(works.thing_at(Vector2i(4, 3)) != null and works.missing_belt().is_empty() and save.coins == 300, "a finger draws the missing belt for nothing")
	for i in 700:
		works.step(STEP)
	await wait_frames(3)
	check(works.stars == 1 and save.factory.stars == 1 and save.coins > 300, "the first customer is happy and it is saved")
	await wait_frames(3)
	check(scene.hud.window_open(), "a window shows what is new")
	scene.go_back()
	await wait_frames(3)
	check(not scene.hud.window_open() and current_scene == scene, "back closes only the window")
	var before: int = save.coins
	(scene.hud._cards["snow"] as Button).pressed.emit()
	await _pull([spot.call(3.0, 6.0), spot.call(4.0, 6.0)] as Array[Vector2])
	var snow := works.thing_at(Vector2i(3, 5))
	check(snow != null and snow.kind == "snow" and save.coins == before - 15 and scene.tool == "", "a machine stands where the finger let it go")
	await _touch(spot.call(4.0, 6.0), true)
	await _touch(spot.call(4.0, 6.0), false)
	check(scene.chosen == snow, "a tap chooses it")
	await _pull([spot.call(4.0, 6.0), spot.call(5.0, 6.0), spot.call(7.0, 6.0)] as Array[Vector2])
	check(works.thing_at(Vector2i(6, 5)) == snow and works.thing_at(Vector2i(3, 5)) == null, "and it can be moved (%s)" % snow.at)
	(scene.hud._ring.get_node("trash") as BaseButton).pressed.emit()
	check(works.thing_at(Vector2i(6, 5)) == null and save.coins == before, "thrown away: all coins are back")
	var center: Vector2 = scene._goal_center
	await _pull([Vector2(700, 400), Vector2(660, 400), Vector2(600, 400)] as Array[Vector2])
	check(scene._goal_center.x > center.x + 0.5, "without a tool the finger moves the view")
	var wide: float = scene._goal_wide
	await _touch(Vector2(500, 300), true, 0)
	await _pull([Vector2(700, 300), Vector2(800, 300), Vector2(900, 300)] as Array[Vector2], 1)
	await _touch(Vector2(500, 300), false, 0)
	check(scene._goal_wide < wide * 0.8, "two fingers bring it closer")
	(scene.hud._plan_rows.find_child("ball", true, false) as Button).pressed.emit()
	check(scene.hud.tool == "ball", "a tap on the list takes the missing machine into the hand")
	scene.hud.choose_tool("")
	scene._whole()
	await wait_frames(60)
	works.put("snow", Vector2i(1, 5))
	await wait_frames(2)
	await _pull([spot.call(2.0, 6.0), spot.call(3.5, 6.4), spot.call(4.5, 6.4), spot.call(5.5, 6.4)] as Array[Vector2])
	check(works.thing_at(Vector2i(3, 6)) != null and works.thing_at(Vector2i(3, 6)).role == "arm" and works.thing_at(Vector2i(5, 6)).role == "belt", "a belt can be pulled right out of a machine")
	save.coins = 5000
	works.stars = 20
	scene.grow()
	await wait_frames(3)
	check(works.hall == 1 and save.coins == 4920, "a bigger hall")
	for order: Dictionary in works.orders:
		order.clear()
	works.made_all.assign({"blower": 1, "glove": 1})
	scene.open_range()
	await wait_frames(3)
	check(scene.state == "range" and scene.field.left() > 25, "ready inventions are tried out")
	var stood: int = scene.field.left()
	for what: String in scene.field.SHOTS:
		scene.field.choose(what)
		for at: Vector2 in [Vector2(640, 250), Vector2(420, 250), Vector2(880, 250), Vector2(300, 200)]:
			scene.field._rest = 0.0
			scene.field.shoot(scene.field.find(at))
			for i in 30:
				scene.field.frame(STEP)
			await wait_frames(2)
	check(scene.field.left() < stood, "and things fall over (%d of %d stand)" % [scene.field.left(), stood])
	for one: Dictionary in scene.field.targets:
		one.down = true
	var coins: int = save.coins
	await wait_frames(4)
	check(save.coins >= coins + 8, "all down: a prize")
	scene.go_back()
	await wait_frames(3)
	check(scene.state == "build" and current_scene == scene, "back to the factory")
	scene.go_back()
	await wait_frames(20)
	check(current_scene != scene and save.factory.hall == 1, "and home, everything is saved")
