extends HeroRobot
## The robot rhino that turns into a tank with a drill. Its horn is the drill, its shoulders and thighs are the boxes over the tracks, its hump is the turret.
## It charges through everything; the tank dives under the streets and bursts out again.

## How long the pieces of a leg are, and from the ankle to the ground.
const LEG_A := 0.85
const LEG_B := 0.80
const HOOF := 0.34
## How high the heart is over the ground, as a rhino and as a tank.
const HIGH := 1.95
const LOW := 1.55
## The tracks: how far apart, the two ends, how round, how many links.
const TRACK := 1.36
const FRONT := 1.60
const BACK := -2.0
const ROUND := 0.50
const LINKS := 35
const SMALL: Array[String] = ["Aerial", "CanL", "CanR", "Dome", "Jaw", "EarL", "EarR", "Tail", "Neck", "Ribs"]

var _legs: Array[Array] = []
var _wheels: Array[Node3D] = []
var _track: MultiMesh
var _mound: MeshInstance3D
var _gait := 0.0
var _rolled := 0.0
## How far each track has run.
var _ran: Array[float] = [0.0, 0.0]
var _spin := 0.0
var _whirl := 0.0
var _sink := 0.0
var _was_fast := 0.0
## 1 = it has just stamped on the ground; before that it rises on its hind legs.
var _stamp := 0.0
var _rage := 0.0
var _open := 0.0
var _kick := 0.0
var _charge := 0.0
var _aim := 0.0
## How deep it is under the street, 0..1.
var _deep := 0.0
var _idle := 0.0


