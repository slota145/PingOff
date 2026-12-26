extends DecorPiece
## Two friends sit down side by side and swing their feet.

const SEATS: Array[Vector3] = [Vector3(-0.40, 0.46, 0.14), Vector3(0.40, 0.46, 0.14)]

var _snow: Node3D
var _on: Array[Resident] = [null, null]


func setup() -> void:
	wide = 0.95
	tall = 1.0
	feet = [Vector3(-0.5, 0, 0.3), Vector3(0, 0, 0.3), Vector3(0.5, 0, 0.3)]
	_snow = node("SeatSnow")


func live(delta: float) -> void:
	var free := 1.0 if not _used(0) and not _used(1) else 0.0
	_snow.scale = _snow.scale.move_toward(Vector3.ONE * maxf(free, 0.01), delta * (0.12 if free > 0.0 else 5.0))


func rest() -> void:
	_snow.scale = Vector3.ONE


func _used(seat: int) -> bool:
	return is_instance_valid(_on[seat]) and has(_on[seat])


func play() -> void:
	Sounds.play(self, "creak", -14.0, 1.4)
	_invite(true)
	for i in 2:
		if _used(i) and _on[i].away:  # already sitting: a little joy
			MenuBay.hearts(enclosure, _on[i], 2)


func visit() -> void:
	_invite(false)


func _invite(hurry: bool) -> void:
	var guests := decor.friends(home, 2, 9.0)
	guests.sort_custom(func(a: Resident, b: Resident) -> bool: return a.position.x < b.position.x)
	for seat in 2:
		if _used(seat) or guests.is_empty():
			continue
		var who: Resident = guests.pop_front()
		_on[seat] = who
		take(who)
		if not hurry:
			come(who, SEATS[seat] + Vector3(0, 0, 0.9), false)
		who.steps.append({"wait": seat * 0.25})
		mount(who, beside(SEATS[seat]))
		who.steps.append({"call": func() -> void:
			Puff.burst(decor, who.position, 12, 70.0, 1.8, Color.WHITE, 0.05)
			Sounds.play(self, "creak", -20.0, 1.8)})
		who.steps.append({"face": spot.z})
		_sit(who, seat, randf_range(6.0, 8.0))
		leave(who)
		who.steps.append({"trick": ["hop", "wave"].pick_random()})


func _sit(who: Resident, seat: int, long: float) -> void:
	who.steps.append({"act": func(t: float, delta: float) -> bool:
		who.waddle = 0.75
		who.walked += delta * 0.9
		who.lean = Vector2(-0.10 + 0.03 * sin(t * 2.0), 0.09 * sin(t * 1.6))
		who.eyes = "happy" if fmod(t + seat, 3.4) < 2.4 else "open"
		who.wings = 0.12 + 0.10 * sin(t * 3.2 + seat * PI)
		return t > long})
