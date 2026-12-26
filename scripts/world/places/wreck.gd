extends Place
## Pirates! Up the ladder: one looks out from the crow's nest with a spyglass, one steers, one walks the plank and jumps into the snow.

const SMALL := 0.74  # of a penguin in the crow's nest

enum { LOOKOUT, PLANK, WHEEL }

var _roles: Array[int] = [0, 0, 0]  # who does it
var _climber := 0
var _ship: Node3D
var _rock := 0.0  # how much the ship sways, 0..1
var _turning := 0.0  # seconds the wheel still turns
var _wind := 0.0
var _cloth: Array[ShaderMaterial] = []


func _build() -> void:
	seats = 3
	guests = 3
	rest = 10.0
	tall = 6.6
	_ship = node("Ship")
	for what: String in ["Sail", "Flag"]:
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/flutter.gdshader")
		look.set_shader_parameter("grow", Vector3(0, -1, 0) if what == "Sail" else Vector3.RIGHT)
		look.set_shader_parameter("high", 0.07 if what == "Sail" else 0.12)
		look.set_shader_parameter("waves", 2.6 if what == "Sail" else 6.0)
		(node(what) as MeshInstance3D).set_surface_override_material(0, look)
		_cloth.append(look)


func _live(delta: float) -> void:
	_rock = move_toward(_rock, 0.0, delta * 0.22)
	_wind = move_toward(_wind, 0.0, delta * 0.3)
	_ship.rotation = Vector3(sin(_time * 1.7) * (0.006 + 0.040 * _rock), 0, sin(_time * 2.3 + 0.6) * (0.008 + 0.045 * _rock))
	if _turning > 0.0:
		_turning -= delta
		_rock = maxf(_rock, 0.35)
	node("Wheel").rotation = Vector3(sin(_time * 1.6) * (2.6 if _turning > 0.0 else 0.15), 0, 0)
	for look in _cloth:
		look.set_shader_parameter("time", _time * 0.75)
		look.set_shader_parameter("wind", _wind)


func _tapped() -> void:
	_rock = 1.0
	_wind = 1.3
	sound("creak", -4.0, 0.85)
	puff(point("ladder") + Vector3(-1.6, 0.2, -0.2), 16, 60.0, 2.4, Color("#f4faff"), 0.08)
	puff(point("hole"), 8, 40.0, 1.8, Color("#f4faff"), 0.06, 0.7, Vector3(0, 0.5, 1))


# --- on board ---

## A marked point of the ship, wherever it has swayed: in the space of the ship.
func _deck(what: String) -> Vector3:
	return point(what) - point("ship")


func _aboard(what: String) -> Vector3:
	return _ship.global_transform * _deck(what)


## Steps: hops to a point of the ship and stays there, swaying with it and doing some tricks.
func _stay(who: Resident, where: String, yaw: float, tricks: Array[String], long: float) -> void:
	var done := {"tricks": 0}
	ride(who, _ship, _deck(where), func(time: float) -> bool:
		if time > 0.5 and not who.busy and done.tricks < tricks.size():
			who.trick(tricks[done.tricks])
			done.tricks += 1
		return time > long and not who.busy, yaw)


## Whether somebody else with this number (get_instance_id) plays here now; numbers, because a penguin may leave the bay for good.
func _busy(number: int, me: Resident) -> bool:
	return users().any(func(who: Resident) -> bool: return who != me and who.get_instance_id() == number)


func _free_role(who: Resident) -> int:
	for role: int in [PLANK, LOOKOUT, WHEEL]:
		if not _busy(_roles[role], who):
			return role
	return PLANK


