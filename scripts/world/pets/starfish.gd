extends SeaPet
## The starfish: waddles on two of its arms, turns cartwheels over the snow, sticks to the igloo or a fence post.
## Tapped: spins like a wheel and shines.

## Where it sticks: the middle of the star and the way it looks there (posts and the igloo of every bay: tools/blender/enclosure.py).
const SPOTS: Array[Vector3] = [Vector3(3.98, 0.98, -1.45), Vector3(4.70, 1.32, -1.72), Vector3(-2.21, 0.50, -4.18), Vector3(-0.88, 0.50, -4.22)]
const LOOKS: Array[Vector3] = [Vector3(-0.46, 0.72, 0.70), Vector3(0.05, 0.92, 0.46), Vector3(0, 0.12, 1), Vector3(0, 0.12, 1)]
const MIDDLE := 0.205
const SPIN := 2.3
const SHINE: Array[Color] = [Color("#ffd23c"), Color("#fff3b0"), Color("#ff9ec4")]

enum Doing { STAND, WALK, WHEEL, STUCK }

var _doing := Doing.STAND
var _left := 2.0
## Turned round its face, and how much of it still has to be finished.
var _roll := 0.0
var _spin := 0.0
var _steps := 0.0
var _walk := 0.0
var _wave := 0.0
var _hop := 0.0
var _lean := 0.0
var _stuck := 0.0
## The place it is jumping to or sits on; -1 = none.
var _spot := -1
var _next_spark := 0.0
var _bones: Skeleton3D
var _arms := PackedInt32Array()
var _rest: Array[Quaternion] = []
var _axis: Array[Vector3] = []
var _bend: Array[Vector3] = []
var _now := PackedVector2Array()
var _look: StandardMaterial3D


func setup() -> void:
	super()
	radius = 0.24
	tall = 0.42
	hub = Vector3(0, MIDDLE, 0)
	_bones = model.find_children("*", "Skeleton3D", true, false)[0]
	for i in 5:
		var bone := _bones.find_bone("Arm%d" % i)
		var own := _bones.get_bone_global_rest(bone).basis.orthonormalized().inverse()
		_arms.append(bone)
		_rest.append(_bones.get_bone_rest(bone).basis.get_rotation_quaternion())
		_axis.append((own * Vector3.BACK).normalized())
		var out := Vector3(sin(i * TAU / 5.0), cos(i * TAU / 5.0), 0)
		_bend.append((own * out.cross(Vector3.BACK)).normalized())
		_now.append(Vector2.ZERO)
	var star := _parts["Star"] as MeshInstance3D
	_look = (star.mesh.surface_get_material(0) as StandardMaterial3D).duplicate()
	_look.emission_texture = _look.albedo_texture
	_look.emission_energy_multiplier = 0.0
	star.set_surface_override_material(0, _look)
	position = enclosure.map.random_place(randi() % 2)
	rotation.y = randf_range(-0.5, 0.5)
	_pose(0.0)


func _process(delta: float) -> void:
	super(delta)
	if leaping() and not unseen:
		_pose(delta)


func live(delta: float) -> void:
	_left -= delta
	_spin = maxf(0.0, _spin - delta)
	match _doing:
		Doing.STAND:
			turn_to(to_player(), delta, 2.5)
			_settle(delta)
			if _left < 0.0 and _spin <= 0.0:
				_plan()
		Doing.WALK:
			_steps += step(delta * (0.0 if _spin > 0.0 else 1.0))
			_settle(delta)
			if not going() or _left < 0.0:
				_pause(randf_range(1.5, 4.0))
		Doing.WHEEL:
			_cartwheel(delta)
		Doing.STUCK:
			_settle(delta)
			if (_left < 0.0 and _spin <= 0.0 and not quiet()) or (enclosure.egg.active and enclosure.egg.blocks(position)):
				_down()
	if _doing != Doing.STUCK:
		give_way(delta, 0.6)
	if not unseen:
		_pose(delta)


