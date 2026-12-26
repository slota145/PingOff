extends Place
## The big wheel: it turns slowly all the time and stops for a moment whenever somebody gets in or out. Every passenger rides
## once round, shivers a little on the way up, and waves from the top.

## Penguins in a gondola stand so far under its axle.
const FLOOR := Vector3(0, -1.36, 0)
const LAZY := 0.10
const FAST := 0.62
const SPARKS: Array[Color] = [Color("#ffd23c"), Color("#ff8fd0"), Color("#5fd0ff"), Color("#8be36b")]

## Where they wait: three on the platform, one at the steps (x, z, on the platform or not).
var _queue: Array[Vector3] = [Vector3(-0.35, -0.13, 1), Vector3(0.95, -0.15, 1), Vector3(-1.25, -0.15, 1), Vector3(-0.35, 1.6, 0)]
var _spots: Array[Resident] = [null, null, null, null]
## Who has each of the eight gondolas, and the frame in which it was last seen there.
var _owner: Array[Resident] = [null, null, null, null, null, null, null, null]
var _last := PackedInt64Array([-9, -9, -9, -9, -9, -9, -9, -9])
var _wheel: Node3D
var _gondolas: Array[Node3D] = []
var _hub := Vector3.ZERO
var _radius := 2.6
var _swing := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0])
var _push := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0])
var _angle := 0.0
var _speed := LAZY
var _pause := 0.0
var _boost := 0.0
var _waits := -9  # the frame in which somebody last waited for a gondola
var _bulbs: Array[StandardMaterial3D] = []
var _organ: AudioStreamPlayer


func _build() -> void:
	seats = 4
	guests = 4
	tall = 7.1
	rest = 12.0
	_wheel = node("Wheel")
	_hub = _wheel.position
	for i in 8:
		_gondolas.append(node("Gondola%d" % i))
	_radius = _gondolas[0].position.distance_to(_hub)
	for i in 2:
		var mesh := node("Bulbs%d" % i) as MeshInstance3D
		var look := (mesh.mesh.surface_get_material(0) as StandardMaterial3D).duplicate() as StandardMaterial3D
		mesh.material_override = look
		_bulbs.append(look)
	_organ = loop("carousel", -13.0)


## How far gondola i has come: 0 = the top, PI = down at the platform; it goes to the right over the top.
func _where(i: int) -> float:
	return fposmod(_angle + TAU * i / 8.0, TAU)


func _process(delta: float) -> void:
	super(delta)
	_roll(delta)  # also when nobody looks: the passengers want to get out


func _live(delta: float) -> void:
	_boost = maxf(0.0, _boost - delta)
	var quick := 6.0 if _boost > 0.0 else (3.0 if _speed > LAZY * 2.0 else 1.2)
	for i in 2:
		var on := fposmod(_time * quick + i, 2.0) < 1.0
		_bulbs[i].emission_energy_multiplier = lerpf(_bulbs[i].emission_energy_multiplier, 1.5 if on else 0.12, 1.0 - exp(-14.0 * delta))
		_bulbs[i].albedo_color = Color("#fff0b8") if on else Color("#d9a94e")


func _roll(delta: float) -> void:
	var now := Engine.get_process_frames()
	var riding := false
	for i in 8:
		riding = riding or now - _last[i] <= 2
	var busy := riding or now - _waits <= 2
	if busy and not _organ.playing:
		_organ.play()
	elif not busy and _organ.playing:
		_organ.stop()
	_pause = maxf(0.0, _pause - delta)
	var goal := FAST if busy else LAZY + 0.5 * minf(_boost, 1.0)
	if _pause > 0.0:
		goal = 0.0
	var before := _speed
	_speed = move_toward(_speed, goal, delta * (3.2 if goal == 0.0 else 0.9))
	_angle = fposmod(_angle + _speed * delta, TAU)
	_wheel.rotation.z = -_angle
	for i in 8:
		var a := _where(i)
		_gondolas[i].position = _hub + Vector3(sin(a), cos(a), 0) * _radius
		# they swing when the wheel jerks and when somebody jumps in
		_push[i] += (-_swing[i] * 14.0 - _push[i] * 1.6) * delta + (_speed - before) * cos(a) * 0.35
		_swing[i] = clampf(_swing[i] + _push[i] * delta, -0.4, 0.4)
		_gondolas[i].rotation.z = _swing[i]


func _tapped() -> void:
	_boost = 2.5
	sound("bell", -8.0, 1.25)
	for i in 8:
		_push[i] += 0.9 * (1.0 if i % 2 == 0 else -1.0)
	for i in 3:
		puff(point("hub") + Vector3(0, 0, 1.2), 14, 180.0, 5.0, SPARKS[i], 0.07, 0.9)


