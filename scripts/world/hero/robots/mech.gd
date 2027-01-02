extends HeroRobot
## The great mech built of all five robots, 24 m tall (model: tools/blender/hero_mech.py). It stands with its soles at 0. It walks with long steps, flies with the jets of the plane,
## cuts with the sword of the tiger, sends off a fist of the gorilla and has a beam in its chest. In the film (hero_film.gd) it comes together piece by piece: see joined.

const HUNG: Dictionary[String, String] = {
	"Belly": "Hips", "ThighA": "Hips", "ThighB": "Hips", "ShinA": "ThighA", "ShinB": "ThighB", "FootA": "ShinA", "FootB": "ShinB", "Chest": "Belly", "Core": "Chest", "DoorA": "Chest",
	"DoorB": "Chest", "Glass": "Chest", "Head": "Chest", "Pack": "Chest", "WingA": "Pack", "WingB": "Pack", "TipA": "WingA", "TipB": "WingB", "FinA": "Pack", "FinB": "Pack",
	"ShoulderA": "Chest", "ShoulderB": "Chest", "UpperA": "Chest", "UpperB": "Chest", "ForeA": "UpperA", "ForeB": "UpperB", "HandA": "ForeA", "HandB": "ForeB", "Sword": "HandA", "Blade": "Sword",
}
const THIGH := 4.9
const SHIN := 5.2
const ANKLE := 1.9
## The way from one step of a foot to its next: slowly and at full speed.
const ROUND := Vector2(9.0, 21.0)
## The groups in which it comes together.
const GROUPS: Array[String] = ["body", "legA", "legB", "back", "arms", "head", "sword"]
const JETS: Array[Vector3] = [Vector3(-2.1, 15.0, -2.75), Vector3(2.1, 15.0, -2.75)]

## How far each group is in its place, 0 (not there) to 1.
var joined: Dictionary[String, float] = {}
## The doors before the cabin.
var doors := 0.0
## The jets: 0 = off.
var fire_up := 0.0
## For the film: the sword is held up high.
var proud := 0.0
var _flames: Array[MeshInstance3D] = []
var _gait := 0.0
var _foot := [0.0, 0.0]
var _walk := 0.0
var _sink := 0.0
var _act := ""
var _act_time := 0.0
var _air := 0.0
var _shine_up := 0.0


