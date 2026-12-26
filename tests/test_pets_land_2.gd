extends "res://tests/test_base.gd"
## All fourteen friends of the snow and the air together with fourteen penguins: on the snow or in the air, never in the way of the egg and
## the care, many of them quietly at the edges, nothing left behind.

const DOINGS := {"hare": ["wash", "sit", "rest", "zigzag"], "reindeer": ["scrape", "shake", "rest", "gallop"], "owl": ["turn", "ruffle", "sleep"],
	"snowbunny": ["wave", "dance", "rest", "apart"], "yeti": ["wave", "build", "rest", "chest"], "mammoth": ["shower", "swing", "rest", "trumpet"],
	"dragonet": ["flutter", "stretch", "rest", "breathe"], "ponycorn": ["prance", "toss", "rest", "rear"], "cloud": ["shade", "giggle", "rest", "snow"],
	"firefly": ["circle", "loop", "rest", "heart"], "crab": ["dig", "dance"], "seal": ["back", "rest"], "bear": ["roll", "wave"], "fox": ["dive", "sit"]}
const IN_AIR: Array[String] = ["cloud", "firefly"]

var _lost := 0
var _inside := 0
var _broken := 0
var _worst := {}
var _quiet := 0
var _middle := 0
var _looks := 0


func run() -> void:
	seed(int(OS.get_environment("PET_SEED")) if OS.has_environment("PET_SEED") else 5)
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	save.penguins.assign(catalog.RARITY.keys())
	save.out.assign(catalog.RARITY.keys().slice(0, 8))
	save.things.assign(DOINGS.keys())
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(5)
	var bay := current_scene
	check(bay.pets.size() == 8 and bay.pets.all(func(pet: Node3D) -> bool: return pet.has_method("nook") and pet.model.get_child_count() > 0), "eight friends live in the small bay")
	var start := _things(bay)
	await _live(bay, 25)
	check(_lost == 0, "a small bay: never off the land (%d)" % _lost)
	while save.bay < 2:
		save.bay += 1
		save.away_things.clear()  # there is room for more
		bay.grow()
		await _live(bay, 9)
		check(not bay.building, "the bay grows (%d)" % save.bay)
	check(bay.pets.size() == 14, "all fourteen live in the big one")
	save.toys.assign(catalog.TOYS.keys())
	bay.toys.refresh()
	save.out.assign(catalog.RARITY.keys().slice(0, 14))
	bay.refresh_herd()
	await _live(bay, 12)  # those who stood where a toy has just been put finish what they are doing and walk away
	_lost = 0
	_looks = 0
	_inside = 0
	_quiet = 0
	_middle = 0
	await _live(bay, 80)
	check(_lost == 0, "in the crowd: never off the land (%d)" % _lost)
	check(_broken == 0, "no part goes astray (%d)" % _broken)
	var share := _inside / (12.0 * _looks)
	check(share < 0.06, "seldom inside somebody (%.1f%%)" % (share * 100.0))
	check(_quiet > _looks * 4, "some are always quiet or up in the air (%.1f)" % (float(_quiet) / _looks))
	check(_middle < _looks * 2.5, "the middle is not crowded (%.1f)" % (float(_middle) / _looks))
	for pet: Node3D in bay.pets:
		check(pet.get_meta("seen").size() >= 3, "%s does many things: %s" % [pet.id, ", ".join(pet.get_meta("seen").keys())])
	await _gone(bay)
	await _in_the_way(bay)
	await _tapping(bay)
	for pet: Node3D in bay.pets:
		while pet.doing in ["fly", "swim", "leap", "jump in"]:
			await process_frame
		pet.begin("idle", 60.0)
	bay._next_prank = 99.0
	await wait_frames(150)
	# somebody is always splashing: what counts is what stays
	var there := bay.get_children().filter(func(child: Node) -> bool: return child != bay._invitation and (child is CPUParticles3D or child is Sprite3D or child is MeshInstance3D))
	var names := there.map(func(child: Node) -> int: return child.get_instance_id())
	await wait_frames(150)
	var left := names.filter(func(id: int) -> bool: return is_instance_id_valid(id)).size() - 1  # the sea
	check(left <= 0, "nothing left behind (%d)" % left)
	check(_things(bay) - start - (bay.residents.size() + bay._asleep.size() - 8) < 12, "the bay is tidy")
	for round_ in 6:  # away and back in the middle of everything
		_all_at_once(current_scene, round_)
		if round_ % 3 == 2:
			for pet: Node3D in current_scene.pets:
				pet.leap(current_scene.map.random_place(0))
		await wait_frames(4 + round_ * 13)
		change_scene_to_file([game.SLIDE, game.MAIN_MENU][round_ % 2])
		await wait_frames(6)
		if round_ == 4:
			save.bay = 20  # the whole big island
		change_scene_to_file(game.ENCLOSURE)
		await wait_frames(4)
	check(current_scene.pets.size() == 14, "leaving the bay at any moment")
	_lost = 0
	await _live(current_scene, 15)
	check(_lost == 0 and _broken == 0, "on the big island (%d)" % _lost)


func _all_at_once(bay: Node, round_: int) -> void:
	for pet: Node3D in bay.pets:
		var list: Array = DOINGS[pet.id]
		if "friend" in pet and round_ % 2 == 0 and not bay.residents.is_empty():
			pet.friend = bay.residents.pick_random()
		pet.begin(list[round_ % list.size()], 5.0)
		if round_ % 3 == 1:
			pet.poke()


