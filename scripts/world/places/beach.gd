extends Place
## Holidays: one sunbathes on the towel in dark glasses, one swings in the hammock, one builds a sandcastle and cannot resist
## jumping on it, one gets a coconut on the head and then plays with it. A small crab runs about.

const SAND := Color("#f0cb84")
const SPOTS: Array[String] = ["nut", "castle", "towel", "hammock"]
const FALL := 9.0

## Who has which spot.
var _taken: Dictionary[String, Resident] = {}
var _shake := 0.0
var _ukulele: AudioStreamPlayer
var _crowns: Array[Node3D] = []
var _umbrella: Node3D
# the hammock: turned round the line between the two palms
var _hammock: Node3D
var _line := Vector3.RIGHT
var _swing := 0.0
var _swing_speed := 0.0
# the castle: how much of it there is
var _castle: Node3D
var _built := 0.0
var _shown := 0.0
var _flat := 0.0
var _old := 0.0
# the coconut: hangs, falls and rolls, is played with, or flies home
var _nut: Node3D
var _nut_home := Vector3.ZERO
var _nut_state := "hang"
var _nut_speed := Vector3.ZERO
var _nut_time := 0.0
var _nut_from := Vector3.ZERO
# the crab
var _crab: Node3D
var _crab_to := Vector3.ZERO
var _crab_wait := 1.0
var _crab_jump := 0.0


func _build() -> void:
	seats = 4
	guests = 4
	tall = 4.9
	_crowns = [node("Crown0"), node("Crown1")]
	_umbrella = node("Umbrella")
	_hammock = node("Hammock")
	_line = (point("tie1") - point("tie0")).normalized()
	_castle = node("Castle")
	_castle.hide()
	_nut = node("Coconut")
	_nut_home = _nut.position
	_crab = node("Crab")
	_crab_to = _crab.position
	_ukulele = loop("ukulele", -15.0)


func _live(delta: float) -> void:
	_shake = move_toward(_shake, 0.0, delta * 0.7)
	for i in 2:
		var wild := _shake * 0.16
		_crowns[i].rotation = Vector3(sin(_time * 1.1 + i * 2.0) * 0.035 + sin(_time * 17.0 + i) * wild, sin(_time * 0.7 + i) * 0.05,
			sin(_time * 1.4 + i * 1.3) * 0.045 + sin(_time * 14.0 + i) * wild)
	_umbrella.rotation = Vector3(sin(_time * 1.3) * 0.012 + sin(_time * 15.0) * _shake * 0.05, _umbrella.rotation.y + delta * _shake * 5.0, sin(_time * 0.9) * 0.012)
	_move_hammock(delta)
	_move_castle(delta)
	_move_nut(delta)
	_move_crab(delta)
	var busy := users().any(func(who: Resident) -> bool: return who.away)
	if busy != _ukulele.playing:
		_ukulele.playing = busy


func _tapped() -> void:
	_shake = 1.0
	_swing_speed += 1.6
	_crab_jump = 1.0
	sound("shake", -6.0, 1.1)
	for crown in _crowns:
		puff(crown.global_position + Vector3(0, -0.2, 0.3), 10, 80.0, 2.4, Color("#6cc44c"), 0.07, 1.5, Vector3.UP, -3.0)


func _here(what: String) -> bool:
	var who: Resident = _taken.get(what)
	return is_instance_valid(who) and who.toy == id


func _play(who: Resident, hurry: bool) -> void:
	for what: String in _taken.keys():
		if _taken[what] == who or not _here(what):
			_taken.erase(what)
	var free := SPOTS.filter(func(what: String) -> bool: return not _taken.has(what))
	var what: String = free[0] if hurry else free.pick_random()
	_taken[what] = who
	match what:
		"nut": _with_nut(who, hurry)
		"castle": _with_castle(who, hurry)
		"towel": _on_towel(who, hurry)
		"hammock": _in_hammock(who, hurry)


