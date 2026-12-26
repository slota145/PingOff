extends DecorPiece
## A penguin sits down on it and rides round the bay; those on its way jump over it.

const SPEED := 3.6
const SEAT := 0.40

var _sled: Node3D
var _rest: Transform3D
var _rider: Resident
var _road := Curve3D.new()
var _at := 0.0
var _trail := 0.0
var _sound: AudioStreamPlayer


func setup() -> void:
	wide = 0.75
	tall = 0.75
	feet = [Vector3(0, 0, 0.55)]
	_sled = node("Sled")
	_rest = _sled.transform
	_sound = Sounds.loop(self, "glide", -14.0)


func live(delta: float) -> void:
	if _riding():
		return
	_sound.stop()
	_sled.transform = _sled.transform.interpolate_with(_rest, 1.0 - exp(-3.0 * delta))


func rest() -> void:
	_sound.stop()
	if not _riding():
		_sled.transform = _rest


func _riding() -> bool:
	return is_instance_valid(_rider) and has(_rider)


func play() -> void:
	if _riding():
		Sounds.play(self, "boost", -10.0, 1.4)
		MenuBay.hearts(enclosure, _rider, 3)
		return
	Sounds.play(self, "bell", -10.0, 1.5)
	_ride(true)


func visit() -> void:
	if not _riding():
		_ride(false)


func _ride(hurry: bool) -> void:
	var guest := decor.friends(home, 1, 12.0, land())
	if guest.is_empty():
		return
	_rider = guest[0]
	var who := _rider
	take(who)
	if not hurry:
		come(who, Vector3(0.9, 0, 0.3), false)
	mount(who, home + Vector3(0, SEAT, 0))
	who.steps.append({"face": spot.z})
	who.steps.append({"call": func() -> void:
		_plan_road()
		if not hush():
			_sound.play()})
	who.steps.append({"act": func(t: float, delta: float) -> bool: return _go(who, t, delta)})
	leave(who)
	who.steps.append({"trick": ["spin", "flap"].pick_random()})


## A round trip over free snow, its corners cut twice.
func _plan_road() -> void:
	var map := enclosure.map
	var all := map.places(land()).filter(func(at: Vector3) -> bool: return at.distance_to(home) > 2.5 and at.distance_to(home) < 7.5)
	var points := PackedVector3Array([home, home + Vector3(sin(spot.z), 0, cos(spot.z)) * 0.7])
	var here := map.free_near(points[1])
	if not all.is_empty():
		var far: Vector3 = all.pick_random()
		for i in 12:  # the second stop well away from the first one
			var other: Vector3 = all.pick_random()
			if other.distance_to(far) > 3.0:
				points.append_array(map.way(here, far))
				here = far
				far = other
				break
		points.append_array(map.way(here, far))
		points.append_array(map.way(far, map.free_near(home)))
	points.append(home)
	for i in 2:
		var smooth := PackedVector3Array([points[0]])
		for k in points.size() - 1:
			smooth.append(points[k].lerp(points[k + 1], 0.25))
			smooth.append(points[k].lerp(points[k + 1], 0.75))
		smooth.append(points[-1])
		points = smooth
	_road.clear_points()
	for at in points:
		_road.add_point(at)
	_at = 0.0


func _go(who: Resident, t: float, delta: float) -> bool:
	var long := _road.get_baked_length()
	var fast := SPEED * clampf(minf(t * 1.2, (long - _at) * 0.9) + 0.12, 0.0, 1.0)
	_at += fast * delta
	var at := _road.sample_baked(minf(_at, long))
	var ahead := _road.sample_baked(minf(_at + 0.35, long))
	at.y = maxf(enclosure.map.height_at(at), 0.0) if _at < long else home.y
	var turn := who.rotation.y
	if Vector2(ahead.x - at.x, ahead.z - at.z).length() > 0.05:
		turn = lerp_angle(who.rotation.y, atan2(ahead.x - at.x, ahead.z - at.z), 1.0 - exp(-7.0 * delta))
	var side := angle_difference(who.rotation.y, turn) / maxf(delta, 0.001)
	_sled.global_transform = Transform3D(Basis(Vector3.UP, turn), at + Vector3(0, 0.03, 0))
	who.position = at + Vector3(0, SEAT + 0.02 * sin(t * 17.0), 0)
	who.rotation.y = turn
	who.lean = Vector2(-0.10, clampf(side * 0.10, -0.25, 0.25))
	who.wings = 0.55 + 0.25 * sin(t * 9.0)
	who.eyes = "happy"
	_trail -= fast * delta
	if _trail <= 0.0:
		_trail = 0.55
		Puff.burst(decor, at - Vector3(sin(turn), -0.05, cos(turn)) * 0.4, 5, 50.0, 1.7, Color.WHITE, 0.05)
		for other in decor.friends(at, 2, 1.3):
			other.stop()
			other.steps.append({"jump": other.position, "high": 1.0, "time": 0.6})
			other.steps.append({"trick": "wave"})
	if _at < long:
		return false
	_sound.stop()
	return true
