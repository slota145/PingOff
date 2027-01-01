extends "res://tests/test_base.gd"
## The decorations of the bay: a free place for each in a bay of every size, with all toys, open ways, a free view of the egg and the care,
## something nice after every tap, and nobody stays caught in them.

const MODELS := "res://assets/models/decor/%s.glb"

const FIRST: Array[String] = ["snowman", "flags", "sign", "mailbox", "lights", "lantern", "campfire", "statue", "snowflake", "arch"]

var ids: Array[String] = []


func run() -> void:
	var pick := OS.get_environment("DECOR_SEED")  # for trying other days
	seed(int(pick) if pick != "" else 7)
	root.size = Vector2i(1280, 720)
	ids = FIRST.duplicate()
	for id in ids:
		check(ResourceLoader.exists(MODELS % id), "a model: %s" % id)
	for bay: int in [0, 1, 2, 20]:
		await _look(bay)
	await _treasures()
	await _play(0)
	await _play(2)
	await _arrive()
	await _grow()


func _open(bay: int, things: Array[String], digging := false) -> Node:
	save.bay = bay
	save.toys.clear()
	for toy: String in load("res://scripts/core/catalog.gd").TOYS:
		if load("res://scripts/core/catalog.gd").TOYS[toy].bay <= bay:
			save.toys.append(toy)
	save.things.assign(things)
	save.away_things.clear()
	save.penguins.assign(["kaniek", "king", "emperor", "lava", "ola", "rainbow", "husky", "blue"])
	save.out.assign(["kaniek", "king", "emperor", "lava", "ola", "rainbow", "husky", "blue"])
	if not digging:
		save.new_day()
		save.daily["treasure"] = true
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(4)
	return current_scene


