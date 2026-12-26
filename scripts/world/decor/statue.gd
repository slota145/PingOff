extends DecorPiece
## An ice penguin. It glitters, and a penguin beside it stands exactly like it.

const POINTS: Array[Vector3] = [Vector3(-0.2, 1.4, 0.2), Vector3(0.22, 1.05, 0.28), Vector3(-0.3, 0.75, 0.22), Vector3(0.36, 0.62, 0.12), Vector3(-0.42, 0.3, 0.32),
	Vector3(0.45, 0.28, 0.32), Vector3(0.05, 0.85, 0.36), Vector3(0.0, 1.5, 0.05)]

var _next := 1.0
var _shine := 0.0


func setup() -> void:
	wide = 0.6
	tall = 1.55
	feet = [Vector3(0, 0, 0.48)]


func live(delta: float) -> void:
	_shine = maxf(0.0, _shine - delta)
	_next -= delta
	if _next <= 0.0:
		_next = 0.13 if _shine > 0.0 else randf_range(1.4, 3.0)
		twinkle(POINTS.pick_random(), 0.22 if _shine > 0.0 else 0.13)


func play() -> void:
	_shine = 1.6
	_next = 0.0
	Sounds.play(self, "crystal", -8.0, 1.1)
	_copy(2, true)


func visit() -> void:
	_copy(1, false)


func _copy(count: int, hurry: bool) -> void:
	var busy_ := enclosure.toys.users(id).size()
	var guests := decor.friends(home, maxi(0, count - busy_), 7.5, land())
	for i in guests.size():
		var who := guests[i]
		take(who)
		var far := 1.25 if i + busy_ == 0 else 2.3  # on the open side, never before it
		bring(who, enclosure.map.free_near(home + Vector3(far, 0, 0.3)), hurry)
		who.steps.append({"face": spot.z})
		who.steps.append({"act": func(t: float, _delta: float) -> bool:  # does not even blink
			who.wings = 0.32 * smoothstep(0.0, 0.3, t)
			who.watch = Vector2.ZERO
			return t > 3.2})
		who.steps.append({"call": func() -> void:
			who.wings = 0.0
			who.watch = Vector2.INF
			_shine = 0.7
			Sounds.play(self, "crystal", -12.0, 1.5)})
		let_go(who)
		who.steps.append({"trick": ["flop", "wave", "wobble"].pick_random()})
