extends DecorPiece
## Icicles that ring one after another; penguins sway to the tune.

const TUNES: Array[Array] = [[0, 1, 2, 3, 2, 1, 0], [3, 1, 2, 0, 3, 3], [0, 2, 1, 3, 0, 2]]
const TONES: Array[float] = [0.9, 1.125, 1.35, 1.8]

var _icicles: Array[Node3D] = []
var _swing: Array[float] = [0.0, 0.0, 0.0, 0.0]
var _tune: Array = []
var _next := 0.0
var _count := 0
var _wind := 3.0


func setup() -> void:
	wide = 0.95
	tall = 1.45
	feet = [Vector3(-0.72, 0, 0.2), Vector3(0.72, 0, 0.2), Vector3(0, 0, 0.3)]
	for i in 4:
		_icicles.append(node("Icicle%d" % i))


func live(delta: float) -> void:
	_next -= delta
	if not _tune.is_empty() and _next <= 0.0:
		_next = 0.24
		_ring(_tune.pop_front(), -9.0)
	_wind -= delta
	if _wind <= 0.0:
		_wind = randf_range(2.5, 6.0)
		_swing[randi() % 4] += 0.25
	for i in 4:
		_swing[i] = maxf(0.0, _swing[i] - delta * (0.25 + _swing[i]))
		_icicles[i].rotation = Vector3(sin(time * 11.0 + i) * 0.35 * _swing[i], 0, sin(time * 1.1 + i * 0.9) * 0.05 + sin(time * 8.0 + i) * 0.35 * _swing[i])


func _ring(i: int, loud: float) -> void:
	_swing[i] = 1.0
	Sounds.play(self, "bell", loud, TONES[i])
	twinkle(_icicles[i].position + Vector3(0, -0.5, 0.12), 0.20)


func rest() -> void:
	_tune.clear()


func play() -> void:
	_tune = TUNES[_count % TUNES.size()].duplicate()
	_count += 1
	_next = 0.0
	for who in decor.friends(home, 4, 8.0):
		take(who)
		who.steps.append({"face": randf_range(-0.4, 0.4)})
		var late := randf() * 0.3
		who.steps.append({"act": func(t: float, _delta: float) -> bool:
			who.lean = Vector2(0, 0.20 * sin((t + late) * 6.5) * smoothstep(0.0, 0.3, t))
			who.wings = 0.35 + 0.25 * sin((t + late) * 6.5)
			who.eyes = "happy"
			return t > 1.9})
		who.steps.append({"trick": ["spin", "hop"].pick_random()})
		let_go(who)


## Somebody touches one of them with a wing.
func visit() -> void:
	for who in decor.friends(home, 1, 7.0):
		take(who)
		come(who, Vector3(0.3, 0, 0.95), false)
		who.steps.append({"face": spot.z + PI})
		who.steps.append({"call": func() -> void: _ring(randi() % 4, -16.0)})
		who.steps.append({"trick": "wave"})
		leave(who)