## Circles that belong to a decoration: x, z, radius. On a floe: the floe.
func _circles(piece: Node3D) -> Array[Vector3]:
	if piece.spot.w > 0.0:
		return [Vector3(piece.spot.x, piece.spot.y, 0.95)] as Array[Vector3]
	return piece.blocks()


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _look(bay: int) -> void:
	var place := await _open(bay, [])
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	var before: Node = place
	var bare := [0, 0]
	for i in 2:
		bare[i] = before.map._land[i].size()
	var doors_before: Array = place.island.reachable(place.map.banks[0][0])
	doors_before.sort()
	var gates: Array[Vector3] = []
	for to: String in catalog.PLAN.bay:
		var gate: Array = catalog.PLAN.bay[to]
		gates.append(place.map.free_near(Vector3(gate[1], 0, gate[2])))
	place = await _open(bay, ids)
	var map: RefCounted = place.map
	var name_ := "bay %d: " % bay
	place.egg.position = Vector3(place.egg.SPOT.x, 0, place.egg.SPOT.z)
	check(place.decor.pieces.size() == ids.size(), name_ + "all %d are here" % ids.size())
	# no land cut off: only what lies under the decorations is gone, and a corner nobody needs
	for i in 2:
		var under := 0
		var open: RefCounted = load("res://scripts/world/bay_map.gd").new(bay)
		for toy: String in save.toys:
			open.block(catalog.TOYS[toy].at, catalog.TOYS[toy].radius)
		for cell: Vector2i in open._land[i]:
			var at: Vector3 = open._to_world(cell)
			if place.decor.pieces.values().any(func(piece: Node3D) -> bool: return piece.blocks().any(func(b: Vector3) -> bool:
					return Vector2(at.x - b.x, at.z - b.y).length() < b.z + 0.25)):
				under += 1
		if OS.has_environment("DECOR_CELLS") and map._land[i].size() < bare[i] - under - 16:
			for cell: Vector2i in open._land[i]:
				var at: Vector3 = open._to_world(cell)
				if not cell in map._land[i] and not place.decor.pieces.values().any(func(piece: Node3D) -> bool: return piece.blocks().any(func(b: Vector3) -> bool:
						return Vector2(at.x - b.x, at.z - b.y).length() < b.z + 0.25)):
					printraw("(%.1f %.1f) " % [at.x, at.z])
			print(ids.map(func(id: String) -> String: return "%s %s" % [id, place.decor._slots[id]]))
		check(map._land[i].size() >= bare[i] - under - 16, name_ + "land %d in one piece (%d of %d, %d under decorations)" % [i, map._land[i].size(), bare[i], under])
		check(map.is_free(map.banks[i][0]) and map.way(map.random_place(i), map.banks[i][0]).size() > 0, name_ + "the way to the bank %d" % i)
	check(map.way(map.banks[1][0], map.climb[0]).size() > 1 and _flat(map.free_near(map.climb[0]), map.climb[0]) < 0.35, name_ + "the way to the slide")
	if bay >= 2:
		for i in gates.size():
			check(_flat(map.free_near(gates[i]), gates[i]) < 0.05, name_ + "gate %d is free" % i)
		var doors: Array = place.island.reachable(map.banks[0][0])
		doors.sort()
		check(doors == doors_before, name_ + "everything on the island can be reached")
	# nothing in anything
	var trouble := ""
	for a in ids:
		var piece: Node3D = place.decor.pieces[a]
		for c in _circles(piece):
			var at := Vector3(c.x, 0, c.y)
			for toy: String in catalog.TOYS:
				if catalog.TOYS[toy].bay <= bay and _flat(at, catalog.TOYS[toy].at) < c.z + float(catalog.TOYS[toy].radius) - 0.12:
					trouble += " %s in %s" % [a, toy]
			for b in ids:
				if a < b:
					for d in _circles(place.decor.pieces[b]):
						if _flat(at, Vector3(d.x, 0, d.y)) < c.z + d.z + 0.1:
							trouble += " %s in %s" % [a, b]
			if piece.spot.w > 0.0:
				for land in 2:
					for cell: Vector2i in map._land[land]:
						if _flat(at, map._to_world(cell)) < c.z:
							trouble += " %s on land" % a
							break
				for id: String in place.island.places:
					var other: Node3D = place.island.places[id]
					if other.map.height_at(at) > -0.7 and absf(at.x - other.position.x) < 11.0 and absf(at.z - other.position.z) < 11.0 and other.map.height_at(at) > other.map.water + 0.05:
						trouble += " %s on %s" % [a, id]
			elif map.height_at(at) < -0.25:
				trouble += " %s in the water" % a
			if place.egg.blocks(at) and not (piece.spot.w > 0.0 and absf(at.x + 2.3) > 5.5):
				trouble += " %s before the egg" % a
			if _flat(at, place.CARE_SPOT) < 1.6 + c.z:
				trouble += " %s at the care spot" % a
			for bank: PackedVector3Array in map.banks:
				if _flat(at, bank[0]) < 0.5 + c.z:
					trouble += " %s on the bank" % a
			for line: PackedVector3Array in [map.slide, map.climb]:
				for p in line:
					if _flat(at, p) < 0.45 + c.z and p.y < 1.0:
						trouble += " %s %s on the slide" % [a, at]
	check(trouble == "", name_ + "everything has its own place%s" % trouble.left(300))
	# every one is found by a finger in its middle
	var missed := ""
	for id in ids:
		var piece: Node3D = place.decor.pieces[id]
		place.look_at_place(piece.position.x)
		await wait_frames(50)
		var at: Vector2 = place.camera.unproject_position(piece.home + Vector3(0, piece.tall / 2.0, 0))
		if place.decor.at_point(place.camera, at) != id or not root.get_visible_rect().has_point(at) or place.toys.at_point(place.camera, at) != "":
			missed += " %s %s of %s" % [id, at, root.get_visible_rect().size]
	check(missed == "", name_ + "a finger finds each%s" % missed)
	for i in 60:  # one that walks may brush against something
		missed = ""
		for who in place.residents:
			if not who.away and place.decor._in_the_way(who.position):
				missed += " %s %s '%s' %s" % [who.species, who.position, who.toy, who.steps.slice(0, 2)]
		if missed == "":
			break
		await process_frame
	check(missed == "", name_ + "nobody stands in a decoration%s" % missed)


## Every day the treasure has a good place, also when a new decoration wants to stand there.
func _treasures() -> void:
	for bay: int in [0, 1, 2]:
		var bad := 0
		var place := await _open(bay, ids, true)
		for day in 14:
			save.daily = {"day": "2031-01-%02d" % (day + 1), "treasure": false, "tasks": []}
			var treasure: Node3D = load("res://scripts/world/treasure.gd").new()
			treasure.enclosure = place
			var at: Vector3 = treasure._place()
			if place.decor._in_the_way(at) or not place.map.is_free(at):
				bad += 1
			for id in ids:
				for b: Vector3 in place.decor.pieces[id].blocks():
					if Vector2(at.x - b.x, at.z - b.y).length() < b.z + 0.6:
						bad += 1
			treasure.free()
		check(bad == 0, "bay %d: the treasure finds a free place every day (%d bad)" % [bay, bad])
	var ok := true
	for spot: Vector3 in [Vector3(-4.7, 0, 0.0), Vector3(-0.8, 0, -2.2), Vector3(-7.0, 0, -0.4)]:
		save.daily = {"day": "2031-02-01", "treasure": false, "tasks": []}
		var place := await _open(0, [] as Array[String], true)
		save.daily["treasure"] = false
		if not place.treasure.is_here():
			place.treasure.settle()
		place.treasure.position = place.map.free_near(spot)
		save.things.assign(ids)
		place.decor.arrive("arch")
		await wait_frames(3)
		for id in ids:
			for b: Vector3 in place.decor.pieces[id].blocks():
				ok = ok and Vector2(place.treasure.position.x - b.x, place.treasure.position.z - b.y).length() > b.z + 0.6
	check(ok, "the treasure makes room for a new decoration")


