extends HeroRobot
## The robot gorilla that turns into a six-wheeled truck. It gallops on its fists, leaps over houses and comes down with both of them.

## How long the pieces of an arm and a leg are, and from the wrist to the knuckles.
const ARM_A := 1.30
const ARM_B := 1.35
const LEG_A := 0.95
const LEG_B := 0.85
const FIST := 0.68
const ANKLE := 0.24
## How high the heart is over the ground, as a gorilla and as a truck.
const HIGH := 2.05
const LOW := 1.80
const WHEEL := 0.70
const SMALL: Array[String] = ["GlassL", "GlassR", "StackL", "StackR", "Frame", "Jaw", "Gate", "Grille", "Board", "Floor", "ArchAL", "ArchAR"]
## Snow on the load bed: where and how big.
const LOAD: Array[Vector4] = [Vector4(-0.55, 0.45, -0.98, 0.95), Vector4(0.52, 0.42, -1.05, 1.0), Vector4(-0.5, 0.40, -1.95, 1.0), Vector4(0.55, 0.45, -2.0, 0.95),
	Vector4(-0.55, 0.42, -2.92, 0.95), Vector4(0.5, 0.40, -2.95, 1.0), Vector4(0.0, 1.0, -1.45, 0.95), Vector4(0.05, 0.98, -2.45, 0.9)]

## Left and right: [upper arm, lower arm, fist, fingers], [thigh, shin, foot].
var _arms: Array[Array] = []
var _legs: Array[Array] = []
var _wheels: Array[Node3D] = []
var _snow: Array[Node3D] = []
var _pads: Array[Node3D] = []
var _flames: Array[MeshInstance3D] = []
var _gait := 0.0
var _rolled := 0.0
var _steer := 0.0
var _up := Vector3.UP
var _ahead := Vector3.BACK
var _roll := 0.0
var _pitch := 0.0
var _sink := 0.0
var _was_fast := 0.0
var _push := 0.0
var _fresh := true
## 1 = just hit the ground with both fists.
var _slam := 0.0
var _open := 0.0
var _threw := 0.0
## Seconds it still beats its chest, and how long it has been standing.
var _proud := 0.0
var _idle := 0.0
var _beat := 0
var _turbo := 0.0


func build() -> void:
	_take("bot_gorilla", {"GlassL": "CabL", "GlassR": "CabR", "Jaw": "Head"})
	for part: String in SMALL:
		(_parts[part] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for s: String in ["L", "R"]:
		_arms.append([_piece("ArmA"), _piece("ArmB"), _piece("Fist" + s), _piece("Fingers", false)])
		_pads.append(_piece("Pad" + s))
		_legs.append([_piece("LegA"), _piece("LegB"), _piece("Foot", false)])
	for k in 6:
		_wheels.append(_piece("Wheel"))
	for k in LOAD.size():
		_snow.append(_piece("Snow", false))
	var fire_ := StandardMaterial3D.new()
	fire_.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fire_.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fire_.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	fire_.disable_fog = true
	fire_.vertex_color_use_as_albedo = true
	fire_.cull_mode = BaseMaterial3D.CULL_DISABLED
	var cone := _flame()
	for s in 2:
		var flame := MeshInstance3D.new()
		flame.mesh = cone
		flame.material_override = fire_
		flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		flame.position = Vector3(0.09 * (1.0 if s else -1.0), 1.72, -0.14)
		flame.rotation = Vector3(-0.35, 0, 0)
		_parts["StackR" if s else "StackL"].add_child(flame)
		_flames.append(flame)


func _piece(name: String, shadow := true) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = CityKit.mesh("bot_brute", name)
	_shine(part)
	if not shadow:
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part)
	return part