func build() -> void:
	_take("bot_rhino", {"Barrel": "Turret", "Dome": "Turret", "Aerial": "Turret", "Jaw": "Head", "EarL": "Head", "EarR": "Head"})
	for part: String in SMALL:
		(_parts[part] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for n in 4:
		_legs.append([_piece("bot_hoof", "LegA"), _piece("bot_hoof", "LegB"), _piece("bot_hoof", "Hoof", false)])
	for n in 10:
		_wheels.append(_piece("bot_hoof", "Roller", false))
	_mound = _piece("bot_hoof", "Mound", false)
	_mound.hide()
	_track = MultiMesh.new()
	_track.transform_format = MultiMesh.TRANSFORM_3D
	_track.mesh = CityKit.mesh("bot_hoof", "Link")
	_track.instance_count = LINKS * 2
	var node := MultiMeshInstance3D.new()
	node.multimesh = _track
	node.custom_aabb = AABB(Vector3(-3, -3, -4), Vector3(6, 6, 8))
	add_child(node)


func passenger() -> Vector3:
	return Vector3(0, lerpf(1.45, 1.75, shape) + _deep * 2.0, lerpf(0.3, -0.35, shape))


func leaves_as() -> float:
	return 1.0


## The cannon jumps back.
func fire() -> void:
	_kick = 1.0


func land(hard: float) -> void:
	_sink = clampf(hard / 40.0, 0.12, 0.6)


## Up on its hind legs and down.
func stamp() -> void:
	_stamp = 1.0
	_open = 1.0


func roar() -> void:
	_open = 1.0
	_rage = 1.0


func twirl() -> void:
	_rage = 1.0


func fresh() -> void:
	_fresh = true
	_sink = 0.6
	_open = 1.0
	_rage = 1.0


# --- the parts ---

## k of the way from a place of the animal to the place in the tank.
func _blend(name: String, k: float, from: Transform3D, size: float, bow := Vector3.ZERO, at := Vector3.INF, small := 1.0) -> void:
	var to := _rest[name] if at == Vector3.INF else at
	var turned := Basis(from.basis.get_rotation_quaternion().slerp(Quaternion.IDENTITY, k))
	_parts[name].transform = Transform3D(turned.scaled_local(Vector3.ONE * lerpf(size, small, k)), from.origin.lerp(to, k) + bow * sin(PI * k))


static func _at(x: float, y: float, z: float, a := 0.0, b := 0.0, c := 0.0) -> Transform3D:
	return Transform3D(Basis.from_euler(Vector3(a, b, c)), Vector3(x, y, z))


func fold() -> void:
	var breath := 0.02 * sin(_time * 2.2) * (1.0 - shape)
	_blend("Hull", _k(0.05, 0.6), _at(0, -0.42, -0.30), 0.66)
	_blend("Rear", _k(0.1, 0.7), _at(0, 0.06 + breath, -1.66, 0.18), 0.98, Vector3(0, 0.2, -0.5))
	_blend("Ribs", _k(0.1, 0.6), _at(0, 0, -0.2), 1.0 + breath, Vector3.ZERO, Vector3(0, -0.5, -0.4), 0.68)
	_blend("Glacis", _k(0.2, 0.75), _at(0, 0.12, 0.78, -0.12), 0.74, Vector3(0, 0.2, 0.3))
	# the head goes in first, then the drill takes its place
	var low := _charge * 0.42 + 0.12 * _rage
	var neck := _k(0.0, 0.5)
	var look := 0.22 * sin(_time * 0.8) * clampf(_idle, 0.0, 1.0)
	var nod := 0.05 * sin(_gait * TAU) * clampf(_was_fast / 12.0, 0.0, 1.0)
	var base := _at(0, 0.24 + breath, 1.18, 0.22 + low * 0.7 + nod, look * 0.5)
	_blend("Neck", neck, base, 1.0, Vector3.ZERO, Vector3(0, -0.35, 0.4), 0.55)
	var head := base * _at(0, 0.04, 0.72, -0.08 + low * 0.5 - 0.25 * _open * (1.0 - _charge), look * 0.6)
	_blend("Head", neck, head, 1.2, Vector3.ZERO, Vector3(0, -0.30, 0.0), 0.55)
	_parts["Jaw"].transform = Transform3D(Basis(Vector3.RIGHT, 0.5 * _open * (1.0 - neck)), _rest["Jaw"])
	for s: float in [-1.0, 1.0]:
		var ear := 0.25 * maxf(0.0, sin(_time * 1.7 + s * 2.0) - 0.7) * 3.0 - 0.7 * _charge
		_parts["EarL" if s < 0.0 else "EarR"].transform = Transform3D(Basis(Vector3.RIGHT, ear), _rest["EarL" if s < 0.0 else "EarR"])
	var horn := head * _at(0, 0.13, 1.50, -0.78 + 0.45 * _charge)
	_blend("Drill", _k(0.2, 0.8), horn, 0.74, Vector3(0, 0.25, 0.5))
	_parts["Drill"].basis = _parts["Drill"].basis * Basis(Vector3.BACK, _spin)
	# the hump and what is in it
	var hump := _k(0.25, 0.75)
	_blend("Turret", hump, _at(0, 0.40 + breath, 0.55, 0.14), 0.82, Vector3(0, 0.55, 0))
	_parts["Turret"].basis = _parts["Turret"].basis * Basis(Vector3.UP, _aim * _k(0.75, 1.0))
	var out := _k(0.6, 1.0)
	_parts["Barrel"].transform = Transform3D(Basis.from_scale(Vector3(1, 1, lerpf(0.45, 1.0, out))), _rest["Barrel"] + Vector3(0, 0, lerpf(-0.75, 0.0, out) - 0.55 * sin(_kick * PI) * _kick))
	_parts["Aerial"].transform = Transform3D(Basis.from_scale(Vector3(1, maxf(0.05, out), 1)), _rest["Aerial"])
	_parts["Dome"].position = _rest["Dome"] - Vector3(0, 0.30 * (1.0 - out), 0)
	for s: float in [-1.0, 1.0]:
		var side := "L" if s < 0.0 else "R"
		_blend("SkirtA" + side, _k(0.15, 0.7), _at(s * 1.00, 0.16 + breath + _heave[0 if s < 0.0 else 1] * 0.08, 1.00, 0.10), 0.85, Vector3(s * 0.7, 0.2, 0.2))
		_blend("SkirtB" + side, _k(0.25, 0.8), _at(s * 0.74, 0.42, -0.10, 0, 0, s * 0.42), 0.66, Vector3(s * 0.8, 0.3, 0))
		_blend("SkirtC" + side, _k(0.2, 0.75), _at(s * 0.96, 0.12 + _heave[2 if s < 0.0 else 3] * 0.08, -1.22, -0.08), 0.84, Vector3(s * 0.7, 0.2, -0.2))
		_blend("Deck" + side, _k(0.1, 0.7), _at(s * 0.33, 0.62 + breath, -0.85, -0.10, 0, s * -0.20), 0.62, Vector3(s * 0.3, 0.4, -0.2))
		_blend("Can" + side, _k(0.35, 0.9), _at(s * 0.40, 0.42, -1.55, -0.25), 0.62, Vector3(s * 0.4, 0.5, -0.3))
	_blend("Tail", _k(0.0, 0.4), _at(0, 0.42, -1.72, 0.25 + 0.2 * _charge, 0, 0.35 * sin(_time * 3.1)), 1.0, Vector3.ZERO, Vector3(0, -0.3, -1.4), 0.5)
	_turn_wheels()


var _heave := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])