func _lost(place: Node) -> String:
	for who in place.residents:
		var ok: bool = absf(who.position.x) < 18.0 and absf(who.position.z) < 8.0 and who.position.y > -0.9 and who.position.y < 9.0 and is_finite(who.position.x)
		if not ok:
			return "%s %s" % [who.species, who.position]
	return ""


func _play(bay: int) -> void:
	var place := await _open(bay, ids)
	var name_ := "bay %d: " % bay
	var lost := ""
	for id in ids:
		for who in place.residents:
			who.stop()
			who.position = place.map.random_place(place.map.land_at(place.decor.pieces[id].home))
		for i in 3:
			place.residents[i].position = place.map.free_near(place.decor.pieces[id].home + Vector3(2.0 - i * 2.0, 0, 1.2))
		var coins: int = save.coins
		place.decor.play(id)
		await wait_frames(9)
		var busy: int = place.residents.filter(func(who: Node3D) -> bool: return who.toy == id).size()
		check(id in ["mailbox"] or busy > 0, name_ + "%s: %d penguins come" % [id, busy])
		var moved := 0
		for i in 30 * 14:
			await process_frame
			if lost == "":
				lost = _lost(place)
			moved += 1
		var still: int = place.residents.filter(func(who: Node3D) -> bool: return who.toy == id or who.held).size()
		check(still <= 3, name_ + "%s: they are free again (%d)" % [id, still])  # one may have come again on its own
		if id == "mailbox":
			check(save.coins - coins in ([5] if bay == 0 else [0, 5]), name_ + "five coins in the letter (%d)" % (save.coins - coins))
			place.decor.play(id)
			await wait_frames(60)
			check(save.coins - coins <= 5, name_ + "but only once (%d)" % (save.coins - coins))  # on a big island the penguin may come late
	# like a child: everything, all the time, in the middle of everything else
	for i in 260:
		var id: String = ids[i % ids.size()] if i % 3 else ids.pick_random()
		place.decor.play(id)
		await wait_frames(randi_range(1, 9))
		if i % 4 == 0:
			var other: Node3D = place.residents.pick_random()
			if other.on_ground() and place.map.is_free(other.position):  # called away: the game does it only on the snow
				other.stop()
		if i % 23 == 5:
			place.chase()
		if i % 23 == 11:
			place.push_into_water()
		if i % 37 == 7:
			place.toys.play(save.toys.pick_random())
		if i % 60 == 9:
			var who: Node3D = place.residents.pick_random()
			place.start_care(who, "hand")
			await wait_frames(20)
			place.go_back()
		if i % 9 == 4:  # sent to the igloo in the middle of the fun, and invited again
			var gone: String = save.out.pick_random()
			save.out.erase(gone)
			place.refresh_herd()
			await wait_frames(randi_range(0, 3))
			save.out.append(gone)
			place.refresh_herd()
		if lost == "":
			lost = _lost(place)
	await wait_frames(30 * 30)
	check(lost == "" and _lost(place) == "", name_ + "nobody got lost %s" % lost)
	var caught: Array = []
	for i in 60:  # one that has just landed there steps out again at once
		caught = place.residents.filter(func(who: Node3D) -> bool: return who.held or (not who.away and place.decor._in_the_way(who.position)))
		if caught.is_empty():
			break
		await process_frame
	check(caught.is_empty(), name_ + "nobody is held or stuck in a decoration %s" % [caught.map(func(who: Node3D) -> String:
		return "%s %s held %s toy '%s' %s" % [who.species, who.position, who.held, who.toy, who.steps.slice(0, 2)])])
	var stuck := 0
	for who in place.residents:
		if not who.away and place.toys.users("spring").is_empty() and _flat(place.map.free_near(who.position), who.position) > 1.0:
			stuck += 1
			lost += " %s %s %s" % [who.species, who.position, who.steps.slice(0, 1)]
	check(stuck == 0, name_ + "all of them stand where they can walk%s" % lost)
	lost = ""
	# an egg in the middle of the fun
	for id in ids:
		place.decor.play(id)
	save.coins = 1000
	place.open_egg()
	# those in a toy or in the water come as soon as they are out, with a leap: a moment later all have settled
	var there := 0
	var missing := ""
	for i in 450:  # the slowest toy, begun just before the egg, takes its time
		await process_frame
		var late: Array = place.residents.filter(func(who: Node3D) -> bool: return not who.away and not who in place.egg._crowd and who != place.egg.star())
		there = place.residents.size() - late.size()
		missing = "".join(late.map(func(who: Node3D) -> String: return "  %s %s held %s toy '%s' %s" % [who.species, who.position, who.held, who.toy, who.steps.slice(0, 2)]))
		lost = ""
		for who: Node3D in place.egg._crowd:
			if place.egg.blocks(who.position):
				lost += " %s %s" % [who.species, who.position]
		if i > 50 and late.is_empty() and lost == "":
			break
	check(place.egg.active and there == place.residents.size(), name_ + "all come to the egg (%d of %d)%s" % [there, place.residents.size(), missing])
	check(lost == "", name_ + "and do not hide it%s" % lost)
	while not place.egg.done:
		await process_frame
		if place.egg.ready_to_tap:
			place.egg.tap()
	place.go_back()
	await wait_frames(30)
	for wait: int in [0, 1, 3, 12, 20, 34, 55]:  # away in the middle of everything
		place = await _open(bay, ids)
		for id in ids:
			place.decor.play(id)
		await wait_frames(wait)
		save.out.assign(["kaniek"])
		place.refresh_herd()
		if wait % 2 == 1:
			await wait_frames(4)
		change_scene_to_file(game.SLIDE)
		await wait_frames(12)
	check(current_scene.scene_file_path == game.SLIDE, name_ + "to the slide in the middle of the fun")


