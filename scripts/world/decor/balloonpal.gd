extends DecorPiece
## A balloon that looks like a penguin. A tap blows it up, bigger and bigger, until the air whistles out and it flies a loop.

var _pal: Node3D
var _string: Node3D
var _wings: Array[Node3D] = []
var _rest := Vector3.ZERO
var _size := 1.0
var _goal := 1.0
var _left := 0.0
var _loop := -1.0


func setup() -> void:
	wide = 0.5
	tall = 1.9
	feet = [Vector3(0, 0, 0.2)]
	_pal = node("Pal")
	_string = node("String")
	_wings = [node("WingL"), node("WingR")]
	_rest = _pal.position


func live(delta: float) -> void:
	_left -= delta
	if _left <= 0.0 and _loop < 0.0:
		_goal = 1.0
	_size = lerpf(_size, _goal, 1.0 - exp(-7.0 * delta))
	var at := _rest + Vector3(sin(time * 0.9) * 0.06, sin(time * 1.5) * 0.05, cos(time * 0.7) * 0.04)
	var tilt := Vector3(sin(time * 1.1) * 0.04, sin(time * 0.5) * 0.25, sin(time * 0.9) * 0.06)
	if _loop >= 0.0:
		_loop += delta
		var t := _loop / 1.8
		_goal = 1.0
		at += Vector3(sin(t * TAU * 2.0) * 0.75, 0.55 * sin(t * PI), cos(t * TAU * 2.0) * 0.35 - 0.35) * smoothstep(0.0, 0.1, t) * smoothstep(1.0, 0.85, t)
		tilt.z += t * TAU * 2.0
		if t >= 1.0:
			_loop = -1.0
	_pal.position = at
	_pal.rotation = tilt
	_pal.scale = Vector3.ONE * _size
	for i in 2:
		_wings[i].rotation.z = (1.0 if i == 0 else -1.0) * (0.10 + 0.12 * sin(time * (3.0 if _loop < 0.0 else 30.0)))
	var way := at - _string.position
	var side := way.cross(Vector3.FORWARD).normalized()
	_string.basis = Basis(side, way, side.cross(way.normalized()).normalized())


func rest() -> void:
	_loop = -1.0
	_goal = 1.0
	_size = 1.0


func play() -> void:
	if _loop >= 0.0:
		return
	_left = 3.0
	if _goal > 1.45:
		_loop = 0.0
		Sounds.play(self, "whistle", -8.0, 1.5)
		Puff.burst(decor, home + Vector3(0, 1.0, 0), 20, 40.0, 3.5, Color.WHITE, 0.05, 0.7, Vector3.DOWN, 0.0)
		cheer(4, ["hop", "wobble", "spin"], 8.0)
		return
	_goal += 0.24
	Sounds.play(self, "bubbles", -8.0, 0.8 + _goal * 0.4)
	cheer(2, ["flap", "hop"], 7.0)


## Somebody waves to it: what a strange penguin.
func visit() -> void:
	cheer(1, ["wave", "admire"], 7.0)