## On foot or, when the player waits, in one leap.
func _come(who: Resident, x: float, z: float, hurry: bool) -> void:
	if hurry:
		leap(who, map.free_near(spot(x, z)), 1.0, 0.6)
	else:
		walk(who, x, z)
	enter(who)


# --- the hammock ---

func _move_hammock(delta: float) -> void:
	_swing_speed += -_swing * 7.0 * delta
	_swing_speed *= exp(-(0.25 if _here("hammock") else 0.8) * delta)
	_swing += _swing_speed * delta
	_swing = clampf(_swing, -0.6, 0.6)
	_hammock.basis = Basis(_line, _swing)


func _in_hammock(who: Resident, hurry: bool) -> void:
	_come(who, -0.9, -0.6, hurry)
	var lying: Array = _data.points["lying"]
	var from := {"at": Vector3.ZERO, "yaw": 0.0}
	var yaw := atan2(-_line.x, -_line.z)  # the head towards the taller palm
	var long := randf_range(8.0, 12.0)
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			from.at = who.position
			from.yaw = who.rotation.y
		if time > 0.55 and time - delta <= 0.55:  # plump
			_swing_speed += 1.5
			sound("creak", -13.0)
		if time > 2.0 and int(time / 3.2) != int((time - delta) / 3.2):
			sound("coo", -13.0, who.pitch * 0.8)
		if absf(_swing) < 0.02 and absf(_swing_speed) < 0.7:
			_swing_speed += 0.35 * signf(_swing_speed)
		var t := clampf(time / 0.55, 0.0, 1.0)
		var swung := Basis(_line, _swing * t)
		who.position = (from.at as Vector3).lerp(_hammock.global_position + swung * Vector3(0, float(lying[1]) + 0.20, 0), t) + Vector3.UP * sin(t * PI) * 0.7
		who.basis = swung * Basis(Vector3.UP, lerp_angle(from.yaw, yaw, t))
		who.stance = "float" if t > 0.6 else "stand"
		who.eyes = "happy" if time < 1.6 else "sleep"
		return time > long})
	who.steps.append({"call": func() -> void:
		who.eyes = "open"
		who.quack()
		_swing_speed -= 1.2})
	leave(who, -0.7, -0.5, ["stretch", "wave"].pick_random())


# --- the towel under the umbrella ---

func _on_towel(who: Resident, hurry: bool) -> void:
	_come(who, 1.9, 1.35, hurry)
	var bed := point("towel")
	leap(who, bed, 0.5, 0.4)
	who.steps.append({"face": 0.15})
	who.steps.append({"call": func() -> void: _put_on_glasses(who)})
	who.steps.append(_lie(who, bed, "float", randf_range(3.5, 5.0)))
	who.steps.append(_roll(who, bed))
	who.steps.append(_lie(who, bed, "belly", randf_range(3.0, 4.5)))
	who.steps.append(_roll(who, bed))
	who.steps.append(_lie(who, bed, "float", randf_range(1.5, 3.0)))
	who.steps.append({"call": func() -> void: _take_off_glasses(who)})
	leave(who, 1.6, 1.8, "stretch")


func _lie(who: Resident, bed: Vector3, how: String, long: float) -> Dictionary:
	return {"act": func(time: float, delta: float) -> bool:
		who.stance = how
		who.eyes = "happy"
		who.position = bed + Vector3(0, (0.10 if how == "float" else 0.0) * smoothstep(0.0, 0.3, time), 0)
		if time > 1.0 and time - delta <= 1.0:
			sound("coo", -14.0, who.pitch * 1.1)
		return time > long}


## A lazy hop to the other side.
func _roll(who: Resident, bed: Vector3) -> Dictionary:
	return {"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			sound("boing", -20.0, 1.3)
		var t := clampf(time / 0.45, 0.0, 1.0)
		who.stance = "stand"
		who.wings = 0.6
		who.position = bed + Vector3(0, sin(t * PI) * 0.45, 0)
		return t >= 1.0}