## A tongue of fire 1 m long, upwards.
static func _flame() -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for layer: Array in [[0.17, 1.0, Color(1.0, 0.36, 0.08, 0.8)], [0.10, 0.6, Color(1.0, 0.9, 0.5, 1.0)]]:
		for k in 8:
			var a := TAU * k / 8.0
			var b := TAU * (k + 1) / 8.0
			var r: float = layer[0]
			for p: Array in [[a, r * 0.6, 0.0, 1.0], [b, r * 0.6, 0.0, 1.0], [b, r, 0.3, 0.8], [a, r * 0.6, 0.0, 1.0], [b, r, 0.3, 0.8], [a, r, 0.3, 0.8], [a, r, 0.3, 0.8], [b, r, 0.3, 0.8], [a, 0.0, 1.0, 0.0]]:
				var color: Color = layer[2]
				color.a *= p[3]
				tool.set_color(color)
				tool.add_vertex(Vector3(cos(p[0]) * p[1], float(p[2]) * float(layer[1]), sin(p[0]) * p[1]))
	return tool.commit()


func passenger() -> Vector3:
	return Vector3(0, lerpf(1.35, 1.66, shape), lerpf(-0.35, 0.55, shape))


func leaves_as() -> float:
	return 0.0


func fire() -> void:
	_threw = 1.0


func land(hard: float) -> void:
	_sink = clampf(hard / 40.0, 0.12, 0.6)


## Both fists on the ground.
func slam() -> void:
	_slam = 1.0
	_open = 1.0
	_sink = 0.55


func roar() -> void:
	_open = 1.0


func twirl() -> void:
	_push = 1.0


func fresh() -> void:
	_fresh = true
	_sink = 0.6
	_slam = 1.0
	_proud = 1.9


# --- the parts ---