func _turn_wheels() -> void:
	for n in 10:
		var s := -1.0 if n % 2 == 0 else 1.0
		var row := n / 2
		var k := _k(0.1 + 0.05 * row, 0.65 + 0.05 * row)
		var there := Vector3(s * TRACK, -LOW + 0.10 + ROUND - 0.05, lerpf(FRONT, BACK, row / 4.0))
		# the first and the last are the round joints of its shoulders and hips, the others wait between the ribs
		var here := Vector3(s * 1.02, -0.20, 1.0) if row == 0 else Vector3(s * 0.98, -0.20, -1.24) if row == 4 else Vector3(s * 0.42, 0.0, 0.5 - 0.45 * row)
		var size := lerpf(0.58 if row in [0, 4] else 0.5, 1.0, k)
		_wheels[n].transform = Transform3D(Basis(Vector3.RIGHT, _ran[n % 2] / 0.42).scaled_local(Vector3.ONE * size), here.lerp(there, k) + Vector3(s * 0.6, -0.1, 0) * sin(PI * k))
	# the links run out of the belly, one after the other
	var straight := FRONT - BACK
	var whole := straight * 2.0 + TAU * ROUND
	var mid := Vector3(0, -LOW + 0.05 + ROUND, 0)
	for n in LINKS * 2:
		var s := -1.0 if n % 2 == 0 else 1.0
		var nth := n / 2
		var k := _k(0.25 + 0.4 * nth / LINKS, 0.5 + 0.48 * nth / LINKS)
		var u := fposmod(whole * nth / LINKS - _ran[n % 2], whole)
		var p: Vector3
		var t: Vector3
		if u < straight:  # along the ground
			p = Vector3(0, -ROUND, BACK + u)
			t = Vector3.BACK
		elif u < straight + PI * ROUND:
			var a := (u - straight) / ROUND
			p = Vector3(0, -cos(a) * ROUND, FRONT + sin(a) * ROUND)
			t = Vector3(0, sin(a), cos(a))
		elif u < straight * 2.0 + PI * ROUND:
			p = Vector3(0, ROUND, FRONT - (u - straight - PI * ROUND))
			t = Vector3.FORWARD
		else:
			var a := (u - straight * 2.0 - PI * ROUND) / ROUND
			p = Vector3(0, cos(a) * ROUND, BACK - sin(a) * ROUND)
			t = Vector3(0, -sin(a), -cos(a))
		var away := Vector3.RIGHT.cross(t) * -1.0  # the outside of the track
		var basis_ := Basis(away.cross(t), away, t)
		var place := (Vector3(s * 0.30, -0.1, -0.2)).lerp(p + mid + Vector3(s * TRACK, 0, 0), k) + Vector3(s * 0.5, 0, 0) * sin(PI * k)
		_track.set_instance_transform(n, Transform3D(basis_.scaled_local(Vector3.ONE * lerpf(0.15, 1.0, k)), place))