## Dark glasses made to measure: right in front of the eyes.
func _put_on_glasses(who: Resident) -> void:
	var head := who.part("Head")
	var glasses := Node3D.new()
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color("#20222c")
	dark.roughness = 0.25
	var frame := StandardMaterial3D.new()
	frame.albedo_color = Color("#ff7a3c")
	head.add_child(glasses)
	var size := who.tall() / 1.6
	var eyes_at: Array[Vector3] = []
	for side: String in ["EyeL", "EyeR"]:
		var eye := who.part(side)
		var middle := eye.position if not eye is MeshInstance3D else eye.transform * (eye as MeshInstance3D).get_aabb().get_center()
		eyes_at.append(middle)
		for layer in 2:  # the frame, and the glass in front of it
			var glass := SphereMesh.new()
			glass.radius = (0.155 if layer == 0 else 0.13) * size
			glass.height = glass.radius * 2.0
			glass.radial_segments = 14
			glass.rings = 6
			glass.material = frame if layer == 0 else dark
			var lens := MeshInstance3D.new()
			lens.mesh = glass
			lens.position = middle + Vector3(middle.x * 0.10, 0.0, 0.05 + 0.02 * layer)
			lens.rotation.y = clampf(middle.x * 2.2, -0.7, 0.7)
			lens.scale = Vector3(1.0, 0.86, 0.35)
			glasses.add_child(lens)
	var bridge := BoxMesh.new()
	bridge.size = Vector3(eyes_at[0].distance_to(eyes_at[1]), 0.045, 0.03)
	bridge.material = frame
	var bar := MeshInstance3D.new()
	bar.mesh = bridge
	bar.position = (eyes_at[0] + eyes_at[1]) / 2.0 + Vector3(0, 0.05, 0.10)
	glasses.add_child(bar)
	who.carried = glasses
	sound("click", -10.0, 1.4)


func _take_off_glasses(who: Resident) -> void:
	if is_instance_valid(who.carried):
		who.carried.queue_free()
	who.carried = null


# --- the sandcastle ---

func _move_castle(delta: float) -> void:
	if _flat > 0.0:  # somebody has jumped on it: flat, and slowly gone
		_flat -= delta
		var wide := 1.25 + 0.15 * (1.0 - _flat / 2.2)
		_castle.scale = Vector3(wide, 0.13 * clampf(_flat / 0.7, 0.05, 1.0), wide)
		if _flat <= 0.0:
			_built = 0.0
			_shown = 0.0
	else:
		if not _here("castle") and _built > 0.0:  # left alone: the wind takes it
			_old += delta
			if _old > 9.0:
				_built = 0.0
		else:
			_old = 0.0
		_shown = move_toward(_shown, _built, delta * 1.6)
		var jelly := 1.0 + 0.10 * sin(_time * 22.0) * clampf((_built - _shown) * 5.0, 0.0, 1.0)
		_castle.scale = Vector3(lerpf(0.75, 1.0, _shown) / jelly, maxf(_shown, 0.01) * jelly, lerpf(0.75, 1.0, _shown) / jelly)
	_castle.visible = _shown > 0.02


