extends DecorPiece
## Three mushrooms that glow and sound like the keys of a piano; penguins hop to the tune.

const TUNES: Array[Array] = [[0, 1, 2, 1, 0], [2, 1, 2, 0, 1, 2], [0, 0, 1, 1, 2, 2, 1]]
const TONES: Array[float] = [0.8, 1.0, 1.25]
const COLOURS: Array[Color] = [Color("#ff7a6e"), Color("#5fc8ff"), Color("#ffd84d")]

var _caps: Array[Node3D] = []
var _halos: Array[MeshInstance3D] = []
var _hits: Array[float] = [0.0, 0.0, 0.0]
var _tune: Array = []
var _next := 0.0
var _count := 0


func setup() -> void:
	wide = 0.8
	tall = 1.1
	feet = [Vector3(0, 0, 0.55)]
	for i in 3:
		_caps.append(node("Cap%d" % i))
		_halos.append(halo(_caps[i].position + Vector3(0, 0.1, 0.1), 1.5 if i == 0 else 1.1, COLOURS[i], model))


func live(delta: float) -> void:
	_next -= delta
	if not _tune.is_empty() and _next <= 0.0:
		_next = 0.30
		_press_key(_tune.pop_front(), -8.0)
	for i in 3:
		_hits[i] = maxf(0.0, _hits[i] - delta * 2.2)
		var much := _hits[i]
		var bounce := sin(much * 14.0) * 0.22 * much
		_caps[i].scale = Vector3(1.0 + bounce * 0.6, 1.0 - bounce, 1.0 + bounce * 0.6)
		var color := COLOURS[i]
		color.a = (0.10 if i == 0 else 0.24) + 0.06 * sin(time * 1.6 + i * 2.0) + 0.60 * much
		tint(_halos[i], color)


func _press_key(i: int, loud: float) -> void:
	_hits[i] = 1.0
	Sounds.play(self, "crystal", loud, TONES[i])
	Puff.burst(decor, _caps[i].global_position + Vector3(0, 0.25, 0), 7, 50.0, 1.9, COLOURS[i], 0.04, 1.0, Vector3.UP, -1.0)


func rest() -> void:
	_tune.clear()


func play() -> void:
	_tune = TUNES[_count % TUNES.size()].duplicate()
	_count += 1
	_next = 0.0
	for who in decor.friends(home, 4, 8.0):
		take(who)
		who.steps.append({"face": toward(who.position) * 0.5})
		for i in 3:
			who.steps.append({"jump": who.position, "high": 0.35 + 0.15 * i, "time": 0.45})
			who.steps.append({"wait": 0.15, "eyes": "happy"})
		who.steps.append({"trick": ["spin", "dance"].pick_random()})
		let_go(who)


func visit() -> void:
	_press_key(randi() % 3, -20.0)
	cheer(1, ["hop", "admire"], 6.0)