## n = 0, 1 in front, 2, 3 behind; the even ones are left.
func _set_leg(n: int, sole: Vector3, lift: float) -> void:
	var s := -1.0 if n % 2 == 0 else 1.0
	var fore := n < 2
	var k := smoothstep(0.05, 0.6, shape)
	var a := Vector3(s * (0.84 if fore else 0.80), -0.14, 1.0 if fore else -1.24)
	var ankle := sole + Vector3(0, HOOF + 0.12 * lift, -0.12 * lift)
	var long := ankle - a
	if long.length() > LEG_A + LEG_B - 0.02:
		ankle = a + long.normalized() * (LEG_A + LEG_B - 0.02)
	var knee := _bend(a, ankle, LEG_A, LEG_B, Vector3(s * 0.12, 0, -0.6 if fore else 0.9))
	var down := Vector3(0, -1, -0.9 * lift).normalized()
	if k > 0.0:  # folded into the belly between the tracks
		var out := Vector3(s * 0.35, -0.2, 0) * sin(PI * k)
		var z := 1.05 if fore else -0.35
		a = a.lerp(Vector3(s * 0.45, -0.72, z), k) + out * 0.4
		knee = knee.lerp(Vector3(s * 0.45, -0.74, z - 0.60), k) + out
		ankle = ankle.lerp(Vector3(s * 0.45, -0.72, z - 1.05), k) + out
		down = down.slerp(Vector3(0, -0.2, -1).normalized(), k)
	var thick := lerpf(1.0, 0.62, k)
	var parts: Array = _legs[n]
	(parts[0] as Node3D).transform = Transform3D(_along((knee - a).normalized(), Vector3.BACK, thick), a)
	(parts[1] as Node3D).transform = Transform3D(_along((ankle - knee).normalized(), Vector3.BACK, thick), knee)
	(parts[2] as Node3D).transform = Transform3D(_along(down, Vector3.BACK if k < 0.5 else Vector3.DOWN, thick), ankle)


func pose(k: float, hanging := false) -> void:
	shape = k
	_rolled = 0.0
	fold()
	for n in 4:
		var s := -1.0 if n % 2 == 0 else 1.0
		var z: float = [1.30, 0.85, -1.15, -1.55][n]
		if hanging:
			_set_leg(n, Vector3(s * 0.95, -1.35, z + (0.5 if n < 2 else -0.5)), 0.7)
		else:
			_set_leg(n, Vector3(s * 0.90, -HIGH, z), 0.0)


# --- every frame ---

func show_at(delta: float, body: HeroBody) -> void:
	super(delta, body)
	shape = move_toward(shape, 1.0 if body.machine else 0.0, delta / CHANGE)
	_sink = maxf(0.0, _sink - delta * 1.6)
	_stamp = maxf(0.0, _stamp - delta * 1.9)
	_open = maxf(0.0, _open - delta * 0.9)
	_rage = maxf(0.0, _rage - delta * 0.9)
	_kick = maxf(0.0, _kick - delta * 2.4)
	_charge = lerpf(_charge, 1.0 if body.charging() else 0.0, 1.0 - exp(-9.0 * delta))
	_deep = move_toward(_deep, 1.0 if body.state == "dig" else 0.0, delta * (3.4 if body.state == "dig" else 7.0))
	var fast := body.fast()
	# the drill: always a little, and like mad where it has work
	var mad := 30.0 if body.state == "dig" or _rage > 0.0 or body.charging() else 22.0 if body.pound or body.machine and body.hold else 0.0
	_whirl = lerpf(_whirl, maxf(mad, minf(fast * 0.4, 14.0) if body.machine else fast * 0.12), 1.0 - exp(-5.0 * delta))
	_spin = wrapf(_spin + _whirl * delta, 0.0, TAU)
	_aim = lerp_angle(_aim, wrapf(body.view - body.turn, -PI, PI), 1.0 - exp(-7.0 * delta))
	_idle = minf(_idle + delta, 2.0) if fast < 0.6 and body.state == "ground" else maxf(0.0, _idle - delta * 4.0)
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
			middle = body.at + Vector3(0, 1.3, 0) + up * (HIGH - 0.35 - body.wide())
		"dig":
			pitch = lerpf(0.75, 0.0, smoothstep(0.1, 0.5, body.time))
		"air":
			pitch = clampf(-body.speed.y * 0.03, -0.95, 0.5) if body.machine and not body.pound else 1.15 if body.pound else clampf(-body.speed.y * 0.02, -0.5, 0.4)
		_:
			if body.machine:
				roll = -body.lean * 0.07 * clampf(fast / 20.0, 0.0, 1.0)
				pitch = clampf((_was_fast - fast) / maxf(delta, 0.001) * 0.0035, -0.10, 0.12)
				if body.state == "ground":
					var nose := body.city.ground(body.at.x + ahead.x * 2.0, body.at.z + ahead.z * 2.0, body.at.y + 1.8)
					var tail := body.city.ground(body.at.x - ahead.x * 2.0, body.at.z - ahead.z * 2.0, body.at.y + 1.8)
					if absf(nose - tail) < 3.0:
						pitch -= atan2(nose - tail, 4.0)
						middle.y += maxf(0.0, (nose + tail) / 2.0 - body.at.y) * 0.8
				else:
					middle.y -= 0.35 - 0.1 * sin(_time * 3.0)  # it swims
			else:
				roll = body.lean * 0.12
	_was_fast = fast
	if _stamp > 0.0 and not body.machine:  # up, then down on both front hooves
		pitch += -0.95 * smoothstep(1.0, 0.78, _stamp) * smoothstep(0.60, 0.72, _stamp) + 0.12 * smoothstep(0.6, 0.5, _stamp) * smoothstep(0.0, 0.4, _stamp)
	pitch -= 0.10 * sin(_kick * PI) * shape
	var turned := _stand(delta, up, ahead, roll, pitch, 16.0 if body.machine else 11.0)
	if _stamp > 0.5 or body.state == "dig" or body.machine and body.state == "air":
		_pitch = lerpf(_pitch, pitch, 1.0 - exp(-14.0 * delta))
	var bob := 0.0
	if body.state in ["ground", "wall"] and not body.machine:
		_gait = fposmod(_gait + fast * delta / (_stride(fast) * 0.9), 1.0)
		if fast > 1.0:
			bob = 0.10 * sin(_gait * TAU * 2.0 + 0.6)
			_pitch += 0.05 * sin(_gait * TAU + 1.0) * clampf(fast / 20.0, 0.0, 1.0)
	elif body.machine and body.state == "ground":
		bob = 0.02 * sin(_time * 47.0) * clampf(fast / 20.0, 0.2, 1.0)
	global_transform = Transform3D(turned * Basis(Vector3.BACK, _roll) * Basis(Vector3.RIGHT, _pitch), middle + _up * (bob - 0.45 * sin(_sink * PI)) - Vector3(0, 2.05 * smoothstep(0.0, 1.0, _deep), 0))
	# in a bend one track runs faster than the other
	for n in 2:
		var runs := body.speed.dot(body.front()) + body.lean * (6.0 if n == 0 else -6.0) * clampf(fast / 10.0, 0.0, 1.0) if body.machine else 0.0
		_ran[n] = fposmod(_ran[n] + runs * delta, 1000.0)
	fold()
	_run(body, fast)
	# the street swells over it
	_mound.visible = _deep > 0.05 and body.state == "dig"
	if _mound.visible:
		var size := smoothstep(0.0, 0.7, _deep) * (1.0 + 0.06 * sin(_time * 31.0))
		_mound.global_transform = Transform3D(Basis(Vector3.UP, body.turn) * Basis(Vector3.BACK, 0.05 * sin(_time * 37.0)).scaled_local(Vector3(0.95, 1.05 + 0.1 * sin(_time * 23.0), 1.15) * size), body.at)
	_fresh = false


