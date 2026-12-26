extends Furniture
## The ball pit: the balls roll under whoever sits there, and fly in all directions when somebody jumps in.

const INSIDE := 0.84
const COLORS: Array[Color] = [Color("#e2665f"), Color("#f3c658"), Color("#62b56c"), Color("#5599cf")]

var _waves: Array[Node3D] = []
var _balls: Array[Node3D] = []
var _pos := PackedVector3Array()
var _speed := PackedVector3Array()
var _flying := PackedByteArray()
var _low := 0.0
var _stir := 0.0
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(8.0, 13.0)
	for i in 3:
		_waves.append(node("Wave%d" % i))
	for i in 12:
		_balls.append(node("Ball%d" % i))
		_pos.append(_balls[i].position)
		_speed.append(Vector3.ZERO)
		_flying.append(0)
		_low += _balls[i].position.y / 12.0


func live(delta: float) -> void:
	var step := minf(delta, 0.05)
	_stir = move_toward(_stir, 0.18 if time < _here else 0.0, delta * 0.7)
	for i in 3:
		_waves[i].position.y = 0.4 + (0.008 + 0.055 * _stir) * sin(time * (1.6 + 7.0 * minf(_stir, 1.0)) + i * 2.1)
	for i in 12:
		if _flying[i]:
			_speed[i] += Vector3(0, -9.0 * step, 0)
			var to := _pos[i] + _speed[i] * step
			var flat := Vector2(to.x, to.z)
			if flat.length() > INSIDE:
				flat = flat.normalized()
				var out := Vector2(_speed[i].x, _speed[i].z).dot(flat)
				_speed[i] -= Vector3(flat.x, 0, flat.y) * maxf(out, 0.0) * 1.7
				to = Vector3(flat.x * INSIDE, to.y, flat.y * INSIDE)
			if to.y < _low and _speed[i].y < 0.0:
				to.y = _low
				_speed[i] = Vector3(_speed[i].x * 0.6, -_speed[i].y * 0.5, _speed[i].z * 0.6)
				if _speed[i].y < 0.7:
					_flying[i] = 0
			_pos[i] = to
			_balls[i].position = to
		else:
			_balls[i].position.y = lerpf(_balls[i].position.y, _low + (0.01 + 0.07 * _stir) * sin(time * 3.0 + i * 1.7), 1.0 - exp(-10.0 * delta))


func _throw(i: int, power: float) -> void:
	_pos[i] = _balls[i].position
	var side := Vector2.from_angle(randf() * TAU) * randf_range(0.2, 1.1)
	_speed[i] = Vector3(side.x, power * randf_range(0.7, 1.1), side.y)
	_flying[i] = 1


func arrive(who: Resident, _slot: Node3D) -> void:
	_stir = 1.0
	for i in 12:
		_throw(i, 4.2)
	Sounds.play(self, "egg_land", -14.0, 1.5)
	Sounds.play(self, "confetti", -14.0, 1.2)
	puff(to_local(who.global_position) + Vector3(0, 0.4, 0.2), 10, COLORS.pick_random(), 0.10, 4.2)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	_here = time + 0.25
	who.lean.y = 0.14 * _stir * sin(t * 5.0)
	if fmod(t, 1.7) < delta and t > 0.8:  # one goes up
		who.trick("flap")
		_stir = maxf(_stir, 0.6)
		_throw(randi() % 12, 5.2)
		_throw(randi() % 12, 4.2)
		Sounds.play(self, "boing", -20.0, randf_range(1.5, 1.9))


func leave(who: Resident, _slot: Node3D) -> void:
	who.lean = Vector2.ZERO
	_stir = 0.8


func play() -> void:
	_stir = 1.6
	for i in 12:
		_throw(i, 6.4)
	for color in COLORS:
		puff(Vector3(randf_range(-0.5, 0.5), 0.6, randf_range(-0.5, 0.5)), 7, color, 0.10, 5.2)
	Sounds.play(self, "confetti", -9.0, 1.1)
	super()
	invite(true)  # there is room for two
