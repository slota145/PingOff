extends "res://tests/test_decor.gd"
## The second pack of decorations goes through the same trials, any ten, fourteen or twenty at once.

## How many different choices are looked at in every bay.
const SETS := 5


func run() -> void:
	var pick := OS.get_environment("DECOR_SEED")
	seed(int(pick) if pick != "" else 7)
	root.size = Vector2i(1280, 720)
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	var all: Array[String] = catalog.things("decor")
	var fresh: Array[String] = all.slice(10)
	check(all.size() == 30 and fresh.size() == 20, "thirty decorations")
	for id in all:
		check(ResourceLoader.exists(MODELS % id) and ResourceLoader.exists("res://scripts/world/decor/%s.gd" % id), "a model and a script: %s" % id)
	var part := OS.get_environment("DECOR_PART")
	if part in ["", "look"]:
		for bay: int in [0, 1, 2, 20]:
			var many: int = catalog.THING_ROOM.decor[mini(bay, 2)]
			for i in (int(OS.get_environment("DECOR_SETS")) if OS.has_environment("DECOR_SETS") else SETS):
				var bag := all.duplicate() if i > 1 else fresh.duplicate()
				if i > 0:
					bag.shuffle()
				ids = bag.slice(0, many)
				await _look(bay)
			await _any(bay, all, many)
	if part in ["", "play"]:
		ids = fresh.slice(0, 10)
		await _play(0)
		ids = fresh.slice(10)
		await _play(1)
	if part in ["", "rest"]:
		ids = fresh.duplicate()
		await _play(2)
		await _arrive()
		ids = fresh.slice(5, 15)
		await _grow()
		await _shelf(0, fresh.slice(0, 10))
		await _shelf(2, fresh)


## Every choice of the player gets a place, whatever comes and goes, and those that stay do not move about.
func _any(bay: int, all: Array[String], many: int) -> void:
	ids = all.slice(0, many)
	var place := await _open(bay, ids)
	var moves := 0
	var bad := ""
	for i in 150:
		var here: Array[String] = save.out_things("decor")
		var spots := {}
		for id in here:
			spots[id] = place.decor.spot_of(id)
		if here.size() == many or (randf() < 0.5 and here.size() > 4):
			save.toggle_thing(here.pick_random())
		var next: String = all.pick_random()
		if not next in save.things:
			save.things.append(next)
			save.take_out(next)
		elif not next in save.out_things("decor"):
			save.toggle_thing(next)
		place.refresh_herd()
		here = save.out_things("decor")
		var taken := {}
		for id in here:
			if not place.decor.pieces.has(id):
				bad += " no %s" % id
				continue
			var spot: Vector4 = place.decor.pieces[id].spot
			if spot == Vector4.ZERO or taken.has(Vector2(spot.x, spot.y)):
				bad += " %s has no place" % id
			taken[Vector2(spot.x, spot.y)] = true
			if spots.has(id) and spots[id] != spot:
				moves += 1
		if here.size() != place.decor.pieces.size():
			bad += " %d of %d" % [place.decor.pieces.size(), here.size()]
	check(bad == "", "bay %d: every choice finds its places%s" % [bay, bad.left(200)])
	check(moves < 100, "bay %d: those that stay do not move (%d times in 150 changes)" % [bay, moves])


## Put away and taken out in the middle of the fun.
func _shelf(bay: int, which: Array[String]) -> void:
	ids = which.duplicate()
	var place := await _open(bay, ids)
	var bad := ""
	for i in 160:
		var id: String = ids.pick_random()
		place.decor.play(id)
		await wait_frames(randi_range(1, 14))
		var other: String = id if i % 2 else ids.pick_random()
		save.toggle_thing(other)
		place.refresh_herd()
		if not other in save.out_things("decor"):
			if place.decor.pieces.has(other) or place.toys.users(other).size() > 0:
				bad += " %s" % other
			await wait_frames(randi_range(0, 5))
			save.toggle_thing(other)
			place.refresh_herd()
		if _lost(place) != "":
			bad += " " + _lost(place)
	check(bad == "", "bay %d: put away in the middle of the fun%s" % [bay, bad.left(200)])
	for id in ids:
		if id in save.out_things("decor"):
			save.toggle_thing(id)
	place.refresh_herd()
	await wait_frames(150)
	check(place.decor.pieces.is_empty(), "bay %d: all put away" % bay)
	check(place.residents.all(func(who: Node3D) -> bool: return not who.toy in ids), "bay %d: nobody plays with what is not there" % bay)
	var free := 0
	for id in ids:
		save.toggle_thing(id)
	place.refresh_herd()
	await wait_frames(40)
	for id in ids:
		for b: Vector3 in place.decor.pieces[id].blocks():
			free += int(place.map.is_free(Vector3(b.x, 0, b.y)))
	check(place.decor.pieces.size() == ids.size() and free == 0, "bay %d: and all taken out again" % bay)