func _run(body: HeroBody, fast: float) -> void:
	var moves := clampf(fast / 3.0, 0.0, 1.0)
	var gallop := smoothstep(8.0, 22.0, fast)
	var inverse := Basis(Vector3.RIGHT, -_pitch) * Basis(Vector3.BACK, -_roll)
	var floor_ := Vector3(0, -HIGH + 0.45 * sin(_sink * PI), 0)
	for n in 4:
		var s := -1.0 if n % 2 == 0 else 1.0
		var fore := n < 2
		var sole := Vector3(s * 0.90, 0, [1.30, 0.85, -1.15, -1.55][n])
		_heave[n] = 0.0
		if body.in_air() and body.state != "wall":
			var falling := smoothstep(6.0, -14.0, body.speed.y)
			sole = Vector3(s * 0.90, -1.35, (1.75 if fore else -2.0)).lerp(Vector3(s * 0.92, -1.62, 1.35 if fore else -1.0), falling)
			_set_leg(n, sole, 1.0 - falling)
			continue
		var right := 0.5 if s > 0.0 else 0.0
		var part := lerpf(right if fore else 0.5 - right, (0.0 if fore else 0.5) + (0.11 if s > 0.0 else 0.0), gallop)
		var a := _round(_gait + part, fast) * moves
		sole += Vector3(0, a.y * 0.55, clampf(a.x, -0.95, 0.95))
		_heave[n] = a.y
		var lift := a.y * 0.8
		if _stamp > 0.58 and fore:  # the front hooves are up
			_set_leg(n, Vector3(s * 0.85, -1.15, 1.75), 0.9)
			continue
		_set_leg(n, inverse * (sole + floor_), lift)
