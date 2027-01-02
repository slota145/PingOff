extends HeroRobot
## The robot tiger that turns into a motorcycle. It gallops faster than all others and pounces three times in a row; the motorcycle rides up walls and over the water.
## The halves of its wheels are the joints of shoulders and hips, its head is the front of the motorcycle, and the blades of light on its back can be thrown.

const LEG_A := 0.80
const LEG_B := 0.75
const PAW := 0.28
## How high the heart is over the ground, as a tiger and as a motorcycle.
const HIGH := 1.60
const LOW := 1.25
const SEGS := 6
const SMALL: Array[String] = ["HandleL", "HandleR", "Screen", "PipeL", "PipeR", "BladeAL", "BladeAR", "BladeBL", "BladeBR", "Jaw", "End", "KeelL", "KeelR", "ForkL", "ForkR", "ArmL", "ArmR"]

## What is hidden deep inside the other shape is not drawn at all.
const ONLY_BIKE: Array[String] = ["HandleL", "HandleR", "Screen", "Guard", "ForkL", "ForkR", "ArmL", "ArmR", "Engine"]
const ONLY_TIGER: Array[String] = ["Chest", "Rump", "Neck", "Jaw", "End"]

var _legs: Array[Array] = []
var _tail: Array[Node3D] = []
var _gait := 0.0
var _rolled := 0.0
var _steer := 0.0
var _flex := 0.0
var _was_fast := 0.0
var _idle := 0.0
var _open := 0.0
var _rage := 0.0
var _sink := 0.0
## 1 = its blades have just flown away; they grow again.
var _gone := 0.0
var _flip := 0.0
var _rear_up := 0.0
var _reach := 0.0
var _heave := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])


