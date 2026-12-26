extends DecorPiece
## Mills snow: the sails turn, and the faster they go the more flakes fly.

var _sails: Node3D
var _speed := 0.7
var _flakes: CPUParticles3D


func setup() -> void:
	wide = 0.95
	tall = 2.2
	feet = [Vector3(0, 0, 0.72)]
	_sails = node("Sails")
	_flakes = shower(Puff.ball(Color.WHITE, 0.055), 60, 1.8, _sails.position + Vector3(0, 0.2, 0.1), Vector3(0.35, 0.5, 1.0), 65.0, Vector2(1.0, 3.0), -1.6, Vector3(0.7, 0.6, 0.05))
	model.add_child(_flakes)


func live(delta: float) -> void:
	_speed = lerpf(_speed, 0.75 + 0.3 * sin(time * 0.4), 1.0 - exp(-0.45 * delta))
	_sails.rotation.z = wrapf(_sails.rotation.z - _speed * delta, -PI, PI)
	_flakes.emitting = _speed > 3.0


func rest() -> void:
	_speed = 0.7
	_flakes.emitting = false


func play() -> void:
	_speed = minf(_speed + 8.0, 17.0)
	Sounds.play(self, "creak", -10.0, 0.9)
	Sounds.play(self, "slide", -14.0, 1.2)
	# they catch the flakes with open beaks
	for who in decor.friends(home, 4, 8.5):
		take(who)
		who.steps.append({"face": randf_range(-0.6, 0.6)})
		var late := randf() * 0.5
		who.steps.append({"act": func(t: float, _delta: float) -> bool:
			who.lean = Vector2(-0.22 * smoothstep(0.0, 0.4, t), 0.08 * sin((t + late) * 4.0))
			who.beak = 0.55 + 0.45 * sin((t + late) * 7.0)
			who.wings = 0.45
			who.eyes = "happy"
			return t > 2.8})
		who.steps.append({"call": func() -> void:
			who.beak = 0.0
			who.wings = 0.0
			who.lean = Vector2.ZERO})
		who.steps.append({"trick": ["hop", "spin"].pick_random()})
		let_go(who)


func visit() -> void:
	_speed += 3.0
	cheer(1, ["admire", "wave"], 6.0)
