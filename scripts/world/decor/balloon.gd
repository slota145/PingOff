extends DecorPiece
## A penguin climbs into the basket, and the balloon rises on its rope.

var _basket: Node3D
var _lines: Node3D
var _envelope: Node3D
var _rope: Node3D
var _basket_rest := Vector3.ZERO
var _envelope_rest := Vector3.ZERO
var _rider: Resident
## How high it is, and how much room the penguin in it needs.
var _up := 0.0
var _room := 0.0


func setup() -> void:
	wide = 0.95
	tall = 2.75
	feet = [Vector3(0, 0, 0.5), Vector3(-0.8, 0.12, 0.2)]
	_basket = node("Basket")
	_lines = node("Lines")
	_envelope = node("Envelope")
	_rope = node("Rope")
	_basket_rest = _basket.position
	_envelope_rest = _envelope.position


func _used() -> bool:
	return is_instance_valid(_rider) and has(_rider)


func live(delta: float) -> void:
	if not _used():
		_up = move_toward(_up, 0.0, delta * 1.2)
		_room = move_toward(_room, 0.0, delta * 1.2)
	_hang()


func rest() -> void:
	if not _used():
		_up = 0.0
		_room = 0.0
		_hang()


func _hang() -> void:
	var free := smoothstep(0.0, 0.5, _up)
	_basket.position = _basket_rest + Vector3(sin(time * 0.8) * 0.22 * free, _up + 0.02 * sin(time * 1.4), cos(time * 0.6) * 0.12 * free)
	_basket.rotation = Vector3(sin(time * 0.9) * 0.02, 0, sin(time * 0.7) * (0.015 + 0.035 * free))
	_envelope.position = _envelope_rest + Vector3(0, _room, 0)
	_envelope.rotation = Vector3(0, sin(time * 0.35) * 0.10, sin(time * 1.1) * 0.02)
	var long := _envelope_rest.y - _lines.position.y
	_lines.scale.y = (long + _room) / long
	# the rope from its peg to the edge of the basket
	var from := _rope.position
	var to := _basket.position + Vector3(-0.36, 0.08, 0.05)
	var way := to - from
	var side := way.cross(Vector3.FORWARD).normalized()
	_rope.basis = Basis(side, way, side.cross(way.normalized()).normalized())


func play() -> void:
	Sounds.play(self, "boost", -10.0, 0.7)
	Puff.burst(decor, home + Vector3(0, 1.2 + _up, 0), 18, 25.0, 2.6, Color("#ffb52e"), 0.05, 0.5, Vector3.UP, 0.0)
	if not _used():
		_fly()


func visit() -> void:
	if not _used():
		_fly()


func _fly() -> void:
	var guests := decor.friends(home, 1, 14.0)
	if guests.is_empty():
		_up = 0.5
		return
	_rider = guests[0]
	var who := _rider
	# as high as the picture allows: at the back of the bay the sky is low
	var high := lerpf(0.7, 1.9, clampf(inverse_lerp(-5.5, 2.0, home.z), 0.0, 1.0))
	take(who)
	who.steps.append({"act": func(t: float, _delta: float) -> bool:  # the balloon makes room first
		_room = maxf(0.0, who.tall() - 0.90) * smoothstep(0.0, 0.6, t)
		return t > 0.6})
	mount(who, home + _basket_rest + Vector3(0, 0.03, 0))
	who.steps.append({"face": 0.0})
	who.steps.append({"call": func() -> void: Sounds.play(self, "rise", -14.0, 1.4)})
	who.steps.append({"act": func(t: float, _delta: float) -> bool:
		_up = high * smoothstep(0.0, 2.6, t) * smoothstep(9.0, 6.4, t)
		_hang()
		who.position = _basket.global_position + Vector3(0, 0.03, 0)
		who.rotation.y = sin(t * 0.9) * 0.7
		who.wings = 0.25 + 0.55 * absf(sin(t * 5.0)) * float(fmod(t, 3.0) > 1.6)
		who.eyes = "happy" if fmod(t, 3.0) > 1.3 else "open"
		return t > 9.0})
	leave(who)
	who.steps.append({"trick": "hop"})
	cheer(2, ["wave", "flap"], 9.0)
