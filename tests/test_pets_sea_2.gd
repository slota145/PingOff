extends "res://tests/test_base.gd"
## All ten friends from the sea live in the bay together: six new ones and the four of test_pets_sea.gd. Swimmers stay in the water and do not
## cross each other, big ones take turns, whatever the player does.  One size only: godot ... -s res://tests/test_pets_sea_2.gd -- 2

const NEW: Array[String] = ["starfish", "walrus", "dolphin", "jellyfish", "narwhal", "seamonster"]
const BIG: Array[String] = ["dolphin", "narwhal", "seamonster"]
const IDS: Array[String] = ["whale", "octopus", "puffin", "turtle", "starfish", "walrus", "dolphin", "jellyfish", "narwhal", "seamonster"]
const MINUTE := 30 * 60
## Those that are out: in the smallest bay only eight fit.
var ids: Array[String] = []

## Counts the errors of scripts: in the game on the phone each of them would close it.
class Errors extends Logger:
	var count := 0

	func _log_error(_function: String, _file: String, _line: int, _code: String, _why: String, _notify: bool, type: int, traces: Array[ScriptBacktrace]) -> void:
		var ours := false
		for trace in traces:
			for i in trace.get_frame_count():
				ours = ours or trace.get_frame_file(i).contains("/pet")
		count += int(ours and type == Logger.ERROR_TYPE_SCRIPT)


var errors := Errors.new()
var bay: Node
var dry := {}
var wet := {}
var lost := 0
## Frames in which two swimmers were in each other, both to be seen.
var crossed := {}
var hidden := {}
var frames := 0
var most_near := 0


func run() -> void:
	OS.add_logger(errors)
	var sizes := [0, 2, 20]
	if not OS.get_cmdline_user_args().is_empty():
		sizes = [int(OS.get_cmdline_user_args()[0])]
	for size: int in sizes:
		await _live(size)
	if 0 in sizes:
		await _grow()
	await _leave(sizes[0])
	check(errors.count == 0, "no errors of scripts (%d)" % errors.count)
	OS.remove_logger(errors)


func _open(size: int) -> void:
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	save.penguins.assign(catalog.RARITY.keys())
	save.bay = size
	save.out.assign(catalog.RARITY.keys().slice(0, save.room()))
	save.toys.assign(catalog.TOYS.keys().filter(func(toy: String) -> bool: return catalog.TOYS[toy].bay <= size))
	ids.assign(IDS if size > 0 else IDS.slice(2))
	save.away_things.clear()
	save.things.assign(ids)
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(4)
	bay = current_scene
	dry.clear()
	wet.clear()
	crossed.clear()
	hidden.clear()
	lost = 0
	frames = 0
	most_near = 0


func _pet(id: String) -> Node3D:
	for pet: Node3D in bay.pets:
		if pet.id == id:
			return pet
	return null


func _add(to: Dictionary, what: String, more: bool) -> void:
	if more:
		to[what] = to.get(what, 0) + 1


## Is there ice right here?
func _on_ice(at: Vector3) -> bool:
	var place: Node3D = bay.island.at(at)
	var map: RefCounted = place.map if place else bay.map
	var known := Rect2(map._origin, Vector2(map._heights[0].size() - 1, map._heights.size() - 1) * map._cell).grow(0.3)
	return known.has_point(Vector2(at.x, at.z)) and map.height_at(at) > -0.6


## One frame: is everybody where it may be?
func _look() -> void:
	await process_frame
	frames += 1
	var swimmers: Array[Node3D] = []
	var near := 0
	for id in ids:
		var pet := _pet(id)
		lost += int(not pet.position.is_finite() or pet.position.length() > 20.0 or pet.position.y > 5.0)
		if id == "whale" or (id in BIG and not pet.outer):
			near += 1
		if pet.leaping() or id in ["puffin", "starfish"] and pet.swimmer:
			continue
		if pet.swimmer:
			if not bay.building:
				_add(dry, id, _on_ice(pet.position))
			_add(hidden, id, pet.under > 0.6)
			if pet.under < 0.3 and pet.position.y < -0.3:
				swimmers.append(pet)
		else:
			_add(wet, id, bay.map.height_at(pet.position) < -0.6 or pet.position.y < -0.4)
	most_near = maxi(most_near, near)
	for i in swimmers.size():
		for k in i:
			var a := swimmers[i]
			var b := swimmers[k]
			_add(crossed, b.id + "+" + a.id, a.position.distance_to(b.position) < (a.radius + b.radius) * 0.62)


