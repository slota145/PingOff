extends "res://tests/test_base.gd"
## The power button held down (hero_might.gd): every hero charges or pours, hits far more than with a short touch, and everything comes to an end again.

const DT := 1.0 / 30.0


func run() -> void:
	_tap()
	for hero in HeroBook.ORDER:
		_mighty(hero)
	_shield()
	_gangs()
	_machines()
	await _scene()


func _new(hero: String, men := 9) -> HeroGame:
	var game := HeroGame.new()
	game.body.change(hero)
	game.body.at = Vector3(56, 0.1, 0)
	for k in men:
		game.snowmen[k].at = Vector3(56 + (k % 3 - 1) * 3.5, 0.1, 16 + 3.5 * (k / 3))
		game.snowmen[k].away = 0.0
	_run(game, 0.4)
	return game


func _run(game: HeroGame, seconds: float) -> void:
	for k in int(seconds / DT):
		game.body.look_along(0.0, HeroBody.LEVEL)
		game.gaze = Vector3(0, 0, 1)
		game.look_for(game.gaze)
		game.step(DT)


func _hits(game: HeroGame) -> Array:
	var out := [0]
	game.smashed.connect(func(_at: Vector3, _how: String) -> void: out[0] += 1)
	return out


## A short touch is what it always was; a slow one as well, and a touch taken away is nothing.
func _tap() -> void:
	var game := _new("captain")
	game.might.press(game, Vector3(0, 0, 1))
	_run(game, 0.1)
	check(game.body.state == "ground" and game.might.charge == 0.0, "nothing yet while the thumb is down")
	check(game.might.release(game, Vector3(0, 0, 1)) and game.body.state == "dash" and game.body.mega == 0.0, "a short touch: the old punch")
	game = _new("captain")
	game.might.press(game, Vector3(0, 0, 1))
	_run(game, 0.4)
	check(game.might.charge > 0.0 and game.might.charge < HeroMight.LEAST, "a slow touch: %s" % game.might.charge)
	game.might.release(game, Vector3(0, 0, 1))
	check(game.body.mega == 0.0 and game.body.state == "dash", "is a short one too")
	game = _new("captain")
	game.might.press(game, Vector3(0, 0, 1))
	_run(game, 2.0)
	check(game.might.full and game.might.charge == 1.0, "full")
	game.might.drop()
	check(not game.might.release(game, Vector3(0, 0, 1)) and game.body.state == "ground", "taken away: nothing happens")
	game.body.board("spider")
	check(game.might.press(game, Vector3(0, 0, 1)) and game.rockets.size() > 0, "robots shoot at once")
	_run(game, 1.0)
	check(game.might.charge == 0.0 and not game.might.pressing, "and do not charge")


func _mighty(hero: String) -> void:
	var counts: Array[int] = []
	for held: float in [0.0, 1.6]:
		var game := _new(hero)
		var hits := _hits(game)
		var struck := [0]
		game.might.struck.connect(func(_at: Vector3, _r: float) -> void: struck[0] += 1)
		game.might.press(game, Vector3(0, 0, 1))
		_run(game, held)
		if held > 0.0:
			check(game.might.full or game.might.streaming, "%s: full or streaming" % hero)
		game.might.release(game, Vector3(0, 0, 1))
		_run(game, 5.5)
		counts.append(hits[0])
		check(game.might.nets.is_empty() and game.boulders.is_empty() and game.hauls.is_empty() and game.rockets.is_empty() and game.blades.is_empty() and game.bees.is_empty() and game.might._later.is_empty() and game.body.mega == 0.0, "%s: nothing stays behind" % hero)
		check(not game.might.streaming and game.might.charge == 0.0 and game.body.at.is_finite() and not game.city.inside(game.body.at + Vector3(0, 1, 0), -0.3), "%s is well" % hero)
		if held > 0.0 and hero in ["captain", "rope", "puff"]:
			check(struck[0] >= 1, "%s ends in a blow" % hero)
	print("  ", hero, " touch ", counts[0], " mighty ", counts[1])
	check(counts[1] >= 6 and counts[1] >= counts[0], "%s: mighty %d, touch %d" % [hero, counts[1], counts[0]])


## The bucket does not help against a mighty one, and who is hit flies and comes down in the open.
func _shield() -> void:
	for hero: String in ["captain", "rope", "bolt", "puff", "robo", "night", "magic"]:
		var game := HeroGame.new([], 3, 1)
		var gang := _find(game, false)
		var down := [0]
		var beaten := [0]
		game.deeds.fell.connect(func(_who: HeroDeeds.Rascal) -> void: down[0] += 1)
		game.deeds.beaten.connect(func(_who: HeroDeeds.Rascal, _how: String) -> void: beaten[0] += 1)
		game.body.change(hero)
		var who: HeroDeeds.Rascal = gang.gang[0]
		game.body.at = Vector3(who.at.x, 0.1, who.at.z) - Vector3(sin(who.turn), 0, cos(who.turn)) * 12.0
		for tries in 6:
			game.might.press(game, Vector3.FORWARD)
			for k in 45:
				game.step(DT)
			var way := (who.middle() - game.body.at - Vector3(0, 1.2, 0)).normalized()
			game.gaze = way
			game.look_for(way)
			game.might.release(game, way)
			for k in 60:
				game.step(DT)
				for one in gang.gang:
					check(one.at.is_finite() and one.at.y > -3.0 and one.at.y < 90.0, "stays in the city") if not (one.at.is_finite() and one.at.y > -3.0 and one.at.y < 90.0) else null
			if who.state != "busy":
				break
		for k in 45:
			game.step(DT)
		check(who.state != "busy" and beaten[0] > 0 and down[0] > 0, "%s sends them flying: %d, down %d" % [hero, beaten[0], down[0]])
		for one in gang.gang:
			if one.state == "dizzy":
				check(not game.city.inside(one.middle(), -0.3), "%s: nobody flies into a house: %s %s" % [hero, one.kind, one.at])


