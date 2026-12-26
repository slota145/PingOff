extends Furniture
## Table football: a match for two, or for nobody at all.

const FIELD := Vector2(0.74, 0.39)
const GOAL := 0.11
const RODS := 6

var _rods: Array[Node3D] = []
var _rod_at: Array[Vector3] = []
var _ball: Node3D
var _low := 0.0
var _pos := Vector2.ZERO
var _speed := Vector2.ZERO
var _kick := PackedFloat32Array([0, 0, 0, 0, 0, 0])
var _spin := PackedFloat32Array([0, 0, 0, 0, 0, 0])
var _until := 0.0
var _wait := 0.0
var _kicked := -1
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(9.0, 14.0)
	for i in RODS:
		_rods.append(node("Rod%d" % i))
		_rod_at.append(_rods[i].position)
	_ball = node("Ball")
	_low = _ball.position.y
	_pos = Vector2(_ball.position.x, _ball.position.z)


func live(delta: float) -> void:
	var step := minf(delta, 0.04)
	var match_ := time < _here or time < _until
	_wait -= delta
	if match_ and _wait <= 0.0:
		if _speed.length() < 0.35:
			_speed = Vector2([-1.0, 1.0].pick_random() * 1.1, randf_range(-0.5, 0.5))
			_kicked = -1
		_roll(step)
	elif not match_:
		_speed = _speed.move_toward(Vector2.ZERO, delta)
		_pos = (_pos + _speed * step).clamp(-FIELD, FIELD)
	_ball.position = Vector3(_pos.x, _low + 0.02 * absf(sin(time * 9.0)) * minf(_speed.length(), 1.0), _pos.y)
	_ball.rotation = Vector3(_pos.y / 0.026, 0, -_pos.x / 0.026)
	for i in RODS:
		_kick[i] = move_toward(_kick[i], 0.0, delta * 4.5)
		_spin[i] = move_toward(_spin[i], 0.0, delta * 1.1)
		var way := 1.0 if i % 2 == 0 else -1.0
		var follow := clampf(_pos.y * 0.45, -0.075, 0.075) if match_ else 0.02 * sin(time * 0.7 + i)
		_rods[i].position.z = lerpf(_rods[i].position.z, _rod_at[i].z + follow, 1.0 - exp(-9.0 * delta))
		_rods[i].rotation.z = way * (1.2 * sin(_kick[i] * PI) + TAU * 3.0 * _spin[i] * _spin[i]) + (0.05 * sin(time * 1.3 + i * 2.0) if not match_ else 0.0)


func _roll(step: float) -> void:
	var before := _pos.x
	_pos += _speed * step
	if absf(_pos.y) > FIELD.y:
		_pos.y = clampf(_pos.y, -FIELD.y, FIELD.y)
		_speed.y = -_speed.y
		Sounds.play(self, "click", -23.0, 1.6)
	for i in RODS:  # even rods play to the right, odd ones to the left
		var x := _rod_at[i].x
		if i != _kicked and (before - x) * (_pos.x - x) <= 0.0:
			_kicked = i
			if randf() < 0.75:
				_kick[i] = 1.0
				_speed = Vector2((1.0 if i % 2 == 0 else -1.0) * randf_range(1.0, 1.9), randf_range(-0.9, 0.9))
				Sounds.play(self, "click", -17.0, randf_range(0.8, 1.1))
			break
	if absf(_pos.x) > FIELD.x:
		if absf(_pos.y) < GOAL + 0.05:
			_goal(0 if _pos.x > 0.0 else 1)
		else:
			_pos.x = clampf(_pos.x, -FIELD.x, FIELD.x)
			_speed.x = -_speed.x
			_kicked = -1


## team: 0 = blue (even rods), 1 = orange.
func _goal(team: int) -> void:
	for i in RODS:
		if i % 2 == team:
			_spin[i] = 1.0
	puff(Vector3(_pos.x, 1.0, 0), 22, Color("#6fb3e6") if team == 0 else Color("#f59a5c"), 0.06, 4.2)
	Sounds.play(self, "cheer", -15.0, 1.2)
	Sounds.play(self, "success", -14.0, 1.0 + 0.2 * team)
	var winner := user_of(stands[1 - team])
	if winner and winner in guests():
		winner.trick("hop")
		MenuBay.hearts(house, winner, 3)
	_pos = Vector2.ZERO
	_speed = Vector2.ZERO
	_wait = 1.1


func arrive(_who: Resident, _slot: Node3D) -> void:
	_wait = maxf(_wait, 0.4)
	Sounds.play(self, "whistle", -18.0, 1.5)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	_here = time + 0.25
	if who.busy:
		return
	who.wings = lerpf(who.wings, 0.34 + 0.14 * sin(t * 9.0), 1.0 - exp(-8.0 * delta))
	who.lean = Vector2(0.08, 0.10 * sin(t * 3.1))


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	_until = time + 4.0
	_wait = 0.0
	for i in RODS:
		_spin[i] = 0.75
	Sounds.play(self, "whistle", -10.0, 1.4)
	super()
	invite(true)  # against each other
