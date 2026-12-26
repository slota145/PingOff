extends Furniture
## The coat rack: the scarf swings, the hat likes to fly.

var _hat: Node3D
var _scarf: Array[Node3D] = []
var _wind := 0.0


func setup() -> void:
	stay = Vector2(3.0, 4.5)
	_hat = node("Hat")
	_scarf = [node("ScarfL"), node("ScarfR")]


func live(delta: float) -> void:
	_wind = move_toward(_wind, 0.0, delta * 0.5)
	for i in 2:
		_scarf[i].rotation = Vector3(0.05 * sin(time * 1.3 + i) - 0.5 * _wind * absf(sin(time * 5.0 + i)), 0, (0.03 + 0.45 * _wind) * sin(time * (1.6 + 4.0 * minf(_wind, 0.6)) + i * 0.7))


func arrive(who: Resident, _slot: Node3D) -> void:
	who.trick("admire")
	_wind = maxf(_wind, 0.5)


func play() -> void:
	_wind = 1.0
	hop(_hat, 0.75, 0.9)
	var spin := _hat.create_tween()
	spin.tween_property(_hat, "rotation:y", _hat.rotation.y + TAU, 0.8)
	Sounds.play(self, "dress", -8.0)
	super()