func fold() -> void:
	var breath := 0.02 * sin(_time * 2.4) * (1.0 - shape)
	_place("Torso", _k(0.05, 0.6), Vector3(0, 0.35, 0.10), Vector3(-0.50, 0, 0))
	_parts["Frame"].transform = Transform3D(Basis(Vector3.RIGHT, -0.45 * (1.0 - _k(0.1, 0.7))).scaled_local(Vector3(1, 1, lerpf(0.34, 1.0, _k(0.2, 0.8)))), Vector3(0, 0.42, -0.1).lerp(_rest["Frame"], _k(0.1, 0.7)))
	_place("Grille", _k(0.25, 0.8), Vector3(0, -0.42, 0.72), Vector3(0.55, 0, 0), 0.62, Vector3(0, -0.3, 0.5))
	_place("Floor", _k(0.2, 0.75), Vector3(0, 0.35, -0.2), Vector3(-0.5, 0, 0), 0.55)
	_place("Board", _k(0.3, 0.75), Vector3(0, 1.08, -0.15), Vector3(-0.50, 0, 0), 0.50, Vector3(0, 0.5, 0))
	_place("Gate", _k(0.4, 0.9), Vector3(0, -0.10, -1.60), Vector3(0.35, 0, 0), 0.50, Vector3(0, 0, -0.5))
	var hips := _k(0.1, 0.7)
	_parts["Hips"].transform = Transform3D(Basis(Vector3.RIGHT, -0.15 * (1.0 - hips)).scaled_local(Vector3.ONE * lerpf(1.05, 0.72, hips)), Vector3(0, -0.42, -1.10).lerp(Vector3(0, -0.62, -2.5), hips))
	# the head sinks between the shoulders and hides under the load
	var head := _k(0.05, 0.6)
	var look := (0.25 * sin(_time * 0.9) * clampf(_idle, 0.0, 1.0) * (1.0 if _proud <= 0.0 else 0.0)) * (1.0 - head)
	_parts["Head"].transform = Transform3D((Basis(Vector3.UP, look) * Basis(Vector3.RIGHT, (0.12 - 0.35 * _open) * (1.0 - head))).scaled_local(Vector3.ONE * lerpf(1.12, 0.60, head)), Vector3(0, 1.22 + breath, 1.15).lerp(Vector3(0, -0.02, -1.3), head) + Vector3(0, 0.25, 0) * sin(PI * head))
	_parts["Jaw"].transform = Transform3D(Basis(Vector3.RIGHT, 0.55 * _open * (1.0 - head)), _rest["Jaw"])
	for s: float in [-1.0, 1.0]:
		var side := "L" if s < 0.0 else "R"
		_place("Chest" + side, _k(0.15, 0.7), Vector3(s * 0.52, 0.42 + breath, 1.12), Vector3(1.02, s * 0.16, 0), 0.84, Vector3(s * 0.5, 0.2, 0.4))
		var heave := _shoulder(side) * (1.0 - _k(0.1, 0.5))
		_place("Cab" + side, _k(0.1, 0.65), Vector3(s * 0.60, 0.10 + breath, 0.22), Vector3(-0.42, 0, s * 0.10), 0.52, Vector3(s * 0.9, 0.35, 0))
		# the pads wait in the cab
		var pad := _k(0.0, 0.5)
		_pads[0 if s < 0.0 else 1].transform = Transform3D(Basis.from_euler(Vector3(-0.22, s * 0.12, s * -0.16) * (1.0 - pad)).scaled_local(Vector3.ONE * lerpf(1.18, 0.70, pad)), (Vector3(s * 1.34, 0.86 + breath, 0.70) + heave).lerp(Vector3(s * 0.55, 0.35, 0.8), pad) + Vector3(s * 0.3, 0.3, 0) * sin(PI * pad))
		_place("ArchA" + side, _k(0.3, 0.8), Vector3(s * 0.92, 0.02, -0.15), Vector3(-0.5, 0, s * -1.15), 0.62, Vector3(s * 0.6, 0, 0.3))
		_place("ArchB" + side, _k(0.35, 0.9), Vector3(s * 0.86, -0.18, -1.15), Vector3(-0.2, 0, s * -0.35), 0.46, Vector3(s * 0.6, 0.2, 0))
		_place("Stack" + side, _k(0.3, 0.75), Vector3(s * 0.62, 0.72, -0.42), Vector3(-0.85, 0, s * -0.22), 0.80, Vector3(s * 0.3, 0.5, 0))
		_place("BedA" + side, _k(0.25, 0.8), Vector3(s * 0.46, 0.98 + breath, -0.02), Vector3(-0.50, 0, s * 1.22), 0.80, Vector3(s * 0.7, 0.7, 0))
		_place("BedB" + side, _k(0.35, 0.9), Vector3(s * 0.44, 0.44, -0.98), Vector3(-0.50, 0, s * 1.12), 0.72, Vector3(s * 0.8, 0.5, -0.4))
	for k in _snow.size():
		var on := smoothstep(0.72 + 0.025 * k, 0.86 + 0.02 * k, shape) * (1.0 - 0.5 * clampf(_threw, 0.0, 1.0) * float(k > 5))
		_snow[k].visible = on > 0.02
		_snow[k].transform = Transform3D(Basis(Vector3(1, 0.4, 0.2).normalized(), k * 1.7 + _bump * 0.1).scaled(Vector3.ONE * maxf(0.02, on) * LOAD[k].w), Vector3(LOAD[k].x, LOAD[k].y + 0.05 * sin(_bump + k), LOAD[k].z))
	_turn_wheels()


var _bump := 0.0
var _heave := PackedFloat32Array([0.0, 0.0])


## The pads follow the arms a little.
func _shoulder(side: String) -> Vector3:
	return Vector3(0, 0.10, 0.10) * _heave[0 if side == "L" else 1]