func build() -> void:
	_take("mech", HUNG)
	for name in GROUPS:
		joined[name] = 1.0
	for jet in JETS:
		var flame := MeshInstance3D.new()
		flame.mesh = (_parts["Flame"] as MeshInstance3D).mesh
		flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_parts["Pack"].add_child(flame)
		flame.position = jet - Vector3(0, 18.0, -2.0)
		_flames.append(flame)
	_parts["Flame"].hide()
	for name: String in ["Blade", "Core", "Glass", "FinA", "FinB", "DoorA", "DoorB"]:
		(_parts[name] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func leaves_as() -> float:
	return 0.0


func passenger() -> Vector3:
	return Vector3(5.0, 20.4, 0.2)


## The node the cabin hangs on, and where its floor is there.
func chest() -> Node3D:
	return _parts["Chest"]


const CABIN := Vector3(0, 1.0, 0.1)


func core() -> Vector3:
	return _parts["Core"].global_position


## Where a group is (for sparks and for the eye), in the axes of the mech.
static func place(group: String) -> Vector3:
	return {"body": Vector3(0, 16.5, 0), "legA": Vector3(-2.5, 6.0, 0), "legB": Vector3(2.5, 6.0, 0), "back": Vector3(0, 18.0, -3.0), "arms": Vector3(0, 15.0, 0), "head": Vector3(0, 22.0, 0.3), "sword": Vector3(-5.5, 9.5, 5.0)}[group]


## cut, fist, chop, beam
func strike(what: String) -> void:
	_act = what
	_act_time = 0.0


func land(hard: float) -> void:
	_sink = clampf(hard / 45.0, 0.25, 1.0)


func roar() -> void:
	_shine_up = 1.0


func fresh() -> void:
	_fresh = true


func pose(_k: float, hanging := false) -> void:
	_air = 1.0 if hanging else 0.0
	fire_up = 1.0 if hanging else 0.0
	_set_pose(0.0)


func show_at(delta: float, body: HeroBody) -> void:
	super(delta, body)
	var fast := Vector2(body.speed.x, body.speed.z).length()
	var ground := body.state != "air"
	_sink = maxf(0.0, _sink - delta * 1.5)
	_shine_up = maxf(0.0, _shine_up - delta)
	_air = move_toward(_air, 0.0 if ground else 1.0, delta * 4.0)
	_walk = lerpf(_walk, clampf(fast / HeroBody.STRIDE, 0.0, 1.0) if ground else 0.0, 1.0 - exp(-6.0 * delta))
	fire_up = move_toward(fire_up, 1.0 if body.jets > 0.0 else 0.35 if not ground else 0.0, delta * 5.0)
	_act_time += delta
	if _act_time > 1.0 and (_act != "beam" or body.beam <= 0.0):
		_act = ""
	if ground and fast > 1.0:
		_gait = fposmod(_gait + fast * delta / lerpf(ROUND.x, ROUND.y, _walk), 1.0)
	var lean := clampf(fast / 60.0, 0.0, 1.0) * 0.55 * _air
	var turned := _stand(delta, Vector3.UP, body.front(), body.lean * (0.06 + 0.20 * _air), lean, 7.0)
	global_transform = Transform3D(turned * Basis(Vector3.BACK, _roll), body.at) * Transform3D(Basis(Vector3.RIGHT, _pitch), Vector3.ZERO).translated(Vector3(0, 9.0 * (1.0 - cos(_pitch)), -9.0 * sin(_pitch)))
	_set_pose(delta)
	_fresh = false


## One foot on its round: ahead (+) or behind and how high; and it says when it comes down.
func _tread(n: int, delta: float) -> Vector2:
	var t := fposmod(_gait + 0.5 * n, 1.0)
	var was: float = _foot[n]
	_foot[n] = t
	if delta > 0.0 and was > 0.6 and t < 0.4 and _walk > 0.08:
		trod.emit(global_transform * Vector3(-2.5 if n == 0 else 2.5, 0.1, _reach()))
	var far := _reach()
	if t < 0.55:
		return Vector2(lerpf(far, -far, t / 0.55), 0.0)
	var u := (t - 0.55) / 0.45
	return Vector2(lerpf(-far, far, smoothstep(0.0, 1.0, u)), sin(PI * u))


func _reach() -> float:
	return lerpf(ROUND.x, ROUND.y, _walk) * 0.55 / 2.0 * minf(1.0, _walk * 4.0)


func _turn(name: String, angles: Vector3) -> void:
	_parts[name].basis = Basis.from_euler(angles)


## From one pose over the next to the last: keys = [[second, Vector3], ...].
static func _key(keys: Array, t: float) -> Vector3:
	for k in range(1, keys.size()):
		if t < float(keys[k][0]):
			return (keys[k - 1][1] as Vector3).lerp(keys[k][1], smoothstep(keys[k - 1][0], keys[k][0], t))
	return keys[-1][1]


func _set_pose(delta: float) -> void:
	var breath := sin(_time * 1.6)
	var swing := sin(_gait * TAU) * _walk
	var crouch := sin(_sink * PI * 0.5) * 2.2
	var step_a := _tread(0, delta)
	var step_b := _tread(1, delta)
	var hips := _parts["Hips"]
	hips.position = _rest["Hips"] + Vector3((step_b.y - step_a.y) * -0.35 * _walk, -0.35 - crouch - 0.5 * _walk + 0.35 * absf(cos(_gait * TAU)) * _walk, 0)
	hips.basis = Basis.from_euler(Vector3(0.10 * _walk, swing * 0.10, 0))
	_turn("Belly", Vector3(0.04 * _walk + crouch * 0.10 + 0.012 * breath, -swing * 0.14, 0))
	_turn("Chest", Vector3(crouch * 0.06 - 0.02 * breath, -swing * 0.12, 0))
	# the legs: soles in the axes of the mech
	for n in 2:
		var s := -1.0 if n == 0 else 1.0
		var step_ := step_a if n == 0 else step_b
		var sole := Vector3(s * 2.75, step_.y * 2.4 * _walk, step_.x)
		var flying := Vector3(s * 2.5, 1.9 + 0.8 * n, -1.6 - 1.4 * n + 0.3 * sin(_time * 2.0 + n))
		_leg("A" if n == 0 else "B", sole.lerp(flying, _air), lerpf(0.35 * step_.y * _walk, 0.5, _air))
	# the arms
	var upper := [Vector3(swing * 0.55 - 0.05 - 0.02 * breath, 0, -0.16 - 0.35 * _air), Vector3(-swing * 0.55 - 0.05 - 0.02 * breath, 0, 0.16 + 0.35 * _air)]
	var fore := [Vector3(-0.42 - 0.25 * _walk, 0, 0), Vector3(-0.42 - 0.25 * _walk, 0, 0)]
	var hand := Vector3(0.95 + 0.25 * _air, 0, 0)
	var twist := 0.0
	var nod := 0.0
	var t := _act_time
	match _act:
		"cut":  # from the side right across
			upper[0] = _key([[0.0, upper[0]], [0.22, Vector3(-0.1, -0.5, -1.62)], [0.45, Vector3(0.1, 2.1, -1.45)], [0.62, Vector3(0.1, 2.2, -1.3)], [0.95, upper[0]]], t)
			fore[0] = _key([[0.0, fore[0]], [0.22, Vector3(-0.5, 0, 0)], [0.45, Vector3.ZERO], [0.65, Vector3.ZERO], [0.95, fore[0]]], t)
			hand = _key([[0.0, hand], [0.22, Vector3(1.0, 0, 0)], [0.45, Vector3(1.55, 0, 0)], [0.65, Vector3(1.5, 0, 0)], [0.95, hand]], t)
			twist = _key([[0.0, Vector3.ZERO], [0.22, Vector3(-0.5, 0, 0)], [0.45, Vector3(0.55, 0, 0)], [0.65, Vector3(0.5, 0, 0)], [0.95, Vector3.ZERO]], t).x
		"chop":  # from high above down to the street
			upper[0] = _key([[0.0, upper[0]], [0.28, Vector3(-3.0, 0, 0.25)], [0.46, Vector3(-0.95, 0, 0.3)], [0.7, Vector3(-0.9, 0, 0.3)], [1.0, upper[0]]], t)
			upper[1] = _key([[0.0, upper[1]], [0.28, Vector3(-2.7, 0, -0.35)], [0.46, Vector3(-0.9, 0, -0.3)], [0.7, Vector3(-0.8, 0, -0.3)], [1.0, upper[1]]], t)
			fore[0] = _key([[0.0, fore[0]], [0.28, Vector3(-0.7, 0, 0)], [0.46, Vector3(-0.1, 0, 0)], [1.0, fore[0]]], t)
			hand = _key([[0.0, hand], [0.28, Vector3(0.6, 0, 0)], [0.46, Vector3(1.35, 0, 0)], [0.7, Vector3(1.35, 0, 0)], [1.0, hand]], t)
			nod = _key([[0.0, Vector3.ZERO], [0.28, Vector3(-0.22, 0, 0)], [0.46, Vector3(0.38, 0, 0)], [0.7, Vector3(0.34, 0, 0)], [1.0, Vector3.ZERO]], t).x
		"fist":
			upper[1] = _key([[0.0, upper[1]], [0.16, Vector3(0.7, 0, 0.3)], [0.30, Vector3(-1.5, 0, 0.0)], [0.75, Vector3(-1.45, 0, 0.0)], [1.0, upper[1]]], t)
			fore[1] = _key([[0.0, fore[1]], [0.16, Vector3(-2.0, 0, 0)], [0.30, Vector3.ZERO], [0.75, Vector3.ZERO], [1.0, fore[1]]], t)
			twist = _key([[0.0, Vector3.ZERO], [0.16, Vector3(0.4, 0, 0)], [0.30, Vector3(-0.5, 0, 0)], [0.75, Vector3(-0.4, 0, 0)], [1.0, Vector3.ZERO]], t).x
		"beam":
			var k := smoothstep(0.0, 0.2, t)
			for n in 2:
				upper[n] = (upper[n] as Vector3).lerp(Vector3(0.6, 0, [-0.75, 0.75][n]), k)
				fore[n] = (fore[n] as Vector3).lerp(Vector3(-0.9, 0, 0), k)
			nod = -0.14 * k
	if proud > 0.0:
		upper[0] = (upper[0] as Vector3).lerp(Vector3(-2.75, 0, 0.20), proud)
		fore[0] = (fore[0] as Vector3).lerp(Vector3(-0.15, 0, 0), proud)
		hand = hand.lerp(Vector3(1.25, 0, 0), proud)
		upper[1] = (upper[1] as Vector3).lerp(Vector3(0.1, 0, 0.55), proud)
		fore[1] = (fore[1] as Vector3).lerp(Vector3(-1.3, 0, 0), proud)
	_parts["Belly"].basis = Basis(Vector3.UP, twist * 0.5) * _parts["Belly"].basis * Basis(Vector3.RIGHT, nod * 0.5)
	_parts["Chest"].basis = Basis(Vector3.UP, twist * 0.6) * _parts["Chest"].basis * Basis(Vector3.RIGHT, nod * 0.7)
	for n in 2:
		var side := "A" if n == 0 else "B"
		_turn("Upper" + side, upper[n])
		_turn("Shoulder" + side, Vector3((upper[n] as Vector3).x * 0.28, 0, (upper[n] as Vector3).z * 0.30))
		_turn("Fore" + side, fore[n])
	_turn("HandA", hand)
	_turn("HandB", Vector3.ZERO)
	_turn("Head", Vector3(-nod * 0.8 - 0.25 * _air, 0.10 * sin(_time * 0.6) * (1.0 - _walk) - twist * 0.8, 0))
	# the wings beat time with the steps and open wide in the air
	for n in 2:
		var s := -1.0 if n == 0 else 1.0
		var side := "A" if n == 0 else "B"
		var fold := lerpf(-0.10, 0.22, _air) + 0.03 * sin(_time * 1.9)
		_turn("Wing" + side, Vector3(0, s * 0.12 * (1.0 - _air), s * fold))
		_turn("Tip" + side, Vector3(0, 0, s * (fold * 0.8 - 0.1)))
		_turn("Fin" + side, Vector3(0.05 * sin(_time * 2.3 + n), 0, 0))
		_turn("Door" + side, Vector3(0, s * 1.9 * doors, 0))
		_flames[n].visible = fire_up > 0.02
		_flames[n].scale = Vector3(1.0, fire_up * (1.0 + 0.16 * sin(_time * 40.0 + n * 2.0)), 1.0) * (0.6 + 0.6 * fire_up)
	_parts["Pack"].basis = Basis.IDENTITY
	_parts["Core"].scale = Vector3.ONE * (1.0 + 0.06 * breath + (0.6 if _act == "beam" else 0.0) + 0.3 * _shine_up)
	_parts["Blade"].scale = Vector3(1.0 + 0.04 * sin(_time * 30.0), 1.0 + 0.04 * sin(_time * 30.0), 1.0)
	_join()


## Two bones from the hip to the ankle; the sole stays level but for toe.
func _leg(side: String, sole: Vector3, toe: float) -> void:
	var hips := _parts["Hips"].transform
	var to := hips.affine_inverse() * (sole + Vector3(0, ANKLE, 0)) - _rest["Thigh" + side]
	var far := clampf(to.length(), 4.0, THIGH + SHIN - 0.03)
	var a := acos(clampf((THIGH * THIGH + far * far - SHIN * SHIN) / (2.0 * THIGH * far), -1.0, 1.0))
	var knee := PI - acos(clampf((THIGH * THIGH + SHIN * SHIN - far * far) / (2.0 * THIGH * SHIN), -1.0, 1.0))
	var ahead := -atan2(to.z, -to.y) - a
	var out := atan2(to.x, -to.y)
	_parts["Thigh" + side].basis = Basis(Vector3.BACK, out) * Basis(Vector3.RIGHT, ahead)
	_turn("Shin" + side, Vector3(knee, 0, 0))
	_parts["Foot" + side].basis = Basis(Vector3.RIGHT, -ahead - knee - hips.basis.get_euler().x + toe) * Basis(Vector3.BACK, -out)


func _slide(name: String, k: float, from: Vector3, size := 1.0) -> void:
	var part := _parts[name]
	part.position = _rest[name] + from * (1.0 - k)
	part.scale = Vector3.ONE * lerpf(size, 1.0, k)


## What is not yet in its place. Every group unfolds on its own.
func _join() -> void:
	var whole := true
	for name in GROUPS:
		whole = whole and joined[name] >= 1.0
	if whole and not _loose:
		return
	_loose = not whole
	var k := joined["body"]
	visible = k > 0.0
	_parts["Hips"].position += Vector3(0, 4.0 * (1.0 - smoothstep(0.3, 1.0, k)), 0)
	_slide("Belly", smoothstep(0.1, 0.9, k), Vector3(0, -1.5, 0), 0.7)
	_parts["Core"].visible = k > 0.5
	k = joined["arms"]
	for n in 2:
		var side := "A" if n == 0 else "B"
		var s := -1.0 if n == 0 else 1.0
		var j := clampf(k * 1.25 - 0.25 * n, 0.0, 1.0)
		for name: String in ["Shoulder", "Upper"]:
			_parts[name + side].visible = j > 0.0
		_slide("Shoulder" + side, _over(clampf(j * 2.0, 0.0, 1.0)), Vector3(s * -2.2, 0, 0), 0.5)
		_slide("Upper" + side, clampf(j * 1.8, 0.0, 1.0), Vector3(s * -1.5, 0.5, 0), 0.6)
		_parts["Upper" + side].basis = _parts["Upper" + side].basis * Basis(Vector3.RIGHT, -2.4 * (1.0 - _over(clampf(j * 1.5 - 0.3, 0.0, 1.0))))
		_parts["Fore" + side].basis = _parts["Fore" + side].basis * Basis(Vector3.RIGHT, -2.2 * (1.0 - _over(clampf(j * 1.6 - 0.6, 0.0, 1.0))))
		k = joined["leg" + side]
		_parts["Thigh" + side].visible = k > 0.0
		_slide("Thigh" + side, clampf(k * 2.5, 0.0, 1.0), Vector3(0, 2.0, 0), 0.5)
		var shin := clampf(k * 1.7 - 0.7, 0.0, 1.0)
		_parts["Shin" + side].visible = k > 0.0
		_slide("Shin" + side, shin * shin, Vector3(s * 2.0, -13.0, 3.0))
		_parts["Shin" + side].basis = _parts["Shin" + side].basis * Basis(Vector3.UP, s * 2.6 * (1.0 - shin))
		_parts["Foot" + side].basis = _parts["Foot" + side].basis * Basis(Vector3.RIGHT, 1.2 * (1.0 - shin))
		k = joined["back"]
		var open := _over(clampf(k * 2.0 - 1.0, 0.0, 1.0))
		_parts["Wing" + side].basis = Basis(Vector3.BACK, s * -1.5 * (1.0 - open)) * _parts["Wing" + side].basis
		_parts["Tip" + side].basis = Basis(Vector3.BACK, s * -1.2 * (1.0 - open)) * _parts["Tip" + side].basis
		_parts["Fin" + side].basis = Basis(Vector3.RIGHT, -1.7 * (1.0 - open)) * _parts["Fin" + side].basis
		k = joined["arms"]
	k = joined["back"]
	_parts["Pack"].visible = k > 0.0
	var dock := clampf(k * 2.0, 0.0, 1.0)
	_slide("Pack", dock * dock, Vector3(0, 3.0, -17.0))
	k = joined["head"]
	_parts["Head"].visible = k > 0.0
	_slide("Head", _over(k), Vector3(0, -3.0, -0.3), 0.8)
	_parts["Head"].basis = _parts["Head"].basis * Basis(Vector3.UP, TAU * 0.5 * (1.0 - smoothstep(0.2, 1.0, k)))
	k = joined["sword"]
	_parts["Sword"].visible = k > 0.0
	_slide("Sword", clampf(k * 3.0, 0.0, 1.0), Vector3(0, 0, 3.0), 0.5)
	_parts["Blade"].visible = k > 0.3
	_parts["Blade"].scale.z = maxf(0.02, _over(clampf(k * 1.5 - 0.5, 0.0, 1.0)))


var _loose := false


## Shoots a little over its goal and comes back.
static func _over(t: float) -> float:
	var u := t - 1.0
	return 1.0 + 2.4 * u * u * u + 1.4 * u * u


## In the film: nobody steers it. air = 1: it hangs in the sky.
func act_out(delta: float, air: float) -> void:
	_time += delta
	_walk = 0.0
	_air = air
	_act = ""
	_sink = maxf(0.0, _sink - delta * 1.2)
	_shine_up = maxf(0.0, _shine_up - delta)
	_set_pose(delta)


## Its fist is on its way.
func lend(out: bool) -> void:
	_parts["ForeB"].visible = not out