func _play(who: Resident, _hurry: bool) -> void:
	var me := who.get_instance_id()
	for i in 3:
		if _roles[i] == me:
			_roles[i] = 0
	if _climber == me:
		_climber = 0
	var role := _free_role(who)
	_roles[role] = me
	var foot := point("ladder")
	walk(who, foot.x - position.x + [0.0, 0.9, -0.9][role], foot.z - position.z + 0.75, 1.5)
	who.steps.append({"act": func(time: float, _delta: float) -> bool:  # the ladder is for one
		if _busy(_climber, who):
			if time > 0.4:
				who.wings = 0.25 + 0.25 * sin(time * 9.0)
			return false
		_climber = me
		return true})
	enter(who)
	leap(who, foot, 0.25, 0.3)
	who.steps.append({"act": func(time: float, delta: float) -> bool: return _climb(who, foot, point("ladder_top"), time / 1.25, delta)})
	who.steps.append({"call": func() -> void: _climber = 0})
	_stay(who, "waist", 0.0, [], 0.5)
	match role:
		PLANK:
			_walk_the_plank(who)
		LOOKOUT:
			_look_out(who)
		WHEEL:
			_steer(who)


## Hand over hand, with the back to the player.
func _climb(who: Resident, from: Vector3, to: Vector3, t: float, delta: float) -> bool:
	who.position = from.lerp(to, clampf(t, 0.0, 1.0))
	who.rotation.y = lerp_angle(who.rotation.y, PI, 1.0 - exp(-12.0 * delta))
	who.lean = Vector2(0.18, 0.12 * sin(t * 20.0))
	who.wings = 0.45 + 0.25 * sin(t * 20.0)
	who.waddle = 1.0
	who.walked += delta * 0.9
	if int(t * 5.0) != int((t - delta) * 5.0):
		sound("click", -20.0, 0.7)
	return t >= 1.0


# --- the plank ---

func _walk_the_plank(who: Resident) -> void:
	_stay(who, "fore", 0.0, [["wave", "flap"].pick_random()], 0.9)
	_stay(who, "plank", 0.0, [], 0.6)
	who.steps.append({"act": func(time: float, delta: float) -> bool:  # small careful steps
		var t := clampf(time / 1.9, 0.0, 1.0)
		who.position = _aboard("plank").lerp(_aboard("end"), t)
		who.rotation.y = lerp_angle(who.rotation.y, 0.0, 1.0 - exp(-8.0 * delta))
		who.waddle = 0.8
		who.walked += delta * 0.7
		who.wings = 0.5 + 0.3 * sin(time * 7.0)
		who.lean.y = 0.10 * sin(time * 5.0)
		return t >= 1.0})
	who.steps.append({"call": func() -> void:
		who.quack()
		sound("creak", -12.0, 1.5)})
	_stay(who, "end", 0.0, ["wobble"], 0.6)
	var dive := {"from": Vector3.ZERO, "to": Vector3.ZERO, "turns": 1.0 if randf() < 0.7 else 2.0}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			dive.from = who.position
			dive.to = map.free_near(spot(who.position.x - position.x, 2.3))
			sound("jump", -6.0)
			_rock = maxf(_rock, 0.5)
		var t := clampf(time / 1.05, 0.0, 1.0)
		var at := (dive.from as Vector3).lerp(dive.to, t) + Vector3.UP * 5.6 * t * (1.0 - t)
		var middle := Vector3(0, who.tall() * 0.45, 0)
		who.rotation = Vector3(float(dive.turns) * TAU * smoothstep(0.12, 0.95, t), 0, 0)
		who.position = at + middle - who.basis.orthonormalized() * middle
		who.wings = 1.0 - 0.6 * sin(t * PI)
		who.eyes = "happy"
		return t >= 1.0})
	who.steps.append({"call": func() -> void:
		who.rotation = Vector3.ZERO
		who.position = dive.to
		who.stance = "belly"
		sound("snow_boom", -4.0)
		sound("cheer", -9.0)
		puff(who.position, 44, 75.0, 4.4, Color("#f4faff"), 0.10)})
	who.steps.append({"wait": 0.9, "stance": "belly", "eyes": "happy"})
	who.steps.append({"call": func() -> void: _roles[PLANK] = 0})
	leave(who, 0.4, 2.7, ["shake", "hop"].pick_random())


# --- the crow's nest ---

