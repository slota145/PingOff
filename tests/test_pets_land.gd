extends "res://tests/test_base.gd"
## The crab, the seal, the bear and the fox in a full bay: on the snow or swimming, never in the way of the egg and the care, nothing left behind.

const PETS: Array[String] = ["crab", "seal", "bear", "fox"]
const DOINGS := {"crab": ["dig", "click", "dance", "drum"], "seal": ["back", "clap", "ball", "rest", "jump in"],
	"bear": ["roll", "scratch", "sit", "wave", "somersault", "rest"], "fox": ["dive", "listen", "sit", "rest"]}

var _lost := 0
var _inside := 0
var _broken := 0
var _worst := {}


func run() -> void:
	seed(int(OS.get_environment("PET_SEED")) if OS.has_environment("PET_SEED") else 11)
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	save.penguins.assign(catalog.RARITY.keys())
	save.out.assign(catalog.RARITY.keys().slice(0, 8))
	save.things.assign(PETS)
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(5)
	var bay := current_scene
	check(bay.pets.size() == 4 and bay.pets.all(func(pet: Node3D) -> bool: return pet.has_method("nook") and pet.model.get_child_count() > 0), "four friends live in the bay")
	var start := _things(bay)
	await _live(bay, 40)
	check(_lost == 0, "a small bay: never off the land (%d)" % _lost)
	for step in 2:
		save.bay += 1
		bay.grow()
		await _live(bay, 9)
		check(not bay.building, "the bay grows (%d)" % save.bay)
	save.toys.assign(catalog.TOYS.keys())
	bay.toys.refresh()
	save.out.assign(catalog.RARITY.keys().slice(0, 14))
	bay.refresh_herd()
	await _live(bay, 120)
	check(_lost == 0, "two minutes in the crowd: never off the land (%d)" % _lost)
	check(_broken == 0, "no part goes astray (%d)" % _broken)
	var share := _inside / (4.0 * 30 * 178)
	check(share < 0.05, "seldom inside somebody (%.1f%%)" % (share * 100.0))
	for pet: Node3D in bay.pets:
		check(pet.get_meta("seen").size() >= 5, "%s does many things: %s" % [pet.id, ", ".join(pet.get_meta("seen").keys())])
	await _gone(bay)
	await _in_the_way(bay)
	await _swimming(bay)
	await _tapping(bay)
	for pet: Node3D in bay.pets:
		pet.begin("idle", 60.0)
	bay._next_prank = 99.0
	await wait_frames(150)
	var left: int = _things(bay) - start - (bay.residents.size() + bay._asleep.size() - 8)  # more penguins came, some of them sleep in the igloo
	for i in 5:  # a last puff of sparks goes out
		if left > 0:
			await wait_frames(40)
			left = _things(bay) - start - (bay.residents.size() + bay._asleep.size() - 8)
	check(left <= 0, "nothing left behind (%d)" % left)
	for round_ in 6:  # away and back in the middle of everything
		for pet: Node3D in current_scene.pets:
			var list: Array = DOINGS[pet.id]
			pet.begin(list[round_ % list.size()], 5.0)
			if round_ % 3 == 1:
				pet.poke()
			elif round_ % 3 == 2:
				pet.leap(current_scene.map.random_place(0))
		await wait_frames(4 + round_ * 11)
		change_scene_to_file([game.SLIDE, game.MAIN_MENU][round_ % 2])
		await wait_frames(6)
		change_scene_to_file(game.ENCLOSURE)
		await wait_frames(4)
	check(current_scene.pets.size() == 4, "leaving the bay at any moment")


## Children of the bay without the sounds: those end in real time.
func _things(bay: Node) -> int:
	return bay.get_children().filter(func(child: Node) -> bool: return not child is AudioStreamPlayer).size()


## Everybody lives; tapped now and then.
func _live(bay: Node, seconds: int) -> void:
	for frame in seconds * 30:
		await process_frame
		for pet: Node3D in bay.pets:
			if randf() < 0.0015:
				pet.poke()
			_watch(bay, pet)


func _watch(bay: Node, pet: Node3D) -> void:
	if not pet.has_meta("seen"):
		pet.set_meta("seen", {})
	(pet.get_meta("seen") as Dictionary)[pet.doing] = true
	if not pet.position.is_finite() or not pet.model.transform.is_finite():
		_broken += 1
	for limb: RefCounted in pet.limbs:
		if limb.shift.length() > 1.2 or not limb.node.transform.is_finite():
			_broken += 1
	if pet.leaping() or pet.doing == "swim" or bay.building:
		return
	var high: float = bay.map.height_at(pet.position)
	if not bay.map.is_free(pet.position) or absf(pet.position.y - high) > 0.12:
		_worst[pet] = _worst.get(pet, 0) + 1
		if _worst[pet] > 25:  # a moment is needed when the land changes under it
			if _lost < 5:
				print("  %s %s at %s, free %s, height %.2f" % [pet.id, pet.doing, pet.position, bay.map.is_free(pet.position), high])
			_lost += 1
	else:
		_worst[pet] = 0
	for who: Node3D in bay.residents:
		if who.on_ground() and Vector2(who.position.x - pet.position.x, who.position.z - pet.position.z).length() < 0.35:
			_inside += 1
			break