func _arrive() -> void:
	for bay: int in [0, 1, 20]:
		var place := await _open(bay, [] as Array[String])
		for id in ids:
			save.things.append(id)
			var where: Vector3 = place.decor.place_of(id)
			for who in place.residents.slice(0, 3):
				who.stop()
				who.position = place.map.free_near(where)
			place.decor.arrive(id)
			await wait_frames(75)
			var piece: Node3D = place.decor.pieces[id]
			check(piece.falling() == false and absf(piece.model.position.y) < 0.12 and piece.model.scale.is_equal_approx(Vector3.ONE) or bay > 0, "bay %d: %s has landed" % [bay, id])
			# a leap planned before may end here: it steps out again at once
			var stuck: Array = []
			for i in 600:
				stuck = place.residents.filter(func(who: Node3D) -> bool: return not who.away and place.decor._in_the_way(who.position))
				if stuck.is_empty():
					break
				await process_frame
			check(_flat(piece.position, where) < 0.01 and stuck.is_empty(), "bay %d: %s: nobody stays under it %s" % [bay, id,
				stuck.map(func(who: Node3D) -> String: return "%s %s %s" % [who.species, who.position, who.steps.slice(0, 1)])])


func _grow() -> void:
	var place := await _open(0, ids)
	for bay: int in [1, 2]:
		save.bay = bay
		place.grow()
		for i in 9:
			place.decor.play(ids.pick_random())
			await wait_frames(30)
		await wait_frames(60)
		var ok := true
		for id in ids:
			ok = ok and place.decor.pieces[id].spot == place.decor.spot_of(id)
			for b: Vector3 in place.decor.pieces[id].blocks():
				ok = ok and not place.map.is_free(Vector3(b.x, 0, b.y))
		check(ok and not place.building, "after growing to %d everything stands in its new place" % bay)
	# the treasure dug up brings a new map: the decorations are marked on it again
	place.map = load("res://scripts/world/bay_map.gd").new(2)
	place.toys.refresh()
	await wait_frames(2)
	var solid: Array = place.decor.pieces.values().filter(func(piece: Node3D) -> bool: return not piece.blocks().is_empty())
	check(solid.all(func(piece: Node3D) -> bool: return piece.blocks().all(func(b: Vector3) -> bool: return not place.map.is_free(Vector3(b.x, 0, b.y)))), "a new map knows the decorations")
