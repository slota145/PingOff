extends "res://tests/test_base.gd"
## Penguin animations: every trick of every species ends in the rest pose, cutting tricks off at any moment leaves no drift
## and makes no jumps, dangling parts stay calm even when the phone is slow.

const PARTS: Array[String] = ["Body", "Head", "WingL", "WingR", "FootL", "FootR", "Jaw"]

var _stage: Node3D


func run() -> void:
	seed(5)
	_stage = Node3D.new()
	root.add_child(_stage)
	var tricks: Array = (load("res://scripts/world/penguin_tricks.gd") as GDScript).get_script_constant_map()["ALL"]
	var species: Array = (load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map()["RARITY"].keys()
	if not OS.get_cmdline_user_args().is_empty():  # only these: godot ... -s res://tests/test_penguin.gd -- dino ninja
		for who: String in OS.get_cmdline_user_args():
			_every_trick(who, tricks)
			_cut_off(who, tricks)
		return
	check(tricks.has("signature") and tricks.size() >= 14, "%d tricks" % tricks.size())
	for who: String in species:
		_every_trick(who, tricks)
	_cut_off("kaniek", tricks)
	_cut_off("chick", tricks)
	_stances("king")
	_steps("emperor")
	_swaying()
	_speed(tricks)


func _penguin(species: String) -> Node3D:
	var out: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
	out.species = species
	out.playful = false
	_stage.add_child(out)
	out.set_process(false)  # the test moves the time
	return out


func _run_time(who: Node3D, seconds: float, delta := 1.0 / 30.0) -> void:
	for i in ceili(seconds / delta):
		who._process(delta)


## The biggest distance from the rest pose: turns in radians, ways in metres (breath and glances allowed for).
func _off_rest(who: Node3D) -> float:
	who._look = Vector3.ZERO
	who._look_goal = Vector3.ZERO
	who._shift = 0.0
	who._shift_goal = 0.0
	who._next_look = 9.0
	who._next_shift = 9.0
	who._process(0.0001)
	var fresh := _penguin(who.species)
	var off: float = who._pose.transform.origin.length() + who._stance.transform.origin.length()
	off = maxf(off, who._pose.quaternion.angle_to(Quaternion.IDENTITY))
	off = maxf(off, who._stance.quaternion.angle_to(Quaternion.IDENTITY))
	for part in PARTS:
		var a: Transform3D = who.part(part).transform
		var b: Transform3D = fresh.part(part).transform  # as in the model file: never moved
		off = maxf(off, a.origin.distance_to(b.origin))
		off = maxf(off, a.basis.get_rotation_quaternion().angle_to(b.basis.get_rotation_quaternion()))
	fresh.free()
	return off


func _every_trick(species: String, tricks: Array) -> void:
	var who := _penguin(species)
	_run_time(who, 0.3)
	var bad := ""
	for what: String in tricks:
		who.trick(what)
		if not who.busy:
			bad += " %s does not start" % what
			continue
		var length: float = who._move.length
		if length > 5.0:
			bad += " %s takes too long" % what
		_run_time(who, length + 0.1)
		if who.busy:
			bad += " %s does not end" % what
		_run_time(who, 0.5)
		var off := _off_rest(who)
		if off > 0.08:
			bad += " %s ends %.2f away" % [what, off]
	who.trick("no such trick")
	if who.busy:
		bad += " busy with nothing"
	check(bad == "", "%s: every trick ends in the rest pose%s" % [species, bad])
	who.free()


func _cut_off(species: String, tricks: Array) -> void:
	var who := _penguin(species)
	var jump := 0.0
	var worst := ""
	for i in 150:
		var what: String = tricks.pick_random()
		_run_time(who, randf_range(0.0, 1.6))
		var before: Array[Vector3] = _corners(who)
		if i % 5 == 0:
			who.calm()
		elif i % 7 == 0:
			who.stance = ["belly", "swim", "nap"].pick_random()
		else:
			who.stance = "stand"
			who.trick(what)
		who._process(0.0005)
		var after: Array[Vector3] = _corners(who)
		for k in before.size():
			if before[k].distance_to(after[k]) > jump:
				jump = before[k].distance_to(after[k])
				worst = what
	check(jump < 0.03, "%s: cutting off makes no jump (%.3f m, %s)" % [species, jump, worst])
	who.stance = "stand"
	who.calm()
	_run_time(who, 2.0)
	var off := _off_rest(who)
	check(off < 0.08 and not who.busy, "%s: no drift after 150 interruptions (%.3f)" % [species, off])
	who.free()


## Points on the parts far from their origins.
func _corners(who: Node3D) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for part in PARTS:
		out.append(who.part(part).global_transform * Vector3(0.1, -0.3, 0.2))
	return out


func _stances(species: String) -> void:
	var who := _penguin(species)
	for stance: String in ["belly", "swim", "float", "nap"]:
		who.trick("dance")
		_run_time(who, 0.4)
		who.stance = stance
		check(not who.busy, "%s ends a trick" % stance)
		_run_time(who, 1.0)
		check(_off_rest(who) > 0.1, "%s looks different from standing" % stance)
		who.stance = "stand"
		_run_time(who, 3.0)
		check(_off_rest(who) < 0.08, "stands up after %s (%.3f)" % [stance, _off_rest(who)])
	who.free()


## A standing foot stays in its place on the ground while the penguin walks.
func _steps(species: String) -> void:
	var who := _penguin(species)
	var ground: float = who.part("FootR").global_position.y + 0.002
	who.waddle = 1.0
	var slid := 0.0
	var lifted := 0.0
	var low := 0
	for i in 120:
		var before: Vector3 = who.part("FootR").global_position
		who.position.z += 1.0 / 30.0
		who.walked += 1.0 / 30.0
		who._process(1.0 / 30.0)
		var after: Vector3 = who.part("FootR").global_position
		lifted = maxf(lifted, after.y)
		if i > 30 and before.y < ground and after.y < ground:
			slid = maxf(slid, absf(after.z - before.z))
			low += 1
	check(low > 20 and slid < 0.012, "a standing foot does not slide (%.4f m a frame, %d)" % [slid, low])
	check(lifted > 0.11, "feet are lifted (%.2f)" % lifted)
	who.waddle = 0.0
	_run_time(who, 1.5)
	check(_off_rest(who) < 0.08, "stands still after a walk")
	who.free()


func _swaying() -> void:
	var who := _penguin("kaniek")
	check(who._sways.size() == 1, "Kaniek's scarf sways")
	# a cape as the king will get it: hangs behind the body
	var cape := MeshInstance3D.new()
	var cloth := BoxMesh.new()
	cloth.size = Vector3(0.6, 0.8, 0.02)
	cape.mesh = cloth
	var hook := Node3D.new()
	hook.name = "SwayCape"
	hook.position = Vector3(0, 0.3, -0.35)
	cape.position = Vector3(0, -0.4, -0.05)
	hook.add_child(cape)
	who.part("Body").add_child(hook)
	var pompom := MeshInstance3D.new()
	pompom.name = "SwayPompom"
	var ball := SphereMesh.new()
	pompom.mesh = ball
	ball.radius = 0.1
	pompom.position = Vector3(0, 0.4, 0)
	var top := Node3D.new()
	top.name = "SwayAntenna"
	top.position = Vector3(0, 0.4, 0)
	who.part("Head").add_child(top)
	pompom.position = Vector3(0, 0.2, 0)
	top.add_child(pompom)
	var kind: GDScript = load("res://scripts/world/penguin_sway.gd")
	who._sways.append(kind.new(hook))
	who._sways.append(kind.new(top))
	var widest := 0.0
	var into := 0.0
	var flown := 0.0
	for i in 600:
		if i % 25 == 0:
			who.trick(["spin", "shake", "hop", "signature", "flop"].pick_random())
		var delta: float = [0.1, 0.016, 0.05, 0.1, 0.3].pick_random()
		who.position += Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.3, 0.3))
		who.rotation.y += randf_range(-0.8, 0.8)
		who._process(delta)
		for sway: RefCounted in who._sways:
			widest = maxf(widest, sway.angle.length())
			if not is_finite(sway.angle.length()):
				widest = INF
		into = minf(into, who._sways[1].angle.x)
		flown = maxf(flown, who._sways[1].angle.x)
	check(widest < 1.4, "dangling parts stay in their limits on a slow phone (%.2f)" % widest)
	check(into > -0.06 and flown > 0.5, "the cape flies away from the body (%.2f), not into it (%.2f)" % [flown, into])
	for i in 90:
		who.calm()
		who._process(0.1)
	var left := 0.0
	for sway: RefCounted in who._sways:
		left = maxf(left, sway.angle.length())
	check(left < 0.12, "then they hang still again (%.3f)" % left)
	who.free()


## Eight penguins have to fit into a frame of a cheap phone.
func _speed(tricks: Array) -> void:
	var who := _penguin("kaniek")
	who.waddle = 1.0
	var start := Time.get_ticks_usec()
	for i in 1000:
		if i % 40 == 0:
			who.trick(tricks[(i / 40) % tricks.size()])
		who._process(1.0 / 60.0)
	print("one penguin, one frame: %d us" % ((Time.get_ticks_usec() - start) / 1000))
	who.free()