func build() -> void:
	_take("bot_tiger", {})
	for name: String in ["Chest", "Rump", "Neck", "Head", "Jaw", "End"]:
		_parts[name] = _piece("bot_paw", name)
	for n in SEGS:
		_tail.append(_piece("bot_paw", "Seg", false))
	for n in 4:
		_legs.append([_piece("bot_paw", "LegA"), _piece("bot_paw", "LegB"), _piece("bot_paw", "Paw", false)])
	for part: String in SMALL:
		(_parts[part] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## One rides on the motorcycle and hides inside the tiger.
func pilot() -> Vector3:
	return Vector3(0, 0.62, -0.50) if shape > 0.75 else Vector3.INF


func passenger() -> Vector3:
	return Vector3(0, lerpf(0.95, 0.85, shape), lerpf(0.0, -1.35, shape))


func leaves_as() -> float:
	return 1.0


func fire() -> void:
	_gone = 1.0
	_open = 1.0


func land(hard: float) -> void:
	_sink = clampf(hard / 40.0, 0.12, 0.6)


func roar() -> void:
	_open = 1.0
	_rage = 1.0


## Head over heels.
func twirl() -> void:
	_flip = 1.0


func fresh() -> void:
	_fresh = true
	_sink = 0.6
	_open = 1.0
	_rage = 1.0


# --- the parts ---

func fold() -> void:
	var breath := 0.02 * sin(_time * 2.4) * (1.0 - shape)
	# the spine bends like that of a cat: the front half and the back half each have their own place
	var chest := _at(0, 0.05 + breath, 0.35, _flex * 0.30)
	var rump := _at(0, 0.05, -0.68, -_flex * 0.42)
	var look := 0.30 * sin(_time * 0.7) * clampf(_idle - 0.5, 0.0, 1.0)
	var neck := chest * _at(0, 0.16, 0.78, -0.30 - _flex * 0.16 + 0.10 * _reach, look * 0.5)
	var head := neck * _at(0, 0.06, 0.56, 0.34 - 0.22 * _open - _flex * 0.12, look * 0.6, 0.08 * sin(_time * 0.9) * clampf(_idle, 0.0, 1.0))
	var inner := _k(0.05, 0.6)
	_blend("Chest", inner, chest, 1.0, Vector3.ZERO, Vector3(0, 0.22, 0.40), 0.50)
	_blend("Rump", inner, rump, 1.0, Vector3.ZERO, Vector3(0, 0.34, -0.55), 0.46)
	_blend("Neck", _k(0.1, 0.65), neck, 1.0, Vector3.ZERO, Vector3(0, 0.50, 0.95), 0.70)
	# the head comes down between the handlebars: its eyes are the lamps
	var nose := _k(0.15, 0.75)
	var steer := Basis(Vector3.UP, _steer)
	_blend("Head", nose, head, 1.0, Vector3(0, 0.3, 0.2), Vector3(0, 0.72, 1.12), 0.86)
	_parts["Head"].basis = _parts["Head"].basis * Basis(Vector3.RIGHT, 0.16 * nose)
	_parts["Jaw"].transform = _parts["Head"].transform * _at(0, -0.20, 0.28, 0.72 * _open * (1.0 - nose))
	# the wheels: two halves on the joints of the legs, closed to a wheel on the motorcycle
	for n in 2:
		var s := -1.0 if n == 0 else 1.0
		var side := "L" if n == 0 else "R"
		var shoulder := chest * _at(s * 0.60, -0.04 + _heave[n] * 0.06, 0.34)
		var hip := rump * _at(s * 0.56, 0.02 + _heave[n + 2] * 0.06, -0.60)
		_blend("WheelF" + side, _k(0.1, 0.72), shoulder, 0.44, Vector3(s * 0.9, 0.1, 0.5))
		_blend("WheelB" + side, _k(0.15, 0.78), hip, 0.46, Vector3(s * 0.9, 0.1, -0.5))
		_parts["WheelF" + side].basis = steer * _parts["WheelF" + side].basis * Basis(Vector3.RIGHT, _rolled)
		_parts["WheelB" + side].basis = _parts["WheelB" + side].basis * Basis(Vector3.RIGHT, _rolled)
		_blend("Fork" + side, _k(0.15, 0.75), chest * _at(s * 0.22, 0.0, 0.2, 0.9), 0.42, Vector3(s * 0.4, 0, 0.4))
		_blend("Arm" + side, _k(0.15, 0.75), rump * _at(s * 0.22, 0.0, -0.3), 0.50, Vector3(s * 0.4, 0, -0.4))
		_blend("Flank" + side, _k(0.2, 0.7), chest * _at(s * 0.55, 0.16, 0.16, 0.25, 0, s * 0.10), 0.74, Vector3(s * 0.7, 0.3, 0.2))
		_blend("Keel" + side, _k(0.25, 0.8), _at(s * 0.34, -0.22, -0.20, 0, 0, s * 0.25), 0.52, Vector3(s * 0.6, -0.3, 0))
		_blend("Pipe" + side, _k(0.3, 0.85), rump * _at(s * 0.36, 0.36, -0.22, -0.20), 0.62, Vector3(s * 0.6, 0.3, -0.2))
		_blend("Handle" + side, _k(0.55, 0.95), chest * _at(s * 0.1, 0.15, 0.3), 0.35, Vector3(0, 0.3, 0))
		var grown := clampf(1.0 - _gone * 1.35, 0.03, 1.0)
		var flare := 1.0 + 0.10 * _rage + 0.04 * sin(_time * 9.0 + s)
		_blend("BladeA" + side, _k(0.2, 0.75), chest * _at(s * 0.47, 0.44, 0.12, 0.05 - 0.25 * _rage, 0, s * -0.22), 1.05, Vector3(s * 0.5, 0.5, 0))
		_blend("BladeB" + side, _k(0.3, 0.85), rump * _at(s * 0.40, 0.42, 0.10, -0.30 - 0.25 * _rage, 0, s * -0.20), 1.0, Vector3(s * 0.6, 0.4, 0))
		_parts["BladeA" + side].scale *= Vector3(1, 1, 1) * grown * flare
		_parts["BladeB" + side].scale *= Vector3(1, 1, 1) * grown * flare
	_blend("Engine", _k(0.1, 0.65), _at(0, -0.12, -0.22), 0.58)
	_blend("Tank", _k(0.15, 0.7), chest * _at(0, 0.40, 0.10), 0.88, Vector3(0, 0.4, 0))
	_blend("Seat", _k(0.2, 0.75), rump * _at(0, 0.40, 0.22), 0.72, Vector3(0, 0.5, 0))
	_blend("Tail", _k(0.2, 0.8), rump * _at(0, 0.42, -0.58, 0.35), 0.62, Vector3(0, 0.4, -0.3))
	_blend("Screen", _k(0.5, 0.95), chest * _at(0, 0.1, 0.2), 0.35, Vector3(0, 0.5, 0), _rest["Screen"] + Vector3(0, 0.26, -0.14))
	_blend("Guard", _k(0.3, 0.85), chest * _at(0, 0.0, 0.3), 0.40, Vector3(0, 0.3, 0.3))
	_parts["Guard"].basis = steer * _parts["Guard"].basis
	for name in ONLY_BIKE:
		_parts[name].visible = shape > 0.02
	for name in ONLY_TIGER:
		_parts[name].visible = shape < 0.98
	for part in _tail:
		part.visible = shape < 0.98
	for leg: Array in _legs:
		for part: Node3D in leg:
			part.visible = shape < 0.98
	# the tail
	var lash := 0.22 + 0.20 * _rage
	var link := rump * _at(0, 0.16, -1.16, 0.55 - 0.45 * clampf(_was_fast / 30.0, 0.0, 1.0))
	var away := _k(0.0, 0.45)
	for n in SEGS:
		link = link * _at(0, 0, 0, (-0.34 if n > 1 else 0.10) * (1.0 - 0.6 * clampf(_was_fast / 30.0, 0.0, 1.0)), lash * sin(_time * 2.6 - n * 0.75))
		_hide_in(_tail[n], link, away)
		link = link * _at(0, 0, -0.34)
	_hide_in(_parts["End"], link, away)


func _hide_in(part: Node3D, from: Transform3D, k: float) -> void:
	part.transform = Transform3D(from.basis.scaled_local(Vector3.ONE * lerpf(1.0, 0.12, k)), from.origin.lerp(Vector3(0, 0.62, -1.3), k))


## n = 0, 1 in front, 2, 3 behind; the even ones are left.
func _set_leg(n: int, sole: Vector3, lift: float) -> void:
	var s := -1.0 if n % 2 == 0 else 1.0
	var fore := n < 2
	var k := smoothstep(0.0, 0.55, shape)
	var a := _at(0, 0.05, 0.35, _flex * 0.30) * Vector3(s * 0.46, -0.06, 0.34) if fore else _at(0, 0.05, -0.68, -_flex * 0.42) * Vector3(s * 0.42, 0.0, -0.60)
	var ankle := sole + Vector3(0, PAW + 0.10 * lift, -0.14 * lift)
	var long := ankle - a
	if long.length() > LEG_A + LEG_B - 0.02:
		ankle = a + long.normalized() * (LEG_A + LEG_B - 0.02)
	var knee := _bend(a, ankle, LEG_A, LEG_B, Vector3(s * 0.10, 0, -0.8 if fore else 0.9))
	var down := Vector3(0, -1, -1.1 * lift).normalized()
	if k > 0.0:  # folded under the tank and the seat
		var out := Vector3(s * 0.40, 0.0, 0) * sin(PI * k)
		var z := 0.70 if fore else -0.15
		a = a.lerp(Vector3(s * 0.15, 0.10, z), k) + out * 0.4
		knee = knee.lerp(Vector3(s * 0.15, 0.12 if fore else 0.40, z - 0.50), k) + out
		ankle = ankle.lerp(Vector3(s * 0.15, 0.0 if fore else 0.50, z - 0.85), k) + out
		down = down.slerp(Vector3(0, -0.2, -1).normalized(), k)
	var thick := lerpf(1.0, 0.42, k)
	var parts: Array = _legs[n]
	(parts[0] as Node3D).transform = Transform3D(_along((knee - a).normalized(), Vector3.BACK, thick), a)
	(parts[1] as Node3D).transform = Transform3D(_along((ankle - knee).normalized(), Vector3.BACK, thick), knee)
	(parts[2] as Node3D).transform = Transform3D(_along(down, Vector3.BACK if k < 0.5 else Vector3.DOWN, thick), ankle)


func pose(k: float, hanging := false) -> void:
	shape = k
	_open = 0.45 if k < 0.5 else 0.0
	_flex = -0.5 if hanging else 0.0
	fold()
	for n in 4:
		var s := -1.0 if n % 2 == 0 else 1.0
		var z: float = [1.05, 0.50, -1.15, -1.75][n]
		if hanging:
			_set_leg(n, Vector3(s * 0.55, -1.25, z + (0.6 if n < 2 else -0.5)), 0.8)
		else:
			_set_leg(n, Vector3(s * 0.52, -HIGH, z), 0.0)


# --- every frame ---

func show_at(delta: float, body: HeroBody) -> void:
	super(delta, body)
	shape = move_toward(shape, 1.0 if body.machine else 0.0, delta / CHANGE)
	_sink = maxf(0.0, _sink - delta * 1.8)
	_open = maxf(0.0, _open - delta * 1.1)
	_rage = maxf(0.0, _rage - delta * 0.9)
	_gone = maxf(0.0, _gone - delta * 0.95)
	_flip = maxf(0.0, _flip - delta * 1.45)
	var fast := body.fast()
	_idle = minf(_idle + delta, 2.0) if fast < 0.6 and body.state == "ground" else maxf(0.0, _idle - delta * 4.0)
	_steer = lerpf(_steer, -body.lean * 0.30 * shape, 1.0 - exp(-8.0 * delta))
	_reach = move_toward(_reach, 1.0 if body.pouncing() else 0.0, delta * 5.0)
	var high := lerpf(HIGH, LOW, smoothstep(0.1, 0.9, shape))
	var up := Vector3.UP
	var ahead := body.front()
	var middle := body.at + Vector3(0, high, 0)
	var roll := 0.0
	var pitch := 0.0
	match body.state:
		"wall":
			up = body.wall
			ahead = body.speed.normalized() if fast > 2.0 else _ahead.slide(up).normalized()
			if ahead.length() < 0.5:
				ahead = Vector3.UP
			middle = body.at + Vector3(0, 1.3, 0) + up * (high - 0.35 - body.wide())
		"swim":
			middle.y = HeroCity.SEA + 0.35 + 0.08 * sin(_time * 3.0)
			pitch = -0.12
		"air":
			pitch = clampf(-body.speed.y * 0.022, -0.6, 0.5)
			roll = body.lean * 0.3
		_:
			if body.machine:
				roll = body.lean * 0.62 * clampf(fast / 22.0, 0.0, 1.0)  # deep into the bend
				var nose := maxf(body.city.ground(body.at.x + ahead.x * 1.8, body.at.z + ahead.z * 1.8, body.at.y + 1.8), HeroCity.SEA)
				var tail := maxf(body.city.ground(body.at.x - ahead.x * 1.8, body.at.z - ahead.z * 1.8, body.at.y + 1.8), HeroCity.SEA)
				if absf(nose - tail) < 3.0:
					pitch -= atan2(nose - tail, 3.6)
					middle.y += maxf(0.0, (nose + tail) / 2.0 - body.at.y) * 0.8
			else:
				roll = body.lean * 0.20
	# the front wheel comes up when it shoots off
	var pull := (fast - _was_fast) / maxf(delta, 0.001)
	_rear_up = lerpf(_rear_up, 1.0 if body.machine and body.state == "ground" and pull > 22.0 and fast > 6.0 else 0.0, 1.0 - exp(-(7.0 if pull > 22.0 else 3.0) * delta))
	_was_fast = fast
	pitch -= 0.42 * _rear_up * shape
	middle += up * 0.45 * _rear_up * shape
	var turned := _stand(delta, up, ahead, roll, pitch, 16.0 if body.machine else 13.0)
	var bob := 0.0
	var flex := 0.0
	if body.state in ["ground", "wall", "swim"] and not body.machine:
		_gait = fposmod(_gait + fast * delta / (_stride(fast) * 1.05), 1.0)
		if fast > 1.0:
			var gallop := smoothstep(10.0, 26.0, fast)
			bob = (0.05 + 0.16 * gallop) * sin(_gait * TAU * (2.0 - gallop) + 0.6)
			flex = gallop * sin(_gait * TAU + 2.2)
	elif not body.machine and body.state == "air":
		flex = -0.7 if body.pouncing() else -0.35
	_flex = lerpf(_flex, flex, 1.0 - exp(-14.0 * delta))
	var over := -TAU * smoothstep(0.0, 1.0, 1.0 - _flip) if _flip > 0.0 else 0.0
	global_transform = Transform3D(turned * Basis(Vector3.BACK, _roll) * Basis(Vector3.RIGHT, _pitch + over), middle + _up * (bob - 0.40 * sin(_sink * PI)))
	_rolled = wrapf(_rolled + (fast * delta / 0.8 if body.machine else 0.0), 0.0, TAU)
	fold()
	_run(body, fast)
	_fresh = false


func _run(body: HeroBody, fast: float) -> void:
	if shape > 0.98:
		for n in 4:
			_set_leg(n, Vector3.ZERO, 0.0)
		return
	var moves := clampf(fast / 3.0, 0.0, 1.0)
	var gallop := smoothstep(10.0, 26.0, fast)
	var inverse := Basis(Vector3.RIGHT, -_pitch) * Basis(Vector3.BACK, -_roll)
	var floor_ := Vector3(0, -HIGH + 0.40 * sin(_sink * PI), 0)
	for n in 4:
		var s := -1.0 if n % 2 == 0 else 1.0
		var fore := n < 2
		_heave[n] = 0.0
		if body.in_air() and body.state != "wall":  # stretched out with its claws ahead, then ready to land
			var falling := smoothstep(4.0, -14.0, body.speed.y) * (1.0 - _reach)
			var sole := Vector3(s * 0.50, -0.55 if fore else -0.95, 2.05 if fore else -2.35).lerp(Vector3(s * 0.52, -1.45, 1.25 if fore else -0.75), falling)
			_set_leg(n, sole, 1.0 - falling)
			continue
		var sole := Vector3(s * 0.50, 0, [1.05, 0.50, -1.15, -1.75][n] if moves < 0.05 else lerpf([1.05, 0.50, -1.15, -1.75][n], 0.80 if fore else -1.40, moves))
		var right := 0.5 if s > 0.0 else 0.0
		var part := lerpf(right if fore else 0.5 - right, (0.0 if fore else 0.45) + (0.10 if s > 0.0 else 0.0), gallop)
		var a := _round(_gait + part, fast) * moves
		sole += Vector3(0, a.y * lerpf(0.35, 0.60, gallop), clampf(a.x, -1.15, 1.15))
		_heave[n] = a.y
		_set_leg(n, inverse * (sole + floor_), a.y * 0.9)
