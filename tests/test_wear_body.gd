extends "res://tests/test_base.gd"
## Clothes on necks, backs and bellies (wear_body.gd): every penguin gets each of them or refuses; taken off, everything is as before.

const NECK: Array[String] = ["scarf", "bowtie", "lei", "medal", "bell", "beads", "rainbowscarf"]
const BACK: Array[String] = ["backpack", "wings", "jetpack", "cape", "ladybug", "basket", "fin", "shell"]

var _wear: GDScript
var _body: GDScript
var _stage: Node3D


func run() -> void:
	seed(3)
	_wear = load("res://scripts/world/wear.gd")
	_body = load("res://scripts/world/wear_body.gd")
	_stage = Node3D.new()
	root.add_child(_stage)
	var refused := 0
	for species: String in load("res://scripts/core/catalog.gd").RARITY:
		refused += await _everything_on(species)
	check(refused <= 6, "only %d refusals" % refused)
	await _own_scarf()
	await _donut()
	await _lively()
	await _in_a_hurry()
	await _tiny_and_flying()


func _penguin(species: String) -> Node3D:
	var out: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
	out.species = species
	out.playful = false
	_stage.add_child(out)
	return out


func _all() -> Array[String]:
	return NECK + BACK + (["donut"] as Array[String])


## All nodes with their meshes and visibility, and what moves.
func _state(who: Node3D) -> Array:
	var out := [who._sways.size(), who._spins.size(), who._flames.size(), who._wing_rest.duplicate()]
	for node: Node3D in who.part("Body").find_children("*", "Node3D", true, false) + [who.part("Body")]:
		out.append([node.name, node.visible, node.mesh if node is MeshInstance3D else null])
	return out


func _everything_on(species: String) -> int:
	var who := _penguin(species)
	await wait_frames(2)
	var before := _state(who)
	var refused := 0
	var good := true
	for id: String in _all():
		_wear.dress(who, [id])
		if not _body.fits(species, id):
			refused += 1
			good = good and not who.clothes.has(id) and _state(who) == before
			continue
		var cloth: Node3D = who.clothes[id]
		good = good and who.part("Body").is_ancestor_of(cloth)
		await wait_frames(2)
		for part: MeshInstance3D in cloth.find_children("*", "MeshInstance3D", true, false):
			var box: AABB = who.global_transform.affine_inverse() * part.global_transform * part.get_aabb()
			good = good and box.is_finite() and box.position.y > -0.05 and box.size.length() < (3.0 if id in ["donut", "cape"] else 2.2)
			good = good and part.mesh.surface_get_material(0) != null and part.global_basis.is_finite()
		_wear.dress(who, [])
		await wait_frames(1)
		good = good and _state(who) == before
	for neck in NECK:
		_wear.dress(who, [neck, BACK.pick_random(), "donut"])
		await wait_frames(1)
	_wear.dress(who, [])
	await wait_frames(1)
	check(good and _state(who) == before, "%s: all on and off again (%d refused)" % [species, refused])
	who.queue_free()
	return refused


func _own_scarf() -> void:
	var who := _penguin("kaniek")
	await wait_frames(1)
	var scarf: Node3D = who.part("Body").find_child("SwayScarf", true, false)
	var body: MeshInstance3D = who.part("Body")
	var surfaces := body.mesh.get_surface_count()
	_wear.dress(who, ["lei"])
	check(not scarf.visible and body.mesh.get_surface_count() == surfaces - 2, "Kaniek takes his own scarf off")
	_wear.dress(who, ["bowtie"])
	await wait_frames(2)
	check(not scarf.visible, "a change does not bring it back")
	_wear.dress(who, ["wings"])
	await wait_frames(2)
	check(scarf.visible and body.mesh.get_surface_count() == surfaces, "with wings he has his own scarf again")
	who.queue_free()
	await wait_frames(2)