func _with_castle(who: Resident, hurry: bool) -> void:
	_come(who, -0.6, 0.1, hurry)
	var middle := point("castle")
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		if _flat <= 0.0 and time > 0.2:
			_built = maxf(_built, 0.02)
			return true
		return false})
	# four sides, a piece from each
	for i in 4:
		var angle: float = [-1.5, -2.6, 2.7, 1.5][i]
		var at := middle + Vector3(sin(angle), 0, cos(angle)) * 1.05
		at.y = map.height_at(at)
		leap(who, at, 0.4, 0.4)
		who.steps.append({"act": func(time: float, delta: float) -> bool:
			who.rotation.y = lerp_angle(who.rotation.y, angle + PI, 1.0 - exp(-12.0 * delta))
			who.lean.x = 0.30 + 0.13 * sin(time * 17.0)
			who.wings = 0.40 + 0.35 * sin(time * 17.0)
			if time <= delta * 1.5:
				sound("dig", -11.0, 0.95 + i * 0.12)
				puff(middle + Vector3(sin(angle), 0.15, cos(angle)) * 0.6, 10, 60.0, 2.4, SAND, 0.06)
			if time > 0.75 and time - delta <= 0.75:
				_built = 0.25 * (i + 1)
				sound("click", -10.0, 0.8 + 0.2 * i)
			return time > 1.1})
	who.steps.append({"call": func() -> void:
		who.lean = Vector2.ZERO
		puff(middle + Vector3(0, 1.2, 0), 14, 90.0, 2.0, Color("#ffe27a"), 0.05)
		sound("success", -15.0)})
	leap(who, map.free_near(middle + Vector3(-0.5, 0, 1.2)), 0.3, 0.35)
	who.steps.append({"face": 0.0})
	who.steps.append({"trick": "admire"})
	# and now it cannot resist
	leap(who, middle + Vector3(0, 0.12, 0), 2.2, 0.85)
	who.steps.append({"call": func() -> void:
		_flat = 2.2
		sound("snow_boom", -12.0, 1.4)
		sound("boing", -8.0, 0.9)
		puff(middle + Vector3(0, 0.3, 0), 40, 75.0, 4.2, SAND, 0.09, 1.0)})
	who.steps.append({"wait": 0.7, "eyes": "happy"})
	who.steps.append({"trick": "shake"})
	leave(who, -0.3, 1.9, ["hop", "dance", "flap"].pick_random())


# --- the coconut ---

func _nut_to(state: String) -> void:
	_nut_state = state
	_nut_time = 0.0
	_nut_from = _nut.position


func _move_nut(delta: float) -> void:
	_nut_time += delta
	match _nut_state:
		"hang":
			_nut.position = _nut_home + _crowns[0].basis * Vector3(0, -0.3, 0.3) - Vector3(0, -0.3, 0.3)
			_nut.rotation = Vector3(0, 0, sin(_time * 2.0) * 0.12 + sin(_time * 19.0) * _shake * 0.3)
		"played":  # moved by the player; when it has been called away: down to the sand
			if not _here("nut"):
				_nut_speed = Vector3(0.5, 0, 0.5)
				_nut_to("free")
		"free":
			_nut_speed.y -= FALL * delta
			_nut.position += _nut_speed * delta
			_nut.rotation.x += _nut_speed.z * delta * 5.0
			var ground := map.height_at(_nut.global_position) + 0.19
			if _nut.position.y < ground:
				_nut.position.y = ground
				_nut_speed = Vector3(_nut_speed.x * 0.7, maxf(0.0, -_nut_speed.y * 0.5 - 0.3), _nut_speed.z * 0.7)
			if _nut_time > 2.5:
				_nut_to("home")
		"home":  # the palm wants it back
			var t := clampf(_nut_time / 0.9, 0.0, 1.0)
			_nut.position = _nut_from.lerp(_nut_home, t) + Vector3.UP * sin(t * PI) * 0.9
			_nut.rotation = Vector3(t * TAU, 0, 0)
			if t >= 1.0:
				_nut.rotation = Vector3.ZERO
				_shake = maxf(_shake, 0.45)
				sound("shake", -16.0, 1.4)
				_nut_to("hang")