func _turn_wheels() -> void:
	for n in 6:
		var s := -1.0 if n % 2 == 0 else 1.0
		var row := n / 2
		var k := _k(0.15 + 0.08 * row, 0.75 + 0.08 * row)
		var there := Vector3(s * 1.25, -LOW + WHEEL, [2.30, -1.45, -2.95][row])
		var here: Vector3 = [Vector3(s * 1.02, 0.78, -0.02), Vector3(s * 1.02, -0.42, -1.12), Vector3(s * 0.40, 0.18, -1.52)][row]
		var turn: Basis = [Basis(Vector3.UP, s * -0.2) * Basis(Vector3.RIGHT, -0.5), Basis.IDENTITY, Basis(Vector3.UP, PI / 2.0) * Basis(Vector3.BACK, -0.45)][row]
		var size: float = [0.62, 0.58, 0.55][row]
		var steer := Basis(Vector3.UP, _steer * (1.0 if row == 0 else -0.25 if row == 2 else 0.0))
		var now := Basis(turn.get_rotation_quaternion().slerp(steer.get_rotation_quaternion(), k)) * Basis(Vector3.RIGHT, _rolled)
		_wheels[n].transform = Transform3D(now.scaled_local(Vector3.ONE * lerpf(size, 1.0, k)), here.lerp(there, k) + Vector3(s * 0.7, 0, 0) * sin(PI * k))


static func _along(way: Vector3, up: Vector3, thick := 1.0) -> Basis:
	if absf(way.dot(up)) > 0.98:
		up = Vector3.UP if absf(way.y) < 0.9 else Vector3.BACK
	var side := up.cross(way).normalized()
	return Basis(side * thick, way.cross(side) * thick, way)


## A limb of two pieces from a to c; bow = where its joint goes. Gives the joint.
static func _bend(a: Vector3, c: Vector3, la: float, lb: float, bow: Vector3) -> Vector3:
	var way := c - a
	var far := clampf(way.length(), absf(la - lb) + 0.05, la + lb - 0.02)
	var along := way.normalized()
	var x := (la * la - lb * lb + far * far) / (2.0 * far)
	return a + along * x + bow.slide(along).normalized() * sqrt(maxf(0.0, la * la - x * x))


## hand = the knuckles, point = the way the fist looks.
func _set_arm(n: int, hand: Vector3, point: Vector3, front: Vector3) -> void:
	var s := -1.0 if n == 0 else 1.0
	var k := smoothstep(0.05, 0.65, shape)
	var a := Vector3(s * 1.26, 0.74, 0.72) + _shoulder("L" if n == 0 else "R")
	var wrist := hand - point * FIST
	var long := wrist - a
	if long.length() > ARM_A + ARM_B - 0.02:
		wrist = a + long.normalized() * (ARM_A + ARM_B - 0.02)
	var elbow := _bend(a, wrist, ARM_A, ARM_B, Vector3(s * 0.55, 0.1, -0.85))
	if k > 0.0:  # folded away between the wheels
		var out := Vector3(s * 0.8, -0.1, 0) * sin(PI * k)
		a = a.lerp(Vector3(s * 0.52, -0.80, 1.75), k) + out * 0.5
		elbow = elbow.lerp(Vector3(s * 0.52, -0.84, 0.47), k) + out
		wrist = wrist.lerp(Vector3(s * 0.52, -0.80, -0.86), k) + out
		point = point.slerp(Vector3(0, 0, -1), k) if point.dot(Vector3(0, 0, -1)) > -0.95 else Vector3(0, 0, -1)
	var thick := lerpf(1.0, 0.78, k)
	var parts: Array = _arms[n]
	(parts[0] as Node3D).transform = Transform3D(_along((elbow - a).normalized(), front, thick), a)
	(parts[1] as Node3D).transform = Transform3D(_along((wrist - elbow).normalized(), front, thick), elbow)
	var fist := Transform3D(_along(point.normalized(), front, thick), wrist)
	(parts[2] as Node3D).transform = fist
	(parts[3] as Node3D).transform = fist * Transform3D(Basis(Vector3.RIGHT, -0.15), Vector3(0, -0.02, 0.62))


