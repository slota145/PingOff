extends Buddy
## A little crab: scuttles sideways, clicks its claws, digs itself into the snow so that only the eyes look out. Tapped: plays the drums
## or dances.

const UPPER := 0.070
const LOWER := 0.088
const STRIDE := 0.17

var _stalks: Array[Limb] = []
var _arms: Array[Limb] = []
var _fores: Array[Limb] = []
var _claws: Array[Limb] = []
var _pinches: Array[Limb] = []
var _legs: Array[Node3D] = []
var _shins: Array[Node3D] = []
var _hips: Array[Vector3] = []
var _feet: Array[Vector3] = []
## Where the face looks, while rotation.y is the way it goes.
var _facing := 0.0
var _side := 1.0
var _tricks := 0


func setup() -> void:
	radius = 0.36
	tall = 0.5
	gait = 0.75
	super()
	_facing = rotation.y


func parts() -> void:
	for side: String in ["L", "R"]:
		_stalks.append(limb("Stalk" + side))
		_arms.append(limb("Arm" + side))
		_fores.append(limb("Fore" + side))
		_claws.append(limb("Claw" + side))
		_pinches.append(limb("Pinch" + side))
		for i in 3:
			_legs.append(model.find_child("Leg%d%s" % [i + 1, side]))
			_shins.append(model.find_child("Shin%d%s" % [i + 1, side]))
			var hip := _legs[-1].position
			_hips.append(hip)
			var down := body.rest.origin.y + hip.y - 0.02
			var out := minf(0.10, sqrt(maxf(0.0, 0.150 * 0.150 - down * down)))
			_feet.append(Vector3(hip.x + signf(hip.x) * out, 0.004, hip.z * 1.45))


func whim() -> void:
	var roll := randf()
	if roll < 0.26:
		begin("dig", randf_range(6.0, 11.0))
	elif roll < 0.40:
		begin("click", 2.4)
	elif roll < 0.50:
		begin("dance", 3.2)
	elif roll < 0.64 and visit():
		pass
	else:
		rest_somewhere("look", 3.0)


func doze() -> void:
	go_and(nook(enclosure.map.land_at(position)), gait, "dig", randf_range(18.0, 30.0))


func trick() -> void:
	_tricks += 1
	if _tricks % 2 == 1:
		begin("drum", 3.6)
	else:
		begin("dance", 3.8)


func facing() -> float:
	return _facing


func pose(delta: float) -> void:
	var bob := sin(time * 2.6)
	body.to_shift.y = -0.012 + bob * 0.004
	for i in 2:
		var s := 1.0 - 2.0 * i
		_stalks[i].to_turn = Vector3(_gaze.y + 0.06 * sin(time * 1.9 + i), _gaze.x * 0.5, 0.06 * sin(time * 1.4 + i * 2.0) - _gaze.x * 0.12)
		_arms[i].to_turn.z = s * (0.05 * sin(time * 2.6 + i))
		_claws[i].to_turn.z = s * 0.06 * sin(time * 1.7 + i * 1.3)
		_pinches[i].to_turn.z = -s * 0.32 * maxf(0.0, sin(time * 2.1 + i * 2.2) - 0.6) * 2.5
	if going():
		if pace < 0.3:  # the side that shows more of the face
			_side = 1.0 if cos(rotation.y + PI / 2.0) > cos(rotation.y - PI / 2.0) else -1.0
		_facing = lerp_angle(_facing, rotation.y + _side * PI / 2.0, 1.0 - exp(-9.0 * delta))
		body.to_shift.y += absf(sin(walked / STRIDE * TAU)) * 0.014
		body.to_turn.z = 0.07 * sin(walked / STRIDE * TAU)
	match doing:
		"click":
			var on := hump(0.0, 0.3, 2.1, 2.4)
			for i in 2:
				var s := 1.0 - 2.0 * i
				_arms[i].to_turn.z = s * 0.25 * on
				_pinches[i].to_turn.z = -s * 0.55 * maxf(0.0, sin(clock * 15.0 + i * PI)) * on
			if passed(0.4) or passed(0.82) or passed(1.24) or passed(1.66):
				say("click", -15.0, 1.9)
			quick = 30.0
		"drum":
			_turn_to(delta, 0.0)
			_drum()
		"dance":
			_turn_to(delta, 0.0)
			_dance()
		"dig":
			_dig()
		"leap":
			_facing = lerp_angle(_facing, 0.0, 1.0 - exp(-6.0 * delta))
			for i in 2:
				_arms[i].to_turn.z = (1.0 - 2.0 * i) * 0.35
	model.rotation.y = 0.0


func _turn_to(delta: float, angle: float) -> void:
	_facing = lerp_angle(_facing, angle, 1.0 - exp(-7.0 * delta))


## Claws beat on the snow one after another, faster and faster, then both up.
func _drum() -> void:
	var beats := clock * 3.2 if clock < 1.6 else 5.12 + (clock - 1.6) * 5.6
	var on := hump(0.0, 0.2, 2.9, 3.0)
	quick = 34.0
	for i in 2:
		var s := 1.0 - 2.0 * i
		var up := absf(sin((beats + 0.5 * i) * PI))
		_arms[i].to_turn = Vector3(0.15, 0, s * 0.10) * on
		_fores[i].to_turn = Vector3(lerpf(1.60, 0.25, up), 0, s * 0.10) * on
		_claws[i].to_turn = Vector3(lerpf(0.40, -0.1, up), 0, s * 0.05) * on
		_stalks[i].to_turn.x = 0.10 * sin(beats * TAU)
	body.to_shift.y -= 0.02 * absf(cos(beats * PI)) * on
	body.to_turn.z = 0.08 * sin(beats * PI) * on
	eyes = "happy" if clock > 1.6 else "open"
	var before := (clock - _delta) * 3.2 if clock - _delta < 1.6 else 5.12 + (clock - _delta - 1.6) * 5.6
	if clock < 2.9 and int(beats * 2.0) != int(before * 2.0):
		say("egg_land", -13.0, 2.3 if int(beats * 2.0) % 2 == 0 else 1.8)
	if clock > 2.95:
		_cheer(hump(2.95, 3.1, 3.45, 3.6))
	if passed(3.0):
		say("bell", -15.0, 1.6)