func _live(size: int) -> void:
	seed(21 + size)
	await _open(size)
	check(bay.pets.filter(func(pet: Node3D) -> bool: return pet.id in ids).size() == ids.size(), "bay %d: all are here" % size)
	var nodes: int = bay.get_child_count()
	var was := {}
	var gone := {}
	var turns := {}
	var sides := {}
	var random := RandomNumberGenerator.new()
	random.seed = size
	for frame in 3 * MINUTE:
		if random.randf() < 0.012:
			_pet(ids[random.randi() % ids.size()]).poke()
		if frame == 900:
			for id in NEW:
				_pet(id).poke()
		if frame in [912, 930]:  # again in the middle of it
			for id in NEW:
				_pet(id).poke()
		if frame in [600, 1500, 2600, 4000]:
			bay.start_care(bay.residents.pick_random(), "hand")
		if frame in [760, 1700, 2760, 4100]:
			for id: String in ["starfish", "walrus"]:
				var pet := _pet(id)
				if bay.care.who and not pet.swimmer:
					check(pet.position.distance_to(bay.care.who.position) > 1.2, "bay %d: %s is not in the way of the care" % [size, id])
			if bay.care.who:
				bay.go_back()
		if frame % 230 == 200:  # penguins go to the igloo and come back in the middle of anything
			save.toggle(save.out.pick_random())
			bay.refresh_herd()
		elif frame % 230 == 229:
			save.out.assign(save.penguins.slice(0, save.room()))
			bay.refresh_herd()
		if frame in [1000, 3000]:
			await _egg(size)
		await _look()
		for id in ids:
			gone[id] = gone.get(id, 0.0) + (_pet(id).position.distance_to(was[id]) if was.has(id) else 0.0)
			was[id] = _pet(id).position
		for id in BIG:
			if sides.has(id) and sides[id] != _pet(id).outer:
				turns[id] = turns.get(id, 0) + 1
			sides[id] = _pet(id).outer
	check(dry.is_empty(), "bay %d: swimmers stay in the water %s" % [size, dry])
	check(wet.is_empty(), "bay %d: walkers stay on the snow %s" % [size, wet])
	check(lost == 0, "bay %d: nobody gets lost (%d)" % [size, lost])
	check(crossed.values().all(func(count: int) -> bool: return count < 40), "bay %d: swimmers do not cross each other %s" % [size, crossed])
	check(hidden.values().all(func(count: int) -> bool: return count < frames * 0.25), "bay %d: nobody hides under the water for long %s of %d" % [size, hidden, frames])
	check(most_near <= 3, "bay %d: at most two big ones near, and one on its way (%d)" % [size, most_near])
	check(turns.size() == 3, "bay %d: the big ones take turns %s" % [size, turns])
	check(ids.all(func(id: String) -> bool: return gone[id] > 3.0), "bay %d: everybody moves %s" % [size, gone.values().map(func(way: float) -> int: return int(way))])
	await wait_frames(200)
	check(bay.get_child_count() < nodes + 40, "bay %d: nothing is left behind (%d, %d)" % [size, nodes, bay.get_child_count()])


func _egg(size: int) -> void:
	if bay.care.who:
		bay.go_back()
	await wait_frames(2)
	for id in ids:  # they were just tapped
		_pet(id).poke()
	await wait_frames(20)
	bay.hud.set_show(true)
	bay.egg.start({"species": bay.residents[0].species, "rarity": 0, "new": false, "again": 1, "up": false})
	var hides := {}
	var longest := 0
	var who := ""
	for frame in 900:
		await _look()
		if bay.egg.ready_to_tap and frame % 9 == 0:
			bay.egg.tap()
		for id in ids:
			var pet := _pet(id)
			var blocked: bool = pet.position.y > -0.4 and bay.egg.blocks(pet.position) and absf(pet.position.x - bay.egg.position.x) < 1.3 and not pet.leaping()
			hides[id] = hides.get(id, 0) + 1 if blocked else 0
			if hides[id] > longest:
				longest = hides[id]
				who = id
		if bay.egg.done:
			break
	check(longest < 75, "bay %d: nobody hides the egg (%.1f s %s)" % [size, longest / 30.0, who])
	bay.go_back()
	await wait_frames(20)


## The bay grows with everybody in it, and a new friend jumps out of an egg.
func _grow() -> void:
	seed(5)
	await _open(0)
	for size in [1, 2, 3, 4, 5]:
		save.bay = size
		bay.grow()
		for frame in 400:
			await _look()
			if frame == 60:
				for id in BIG:
					_pet(id).poke()
		check(not bay.building and dry.is_empty() and wet.is_empty(), "grown to %d: dry %s, wet %s" % [size, dry, wet])
	for id in NEW:
		var old := _pet(id)
		bay.pets.erase(old)
		old.free()
		bay.refresh_pets(id)
		_pet(id).poke()
		await wait_frames(70)
		check(not id in BIG or not _pet(id).outer, "%s is shown in the bay first" % id)
		for frame in 60:
			await _look()
		check(_pet(id) != null and dry.is_empty() and wet.is_empty() and lost == 0, "%s comes out of an egg" % id)


## All penguins and the whole bay disappear in the middle of every number.
func _leave(size: int) -> void:
	for moment: int in [1, 8, 20, 35, 60]:
		await _open(size)
		for i in 2:
			for id in ids:
				_pet(id).poke()
			if moment == 20:
				for id in BIG:
					_pet(id)._go_under()
			await wait_frames(moment)
		save.out.assign(["king"])
		bay.refresh_herd()
		await wait_frames(3)
		for id in ids:
			_pet(id).poke()
		await wait_frames(moment / 3)
		change_scene_to_file(game.MAIN_MENU)
		await wait_frames(4)
	check(current_scene.name != "Enclosure", "leaving in the middle of everything")