func _play(who: Resident, hurry: bool) -> void:
	for list: Array[Resident] in [_spots, _owner]:
		for i in list.size():
			if list[i] == who:
				list[i] = null
	var place := -1
	for i in 4:
		if not (is_instance_valid(_spots[i]) and _spots[i].toy == id):
			place = i
			break
	if place < 0:
		who.toy = ""
		return
	_spots[place] = who
	var small := minf(0.80, 1.24 / who.tall())
	var wait := position + Vector3(_queue[place].x, 0, _queue[place].y)
	wait.y = point("deck").y if _queue[place].z > 0.5 else map.height_at(wait)
	if hurry:
		enter(who)
	else:
		walk(who, wait.x - position.x, 1.7)
		enter(who)
	leap(who, wait, 0.7, 0.5)
	var trip := {"seat": -1, "start": 0.0, "gone": 0.0, "before": 0.0, "waved": false, "from": wait}
	who.steps.append({"act": func(time: float, delta: float) -> bool:  # looks up and waits for an empty one
		_waits = Engine.get_process_frames()
		who.rotation.y = lerp_angle(who.rotation.y, atan2(_hub.x - _queue[place].x, _hub.z - _queue[place].y), 1.0 - exp(-8.0 * delta))
		who.watch = Vector2(0, 0.5)
		who.wings = 0.3 + 0.3 * absf(sin(time * 5.0))
		who.position.y = wait.y + maxf(0.0, sin(time * 7.0 + place)) * 0.10
		if _pause > 0.0:
			return false
		for i in 8:
			var left := PI - _where(i)
			if left < 0.06 and left > -0.10 and _empty(i):
				_owner[i] = who
				trip.seat = i
				_pause = 1.0
				return true
		return false})
	who.steps.append({"call": func() -> void: who.position.y = wait.y})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:  # into the gondola
		if time < 0.05:
			trip.from = who.position
		_last[trip.seat] = Engine.get_process_frames()
		var t := minf(time / 0.6, 1.0)
		var to := _gondolas[trip.seat].global_transform * FLOOR
		who.position = (trip.from as Vector3).lerp(to, smoothstep(0.0, 1.0, t)) + Vector3.UP * sin(t * PI) * 0.55
		who.scale = Vector3.ONE * lerpf(1.0, small, t)
		who.wings = sin(t * PI)
		if t < 1.0:
			return false
		_push[trip.seat] += 1.0
		trip.before = _where(trip.seat)
		sound("boing", -14.0, 1.2)
		return true})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var i: int = trip.seat
		_last[i] = Engine.get_process_frames()
		who.position = _gondolas[i].global_transform * FLOOR
		who.rotation = Vector3(0, lerp_angle(who.rotation.y, 0.0, 1.0 - exp(-7.0 * delta)), _swing[i])
		var a := _where(i)
		trip.gone += fposmod(a - float(trip.before) + PI, TAU) - PI
		trip.before = a
		var gone: float = trip.gone
		if gone < 2.4:  # up: oh, how high it is
			who.eyes = "open"
			who.watch = Vector2(0.5 * sin(time * 1.7), -0.35)
			who.wings = 0.15 + 0.1 * sin(time * 14.0)
		else:
			who.eyes = "happy"
			who.watch = Vector2(0.0, 0.05)
			who.wings = move_toward(who.wings, 0.25, delta)
		if gone > 2.65 and not trip.waved:  # the top
			trip.waved = true
			who.trick("wave")
			who.quack()
			puff(who.position + Vector3(0, 1.0, 0.6), 18, 70.0, 3.0, SPARKS[i % 4], 0.07, 1.2, Vector3.UP, -4.0)
		if gone < TAU - 0.05:
			return false
		_pause = maxf(_pause, 0.9)
		return true})
	who.steps.append({"call": func() -> void:
		who.watch = Vector2.INF
		who.rotation.z = 0.0
		_push[trip.seat] -= 1.0
		_owner[trip.seat] = null
		sound("jump", -9.0, 1.1)})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.scale = Vector3.ONE * lerpf(small, 1.0, minf(time / 0.15, 1.0))
		return time >= 0.15})
	var out := randf_range(-1.6, 1.6)
	leap(who, map.free_near(spot(out, 1.9)), 0.6, 0.75)
	leave(who, out + signf(out) * 0.5, 2.4, ["spin", "wobble", "dance", "flap"].pick_random())


func _empty(i: int) -> bool:
	return not (is_instance_valid(_owner[i]) and _owner[i].toy == id and _owner[i].away)
