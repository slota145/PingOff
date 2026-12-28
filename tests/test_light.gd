extends "res://tests/test_base.gd"
## Light twins of the penguins (tools/blender/light.py, scripts/world/penguin_rig.gd): every species has one within the limits, it does
## everything the full one does, and penguins change between both by the distance to the camera, with clothes and all.

const TRIANGLES := 5000
const CALLS := 10
## A checked shirt with sleeves keeps its picture: one more.
const MORE: Array[String] = ["daniel", "fijap"]

var _stage: Node3D
var _camera: Camera3D


func run() -> void:
	seed(7)
	_stage = Node3D.new()
	root.add_child(_stage)
	_camera = Camera3D.new()
	_camera.fov = 70.0
	_stage.add_child(_camera)
	_camera.make_current()
	var tricks: Array = (load("res://scripts/world/penguin_tricks.gd") as GDScript).get_script_constant_map()["ALL"]
	var species: Array = (load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map()["RARITY"].keys()
	for who: String in species:
		_twin(who, tricks)
	check(FileAccess.get_file_as_string("res://scripts/world/enclosure.gd").find("adaptive = true") < 0, "the bay still shows full penguins")
	_switching("king")
	_switching("krzychu")
	_rhythm()
	await _clothes()
	await _held()
	await _freeing()


func _penguin(species: String, light: bool, adaptive := false) -> Node3D:
	var out: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
	out.species = species
	out.playful = false
	out.light = light
	out.adaptive = adaptive
	_stage.add_child(out)
	out.set_process(false)  # the test moves the time
	return out


func _run_time(who: Node3D, seconds: float, delta := 1.0 / 30.0) -> void:
	for i in ceili(seconds / delta):
		who._process(delta)


func _twin(species: String, tricks: Array) -> void:
	var rig: GDScript = load("res://scripts/world/penguin_rig.gd")
	if not rig.has_light(species):
		check(false, "%s has a light twin (tools/blender/build.sh \"light.py %s\")" % [species, species])
		return
	_camera.position = Vector3(0, 1, 5)
	var full := _penguin(species, false)
	var who := _penguin(species, true)
	full._process(0.001)
	who._process(0.001)
	var bad := ""
	var triangles := 0
	var calls := 0
	var looks: Dictionary[Material, bool] = {}
	for node: MeshInstance3D in who.find_children("*", "MeshInstance3D", true, false):
		if node.is_visible_in_tree():
			for i in node.mesh.get_surface_count():
				triangles += node.mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size() / 3
				calls += 1
				looks[node.mesh.surface_get_material(i)] = true
	if triangles > TRIANGLES or triangles < 1500:
		bad += " %d triangles" % triangles
	if calls > CALLS + int(species in MORE):
		bad += " %d draw calls" % calls
	if looks.size() > 2:
		bad += " %d materials" % looks.size()
	for part: String in rig.PARTS:
		var a: Node3D = full.part(part)
		var b: Node3D = who.part(part)
		if a == null or b == null:
			bad += " no " + part
		elif not (part.begins_with("Eye") or part.begins_with("Happy")) and not a.transform.origin.is_equal_approx(b.transform.origin) and part.begins_with("Foot"):
			bad += " %s elsewhere" % part
	# as big as the full one
	var one: AABB = (full.part("Body") as MeshInstance3D).get_aabb()
	var two: AABB = (who.part("Body") as MeshInstance3D).get_aabb()
	if absf(one.size.y - two.size.y) > 0.12 and two.size.y < one.size.y:
		bad += " the body is %.2f m high, not %.2f" % [two.size.y, one.size.y]
	for eyes: String in ["happy", "sleep", "open"]:
		who.eyes = eyes
		who._process(0.01)
		if who.part("EyeL").visible != (eyes == "open") or who.part("HappyL").visible != (eyes != "open"):
			bad += " wrong eyes: " + eyes
	for what: String in tricks:
		who.trick(what)
		if not who.busy:
			bad += " %s does not start" % what
			continue
		_run_time(who, who._move.length + 0.1)
		if who.busy:
			bad += " %s does not end" % what
	for stance: String in ["belly", "swim", "float", "nap", "sit", "lie", "stand"]:
		who.stance = stance
		_run_time(who, 0.7)
	who.waddle = 1.0
	for i in 20:
		who.walked += 0.03
		who._process(1.0 / 30.0)
	if not who.part("Head").global_transform.is_finite():
		bad += " lost its head"
	check(bad == "", "%s: %d triangles, %d draw calls, everything works%s" % [species, triangles, calls, bad])
	full.free()
	who.free()


## The camera goes away and comes back.
func _switching(species: String) -> void:
	var who := _penguin(species, false, true)
	var twin := _penguin(species, false)
	_camera.position = Vector3(0, 0.7, 4)
	who._process(0.01)
	check(not who.is_light() and who.every == 1, "%s is full from near" % species)
	who.trick("dance")
	twin.trick("dance")
	_run_time(who, 0.4)
	_run_time(twin, 0.4)
	who._look = twin._look
	_camera.position.z = 8.6
	var changes := 0
	var was: bool = who.is_light()
	for i in 60:  # shaking on the border
		_camera.position.z = 8.6 if i % 12 < 6 else 7.4
		who._process(0.01)
		changes += int(who.is_light() != was)
		was = who.is_light()
	check(who.is_light() and changes == 1, "%s changes once on the border, not again and again (%d)" % [species, changes])
	who.calm()
	_run_time(who, 0.5)
	# nothing jumps: the parts of both models are in the same places
	who._process(0.001)
	var before: Array[Transform3D] = []
	for what: String in ["Body", "Head", "Jaw", "WingL", "WingR", "FootL", "FootR"]:
		before.append(who._light.parts[what].global_transform)
	var hidden_hold := true
	who.show_light(false)
	who._process(0.0001)
	var jump := 0.0
	var i := 0
	for what: String in ["Body", "Head", "Jaw", "WingL", "WingR", "FootL", "FootR"]:
		jump = maxf(jump, (before[i] * Vector3(0, -0.3, 0.2)).distance_to(who.part(what).global_transform * Vector3(0, -0.3, 0.2)))
		i += 1
	hidden_hold = not who._light.model.visible and who._full.model.visible
	check(jump < 0.01 and hidden_hold, "%s: no part jumps when the model changes (%.4f m)" % [species, jump])
	_camera.position.z = 30.0
	_run_time(who, 0.5)
	check(who.is_light() and who._light.model.visible and not who._full.model.visible, "far away only the light twin is seen")
	var head: Vector3 = who._light.parts["Head"].global_position
	check(who.part("Head").global_position.distance_to(head) < 0.001 and who.beak_position().distance_to(head) < 0.6, "part() is in the right place then too")
	_camera.position.z = 3.0
	_run_time(who, 0.5)
	check(not who.is_light() and not who._light.model.visible, "and the full one comes back")
	who.free()
	twin.free()


## Far away a pose is made in every 2nd or 3rd frame, no time gets lost.
func _rhythm() -> void:
	var who := _penguin("kaniek", true)
	for far: Array in [[5.0, 1], [15.0, 2], [25.0, 3]]:
		_camera.position = Vector3(0, 0.7, far[0])
		who._look_at_camera = 0
		_run_time(who, 0.5)
		var time: float = who._time
		var poses := 0
		for i in 60:
			var before: float = who._time
			who._process(0.01)
			poses += int(who._time != before)
		check(who.every == far[1] and poses == 60 / int(far[1]) and absf(who._time - time - 0.6) < 0.075,  # (up to two frames of 1/30 s were saved before)
			"%d m away: a pose in every %d. frame (%d of 60, %.3f s)" % [far[0], far[1], poses, who._time - time])
	_camera.position = Vector3(0, 0.7, -9.0)  # looks away
	who._look_at_camera = 0
	_run_time(who, 0.2)
	check(who.every == 4, "nearly nothing to do behind the camera")
	who.free()


func _clothes() -> void:
	var wear: GDScript = load("res://scripts/world/wear.gd")
	_camera.position = Vector3(0, 0.7, 20)
	var who := _penguin("adelie", false, true)
	_run_time(who, 0.5)
	wear.dress(who, ["tophat", "cape", "starglasses"])
	check(who.clothes.size() == 3 and not who.is_light(), "dressed far away: fitted to the full model")
	await process_frame
	_run_time(who, 0.5)
	check(who.is_light() and who._full.model.visible, "then the light twin again, in clothes")
	var hat: Node3D = who.clothes["tophat"]
	who.stance = "belly"
	_run_time(who, 1.0)
	var shown := 0
	for node: MeshInstance3D in who._full.model.find_children("*", "MeshInstance3D", true, false):
		if who._full.owns(node) and node.layers != 0:
			shown += 1
	check(shown == 0 and hat.is_visible_in_tree(), "only the clothes of the full model are drawn")
	check(hat.global_position.distance_to(who._light.parts["Head"].global_position) < 0.7, "the hat moves with the head")
	wear.dress(who, ["tophat"])
	await process_frame
	await process_frame
	_run_time(who, 0.5)
	wear.dress(who, [])
	await process_frame
	await process_frame
	_run_time(who, 0.5)
	check(who.is_light() and not who._full.model.visible, "undressed far away")
	_camera.position.z = 3.0
	_run_time(who, 0.5)
	check(not who.is_light() and (who.part("Body") as MeshInstance3D).layers == 1, "near again: the full model is drawn")
	who.free()
	# a hat of its own in the way: it stays full
	_camera.position.z = 20.0
	who = _penguin("pirate", false, true)
	wear.dress(who, ["tophat"])
	_run_time(who, 0.5)
	check(not who.is_light(), "a pirate in another hat stays full: his own is melted into the light twin")
	wear.dress(who, [])
	await process_frame
	await process_frame
	_run_time(who, 0.5)
	check(who.is_light(), "without it he is light again")
	who.free()
	who = _penguin("adelie", true)
	wear.dress(who, ["tophat", "cape"])
	_run_time(who, 0.2)
	check(who.clothes.is_empty(), "a penguin that is only light wears nothing")
	who.free()


## Something put into a wing far away.
func _held() -> void:
	_camera.position = Vector3(0, 0.7, 20)
	var who := _penguin("blue", false, true)
	_run_time(who, 0.5)
	var ball := MeshInstance3D.new()
	ball.mesh = SphereMesh.new()
	ball.position = Vector3(0, -0.4, 0)
	who.part("WingR").add_child(ball)
	_run_time(who, 0.5)
	who.wings = 1.0
	_run_time(who, 0.5)
	var goal: Vector3 = who._light.parts["WingR"].global_transform * Vector3(0, -0.4, 0)
	check(who.is_light() and ball.is_visible_in_tree() and ball.global_position.distance_to(goal) < 0.001, "a thing in the wing is seen and moves with it")
	ball.queue_free()
	await process_frame
	_run_time(who, 0.5)
	check(not who._full.model.visible, "without it the full model is hidden again")
	who.free()


func _freeing() -> void:
	_camera.position = Vector3(0, 0.7, 9)
	for i in 6:
		var who := _penguin(["bee", "king", "daniel"][i % 3], i % 2 == 0, i % 2 == 1)
		who.set_process(true)
		who.trick("signature")
		await wait_frames(4)
		_camera.position.z = 5.0 if i % 2 else 30.0
		await wait_frames(4)
		who.queue_free()
		await wait_frames(2)
	check(_stage.get_child_count() == 1, "freed in the middle of tricks")
