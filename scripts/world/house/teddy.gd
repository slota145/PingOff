extends Furniture
## The big plush penguin: it cannot be knocked over, and it hugs back.

var _body: Node3D
var _head: Node3D
var _head_at: Vector3
var _wings: Array[Node3D] = []
var _feet: Array[Node3D] = []
var _bow: Node3D
var _tilt := 0.0
var _tilt_speed := 0.0
var _press_ := 0.0
var _press_speed := 0.0
var _hug := 0.0
var _until := 0.0
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(5.0, 8.0)
	_body = node("Body")
	_head = node("Head")
	_head_at = _head.rotation
	_wings = [node("WingL"), node("WingR")]
	_feet = [node("FootL"), node("FootR")]
	_bow = node("Bow")


func live(delta: float) -> void:
	var step := minf(delta, 0.033)
	_tilt_speed += (-38.0 * _tilt - 1.7 * _tilt_speed) * step
	_tilt += _tilt_speed * step
	_press_speed += (-190.0 * _press_ - 7.0 * _press_speed) * step
	_press_ += _press_speed * step
	var held := time < _here
	_hug = lerpf(_hug, 1.0 if held else 0.0, 1.0 - exp(-5.0 * delta))
	var flat := clampf(_press_ + 0.08 * _hug + 0.03 * _hug * sin(time * 5.0), -0.35, 0.5)
	_body.scale = Vector3(1.0 + 0.45 * flat, 1.0 - flat + 0.010 * sin(time * 1.6), 1.0 + 0.45 * flat)
	_body.rotation.x = _tilt
	_head.rotation = _head_at + Vector3(0.18 * _hug - _tilt * 0.4, 0.10 * sin(time * 0.6) * (1.0 - _hug), 0.12 * sin(time * 0.9))
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var wave := (0.8 + 0.5 * sin(time * 15.0)) if time < _until else 0.0
		# round whoever stands there
		_wings[i].rotation = Vector3(-1.05 * _hug, -side * 0.35 * _hug, side * (wave * (1.0 - _hug) + 0.04 * sin(time * 1.6)))
		_feet[i].rotation.x = 0.10 * sin(time * 2.2 + i * 1.8) - 0.25 * absf(_tilt)
	_bow.rotation.z = 0.08 * sin(time * 1.2) + _press_ * 0.8


func squeeze(how: float) -> void:
	_press_speed = how
	Sounds.play(self, "boing", -12.0, 0.7)


func arrive(who: Resident, slot: Node3D) -> void:
	squeeze(3.0)
	MenuBay.hearts(house, who, 4)
	if slot != stands[0]:
		_tilt_speed = 1.4


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	if slot == stands[0]:  # deep into the soft belly
		_here = time + 0.25
		var near := smoothstep(0.2, 0.7, t)
		who.position = transform * (transform.affine_inverse() * who.position + Vector3(0, 0, -0.10 * near))
		who.wings = 0.55 * near
		who.lean = Vector2(0.13 * near, 0.06 * near * sin(t * 2.5))
		if fmod(t, 2.0) < delta and t > 1.0:
			MenuBay.hearts(house, who, 2)
	elif fmod(t, 2.2) < delta and t > 0.8:  # pushes it
		who.trick("wave")
		_tilt_speed = 2.6
		squeeze(1.6)


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO
	_press_speed = -2.0


func play() -> void:
	_tilt_speed = -3.6
	squeeze(4.8)
	_until = time + 1.8
	Sounds.play(self, "quack_2", -9.0, 0.6)
	super()
