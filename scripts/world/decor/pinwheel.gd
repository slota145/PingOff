extends DecorPiece
## Turns in the wind; penguins blow at it, and it whirls until colours fly.

var _wheel: Node3D
var _speed := 0.8
var _spark := 0.0


func setup() -> void:
	wide = 0.65
	tall = 1.85
	feet = [Vector3(0, 0, 0.2)]
	_wheel = node("Wheel")


func live(delta: float) -> void:
	_speed = lerpf(_speed, 0.9 + 0.7 * sin(time * 0.37) + 0.4 * sin(time * 0.91), 1.0 - exp(-0.55 * delta))
	_wheel.rotation.z = wrapf(_wheel.rotation.z - _speed * delta, -PI, PI)
	model.rotation.z = sin(time * 1.3) * 0.02 + clampf(_speed * 0.002, 0.0, 0.04) * sin(time * 25.0)
	_spark -= delta * maxf(0.0, _speed - 7.0)
	if _spark <= 0.0 and _speed > 7.0:
		_spark = 1.6
		var a := randf() * TAU
		Puff.burst(decor, beside(Vector3(cos(a) * 0.6, 1.2 + sin(a) * 0.6, 0.15)), 3, 70.0, 2.2, Toys.NOTES.pick_random(), 0.045, 0.9, Vector3.UP, -2.0)


func play() -> void:
	_speed = minf(_speed + 13.0, 30.0)
	Sounds.play(self, "slide", -14.0, 1.7)
	_blow(2, true)


func visit() -> void:
	_blow(1, false)


func _blow(count: int, hurry: bool) -> void:
	var guests := decor.friends(home, count, 8.0)
	for i in guests.size():
		var who := guests[i]
		take(who)
		if spot.w <= 0.0:
			come(who, [Vector3(-1.1, 0, 0.7), Vector3(1.2, 0, 0.6)][i], hurry)
		who.steps.append({"call": func() -> void: who.steps.insert(1, {"face": toward(who.position)})})
		who.steps.append({"wait": 0.15 + i * 0.5})
		who.steps.append({"act": func(t: float, delta: float) -> bool:
			var blow := smoothstep(0.45, 0.6, t) * smoothstep(1.6, 1.3, t)
			who.lean.x = -0.16 * smoothstep(0.0, 0.4, t) * (1.0 - blow) * float(t < 0.7) + 0.20 * blow
			who.beak = 0.6 * blow
			who.eyes = "happy" if t > 1.4 else "open"
			_speed = minf(_speed + 14.0 * blow * delta, 30.0)
			return t > 1.7})
		who.steps.append({"call": func() -> void:
			who.beak = 0.0
			who.lean = Vector2.ZERO})
		who.steps.append({"trick": ["spin", "hop"].pick_random()})
		leave(who)
