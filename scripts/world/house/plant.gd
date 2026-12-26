extends Furniture
## The frost plant: rustles, and when somebody is kind to it, it grows for a moment.

var _leaves: Array[Node3D] = []
var _rest: Array[Vector3] = []
var _big := 0.0
var _wind := 0.0


func setup() -> void:
	stay = Vector2(3.0, 4.5)
	for i in 6:
		_leaves.append(node("Leaf%d" % i))
		_rest.append(_leaves[i].rotation)


func live(delta: float) -> void:
	_wind = move_toward(_wind, 0.0, delta * 0.6)
	_big = move_toward(_big, 0.0, delta * 0.35)
	for i in _leaves.size():
		_leaves[i].rotation = _rest[i] + Vector3(sin(time * 1.1 + i), 0, cos(time * 0.9 + i * 2.0)) * (0.03 + 0.12 * _wind * absf(sin(time * 9.0 + i)))
		_leaves[i].scale = Vector3.ONE * (1.0 + 0.35 * smoothstep(0.0, 0.6, _big))


func arrive(who: Resident, _slot: Node3D) -> void:
	who.trick("wave")
	_bloom()


func _bloom() -> void:
	_wind = 1.0
	_big = 1.0
	for i in 6:
		twinkle(Vector3(randf_range(-0.5, 0.5), randf_range(0.7, 1.6), randf_range(0.0, 0.4)), randf_range(0.10, 0.2))


func play() -> void:
	_bloom()
	Sounds.play(self, "crystal", -8.0, 1.2)
	puff(Vector3(0, 1.0, 0), 14, Color("#e6fbff"), 0.04, 2.2, -3.0)
	super()
