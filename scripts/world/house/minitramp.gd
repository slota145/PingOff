extends Furniture
## The little trampoline: every jump is higher than the last one, with somersaults up there.

const FALL := 13.0

var _mat: Node3D
var _mat_at: Vector3
var _sag := 0.0
var _speed := 0.0
## The jump going on: how high, how long in the air, which one.
var _high := 0.3
var _air := 0.0
var _count := 0
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(8.0, 11.0)
	_mat = node("Mat")
	_mat_at = to_local(stands[0].global_position)


func live(delta: float) -> void:
	if time >= _here:  # trembles until it is calm
		var step := minf(delta, 0.033)
		_speed += (-420.0 * _sag - 5.0 * _speed) * step
		_sag += _speed * step
	_mat.scale.y = 1.0 + _sag / 0.05 + 0.10 * sin(time * 2.0)


func arrive(_who: Resident, _slot: Node3D) -> void:
	_high = 0.30
	_air = _long()
	_count = 0


func _long() -> float:
	return 2.0 * sqrt(2.0 * _high / FALL)


func at_work(who: Resident, _slot: Node3D, _t: float, delta: float) -> void:
	_here = time + 0.25
	_air += delta
	var long := _long()
	var up := 0.0
	var turn := Basis.IDENTITY
	_sag = 0.0
	if _air < long:
		var f := _air / long
		up = 4.0 * _high * f * (1.0 - f)
		who.wings = 0.9 * sin(f * PI)
		if _high > 0.75:
			var round_ := TAU * smoothstep(0.12, 0.88, f)
			match _count % 4:
				0: turn = Basis(Vector3.RIGHT, round_)
				1: turn = Basis(Vector3.UP, round_ * 2.0)
				2: turn = Basis(Vector3.RIGHT, -round_)
	else:
		var k := (_air - long) / 0.17
		_sag = 0.24 * minf(1.0, 0.45 + _high * 0.5) * sin(minf(k, 1.0) * PI)
		up = -_sag
		who.wings = 0.0
		if k >= 1.0:
			_air = 0.0
			_count += 1
			_high = minf(_high + 0.24, clampf(3.3 - who.tall(), 0.7, 1.6))
			Sounds.play(self, "boing", -13.0, 0.75 + _high * 0.35)
			if _high > 0.9:
				twinkle(_mat_at + Vector3(randf_range(-0.6, 0.6), _high + 1.2, 0.3))
	var middle := Vector3(0, who.tall() * 0.45, 0)
	who.position = transform * (_mat_at + Vector3(0, up, 0) + middle - turn * middle)
	who.basis = transform.basis * turn


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	_speed = 2.0


func play() -> void:
	if guests().is_empty():
		_speed = 4.5
	else:
		_high = 1.6  # the next one will be cut to what fits under the roof
		for who in guests():
			_high = clampf(3.3 - who.tall(), 0.7, 1.6)
		for i in 5:
			twinkle(_mat_at + Vector3(randf_range(-0.9, 0.9), randf_range(0.5, 2.4), 0.4), 0.22)
	Sounds.play(self, "boing", -8.0)
	puff(_mat_at, 14, STAR, 0.05, 3.0)
	super()