func _pause(seconds: float) -> void:
	_doing = Doing.STAND
	_left = seconds
	_way = PackedVector3Array()


func _plan() -> void:
	var luck := randf()
	var map := enclosure.map
	if luck < 0.18 and not quiet():
		var spot := randi() % SPOTS.size()
		if _is_free(SPOTS[spot]) and SPOTS[spot].distance_to(position) < 7.0:
			_stick(spot)
			return
	if luck < 0.62:
		var there := map.free_near(position + Vector3([-1.0, 1.0].pick_random() * randf_range(1.6, 3.6), 0, randf_range(-0.7, 0.7)))
		if map.land_at(there) == map.land_at(position) and there.distance_to(position) > 1.0:
			_doing = Doing.WHEEL
			_left = 7.0
			walk(map.way(position, there), 1.35)
			sound("boing", -20.0, 1.6)
			return
	elif luck < 0.85:
		var there := map.free_near(position + Vector3(randf_range(-1.4, 1.4), 0, randf_range(-1.2, 1.2)))
		if map.land_at(there) == map.land_at(position):
			_doing = Doing.WALK
			_left = 6.0
			walk(map.way(position, there), 0.42)
			return
	_wave = 1.6
	_pause(randf_range(2.0, 4.0))


## Rolls along its way like a wheel, its face to the player.
func _cartwheel(delta: float) -> void:
	if not going() or _left < 0.0:
		_pause(randf_range(1.0, 3.0))
		_wave = 1.4
		return
	var to := _way[_index] - position
	var flat := Vector3(to.x, 0, to.z)
	if flat.length() < 0.04:
		_index += 1
		return
	var face := atan2(-flat.z, flat.x)  # across the way
	if absf(angle_difference(face, to_player())) > PI / 2.0:
		face += PI
	rotation.y = lerp_angle(rotation.y, face, 1.0 - exp(-9.0 * delta))
	var move := minf(to.length(), _speed * delta)
	position += to.normalized() * move
	_roll -= signf(global_basis.x.dot(flat)) * move / MIDDLE


## Finishes the last turn, so that it stands on its arms.
func _settle(delta: float) -> void:
	if _spin > 0.0:
		_roll -= delta * 17.0 * sqrt(_spin / SPIN)
		return
	var rest := fposmod(_roll, TAU)
	if rest == 0.0:
		return
	var left := TAU - rest if rest > PI * 0.5 else -rest
	_roll += signf(left) * minf(absf(left), delta * (2.0 + 4.0 * absf(left)))
	if absf(left) < 0.01:
		_roll = 0.0


# --- sticking to things ---

func _is_free(there: Vector3) -> bool:
	return enclosure.pets.all(func(pet: Pet) -> bool: return pet == self or pet.position.distance_to(there) > 0.8)


func _stick(spot: int) -> void:
	_doing = Doing.STUCK
	_spot = spot
	_left = randf_range(9.0, 16.0)
	swimmer = true  # up there it is in nobody's way
	super.leap(SPOTS[spot] - Vector3(0, MIDDLE, 0), 0.9)
	rotation.y = atan2(LOOKS[spot].x, LOOKS[spot].z)
	sound("boing", -16.0, 1.5)
	_leap.tween_callback(func() -> void:
		_hop = 1.0
		sound("click", -10.0, 0.7))


func _down() -> void:
	leap(enclosure.map.free_near(position + Vector3(randf_range(-0.5, 0.5), 0, 1.3)), 0.8)


func leap(to: Vector3, seconds := 0.8) -> void:
	_spot = -1
	swimmer = false
	_pause(randf_range(1.5, 3.0))
	super(to, seconds)
	rotation.y = lerp_angle(rotation.y, to_player(), 0.7)


# --- its number ---

