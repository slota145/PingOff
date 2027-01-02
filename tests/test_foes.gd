extends "res://tests/test_base.gd"
## The great foes of the city: they come, walk, play their pranks, lose their parts and fly home; every hero and every robot can beat them.
## -- <hero or robot> ... only fights with these; held = with the power button held down.

const DT := 1.0 / 30.0

var _held := false


func run() -> void:
	var only := OS.get_cmdline_user_args()
	_held = "held" in only
	only.remove_at(only.find("held")) if _held else false
	if only.is_empty():
		_test_order()
		_test_pranks()
		_test_parts()
		_test_save()
		await _test_scene()
		only = ["captain", "ice", "wave", "mech", "rhino"]
	for who in only:
		for id in HeroVillains.ORDER:
			_fight(who, id)


func _game(at := Vector3(56, 0.2, 100), seed_ := 3) -> HeroGame:
	var game := HeroGame.new([], seed_)
	game.body.at = at
	game.villains.awake = true
	return game


func _test_order() -> void:
	var foes := _game().villains
	check(foes.next() == "mors", "Doctor Mors comes first")
	foes.wins = {"mors": 1}
	check(foes.next() == "frost", "then the Baron")
	foes.wins = {"mors": 1, "frost": 1}
	check(foes.next() == "gull", "then the Queen")
	foes.wins = {"mors": 1, "frost": 1, "gull": 1}
	check(foes.next() == "mors", "and again from the start")
	# nobody comes before the hero is ready
	var game := _game()
	game.villains.awake = false
	for k in 3000:
		game.villains.step(DT)
	check(game.villains.now == null, "nobody comes while the hero is chosen")
	game.villains.awake = true
	for k in int(HeroVillains.FIRST / DT) + 3:
		game.villains.step(DT)
	check(game.villains.now != null and game.villains.now.at.distance_to(game.body.at) < 130.0, "the first comes by itself, not far away")


## They walk about the streets only and never end.
func _test_pranks() -> void:
	for id in HeroVillains.ORDER:
		var game := _game()
		var foes := game.villains
		var seen: Dictionary[String, int] = {}
		var hits := [0, 0]
		foes.began.connect(func(what: String) -> void: seen[what] = seen.get(what, 0) + 1)
		foes.landed.connect(func(_mark: HeroVillains.Mark, on_hero: bool) -> void: hits[int(on_hero)] += 1)
		foes.call_in(id)
		var inside := 0
		for k in 30 * 100:
			game.step(DT)
			if k == 30 * 50 and id != "gull":  # the last pranks, when its best parts are gone
				for part in foes.now.parts.slice(0, 2):
					part.health = 0.1
					part.safe = 0.0
					foes.hit(part, "dash")
			var at := foes.now.at
			if not foes.now.flies() and game.city.ground(at.x, at.z, 40.0) > 1.0:
				inside += 1
			if absf(at.x) > HeroCity.SHORE or absf(at.z) > HeroCity.SHORE or not game.body.at.is_finite():
				inside += 1000
		check(inside == 0, "%s stays in the streets: %d" % [id, inside])
		var want: Array = {"mors": ["punch", "stomp"], "frost": ["balls", "men", "charge", "steam"], "gull": ["fish"]}[id]
		check(want.all(func(one: String) -> bool: return seen.has(one)), "%s plays all its pranks: %s" % [id, seen])
		check(hits[1] > 0, "%s hits who stands still: %s" % [id, hits])
		check(foes.marks.size() < 9, "no marks are left over")
	# who runs away from the mark is not hit
	var game := _game()
	var foes := game.villains
	foes.call_in("mors", Vector3(56, 0, 56))
	var got := [0]
	foes.landed.connect(func(mark: HeroVillains.Mark, on_hero: bool) -> void: got[0] += int(on_hero and mark.kind == "punch"))
	for k in 30 * 30:
		for mark in foes.marks:
			if mark.kind == "punch" and mark.time > 0.3:
				game.body.at = mark.at + Vector3(0, 0.2, 12)
		game.step(DT)
	check(got[0] == 0, "who runs away from the red mark is not hit: %d" % got[0])
	# the great mech does not feel it
	game.body.board("mech")
	var before := game.body.at
	game.body.knocked(before + Vector3(1, 0, 0))
	check(game.body.state != "air" or game.body.speed.length() < 1.0 or game.body.at == before, "the mech stands like a rock")


func _test_parts() -> void:
	var game := _game()
	var foes := game.villains
	foes.call_in("mors", Vector3(56, 0, 56))
	check(foes.targets().is_empty(), "nobody hits it while it comes")
	for k in 150:
		foes.step(DT)
	check(foes.targets().size() == 3, "three parts can be hit, the dome not yet")
	var clang := [0]
	foes.clanged.connect(func(_part: HeroVillains.Part) -> void: clang[0] += 1)
	var dome := foes.now.part("dome")
	foes.hit(dome, "dash")
	check(clang[0] == 1 and dome.health == dome.full, "the dome only rings")
	var glove := foes.now.part("glove_l")
	foes.hit(glove, "dash")
	var left := glove.health
	foes.hit(glove, "dash")
	check(left < glove.full and glove.health == left, "one blow counts once")
	var ends := [0, 0]
	foes.beaten.connect(func(_who: HeroVillains.Villain) -> void: ends[0] += 1)
	foes.left.connect(func(_who: HeroVillains.Villain) -> void: ends[1] += 1)
	for part in foes.now.parts:
		for k in 60:
			part.safe = 0.0
			foes.hit(part, "dash")
		check(part.gone, "%s falls off" % part.id)
	check(ends[0] == 1 and foes.now.state == "beaten" and foes.targets().is_empty(), "it is beaten once")
	for k in int(HeroVillains.LAST / DT) + 3:
		foes.step(DT)
	check(ends[1] == 1 and foes.now == null and foes.wins == {"mors": 1}, "and gone: %s" % foes.wins)
	check(foes.wait > 30.0, "the next one takes its time")
	foes.call_in("mors")
	check(foes.now.parts[0].full > glove.full, "next time it is a little stronger")