func _cheer(on: float) -> void:
	for i in 2:
		var s := 1.0 - 2.0 * i
		_arms[i].to_turn.z = s * 0.55 * on
		_pinches[i].to_turn.z = -s * 0.5 * on
	body.to_shift.y = 0.03 * on


## Claws up, clicking, side to side on tiptoes.
func _dance() -> void:
	var on := hump(0.0, 0.3, lasts - 0.4, lasts)
	var beat := clock * 7.0
	quick = 26.0
	body.to_shift = Vector3(0.055 * sin(beat), 0.012 + 0.018 * absf(cos(beat)), 0) * on
	body.to_turn = Vector3(0, 0.22 * sin(beat * 0.5), -0.16 * sin(beat)) * on
	for i in 2:
		var s := 1.0 - 2.0 * i
		_arms[i].to_turn.z = (s * 0.35 + 0.30 * sin(beat)) * on
		_claws[i].to_turn.z = 0.35 * sin(beat + 0.6) * on
		_pinches[i].to_turn.z = -s * 0.5 * maxf(0.0, sin(beat * 2.0)) * on
		_stalks[i].to_turn.z = 0.18 * sin(beat - 0.7) * on
	eyes = "happy" if on > 0.5 else "open"
	for k in 7:
		if passed(0.4 + k * 0.449):
			say("click", -15.0, 1.7 + 0.2 * (k % 2))


## Wriggles down into the snow; two eyes look round; and out again.
func _dig() -> void:
	var down := hump(0.15, 1.1, lasts - 0.55, lasts - 0.1)
	var work := hump(0.0, 0.15, 0.95, 1.15)
	whole.to_shift.y = -0.285 * down
	quick = 18.0
	body.to_turn.y = 0.25 * sin(clock * 22.0) * work
	for i in 2:
		var s := 1.0 - 2.0 * i
		_arms[i].to_turn.z = -s * 1.5 * down
		_fores[i].to_turn.z = -s * 0.6 * down
		_stalks[i].to_turn.y = _gaze.x * 1.1 * down
		_stalks[i].to_shift.y = -0.05 * maxf(0.0, sin(clock * 0.9) - 0.9) * 10.0 * down
	if down > 0.75:
		mound(0.17)
	elif _mound:
		_mound.hide()
	if passed(0.15):
		say("dig", -16.0, 1.6)
	if passed(0.3) or passed(0.6) or passed(0.9) or passed(lasts - 0.5):
		puff(12)


func _show(k: float) -> void:
	super(k)
	model.transform = Transform3D(Basis(Vector3.UP, wrapf(_facing - rotation.y, -PI, PI)) * whole.node.basis, whole.shift)
	var phase := walked / STRIDE
	var inside := body.node.transform.affine_inverse()
	for i in 6:
		var s := 1.0 if i < 3 else -1.0
		# three legs step, three stand
		var p := fposmod(phase + 0.5 * ((i + int(i > 2)) % 2), 1.0)
		var foot := _feet[i]
		var along := 0.5 - p * 2.0 if p < 0.5 else (p - 0.5) * 2.0 - 0.5
		foot.x -= _side * along * STRIDE * 0.5 * pace
		foot.y += sin((p - 0.5) * TAU) * 0.035 * pace if p > 0.5 else 0.0
		if doing == "dance":
			foot.y += 0.02 * maxf(0.0, sin(clock * 7.0 + i * PI)) * hump(0.0, 0.3, lasts - 0.4, lasts)
		elif doing == "leap":
			foot.y += 0.03 * sin(time * 20.0 + i)
		_reach(i, s, inside * foot)


## Bends a leg so that it ends there (in the space of the body).
func _reach(i: int, s: float, to: Vector3) -> void:
	var way := to - _hips[i]
	var flat := Vector3(way.x, 0, way.z)
	var out := flat.normalized() if flat.length() > 0.005 else Vector3(s, 0, 0)
	var far := clampf(way.length(), 0.03, UPPER + LOWER - 0.002)
	var raise := atan2(way.y, flat.length()) + acos(clampf((UPPER * UPPER + far * far - LOWER * LOWER) / (2.0 * UPPER * far), -1.0, 1.0))
	var thigh := out * cos(raise) + Vector3.UP * sin(raise)
	var knee := thigh * UPPER
	var shin := (way.normalized() * far - knee).normalized()
	var top := Vector3.UP * cos(raise) - out * sin(raise)
	var upper := Basis(thigh * s, top, (thigh * s).cross(top))
	_legs[i].transform = Transform3D(upper, _hips[i])
	var across := (out * -shin.y + Vector3.UP * shin.dot(out)).normalized() * s
	_shins[i].transform = Transform3D(upper.transposed() * Basis(across, -shin, across.cross(-shin)), Vector3(s * UPPER, 0, 0))