func _set_leg(n: int, sole: Vector3, lift: float) -> void:
	var s := -1.0 if n == 0 else 1.0
	var k := smoothstep(0.1, 0.75, shape)
	var a := Vector3(s * 0.80, -0.44, -1.12)
	var ankle := sole + Vector3(0, ANKLE + 0.15 * lift, -0.1 * lift)
	var long := ankle - a
	if long.length() > LEG_A + LEG_B - 0.02:
		ankle = a + long.normalized() * (LEG_A + LEG_B - 0.02)
	var knee := _bend(a, ankle, LEG_A, LEG_B, Vector3(s * 0.45, 0.2, 0.9))
	var toes := Vector3(s * 0.18, -0.7 * lift, 1).normalized()
	if k > 0.0:
		var out := Vector3(s * 0.5, -0.15, 0) * sin(PI * k)
		a = a.lerp(Vector3(s * 0.52, -0.80, -1.45), k) + out * 0.5
		knee = knee.lerp(Vector3(s * 0.52, -0.82, -2.38), k) + out
		ankle = ankle.lerp(Vector3(s * 0.52, -0.80, -3.1), k) + out
		toes = toes.slerp(Vector3(0, 1, 0.1).normalized(), k)
	var thick := lerpf(1.0, 0.75, k)
	var parts: Array = _legs[n]
	(parts[0] as Node3D).transform = Transform3D(_along((knee - a).normalized(), Vector3.BACK, thick), a)
	(parts[1] as Node3D).transform = Transform3D(_along((ankle - knee).normalized(), Vector3.BACK, thick), knee)
	(parts[2] as Node3D).transform = Transform3D(_along(toes, Vector3.UP if k < 0.5 else Vector3.FORWARD, thick), ankle)


func pose(k: float, hanging := false) -> void:
	shape = k
	_rolled = 0.0
	fold()
	for n in 2:
		var s := -1.0 if n == 0 else 1.0
		if hanging:
			_set_arm(n, Vector3(s * 1.25, 2.9, 1.2), Vector3(0, 0.9, 0.45).normalized(), Vector3(0, -0.45, 0.9))
			_set_leg(n, Vector3(s * 1.0, -1.75, -0.75), 0.6)
		else:
			_set_arm(n, Vector3(s * (1.55 if n else 1.50), -HIGH, 1.55 if n else 1.15), Vector3.DOWN, Vector3.BACK)
			_set_leg(n, Vector3(s * 1.02, -HIGH, -1.15 if n else -0.9), 0.0)
	for flame in _flames:
		flame.hide()


# --- every frame ---

