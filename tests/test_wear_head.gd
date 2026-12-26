extends "res://tests/test_base.gd"
## Clothes for faces and heads on every penguin: each sits where it should or is refused, taking off gives everything back, changing in the middle
## of a trick and freeing a dressed penguin break nothing.

## All things of the catalogue that have a model already.
var FACE: Array[String] = []
var HATS: Array[String] = []
## They sit on the beak and not on the eyes.
const ON_BEAK: Array[String] = ["clownnose", "moustache"]

var _wear: GDScript
var _stage: Node3D


func run() -> void:
	seed(3)
	_wear = load("res://scripts/world/wear.gd")
	var things: Dictionary = (load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map()["THINGS"]
	for id: String in things:
		if things[id].get("slot", "") in ["face", "head"] and ResourceLoader.exists("res://assets/models/wear/%s.glb" % id):
			(FACE if things[id].slot == "face" else HATS).append(id)
	check(FACE.size() >= 8 and HATS.size() >= 11, "%d things for faces, %d for heads" % [FACE.size(), HATS.size()])
	_stage = Node3D.new()
	root.add_child(_stage)
	var refused: Array[String] = []
	var species: Array = (load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map()["RARITY"].keys()
	var spent := 0
	for who: String in species:
		spent += await _try_on(who, refused)
	check(refused.size() <= 3, "%d of %d refused: %s" % [refused.size(), species.size() * (FACE.size() + HATS.size()), refused])
	print("the first dressing: %.1f ms" % (spent / 1000.0 / species.size() / (FACE.size() + HATS.size())))
	for who: String in ["kaniek", "king", "astronaut", "hero", "lava"]:
		await _change_in_a_trick(who)
	await _free_dressed()
	await _gone_in_the_middle()
	await _leave_scenes()


func _penguin(species: String) -> Node3D:
	var out: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
	out.species = species
	out.playful = false
	_stage.add_child(out)
	return out


## Everything of the penguin itself: names, what is visible, the mesh of the head.
func _state(who: Node3D) -> String:
	var out: Array[String] = []
	for node: Node3D in who._pose.find_children("*", "Node3D", true, false):
		if not str(node.name) in ["EyeL", "EyeR", "HappyL", "HappyR"] and not node.name.begins_with("Hold"):
			out.append("%s %s" % [who.get_path_to(node), node.visible])
	return "%s %s %d %d %d" % ["\n".join(out), (who.part("Head") as MeshInstance3D).mesh.get_rid(), who._sways.size(), who._spins.size(), who._flames.size()]


func _try_on(species: String, refused: Array[String]) -> int:
	var who := _penguin(species)
	await wait_frames(2)
	var before := _state(who)
	var eye: Vector3 = who.part("EyeR").position
	var bad: Array[String] = []
	var spent := 0
	for id: String in FACE + HATS:
		var start := Time.get_ticks_usec()
		_wear.dress(who, [id])
		spent += Time.get_ticks_usec() - start
		if not _wear.fits(species, id):
			refused.append("%s %s" % [species, id])
			if who.clothes.has(id):
				bad.append(id + " not refused")
			continue
		var cloth: Node3D = who.clothes.get(id)
		if cloth == null or not cloth.is_visible_in_tree() or not who.part("Head").is_ancestor_of(cloth):
			bad.append(id + " not on")
			continue
		var box := AABB()
		for mesh: MeshInstance3D in cloth.find_children("*", "MeshInstance3D", true, false):
			if not mesh.is_visible_in_tree():
				bad.append(id + " hidden")
			var own: AABB = who.part("Head").global_transform.affine_inverse() * mesh.global_transform * mesh.get_aabb()
			box = own if box.size == Vector3.ZERO else box.merge(own)
		if not box.is_finite() or box.size.length() > 2.2:
			bad.append("%s is broken: %s" % [id, box])
		elif id in ON_BEAK:
			var thing: MeshInstance3D = cloth.find_children("Beak*", "MeshInstance3D", true, false)[0]
			var at: AABB = who.part("Head").global_transform.affine_inverse() * thing.global_transform * thing.get_aabb()
			var middle := at.get_center()
			var inner := eye.x - (who.part("EyeR") as MeshInstance3D).mesh.get_aabb().size.x * 0.42
			if absf(middle.x) > 0.01 or middle.z < eye.z or middle.y > eye.y + 0.02 or middle.y < eye.y - 0.24:
				bad.append("%s is not on the beak: %s" % [id, at])
			elif id == "clownnose" and at.end.x > inner + 0.01:
				bad.append("the nose hides the eyes: %s" % at)
		elif id == "monocle":
			if not (box.position.x > 0.0 and box.position.x < eye.x - 0.04 and box.end.x > eye.x + 0.04 and box.end.y > eye.y + 0.04 and box.end.z > eye.z + 0.01):
				bad.append("the monocle is not on the eye: %s" % box)
		elif id in FACE:  # round the eyes, not lost in the head
			if not (box.position.y < eye.y - 0.04 and box.end.y > eye.y + 0.04 and box.end.x > eye.x + 0.04 and box.end.z > eye.z + 0.01):
				bad.append("%s is not on the eyes: %s" % [id, box])
		elif box.end.y < float(who.SHAPES[species]["head"]) * 0.85:
			bad.append("%s is too low: %s" % [id, box])
	_wear.dress(who, [])
	await wait_frames(2)
	if _state(who) != before or who.clothes.size() > 0:
		bad.append("something is left after taking off")
	check(bad.is_empty(), "%s tries everything on %s" % [species, bad if bad else ""])
	who.queue_free()
	await wait_frames(1)
	return spent


func _change_in_a_trick(species: String) -> void:
	var who := _penguin(species)
	await wait_frames(2)
	var before := _state(who)
	who.snow = 2
	for i in 60:
		if i % 9 == 0:
			who.trick(["signature", "spin", "flop", "dance"].pick_random())
		_wear.dress(who, [[FACE.pick_random(), HATS.pick_random()], [HATS.pick_random()], [FACE.pick_random()], []].pick_random())
		await wait_frames(randi() % 3)
	_wear.dress(who, ["starglasses", "tophat"])
	check(who.clothes.size() == 2, "%s changed 60 times and has both on" % species)
	_wear.dress(who, ["starglasses"])
	_wear.dress(who, ["tophat"])  # off and on before the next frame
	await wait_frames(2)
	var worn: Array = who.part("Head").get_children().filter(func(node: Node) -> bool: return node.find_child("Tophat", true, false) or node.find_child("Starglasses", true, false))
	check(who.clothes.keys() == ["tophat"] and worn == [who.clothes["tophat"]], "only one hat stays")
	_wear.dress(who, [])
	await wait_frames(2)
	check(_state(who) == before, "%s has its own things back" % species)
	who.queue_free()
	await wait_frames(1)


func _free_dressed() -> void:
	for species: String in ["king", "beanie", "robot"]:
		var who := _penguin(species)
		_wear.dress(who, ["goggles", "headphones"])
		await wait_frames(1)
		if species == "beanie":
			_stage.remove_child(who)
			_stage.add_child(who)
			check(not who.part("Head").get_node("SwayPompom").visible, "its own hat stays off after moving to another place")
		if species == "robot":
			who.free()
		else:
			who.queue_free()
	await wait_frames(3)
	check(_stage.get_child_count() == 0, "a dressed penguin goes away")


## Undressed, changed and freed at once, at any moment of a trick and in any order: no script may touch what is gone.
func _gone_in_the_middle() -> void:
	for i in 40:
		var who := _penguin(["king", "beanie", "astronaut", "hero", "kaniek", "sleepy"][i % 6])
		await wait_frames(randi() % 2)
		who.snow = 2
		_wear.dress(who, [FACE.pick_random(), HATS.pick_random()])
		who.trick("signature")
		await wait_frames(randi() % 12)
		if i % 3 > 0:
			_wear.dress(who, [] if i % 3 == 1 else [HATS.pick_random()])
		match i % 4:
			0: who.free()
			1: who.queue_free()
			2:
				_stage.remove_child(who)
				who.queue_free()
			3:
				who.queue_free()
				_wear.dress(who, ["tophat", "mask"])
	await wait_frames(4)
	check(_stage.get_child_count() == 0, "40 penguins gone in the middle of changing")


## The bay and the slide left while everybody (the tiny ones too) is changing clothes.
func _leave_scenes() -> void:
	save.penguins.assign(["kaniek", "king", "beanie", "hero", "olek"])
	save.out.assign(save.penguins)
	save.again.assign({"kaniek": 6, "king": 7})
	save.things.assign(FACE + HATS)
	for round in 6:
		change_scene_to_file(game.ENCLOSURE)
		await wait_frames(4 + round * 5)
		var bay := current_scene
		for i in 6:
			for who: String in save.out:
				save.dress[who] = [[FACE.pick_random(), HATS.pick_random()], [HATS.pick_random()], []].pick_random()
				bay.redress(who)
				bay.resident(who).trick("signature")
			await wait_frames(randi() % 4)
		change_scene_to_file(game.SLIDE)
		await wait_frames(3 + round * 4)
	check(current_scene != null, "leaving scenes in the middle of changing clothes")