func play() -> void:
	joy = 2.8
	_spin = SPIN
	_wave = 0.0
	sound("power", -13.0, 1.5)
	if _doing in [Doing.WALK, Doing.WHEEL]:
		_pause(3.0)


func _pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-9.0 * delta) if delta > 0.0 else 1.0
	_wave = maxf(0.0, _wave - delta)
	_hop = maxf(0.0, _hop - delta * 2.2)
	if leaping():
		_roll -= delta * 9.0
		_spin = maxf(0.0, _spin - delta)
	_walk = lerpf(_walk, 1.0 if _doing == Doing.WALK and going() and _spin <= 0.0 else 0.0, soft)
	var wheel := 1.0 if _spin > 0.0 or _doing == Doing.WHEEL or leaping() else 0.0
	_stuck = lerpf(_stuck, 1.0 if _doing == Doing.STUCK else 0.0, soft * 0.6)
	_lean = lerpf(_lean, -asin(LOOKS[_spot].normalized().y) if _spot >= 0 else -0.10, soft * 0.6)
	var foot := _steps * 15.0
	var shine := smoothstep(0.0, 0.5, _spin)
	var hop := absf(sin(_hop * PI * 2.0)) * _hop
	var size := (1.0 + 0.16 * shine) * (1.0 + sin(time * 2.4) * 0.015)
	var squash := 1.0 + hop * 0.22 * (1.0 - _stuck)
	var up := absf(sin(foot)) * 0.02 * _walk + MIDDLE * (size - 1.0) + 0.16 * shine * (1.0 - _stuck)
	var roll := _roll + sin(foot) * 0.16 * _walk + sin(time * 1.6) * 0.05 * (1.0 - wheel)
	var pose := Basis(Vector3.RIGHT, _lean) * Basis(Vector3.BACK, roll)
	hold(pose.scaled_local(Vector3(size / sqrt(squash), size * squash, size) * (Vector3.ONE - Vector3(0, 0, 0.18) * _stuck)), Vector3(0, MIDDLE + up, 0.02 * sin(_hop * PI)))
	# arms: x = towards its left side round the face, y = forwards
	for i in 5:
		var goal := Vector2(sin(time * 2.0 + i * 1.3) * 0.07, sin(time * 1.7 + i * 2.1) * 0.10)
		if wheel > 0.0:
			goal = Vector2(0.10 * signf(_spin), -0.10)
		elif _doing == Doing.STUCK:
			goal = Vector2(sin(time * 1.4 + i * 1.3) * 0.05, -0.18 + 0.30 * maxf(0.0, sin(time * 0.9 + i * 2.4) - 0.8) * 5.0 * float(i in [0, 1, 4]))
		elif i in [2, 3] and _walk > 0.1:
			var phase := foot + (0.0 if i == 2 else PI)
			goal = Vector2(sin(phase) * 0.12, sin(phase) * 0.50 * _walk)
		elif i in [1, 4] and _wave > 0.0:
			goal = Vector2((1.0 if i == 1 else -1.0) * (0.30 + sin(time * 13.0) * 0.28), 0.10)
		_now[i] = _now[i].lerp(goal, minf(1.0, soft * 1.5))
		_bones.set_bone_pose_rotation(_arms[i], _rest[i] * Quaternion(_axis[i], _now[i].x) * Quaternion(_bend[i], _now[i].y))
	if _look.emission_enabled != (shine > 0.0):
		_look.emission_enabled = shine > 0.0
	if shine > 0.0:
		_look.emission = Color.BLACK  # only the picture shines
		_look.emission_energy_multiplier = shine * (0.55 + 0.20 * sin(time * 16.0))
		_next_spark -= delta
		if _next_spark < 0.0 and _spin > 0.4:
			_next_spark = 0.24
			Puff.burst(enclosure, global_position + Vector3(0, MIDDLE, 0.1), 7, 180.0, 2.6, SHINE.pick_random(), 0.04, 0.7, Vector3.UP, -2.0)