func show_at(delta: float, body: HeroBody) -> void:
	super(delta, body)
	shape = move_toward(shape, 1.0 if body.machine else 0.0, delta / CHANGE)
	_sink = maxf(0.0, _sink - delta * 1.6)
	_slam = maxf(0.0, _slam - delta * 1.7)
	_open = maxf(0.0, _open - delta * 0.9)
	_threw = maxf(0.0, _threw - delta * 1.1)
	_push = maxf(0.0, _push - delta * 0.7)
	_turbo = lerpf(_turbo, 1.0 if body.hold and body.machine else 0.0, 1.0 - exp(-7.0 * delta))
	var fast := body.fast()
	var standing := body.state == "ground" and fast < 0.6 and not body.machine and _slam <= 0.0
	_idle = _idle + delta if standing else 0.0
	if _idle > 6.0:
		_idle = 0.0
		_proud = 1.6
	if not standing and _slam <= 0.0 or body.machine:
		_proud = 0.0
	if standing:
		_proud = maxf(0.0, _proud - delta)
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
		"air":
			if body.machine:
				pitch = clampf(-body.speed.y * 0.012, -0.35, 0.4)
			elif body.pound:
				pitch = 0.45
			else:
				pitch = clampf(-body.speed.y * 0.022, -0.55, 0.45)
		_:
			if body.machine:
				roll = -body.lean * 0.13 * clampf(fast / 20.0, 0.0, 1.0)
				pitch = clampf((_was_fast - fast) / maxf(delta, 0.001) * 0.0035, -0.10, 0.12)
				if body.state == "ground":
					var nose := body.city.ground(body.at.x + ahead.x * 2.3, body.at.z + ahead.z * 2.3, body.at.y + 1.8)
					var tail := body.city.ground(body.at.x - ahead.x * 2.3, body.at.z - ahead.z * 2.3, body.at.y + 1.8)
					if absf(nose - tail) < 3.0:
						pitch -= atan2(nose - tail, 4.6)
						middle.y += maxf(0.0, (nose + tail) / 2.0 - body.at.y) * 0.8
				else:
					middle.y -= 0.35 - 0.1 * sin(_time * 3.0)  # it swims
			else:
				roll = body.lean * 0.14
	_was_fast = fast
	if _proud > 0.0:
		pitch -= 0.55 * smoothstep(0.0, 0.35, _proud) * (1.0 - _slam)
	if _fresh:
		_up = up
		_ahead = ahead
	_up = _up.slerp(up, 1.0 - exp(-11.0 * delta)) if _up.dot(up) > -0.98 else (_up + ahead * 0.1).normalized()
	_ahead = _ahead.slerp(ahead, 1.0 - exp(-(16.0 if body.machine else 11.0) * delta)) if _ahead.dot(ahead) > -0.98 else (_ahead + up.cross(ahead) * 0.3).normalized()
	_roll = lerpf(_roll, roll, 1.0 - exp(-7.0 * delta))
	_pitch = lerpf(_pitch, pitch, 1.0 - exp(-8.0 * delta))
	var z := _ahead.normalized()
	var x := _up.cross(z)
	x = x.normalized() if x.length() > 0.05 else global_basis.x.normalized()
	var turned := Basis(x, z.cross(x), z).orthonormalized()
	var bob := 0.0
	_gallop(delta, body, fast)
	if not body.machine and body.state in ["ground", "wall"] and fast > 1.0:
		bob = 0.13 * sin(_gait * TAU * 2.0 + 0.6)
		_pitch += 0.055 * sin(_gait * TAU + 1.0) * clampf(fast / 20.0, 0.0, 1.0)
	elif body.machine and body.state == "ground":
		bob = 0.025 * sin(_time * 43.0) * clampf(fast / 25.0, 0.0, 1.0) + 0.012 * sin(_time * 60.0)
	global_transform = Transform3D(turned * Basis(Vector3.BACK, _roll) * Basis(Vector3.RIGHT, _pitch), middle + _up * (bob - 0.5 * sin(_sink * PI)))
	_rolled = wrapf(_rolled + body.speed.dot(body.front()) * delta / WHEEL, 0.0, TAU) if body.machine else move_toward(_rolled, 0.0, delta * 9.0)
	_steer = lerpf(_steer, clampf(-body.lean * 0.5, -0.5, 0.5) if body.machine else 0.0, 1.0 - exp(-10.0 * delta))
	_bump += fast * delta * 1.5 if body.machine else 0.0
	fold()
	_limbs(body, fast)
	for k in 2:
		var on := maxf(_turbo, _push) * smoothstep(0.7, 1.0, shape)
		_flames[k].visible = on > 0.05
		_flames[k].scale = Vector3(1.3, (0.5 + 1.5 * on) * (1.0 + 0.2 * sin(_time * 51.0 + k * 2.0)), 1.3)
	_fresh = false


## How far one run of all four takes it.
func _stride(fast: float) -> float:
	return lerpf(2.6, 7.6, smoothstep(3.0, 26.0, fast))


func _gallop(delta: float, body: HeroBody, fast: float) -> void:
	if body.state in ["ground", "wall"] and not body.machine:
		_gait = fposmod(_gait + fast * delta / _stride(fast), 1.0)


## Where a hand or a foot is on its round: x = ahead of its place, y = how high.
func _round(part: float, fast: float) -> Vector2:
	var t := fposmod(part, 1.0)
	var duty := lerpf(0.62, 0.34, smoothstep(3.0, 26.0, fast))  # how long it stays on the ground
	var reach := _stride(fast) * duty / 2.0
	if t < duty:
		return Vector2(lerpf(reach, -reach, t / duty), 0.0)
	var u := (t - duty) / (1.0 - duty)
	return Vector2(lerpf(-reach, reach, smoothstep(0.0, 1.0, u)), sin(PI * u))