func _find(game: HeroGame, big: bool) -> HeroDeeds.Deed:
	for k in 60:
		for deed in game.deeds.deeds:
			if deed.kind == "gang" and deed.big == big:
				return deed
		game.deeds.deeds.pop_front()
		for n in 90:
			game.step(DT)
	return null


func _gangs() -> void:
	var game := HeroGame.new([], 2, 12)
	var gang := _find(game, true)
	check(gang != null and gang.gang.size() >= 8, "a whole crowd")
	if gang == null:
		return
	var close := 0
	for a in gang.gang.size():
		for b in a:
			close += 1 if gang.gang[a].at.distance_to(gang.gang[b].at) < 1.5 else 0
	check(close <= 1, "they do not stand in each other (two may just meet): %d" % close)
	game.body.change("rope")
	var best := 0
	for tries in 10:
		if gang.busy().is_empty():
			break
		var who: HeroDeeds.Rascal = gang.busy()[0]
		game.body.at = Vector3(who.at.x, 30.0, who.at.z)
		game.body._go("air")
		game.might.press(game, Vector3.DOWN)
		for k in 42:
			game.body.at = Vector3(who.at.x, 22.0, who.at.z)
			game.step(DT)
		var before := gang.busy().size()
		game.gaze = Vector3.DOWN
		game.look_for(Vector3.DOWN)
		game.might.release(game, Vector3.DOWN)
		for k in 40:
			game.step(DT)
		best = maxi(best, before - gang.busy().size())
	check(gang.busy().is_empty(), "all of them are caught")
	check(best >= 2, "several in one net: %d" % best)
	var small := HeroGame.new([], 2, 0)
	check(small.deeds.deeds.all(func(one: HeroDeeds.Deed) -> bool: return not one.big), "not at the very beginning")


## One charged blow does far more to a great machine than a touch.
func _machines() -> void:
	var lost: Array[float] = []
	for strong: float in [0.0, 1.0]:
		var game := HeroGame.new([], 5)
		game.villains.awake = true
		game.body.at = Vector3(56, 0.2, 90)
		game.villains.call_in("mors", Vector3(56, 0, 56))
		for k in 200:
			game.step(DT)
		var before := game.villains.now.parts.reduce(func(sum: float, one: HeroVillains.Part) -> float: return sum + one.health, 0.0) as float
		var way := (game.villains.now.parts[0].at - game.body.at).normalized()
		game.look_for(way)
		game.power(way, strong)
		for k in 45:
			game.step(DT)
		lost.append(before - (game.villains.now.parts.reduce(func(sum: float, one: HeroVillains.Part) -> float: return sum + one.health, 0.0) as float))
	print("  a great machine loses ", lost)
	check(lost[1] > lost[0] * 2.5 and lost[0] > 0.0, "a charged blow: %s" % [lost])


func _scene() -> void:
	var save: Node = root.get_node("Save")
	save.penguins.assign(["kaniek"])
	save.hero = {"found": HeroBook.FISH.keys(), "hero": "captain", "stars": {}, "helps": 20, "gems": [], "robot": "", "calls": {"mech": 1}, "films": false}
	var scene: Node = load("res://scenes/hero.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.call("start")
	(scene.get("game") as HeroGame).villains.awake = false  # no film of a great foe in between
	await _frames(5)
	var pad: Node = scene.get("hud").get("pad")
	var at: Vector2 = pad.call("power_at")
	for hero in HeroBook.ORDER:
		scene.call("change_hero", hero)
		await _frames(20)
		var game: HeroGame = scene.get("game")
		game.body.rest = 0.0
		pad.call("_touch", 7, at)
		await _frames(50)
		check(float(pad.get("charge")) >= 1.0 or pad.get("streaming"), "%s: the ring is full" % hero)
		pad.call("_release", 7)
		await _frames(40)
		check(float(pad.get("charge")) == 0.0 and not pad.get("streaming"), "%s: and empty again" % hero)
	check(int(save.hero.held) == 3, "it has been learned: %s" % save.hero.held)
	var game: HeroGame = scene.get("game")
	scene.call("change_hero", "captain")
	await _frames(40)
	game.body.rest = 0.0
	pad.call("_touch", 7, at)
	await _frames(60)
	check(game.might.charge > 0.5, "charging")
	(pad as Control).hide()
	await _frames(3)
	check(game.might.charge == 0.0 and game.body.mega == 0.0, "a card takes the thumb away: nothing happens")
	(pad as Control).show()
	pad.call("_touch", 7, at)
	await _frames(40)
	scene.call("change_hero", "puff")
	check(game.might.charge == 0.0, "another suit: nothing happens")
	pad.call("_release", 7)
	await _frames(30)
	scene.queue_free()
	await _frames(5)


func _frames(count: int) -> void:
	for k in count:
		await process_frame
