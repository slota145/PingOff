extends DecorPiece
## Penguins come and warm themselves; a tap makes the fire flare up.

const SEATS := 4
## How far from the fire they sit.
const NEAR := 1.2
const FAR := 2.3

var _flames: Array[Node3D] = []
var _halo: StandardMaterial3D
var _flare := 0.0
var _next_spark := 1.0
## Who sits where: place on the snow -> penguin.
var _seats: Array[Vector3] = []
var _sitting: Array[Resident] = []


func setup() -> void:
	model.get_child(0).scale = Vector3.ONE * 0.9
	wide = 0.7
	tall = 0.95
	feet = [Vector3(0, 0, 0.55)]
	for flame: String in ["FlameTall", "FlameLeft", "FlameRight", "FlameMid", "FlameCore"]:
		_flames.append(node(flame))
	_halo = (halo(Vector3(0, 0.45, 0.25), 2.9, Color("#ffa63d"), model).mesh as QuadMesh).material as StandardMaterial3D


func live(delta: float) -> void:
	_flare = maxf(0.0, _flare - delta)
	var big := smoothstep(0.0, 0.6, _flare)
	for i in _flames.size():
		var flicker := sin(time * (7.0 + i * 1.3) + i * 2.0) * 0.6 + sin(time * (12.7 + i) + i) * 0.4
		_flames[i].scale = Vector3(1.0 - 0.05 * flicker + 0.15 * big, 1.0 + 0.10 * flicker + 0.45 * big, 1.0 - 0.05 * flicker)
		_flames[i].rotation = Vector3(0, sin(time * 1.9 + i) * 0.25, sin(time * 3.1 + i * 1.7) * 0.06)
	_halo.albedo_color.a = 0.20 + 0.025 * sin(time * 8.0) + 0.28 * big
	_next_spark -= delta
	if _next_spark <= 0.0:
		_next_spark = 0.22 if _flare > 0.0 else randf_range(1.2, 2.4)
		Puff.burst(decor, home + Vector3(randf_range(-0.2, 0.2), 0.7, 0.1), 3, 25.0, 1.5, [Color("#ff8a2b"), Color("#ffb52e")].pick_random(), 0.032, 1.3, Vector3.UP, 0.4)


func play() -> void:
	_flare = 2.2
	Sounds.play(self, "boost", -14.0, 0.75)
	Puff.burst(decor, home + Vector3(0, 0.6, 0.1), 34, 35.0, 4.5, Color("#ff9a2e"), 0.045, 1.2, Vector3.UP, -3.0)
	_invite(SEATS, 9.0, true)


func visit() -> void:
	_invite(2, 7.0, false)


## Places beside and behind the fire, the nearest first, so that the player sees it.
func _find_seats() -> void:
	_seats.clear()
	var map := enclosure.map
	var near := map.places(land()).filter(func(at: Vector3) -> bool:
		var out := Vector2(at.x - home.x, at.z - home.z)
		return out.length() > NEAR and out.length() < FAR and out.y < absf(out.x) * 0.9 and at.distance_to(map.climb[0]) > 0.5)
	near.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(home) < b.distance_squared_to(home))
	for at: Vector3 in near:
		if _seats.size() < SEATS and _seats.all(func(other: Vector3) -> bool: return other.distance_to(at) > 0.95):
			_seats.append(at)
	_sitting.resize(_seats.size())


func _invite(count: int, reach: float, hurry: bool) -> void:
	_find_seats()
	var free: Array[int] = []
	for i in _seats.size():
		if not is_instance_valid(_sitting[i]) or _sitting[i].toy != id:
			free.append(i)
	var guests := decor.friends(home, mini(count, free.size()), reach, land())
	for who in guests:
		free.sort_custom(func(a: int, b: int) -> bool: return _seats[a].distance_squared_to(who.position) < _seats[b].distance_squared_to(who.position))
		var seat: int = free.pop_front()
		_sitting[seat] = who
		take(who)
		bring(who, _seats[seat], hurry)
		who.steps.append({"face": toward(_seats[seat])})
		_warm(who)


## Wings to the fire, swaying with pleasure.
func _warm(who: Resident) -> void:
	var long := randf_range(7.0, 11.0)
	var beat := randf_range(1.8, 2.6)
	who.steps.append({"act": func(t: float, _delta: float) -> bool:
		who.eyes = "happy" if fmod(t, 5.0) < 3.8 else "sleep"
		who.wings = (0.42 + 0.10 * sin(t * beat * 2.0)) * smoothstep(0.0, 0.5, t) * smoothstep(0.0, 0.4, long - t)
		who.lean = Vector2(0.06, 0.07 * sin(t * beat))
		return t > long})
	who.steps.append({"call": func() -> void:
		who.wings = 0.0
		who.lean = Vector2.ZERO
		who.eyes = "open"})
	let_go(who)
	who.steps.append({"trick": ["stretch", "shake", "wave"].pick_random()})