func _limbs(body: HeroBody, fast: float) -> void:
	var moves := clampf(fast / 3.0, 0.0, 1.0)
	var gallop := smoothstep(8.0, 22.0, fast)
	var inverse := Basis(Vector3.RIGHT, -_pitch) * Basis(Vector3.BACK, -_roll)
	var floor_ := Vector3(0, -HIGH + 0.5 * sin(_sink * PI), 0)
	for n in 2:
		var s := -1.0 if n == 0 else 1.0
		var hand := Vector3(s * (1.55 if n else 1.50), 0, 1.55 if n else 1.15)
		var foot := Vector3(s * 1.02, 0, -1.15 if n else -0.9)
		var point := Vector3.DOWN
		var front := Vector3.BACK
		var lift := 0.0
		_heave[n] = 0.0
		if body.state == "air" or body.in_air() and body.state != "wall":
			var falling := smoothstep(6.0, -14.0, body.speed.y)
			if body.pound:  # both fists high over the head
				hand = Vector3(s * 0.62, 2.75, 0.9)
				point = Vector3(s * -0.25, 0.95, 0.2).normalized()
				front = Vector3(0, -0.2, 1)
			else:
				hand = Vector3(s * 1.7, -1.5, -0.3).lerp(Vector3(s * 1.55, -1.45, 2.0), falling)
				point = Vector3(s * 0.2, -0.8, -0.6).normalized().slerp(Vector3(0, -0.85, 0.5).normalized(), falling)
			foot = Vector3(s * 0.98, -1.95, -1.9).lerp(Vector3(s * 1.05, -1.55, -0.5), falling)
			lift = 1.0 - falling
			_set_arm(n, hand, point, front)
			_set_leg(n, foot, lift)
			continue
		# on a walk crosswise, at a gallop first the hands, then the feet
		var a := _round(_gait + lerpf(0.5 * n, 0.10 * n, gallop), fast) * moves
		var b := _round(_gait + lerpf(0.5 * (1 - n), 0.52 + 0.10 * n, gallop), fast) * moves
		hand += Vector3(0, a.y * 0.75, clampf(a.x, -1.25, 1.25))
		foot += Vector3(0, b.y * 0.55, clampf(b.x, -1.0, 1.1))
		lift = b.y * 0.8
		point = (Vector3.DOWN + Vector3(0, 0, 0.35 * a.y)).normalized()
		_heave[n] = a.y
		if _slam > 0.0:  # the fists lie where they hit
			var k := smoothstep(0.0, 0.35, _slam)
			hand = hand.lerp(Vector3(s * 0.85, 0.0, 2.15), k)
			foot = foot.lerp(Vector3(s * 1.15, 0, -0.9), k)
		hand = inverse * (hand + floor_)
		foot = inverse * (foot + floor_)
		point = inverse * point
		if _proud > 0.0 and _slam <= 0.0:  # it beats its chest
			var k := smoothstep(0.0, 0.25, _proud)
			var t := sin(_time * 21.0 + n * PI)
			var beat := Vector3(s * (0.55 + 0.12 * t), 0.25 + 0.1 * t, 1.75 + 0.5 * maxf(0.0, t))
			hand = hand.lerp(beat, k)
			point = point.slerp(Vector3(s * -0.85, 0.15, -0.5).normalized(), k)
			front = front.slerp(Vector3.UP, k)
			_open = maxf(_open, 0.8)
		_set_arm(n, hand, point, front)
		_set_leg(n, foot, lift)
	if _proud > 0.0 and _slam <= 0.0:
		if _beat == 0:
			_beat = 1
			noise.emit("robot_chest")
	else:
		_beat = 0
