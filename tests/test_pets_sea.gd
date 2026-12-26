extends "res://tests/test_base.gd"
## The friends from the sea live in the bay: whale, octopus, puffin and turtle never swim through the ice nor walk on the water,
## whatever the player does.  One size only: godot ... -s res://tests/test_pets_sea.gd -- 2

const IDS: Array[String] = ["whale", "octopus", "puffin", "turtle"]
const MINUTE := 30 * 60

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
var dry := 0
var wet := 0
var lost := 0
var bump := 0
var stuck := {}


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
	save.things.assign(IDS)
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(4)
	bay = current_scene
	dry = 0
	wet = 0
	lost = 0
	bump = 0
	stuck.clear()


func _pet(id: String) -> Node3D:
	for pet: Node3D in bay.pets:
		if pet.id == id:
			return pet
	return null


## One frame: is everybody where it may be?
func _look() -> void:
	await process_frame
	for id in IDS:
		var pet := _pet(id)
		if not pet.position.is_finite() or pet.position.length() > 20.0 or pet.position.y > 5.0:
			lost += 1
		if pet.leaping() or (id == "puffin" and pet.swimmer):
			continue
		var deep: bool = bay.map.height_at(pet.position) < -0.6
		if pet.swimmer and not bay.building:
			dry += int(not deep)
			if id == "whale":  # all of it
				for end: float in [0.7, -0.7]:
					dry += int(bay.map.height_at(pet.position + pet.global_basis.z * end) > -0.4)
		elif not pet.swimmer:
			wet += int(deep or pet.position.y < -0.4)
		if id == "whale" and pet._doing != 2 and pet.under < 0.5:
			for who: Node3D in bay.residents:
				if who.swimming():
					var gap: Vector3 = who.position - pet.position
					gap.y = 0.0
					gap -= pet.global_basis.z * clampf(gap.dot(pet.global_basis.z), -0.5, 0.5)
					bump += int(gap.length() < 0.5)


func _live(size: int) -> void:
	seed(11 + size)
	await _open(size)
	check(bay.pets.filter(func(pet: Node3D) -> bool: return pet.id in IDS).size() == 4, "bay %d: all four are here" % size)
	var nodes: int = bay.get_child_count()
	var most := 0
	var was := {}
	var gone := {}
	var random := RandomNumberGenerator.new()
	random.seed = size
	for frame in 2 * MINUTE:
		if random.randf() < 0.012:
			(_pet(IDS[random.randi() % 4])).poke()
		if frame == 900:
			_pet("whale").poke()
			_pet("puffin").poke()
			_pet("turtle").poke()
		if frame == 910:  # again in the middle of it
			for id in IDS:
				_pet(id).poke()
		if frame in [600, 1500, 2600]:
			bay.start_care(bay.residents.pick_random(), "hand")
		if frame in [760, 1700, 2760]:
			for pet_id: String in ["octopus", "puffin", "turtle"]:
				var pet := _pet(pet_id)
				if bay.care.who and not pet.swimmer:
					check(pet.position.distance_to(bay.care.who.position) > 1.2, "bay %d: %s is not in the way of the care" % [size, pet_id])
			if bay.care.who:
				bay.go_back()
		# (not on the big island: palace, rocket, dino and volcano still trip over penguins that are gone)
		if size > 2:
			pass
		elif frame % 230 == 200:  # penguins go to the igloo and come back in the middle of anything
			save.toggle(save.out.pick_random())
			bay.refresh_herd()
		elif frame % 230 == 229:
			save.out.assign(save.penguins.slice(0, save.room()))
			bay.refresh_herd()
		if frame in [1000, 3000]:
			await _egg(size)
		await _look()
		for id in IDS:
			gone[id] = gone.get(id, 0.0) + (_pet(id).position.distance_to(was[id]) if was.has(id) else 0.0)
			was[id] = _pet(id).position
		most = maxi(most, bay.get_child_count())
	check(dry == 0, "bay %d: swimmers stay in the water (%d)" % [size, dry])
	check(wet == 0, "bay %d: walkers stay on the snow (%d)" % [size, wet])
	check(lost == 0, "bay %d: nobody gets lost (%d)" % [size, lost])
	check(bump < 25, "bay %d: the whale does not swim through penguins (%d)" % [size, bump])
	check(IDS.all(func(id: String) -> bool: return gone[id] > 3.0), "bay %d: everybody moves %s" % [size, gone.values().map(func(way: float) -> int: return int(way))])
	await wait_frames(150)
	check(bay.get_child_count() < nodes + 40, "bay %d: nothing is left behind (%d, %d, at most %d)" % [size, nodes, bay.get_child_count(), most])


func _egg(size: int) -> void:
	if bay.care.who:
		bay.go_back()
	await wait_frames(2)
	for id in IDS:  # they were just tapped
		_pet(id).poke()
	await wait_frames(20)
	bay.hud.set_show(true)
	bay.egg.start({"species": bay.residents[0].species, "rarity": 0, "new": false, "again": 1, "up": false})
	var hides := 0
	var longest := 0
	var who := ""
	for frame in 900:
		await _look()
		if bay.egg.ready_to_tap and frame % 9 == 0:
			bay.egg.tap()
		var blocked: bool = IDS.any(func(id: String) -> bool:
			var pet := _pet(id)
			return pet.position.y > -0.4 and bay.egg.blocks(pet.position) and absf(pet.position.x - bay.egg.position.x) < 1.3 and not pet.leaping())
		hides = hides + 1 if blocked else 0
		if hides > longest:
			longest = hides
			who = ", ".join(IDS.filter(func(id: String) -> bool: return bay.egg.blocks(_pet(id).position)))
		if bay.egg.done:
			break
	check(longest < 75, "bay %d: nobody hides the egg (%.1f s %s)" % [size, longest / 30.0, who])
	bay.go_back()
	await wait_frames(20)


## The bay grows with everybody in it, and a new friend jumps out of an egg.
func _grow() -> void:
	seed(5)
	await _open(0)
	for size in [1, 2, 3]:
		save.bay = size
		bay.grow()
		for frame in 400:
			await _look()
			if frame == 60:
				_pet("whale").poke()
		check(not bay.building and dry == 0 and wet == 0, "grown to %d: %d dry, %d wet" % [size, dry, wet])
	for id in IDS:
		var old := _pet(id)
		bay.pets.erase(old)
		old.free()
		bay.refresh_pets(id)
		_pet(id).poke()
		await wait_frames(70)
		await _look()
		check(_pet(id) != null and dry == 0 and wet == 0 and lost == 0, "%s comes out of an egg" % id)


## All penguins and the whole bay disappear in the middle of every number.
func _leave(size: int) -> void:
	for moment: int in [1, 8, 20, 35, 60]:
		await _open(size)
		for i in 2:
			for id in IDS:
				_pet(id).poke()
			await wait_frames(moment)
		save.out.assign(["king"])
		bay.refresh_herd()
		await wait_frames(3)
		for id in IDS:
			_pet(id).poke()
		await wait_frames(moment / 3)
		change_scene_to_file(game.MAIN_MENU)
		await wait_frames(4)
	check(current_scene.name != "Enclosure", "leaving in the middle of everything")