## Penguins disappear just when somebody follows them, looks at them or sits by them.
func _gone(bay: Node) -> void:
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	var all: Array = catalog.RARITY.keys()
	var alone := 0
	for round_ in 24:
		for pet: Node3D in bay.pets:
			if not pet.leaping() and pet.doing != "swim":
				pet.visit()
		await wait_frames(randi_range(3, 40))
		for pet: Node3D in bay.pets:
			alone += int(is_instance_valid(pet.friend))
		save.out.assign([all[round_ % 20]] if round_ % 2 == 0 else all.slice(round_ % 10, round_ % 10 + 12))
		bay.refresh_herd()
		await wait_frames(randi_range(2, 60))
	check(alone > 20, "friends may leave at any moment (%d)" % alone)
	save.out.assign(all.slice(0, 14))
	bay.refresh_herd()


## The egg and the care in the middle of everything they do.
func _in_the_way(bay: Node) -> void:
	var slow := 0
	for round_ in 6:
		var egg := round_ % 2 == 0
		var spot := Vector3(-2.3, 0, 1.0)
		for pet: Node3D in bay.pets:
			while pet.leaping() or pet.doing == "swim":
				await process_frame
			pet.position = bay.map.free_near(spot + Vector3(randf_range(-1.0, 1.0), 0, randf_range(-0.8, 1.2)))
			var list: Array = DOINGS[pet.id]
			pet.begin(list[round_ % list.size()], 6.0)
		await wait_frames(25 + round_ * 9)
		if egg:
			bay.hud.set_show(true)
			bay.egg.start({"species": "king", "rarity": 0, "new": false, "again": 2, "up": false})
		else:
			bay.start_care(bay.residents[round_], "hand")
		for frame in 1500:
			await process_frame
			if bay.egg.ready_to_tap:
				bay.egg.tap()
			if frame > 200 and (not egg or bay.egg.done):
				break
			if frame % 40 == 20:
				bay.pets[randi() % 4].poke()
			if frame > 60:
				for pet: Node3D in bay.pets:
					if pet.leaping():
						continue
					if bay.egg.blocks(pet.position) if egg else bay.care.who.position.distance_to(pet.position) < 1.75:
						slow += 1
		await wait_frames(45 if egg else 0)  # its last number
		bay.go_back()
		await wait_frames(40)
		check(not bay.egg.active and bay.care.who == null, "%s ends" % ("the egg" if egg else "the care"))
	check(slow < 10, "they make room (%d)" % slow)


func _swimming(bay: Node) -> void:
	var seal: Node3D = bay.pets.filter(func(pet: Node3D) -> bool: return pet.id == "seal")[0]
	while seal.leaping() or seal.doing == "swim":
		await process_frame
	seal._to_the_water()
	var swam := 0
	for frame in 2400:
		await process_frame
		if seal.doing == "swim":
			swam += 1
			if swam == 30:
				seal.poke()
			if swam == 60:
				bay.egg.start({"species": "blue", "rarity": 0, "new": false, "again": 2, "up": false})
				bay.hud.set_show(true)
		elif swam > 0 and not seal.leaping():
			break
	while bay.egg.active and not bay.egg.done:
		await process_frame
		if bay.egg.ready_to_tap:
			bay.egg.tap()
	if bay.egg.active:
		bay.go_back()
	await wait_frames(20)
	check(swam > 60 and bay.map.is_free(seal.position), "the seal swims and comes back (%.1f s)" % (swam / 30.0))


func _tapping(bay: Node) -> void:
	for pet: Node3D in bay.pets:
		for doing: String in DOINGS[pet.id]:
			while pet.leaping() or pet.doing == "swim":
				await process_frame
			pet.begin(doing, 5.0)
			await wait_frames(randi_range(5, 60))
			if pet.leaping() or pet.doing == "swim":
				continue
			var before: float = pet.clock
			pet.poke()
			if pet.clock > 0.0 and pet.clock >= before:
				check(false, "%s answers at once from %s" % [pet.id, doing])
	check(true, "a tap is answered at once")