## Children of the bay without the sounds: those end in real time.
func _things(bay: Node) -> int:
	return bay.get_children().filter(func(child: Node) -> bool: return not child is AudioStreamPlayer).size()


## Everybody lives; tapped now and then.
func _live(bay: Node, seconds: int) -> void:
	for frame in seconds * 30:
		await process_frame
		for pet: Node3D in bay.pets:
			if randf() < 0.001:
				pet.poke()
			_watch(bay, pet)
		if not bay.building:
			_looks += 1


func _watch(bay: Node, pet: Node3D) -> void:
	if not pet.has_meta("seen"):
		pet.set_meta("seen", {})
	(pet.get_meta("seen") as Dictionary)[pet.doing] = true
	if not pet.position.is_finite() or not pet.model.transform.is_finite() or pet.position.y > 7.0 or absf(pet.position.x) > 19.0:
		if _broken < 3:
			print("  %s %s is at %s" % [pet.id, pet.doing, pet.position])
		_broken += 1
	for limb: RefCounted in pet.limbs:
		if (limb.shift.length() > 1.2 and limb != pet.whole) or limb.shift.length() > 3.4 or not limb.node.transform.is_finite():
			if _broken < 3:
				print("  a part of %s (%s) is at %s" % [pet.id, pet.doing, limb.shift])
			_broken += 1
	_quiet += int(pet.aloft() or pet._dozing)
	if pet.leaping() or pet.doing in ["swim", "fly", "zigzag"] or bay.building or pet.id in IN_AIR or pet.aloft():
		return
	_middle += int(pet.position.distance_to(bay.CARE_SPOT) < 2.0)
	var high: float = bay.map.height_at(pet.position)
	if (not bay.map.is_free(pet.position) and bay.map.free_near(pet.position).distance_to(pet.position) > 0.35) or absf(pet.position.y - high) > 0.12:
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


## Penguins disappear just when somebody follows them, shades them, circles them or sits by them.
func _gone(bay: Node) -> void:
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	var all: Array = catalog.RARITY.keys()
	var alone := 0
	for round_ in 20:
		for pet: Node3D in bay.pets:
			if pet.leaping() or pet.doing in ["swim", "fly", "jump in"]:
				continue
			if pet.id in IN_AIR and not bay.residents.is_empty():
				pet.friend = bay.residents.pick_random()
				pet.begin("shade" if pet.id == "cloud" else "circle", 9.0)
			else:
				pet.visit()
		await wait_frames(randi_range(3, 40))
		for pet: Node3D in bay.pets:
			alone += int(is_instance_valid(pet.friend))
		save.out.assign([all[round_ % 20]] if round_ % 2 == 0 else all.slice(round_ % 10, round_ % 10 + 12))
		bay.refresh_herd()
		await wait_frames(randi_range(2, 50))
	check(alone > 20, "friends may leave at any moment (%d)" % alone)
	save.out.assign(all.slice(0, 14))
	bay.refresh_herd()


## The egg and the care in the middle of everything they do.
func _in_the_way(bay: Node) -> void:
	var slow := {}
	for round_ in 6:
		var egg := round_ % 2 == 0
		var spot := Vector3(-2.3, 0, 1.0)
		for pet: Node3D in bay.pets:
			while pet.leaping() or pet.doing in ["swim", "fly", "jump in"]:
				await process_frame
			if pet.id in IN_AIR:
				pet.position = Vector3(spot.x + randf_range(-1, 1), 2.0, spot.z + randf_range(-0.5, 1.5))
			else:
				pet.position = bay.map.free_near(spot + Vector3(randf_range(-1.0, 1.0), 0, randf_range(-0.8, 1.2)))
		_all_at_once(bay, round_)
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
				bay.pets.pick_random().poke()
			if frame > 75:
				for pet: Node3D in bay.pets:
					if pet.leaping() or pet.doing == "fly" or pet.doing == "zigzag" or (pet.aloft() and not pet.id in IN_AIR):
						continue
					var low := Vector3(pet.position.x, 0, pet.position.z)
					if bay.egg.blocks(low) if egg else bay.care.who.position.distance_to(low) < 1.75 and not (pet.id in IN_AIR and pet.position.z < bay.care.who.position.z):
						slow[pet.id] = slow.get(pet.id, 0) + 1
		await wait_frames(45 if egg else 0)  # its last number
		bay.go_back()
		await wait_frames(40)
		check(not bay.egg.active and bay.care.who == null, "%s ends" % ("the egg" if egg else "the care"))
	var most := 0
	for id: String in slow:
		most = maxi(most, slow[id])
	check(most < 25, "they make room %s" % slow)


func _tapping(bay: Node) -> void:
	for pet: Node3D in bay.pets:
		for doing: String in DOINGS[pet.id]:
			while pet.leaping() or pet.doing in ["swim", "jump in"]:
				await process_frame
			pet.begin(doing, 5.0)
			await wait_frames(randi_range(5, 60))
			if pet.leaping() or pet.doing in ["swim", "jump in"]:
				continue
			var before: float = pet.clock
			pet.poke()
			if pet.clock > 0.0 and pet.clock >= before:
				check(false, "%s answers at once from %s" % [pet.id, doing])
	check(true, "a tap is answered at once")