func _with_nut(who: Resident, hurry: bool) -> void:
	var at := point("nutter")
	_come(who, at.x - position.x, at.z - position.z, hurry)
	who.steps.append({"face": -0.3})
	# looks up: what is rustling there?
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.lean.x = -0.22 * smoothstep(0.0, 0.3, time)
		if _nut_state != "hang":
			return time > 5.0
		_shake = maxf(_shake, 0.5)
		return time > 0.7})
	var drop := {"from": Vector3.ZERO}
	# bonk
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		who.lean.x = -0.22
		if time <= delta * 1.5:
			drop.from = _nut.position
			_nut_to("played")
			sound("whistle", -20.0, 1.6)
		var t := clampf(time / 0.42, 0.0, 1.0)
		_nut.position = (drop.from as Vector3).lerp(_over(who), t)
		_nut.position.y = lerpf((drop.from as Vector3).y, _over(who).y, t * t)
		return t >= 1.0})
	who.steps.append({"call": func() -> void:
		sound("boing", -6.0, 0.8)
		puff(who.position + Vector3(0, who.tall() + 0.2, 0), 9, 85.0, 2.2, Color("#ffd94a"), 0.07, 0.9, Vector3.UP, -3.0)})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:  # flat for a moment, and quite dizzy
		var squash := exp(-time * 5.0) * cos(time * 22.0) * 0.26
		who.scale = Vector3(1.0 + squash * 0.6, 1.0 - squash, 1.0 + squash * 0.6)
		who.eyes = "sleep" if time < 0.7 else "open"
		who.lean = Vector2(sin(time * 7.0), cos(time * 7.0)) * 0.10 * clampf(time * 3.0, 0.0, 1.0)
		var hop := 4.0 * 0.45 * clampf(time / 1.2, 0.0, 1.0) * (1.0 - clampf(time / 1.2, 0.0, 1.0))
		_nut.position = _over(who) + Vector3(0, hop, 0)
		_nut.rotation.z = time * 5.0
		return time > 1.2})
	who.steps.append({"call": func() -> void: who.scale = Vector3.ONE})
	# then it finds out that it is a ball
	for i in 5:
		var high := 0.7 + 0.22 * i
		var long := 0.62 + 0.09 * i
		who.steps.append({"act": func(time: float, delta: float) -> bool:
			if time <= delta * 1.5:
				sound("boing", -13.0, 1.0 + 0.12 * i)
			var t := clampf(time / long, 0.0, 1.0)
			who.eyes = "happy"
			who.wings = 0.35 + 0.35 * sin(t * PI)
			who.scale.y = 1.0 - 0.12 * maxf(0.0, 1.0 - time * 7.0)
			who.lean = Vector2(0.0, 0.10 * sin(t * TAU))
			_nut.position = _over(who) + Vector3(0, 4.0 * high * t * (1.0 - t), 0)
			_nut.rotation.x = t * TAU
			return t >= 1.0})
	who.steps.append({"call": func() -> void:
		who.scale = Vector3.ONE
		who.lean = Vector2.ZERO
		sound("jump", -9.0, 1.2)
		_nut_to("home")})
	leave(who, -2.0, 0.4, ["spin", "flap", "wave"].pick_random())


## Where the coconut touches the head, in this place.
func _over(who: Resident) -> Vector3:
	return who.position - position + Vector3(0, who.tall() * who.scale.y + 0.13, 0.03)


# --- the crab ---

## Sideways, of course. Jumps when the player taps, and runs away from penguins that come too close.
func _move_crab(delta: float) -> void:
	_crab_jump = move_toward(_crab_jump, 0.0, delta * 2.0)
	_crab_wait -= delta
	var way := _crab_to - _crab.position
	way.y = 0.0
	if way.length() > 0.05:
		_crab.position += way.normalized() * minf(way.length(), delta * (1.1 + _crab_jump * 2.0))
		_crab.rotation.z = sin(_time * 30.0) * 0.07
	else:
		_crab.rotation.z = 0.0
		if _crab_wait <= 0.0:
			_crab_wait = randf_range(1.5, 4.0)
			for tries in 6:
				var to := Vector3(randf_range(-2.0, 1.4), 0, randf_range(-1.7, 0.1))
				var clear := enclosure.residents.all(func(who: Resident) -> bool: return who.position.distance_to(position + to) > 0.9)
				if clear and map.is_free(position + to):
					_crab_to = to
					break
	_crab.position.y = map.height_at(position + _crab.position) + 0.45 * sin(_crab_jump * PI)
	_crab.rotation.y = clampf(way.x, -1.0, 1.0) * 0.25