## A swimming ring lifts the wings, makes a cape wider and takes the place of the diver's own ring; a new one may come before the old one is gone.
func _donut() -> void:
	var who := _penguin("kaniek")
	await wait_frames(1)
	var rest: Array = who._wing_rest.duplicate()
	_wear.dress(who, ["cape"])
	var scarf: Node3D = who.part("Body").find_child("SwayScarf", true, false)
	check(not scarf.visible, "a cape takes the scarf off")
	var cape := who.clothes["cape"].find_child("SwayCape", true, false) as MeshInstance3D
	var narrow := cape.mesh.get_aabb().size.x
	_wear.dress(who, ["cape", "donut"])
	check(cape.mesh.get_aabb().size.x > narrow + 0.05, "the cape hangs over the ring")
	_wear.dress(who, ["cape"])
	_wear.dress(who, ["cape", "donut"])
	await wait_frames(2)
	check(who.has_meta("wings") and cape.mesh.get_aabb().size.x > narrow + 0.05, "a quick change of rings")
	who.stance = "belly"
	await wait_frames(30)
	check(who._stage.position.y > 0.1, "it slides on the ring")
	_wear.dress(who, ["cape"])
	await wait_frames(2)
	check(who._wing_rest == rest and who._stage.position.y == 0.0 and is_equal_approx(cape.mesh.get_aabb().size.x, narrow), "without the ring as before")
	who.queue_free()
	var robot := _penguin("robot")  # its wings hang the most
	await wait_frames(1)
	rest = robot._wing_rest.duplicate()
	_wear.dress(robot, ["donut"])
	check(robot._wing_rest != rest, "the wings rest on the ring")
	_wear.dress(robot, [])
	_wear.dress(robot, ["donut"])
	await wait_frames(2)
	check(robot._wing_rest != rest, "also after a quick change")
	robot.free()
	var diver := _penguin("diver")
	await wait_frames(1)
	var surfaces: int = diver.part("Body").mesh.get_surface_count()
	_wear.dress(diver, ["donut"])
	check(diver.part("Body").mesh.get_surface_count() == surfaces - 2, "the diver takes his own ring off")
	diver.queue_free()
	await wait_frames(2)


## Hard wings open, the fish wags its tail, the bell rings once.
func _lively() -> void:
	var who := _penguin("chubby")
	await wait_frames(1)
	_wear.dress(who, ["ladybug", "bell"])
	await wait_frames(40)
	var wing: Node3D = who.clothes["ladybug"].find_child("CaseL", true, false)
	var before := wing.basis
	var dings := func() -> int:
		return who.get_children().filter(func(node: Node) -> bool: return node is AudioStreamPlayer and node.stream.resource_path.ends_with("coin.ogg")).size()
	who.trick("hop")
	await wait_frames(1)
	who.trick("hop")
	await wait_frames(8)
	check(not wing.basis.is_equal_approx(before), "the ladybug opens its wings")
	check(dings.call() == 1, "the bell rings once")
	_wear.dress(who, ["basket"])
	await wait_frames(1)
	var tail: Node3D = who.clothes["basket"].find_child("Wag", true, false)
	before = tail.basis
	await wait_frames(6)
	check(not tail.basis.is_equal_approx(before), "the fish wags its tail")
	who.unseen = true
	_wear.dress(who, ["bell"])
	await wait_frames(150)
	var rung: int = dings.call()
	who.trick("hop")
	await wait_frames(5)
	check(dings.call() == rung, "no bell when nobody looks")
	who.free()


## Changed again and again in a trick, taken out of the scene, freed with everything on.
func _in_a_hurry() -> void:
	for species: String in ["kaniek", "ola", "dragon", "king"]:
		var who := _penguin(species)
		await wait_frames(1)
		var before := _state(who)
		for i in 40:
			if i % 10 == 0:
				who.trick("signature")
			_wear.dress(who, [NECK[i % NECK.size()], BACK[(i * 3) % BACK.size()], "donut"] if i % 4 else [])
			if i % 3 == 0:
				await wait_frames(1)
		_stage.remove_child(who)
		_stage.add_child(who)
		await wait_frames(2)
		_wear.dress(who, [])
		await wait_frames(2)
		var after := _state(who).slice(3)
		check(after.size() == before.size() - 3 and after.all(func(x: Variant) -> bool: return x in before), "%s: many changes in a trick" % species)
		_wear.dress(who, ["scarf", "jetpack", "donut"])
		who.trick("signature")
		await wait_frames(3)
		who.free()
	await wait_frames(2)
	check(true, "freed with everything on")


func _tiny_and_flying() -> void:
	var who := _penguin("kaniek")
	who.scale = Vector3.ONE * 0.42
	await wait_frames(1)
	_wear.dress(who, ["scarf", "jetpack"])
	await wait_frames(2)
	var smoke: CPUParticles3D = who.clothes["jetpack"].find_children("*", "CPUParticles3D", true, false)[0]
	check(not smoke.emitting, "no smoke while standing")
	who.trick("hop")
	await wait_frames(3)
	check(smoke.emitting, "smoke in a trick")
	who.unseen = true
	await wait_frames(2)
	check(not smoke.emitting, "none when nobody looks")
	_wear.dress(who, ["wings"])
	who.unseen = false
	var wing: Node3D = who.clothes["wings"].find_child("FlutterL", true, false)
	var before := wing.basis
	await wait_frames(5)
	check(not wing.basis.is_equal_approx(before), "wings flutter")
	who.free()
