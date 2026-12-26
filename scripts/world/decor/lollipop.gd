extends DecorPiece
## A lollipop as big as a penguin. Of course somebody licks it.

var _candy: Node3D
var _bend := 0.0
var _spin := 0.0
var _taster: Array[Resident] = [null, null]


func setup() -> void:
	wide = 0.55
	tall = 1.6
	feet = [Vector3(0, 0, 0.2)]
	_candy = node("Candy")


func live(delta: float) -> void:
	_bend = move_toward(_bend, 0.0, delta * 0.7)
	_spin = move_toward(_spin, 0.0, delta * TAU)
	_candy.rotation = Vector3(sin(time * 9.0) * 0.10 * _bend, _spin, sin(time * 1.2) * 0.02 + sin(time * 11.0) * 0.16 * _bend)


func rest() -> void:
	_spin = 0.0
	_bend = 0.0


func play() -> void:
	_bend = 1.0
	_spin = TAU
	Sounds.play(self, "boing", -10.0, 1.5)
	for i in 4:
		twinkle(Vector3(randf_range(-0.45, 0.45), randf_range(0.8, 1.5), 0.2), 0.14)
	_lick(2, true)


func visit() -> void:
	_lick(1, false)


func _lick(count: int, hurry: bool) -> void:
	for side in count:
		if is_instance_valid(_taster[side]) and has(_taster[side]):
			continue
		var guests := decor.friends(home, 1, 9.0, land())
		if guests.is_empty():
			return
		var who := guests[0]
		_taster[side] = who
		take(who)
		come(who, Vector3(-0.95 if side == 0 else 0.95, 0, 0.12), hurry)
		who.steps.append({"call": func() -> void: who.steps.insert(1, {"face": toward(who.position)})})
		who.steps.append({"act": func(t: float, _delta: float) -> bool:
			var lick := 0.5 - 0.5 * cos(t * 5.2)
			who.lean.x = 0.10 + 0.20 * lick
			who.beak = 0.75 * lick
			who.eyes = "happy"
			who.wings = 0.15
			_bend = maxf(_bend, 0.25 * lick)
			return t > 3.7})
		who.steps.append({"call": func() -> void:
			who.beak = 0.0
			who.wings = 0.0
			who.lean = Vector2.ZERO
			Sounds.play(self, "munch", -14.0, 1.5)
			MenuBay.hearts(enclosure, who, 3)})
		who.steps.append({"trick": ["spin", "dance"].pick_random()})
		leave(who)