func _look_out(who: Resident) -> void:
	_stay(who, "nest_foot", PI, [], 0.5)
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		who.scale = Vector3.ONE * lerpf(1.0, SMALL, clampf(time / 1.8, 0.0, 1.0))
		return _climb(who, _aboard("nest_foot"), _aboard("nest_top"), time / 1.8, delta)})
	_stay(who, "nest", 0.0, ["flap"], 0.6)
	who.steps.append({"call": func() -> void:
		_take_spyglass(who)
		who.quack()})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		who.position = _aboard("nest")
		who.eyes = "open"
		# slowly from side to side, stops where something is
		who.rotation.y = lerp_angle(who.rotation.y, 1.15 * sin(time * 1.1) + 0.12 * sin(time * 5.0), 1.0 - exp(-5.0 * delta))
		who.wings = lerpf(who.wings, 0.12, 1.0 - exp(-6.0 * delta))
		return time > 5.6})
	who.steps.append({"call": func() -> void:
		if is_instance_valid(who.carried):
			who.carried.queue_free()
		sound("whistle", -10.0)})  # land ahoy!
	_stay(who, "nest", 0.0, ["wave"], 0.6)
	who.steps.append({"call": func() -> void:
		who.scale = Vector3.ONE
		_roles[LOOKOUT] = 0})
	leap(who, map.free_near(spot(-0.9, 2.3)), 0.9, 1.15)
	who.steps.append({"call": func() -> void:
		sound("snow_boom", -8.0)
		puff(who.position, 28, 80.0, 3.2, Color("#f4faff"), 0.09)})
	leave(who, -1.3, 2.5, "flop")


func _take_spyglass(who: Resident) -> void:
	var glass := Node3D.new()
	var brass := StandardMaterial3D.new()
	brass.albedo_color = Color("#e8b23c")
	brass.roughness = 0.35
	var brown := StandardMaterial3D.new()
	brown.albedo_color = Color("#7a4526")
	for i in 3:
		var tube := MeshInstance3D.new()
		var shape := CylinderMesh.new()
		shape.top_radius = 0.055 + 0.022 * i
		shape.bottom_radius = shape.top_radius
		shape.height = 0.2
		shape.radial_segments = 10
		shape.rings = 1
		shape.material = brown if i == 1 else brass
		tube.mesh = shape
		tube.rotation.x = PI / 2.0
		tube.position.z = 0.18 * i
		glass.add_child(tube)
	var head: Dictionary = Penguin.SHAPES[who.species]
	glass.position = Vector3(float(head["head"]) * 0.42, float(head["head_z"]) + float(head["head"]) * 0.15, float(head["head"]) + 0.02)
	who.add_child(glass)
	who.carried = glass  # gone when it is called away


# --- the wheel ---

func _steer(who: Resident) -> void:
	_stay(who, "wheel", PI / 2.0 - 0.75, [["wave", "flap"].pick_random()], 0.7)
	who.steps.append({"call": func() -> void: sound("ship_horn", -9.0, 1.15)})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		_turning = 0.3
		who.position = _aboard("wheel")
		who.rotation.y = lerp_angle(who.rotation.y, PI / 2.0 - 0.35, 1.0 - exp(-7.0 * delta))
		var turn := sin(_time * 1.6)
		who.lean = Vector2(0.10, 0.26 * turn)
		who.wings = 0.55 + 0.25 * turn
		who.eyes = "happy"
		if int(time * 0.9) != int((time - delta) * 0.9):
			sound("creak", -13.0, randf_range(0.9, 1.2))
		return time > 5.2})
	_stay(who, "wheel", 0.0, ["hop"], 0.6)
	who.steps.append({"call": func() -> void: _roles[WHEEL] = 0})
	leap(who, map.free_near(spot(-2.6, 1.9)), 1.1, 0.9)
	who.steps.append({"call": func() -> void:
		sound("snow_boom", -10.0)
		puff(who.position, 22, 80.0, 2.8, Color("#f4faff"), 0.08)})
	leave(who, -2.8, 2.0)
