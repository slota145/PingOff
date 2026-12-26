extends DecorPiece
## A chest full of fish: they leap out, and penguins catch them.

var _fish: Array[Node3D] = []
var _rest: Array[Vector3] = []
var _lid: Node3D
var _clap := 0.0
var _jumping := 0


func setup() -> void:
	wide = 0.75
	tall = 0.95
	feet = [Vector3(0, 0, 0.5)]
	_lid = node("Lid")
	for i in 4:
		_fish.append(node("Fish%d" % i))
		_rest.append(_fish[i].rotation)


func live(delta: float) -> void:
	_clap = maxf(0.0, _clap - delta)
	_lid.rotation.x = 0.03 * sin(time * 1.1) + 0.55 * absf(sin(_clap * 9.0)) * minf(_clap * 2.0, 1.0)
	for i in 4:  # one after another wags its tail
		var much := maxf(0.0, sin(time * 0.9 + i * 1.6) - 0.6) * 2.0 + minf(_clap * 2.0, 1.0)
		_fish[i].rotation = _rest[i] + Vector3(0, 0, sin(time * 17.0 + i) * 0.12 * much)


func play() -> void:
	_clap = 1.2
	Sounds.play(self, "chest", -10.0, 1.2)
	enclosure.drops(home + Vector3(0, 0.7, 0), 20)
	_throw(3, true)


func visit() -> void:
	_clap = 0.6
	_throw(1, false)


func _throw(count: int, hurry: bool) -> void:
	var guests := decor.friends(home, count, 9.0 if hurry else 5.0)
	for i in guests.size():
		var who := guests[i]
		take(who)
		who.steps.append({"face": toward(who.position)})
		who.steps.append({"wait": 0.05 + i * 0.4, "eyes": "happy"})
		who.steps.append({"call": _leap.bind(who, i)})
		who.steps.append({"act": func(t: float, _delta: float) -> bool:
			who.beak = minf(t * 3.0, 1.0) if t < 0.9 else 0.5 + 0.5 * sin(t * 26.0)
			who.lean.x = -0.18 * smoothstep(0.0, 0.3, t) * smoothstep(1.3, 0.9, t)
			who.wings = 0.5 * smoothstep(0.0, 0.3, t) * smoothstep(1.3, 0.9, t)
			who.eyes = "open" if t < 0.9 else "happy"
			return t > 1.8})
		who.steps.append({"call": func() -> void:
			who.beak = 0.0
			who.wings = 0.0
			who.lean = Vector2.ZERO
			MenuBay.hearts(enclosure, who, 2)})
		who.steps.append({"trick": ["hop", "dance", "flap"].pick_random()})
		let_go(who)
	if guests.is_empty():  # nobody there: it leaps back in
		fling(load_model("herring"), home + Vector3(0, 0.5, 0), home + Vector3(0, 0.5, 0), 1.4, 1.0, 1.0, func() -> void: pass)


func _leap(who: Resident, i: int) -> void:
	Sounds.play(self, "splash", -14.0, 1.5 + i * 0.15)
	var to := who.position + Vector3(sin(who.rotation.y) * 0.3, who.tall() * 0.78, cos(who.rotation.y) * 0.3)
	fling(load_model("herring"), home + Vector3(0, 0.5, 0), to, 1.3, 0.9, 1.0, func() -> void: Sounds.play(decor, "munch", -8.0, 1.0 + i * 0.1))