func _test_save() -> void:
	var known: Dictionary = (root.get_node("Save") as Node).call("_known_hero", {"foes": {"mors": 2.0, "nobody": 5, "gull": "x"}})
	check(known.foes == {"mors": 2, "gull": 0} or known.foes == {"mors": 2}, "the wins are read well: %s" % known.foes)
	check((root.get_node("Save") as Node).call("_known_hero", null).foes == {}, "an old save has none")


## The hero looks at the foe and uses the power as soon as it can.
func _fight(who: String, id: String) -> void:
	var game := _game(Vector3(56, 0.2, 90), 5)
	var robot := who in HeroBook.ROBOTS
	if robot:
		game.gems.assign(HeroBook.CRYSTALS.keys())
		game.body.board(who)
		game.body.at = Vector3(56, 0.2, 100)
	else:
		game.body.change(who)
	var foes := game.villains
	foes.call_in(id, Vector3(56, 0, 56))
	var time := 0.0
	var over := [false]
	foes.beaten.connect(func(_v: HeroVillains.Villain) -> void: over[0] = true)
	while time < 240.0 and not over[0]:
		time += DT
		var aims := foes.targets()
		var to: Vector3 = aims[0][0] if not aims.is_empty() else foes.now.at + Vector3(0, 8, 0)
		for one: Array in aims:
			if (one[0] as Vector3).distance_to(game.body.heart()) < to.distance_to(game.body.heart()):
				to = one[0]
		var look := (to - game.body.heart()).normalized()
		game.body.view = atan2(look.x, look.z)
		game.body.rise = asin(clampf(look.y, -1.0, 1.0))
		game.gaze = look
		var flat := Vector2(to.x - game.body.at.x, to.z - game.body.at.z)
		game.body.wish = flat.normalized() if flat.length() > (16.0 if robot else 11.0) else Vector2.ZERO
		if game.body.state == "ground" and to.y > 12.0 and fmod(time, 1.2) < DT:
			game.body.tap()
		game.look_for(look)
		if _held:
			if not game.might.pressing:
				game.might.press(game, look)
			elif game.might.full and to.distance_to(game.body.at) < 55.0:
				game.might.release(game, look)
		elif fmod(time, 0.25) < DT:  # as quick as small fingers
			game.power(look)
		game.step(DT)
	print("  %s against %s: %.0f s" % [who, id, time])
	check(over[0], "%s beats %s" % [who, id])
	check(time > 8.0, "not at once")


# --- in the scene ---

func _test_scene() -> void:
	var save := root.get_node("Save")
	save.set("path", "user://test_foes.json")
	save.set("hero", {"found": [], "hero": "captain", "stars": {}, "helps": 500, "gems": HeroBook.CRYSTALS.keys(), "robot": "mech", "calls": {"mech": 1}})
	save.set("coins", 0)
	var scene := (load("res://scenes/hero.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	current_scene = scene
	await _frames(3)
	scene.call("start")
	await _frames(3)
	var game: HeroGame = scene.get("game")
	var foes := game.villains
	for id in HeroVillains.ORDER:
		game.body.at = Vector3(56, 0.2, 96)
		foes.call_in(id, Vector3(56, 0, 56))
		await _frames(3)
		check(scene.get("state") == "film", "%s comes with a film" % id)
		await _until(scene, 260)
		check(scene.get("state") == "play" and foes.now.state in ["walk", "aim"], "the film of %s ends and it walks" % id)
		await _frames(200)
		for part in foes.now.parts:
			part.health = 0.1
			part.safe = 0.0
			foes.hit(part, "dash")
			await _frames(4)
		check(scene.get("state") == "film", "%s is beaten with a film" % id)
		if id == "frost":  # a tap on the arrow
			await _frames(5)
			(scene.get("_film") as Node).call("skip")
		await _until(scene, 300)
		check(scene.get("state") == "play" and foes.now == null, "%s is gone" % id)
		await _frames(60)
	check(int(save.get("coins")) >= 3 * HeroBook.FOE_COINS, "coins for all three: %s" % save.get("coins"))
	check(save.get("hero").helps == 500 + 3 * HeroBook.FOE_HELPS and save.get("hero").foes == {"mors": 1, "frost": 1, "gull": 1}, "and hearts: %s" % save.get("hero"))
	# a second time without a film
	foes.call_in("mors")
	await _frames(3)
	check(scene.get("state") != "film", "the second time it just comes")
	scene.queue_free()
	await _frames(3)


func _until(scene: Node, most: int) -> void:
	for k in most:
		if scene.get("state") != "film":
			return
		await process_frame


func _frames(count: int) -> void:
	for k in count:
		await process_frame
