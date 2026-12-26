extends Place
## The harbour: penguins jump into the red boat and sail round the pier; on the way something hangs on the rod, a fish or an old boot.
## The boat comes back tail first, beeping like a lorry. One more dives from the end of the pier.

enum Phase { MOORED, OUT, FISHING, ROUND, BACK }

const SPEED := 1.45
## Where they stand in the boat: the bow, the roof of the cabin, the stern (its nose is +Z).
const ABOARD: Array[Vector3] = [Vector3(0, 0.32, 0.86), Vector3(0, 1.42, -0.08), Vector3(0, 0.26, -0.86)]
## The way of the boat (x, z), and back into its corner.
const WAY: Array[Vector2] = [Vector2(1.38, 2.05), Vector2(1.75, 3.10), Vector2(2.70, 3.90), Vector2(4.05, 4.00), Vector2(4.65, 3.35), Vector2(3.95, 2.98),
	Vector2(3.00, 3.15), Vector2(2.40, 3.65), Vector2(2.20, 4.25)]
const HOME: Array[Vector2] = [Vector2(2.20, 4.25), Vector2(2.00, 3.50), Vector2(1.55, 2.75), Vector2(1.38, 2.05)]
const REST_YAW := 0.18
## Where the line of the rod meets the water, from the middle of the boat.
const LINE := Vector3(-1.18, 0.0, -0.62)
const DIVE := Vector2(4.40, 2.55)

var _boat: Node3D
var _phase := Phase.MOORED
var _gone := 0.0
var _fished := 0.0
var _trips := 0
var _yaw := REST_YAW
var _rock := 0.0
var _alone := 0.0
var _crew: Array[Resident] = [null, null, null]
var _aboard: Array[bool] = [false, false, false]
var _way := Curve3D.new()
var _home := Curve3D.new()
var _stop := 0.0
var _engine: AudioStreamPlayer
var _foam := 0.0
## What was caught: flies out of the water and lands on the head of somebody in the boat.
var _prey: Node3D
var _prey_time := -1.0
var _prey_from := Vector3.ZERO
var _prey_to := Vector3.ZERO
var _on_head := false


func _build() -> void:
	seats = 4
	guests = 4
	rest = 14.0
	tall = 3.0
	_boat = node("Boat")
	node("Catch").hide()
	node("Boot").hide()
	_engine = loop("chug", -15.0)
	_fill(_way, WAY)
	_fill(_home, HOME)
	_stop = _way.get_closest_offset(Vector3(WAY[2].x + 0.4, 0, WAY[2].y + 0.1))


## A smooth line through the points.
static func _fill(line: Curve3D, points: Array[Vector2]) -> void:
	for i in points.size():
		var before := points[maxi(i - 1, 0)]
		var after := points[mini(i + 1, points.size() - 1)]
		var pull := (after - before) / 6.0
		line.add_point(Vector3(points[i].x, 0, points[i].y), Vector3(-pull.x, 0, -pull.y), Vector3(pull.x, 0, pull.y))


func _sails(seat: int) -> bool:
	return is_instance_valid(_crew[seat]) and _crew[seat].toy == id


func _process(delta: float) -> void:
	super(delta)
	_sail(delta)
	_move_prey(delta)


## The boat always finishes its trip, also when everybody was called away.
func _sail(delta: float) -> void:
	var on_board := 0
	var coming := 0
	for i in 3:
		if not _sails(i):
			_aboard[i] = false
		elif _aboard[i]:
			on_board += 1
		else:
			coming += 1
	var line := _way
	match _phase:
		Phase.MOORED:
			_alone = _alone + delta if on_board > 0 else 0.0
			if on_board > 0 and ((coming == 0 and _alone > 1.3) or _alone > 5.0):
				_phase = Phase.OUT
				_gone = 0.0
				sound("ship_horn", -7.0, 1.15)
				_rock = 0.6
		Phase.OUT:
			_gone = move_toward(_gone, _stop, delta * SPEED)
			if _gone >= _stop:
				_phase = Phase.FISHING
				_fished = 0.0
		Phase.FISHING:
			_fished += delta
			if _fished > 0.9 and _fished - delta <= 0.9:
				_catch(["Catch", "Boot"].pick_random())
			if _fished > 2.6:
				_phase = Phase.ROUND
		Phase.ROUND:
			_gone += delta * SPEED
			if _gone >= _way.get_baked_length():
				_phase = Phase.BACK
				_gone = 0.0
		Phase.BACK:
			line = _home
			var before := _gone
			_gone += delta * SPEED * 0.8
			if int(_gone / 0.6) != int(before / 0.6):
				sound("beep", -16.0)
			if _gone >= _home.get_baked_length():
				_phase = Phase.MOORED
				_trips += 1
				_alone = 0.0
				_rock = 0.7
				sound("creak", -8.0, 0.8)
	if _phase == Phase.MOORED:
		_boat.position = Vector3(WAY[0].x, map.water, WAY[0].y)
	else:
		var at := line.sample_baked(_gone)
		var ahead := line.sample_baked(_gone + 0.12) - line.sample_baked(maxf(0.0, _gone - 0.12))
		if _phase == Phase.BACK:
			ahead = -ahead
		_yaw = lerp_angle(_yaw, atan2(ahead.x, ahead.z), 1.0 - exp(-4.0 * delta))
		_boat.position = Vector3(at.x, map.water, at.z)
	if _phase == Phase.MOORED:
		_yaw = lerp_angle(_yaw, REST_YAW, 1.0 - exp(-4.0 * delta))
	_rock = move_toward(_rock, 0.15, delta * 0.35)
	_boat.position.y += 0.035 * sin(_time * 1.9)
	_boat.basis = Basis(Vector3.UP, _yaw) * Basis.from_euler(Vector3(0.03 * sin(_time * 1.6) + 0.10 * _rock * sin(_time * 5.0), 0, 0.045 * sin(_time * 1.2) + 0.16 * _rock * sin(_time * 4.1)))
	var moving := _phase in [Phase.OUT, Phase.ROUND, Phase.BACK]
	if moving and seen != _engine.playing:
		_engine.playing = seen
	elif not moving and _engine.playing:
		_engine.stop()
	if moving:
		_foam -= delta
		if _foam <= 0.0:
			_foam = 0.16
			puff(_boat.global_transform * Vector3(randf_range(-0.3, 0.3), 0.05, 1.45 if _phase == Phase.BACK else -1.45), 5, 60.0, 1.3, Color("#eafcff"), 0.08, 0.7)


func _live(delta: float) -> void:
	node("Lantern").rotation.z = 0.10 * sin(_time * 1.4) + 0.3 * maxf(0.0, _rock - 0.2) * sin(_time * 6.0)


func _tapped() -> void:
	_rock = 1.0
	sound("splash", -9.0, 1.2)
	puff(_boat.global_position + Vector3(0, 0.1, 1.2), 30, 60.0, 4.5)
	if _phase == Phase.MOORED:  # a fish looks what is going on
		_leap_out("Catch", spot(0.3, 2.4), spot(2.1, 3.9), false)


# --- what comes out of the water ---

func _leap_out(what: String, from: Vector3, to: Vector3, on_head: bool) -> void:
	if is_instance_valid(_prey):
		_prey.hide()
	_prey = node(what)
	_prey_time = 0.0
	_prey_from = Vector3(from.x, map.water - 0.2, from.z)
	_prey_to = Vector3(to.x, map.water - 0.2, to.z)
	_on_head = on_head
	_prey.scale = Vector3.ONE
	_prey.show()


func _catch(what: String) -> void:
	var from := _boat.global_transform * LINE
	sound("splash", -6.0, 1.0)
	puff(from, 40, 40.0, 5.0)
	_rock = 1.0
	_leap_out(what, from, from, true)
	for i in 3:
		if _sails(i) and _aboard[i]:
			_crew[i].quack()


## The one in the boat who gets it on the head.
func _lucky() -> Resident:
	for i: int in [0, 2, 1]:
		if _sails(i) and _aboard[i]:
			return _crew[i]
	return null


func _move_prey(delta: float) -> void:
	if _prey_time < 0.0:
		return
	_prey_time += delta
	var t := _prey_time / 1.05
	var to := _prey_to
	var who: Resident = _lucky() if _on_head else null
	if _on_head:
		if who == null:
			if t >= 1.0:  # nobody there any more: back into the sea
				_prey.hide()
				_prey_time = -1.0
				return
		else:
			to = who.position + who.basis.y * (who.tall() * 0.98)
	if t < 1.0:
		_prey.global_position = _prey_from.lerp(to, t) + Vector3.UP * sin(t * PI) * 1.7
		_prey.rotation = Vector3(0, _time * 5.0, lerpf(-0.9, 0.9, t)) if not _on_head else Vector3(0, _yaw, TAU * t)
		return
	if who == null:
		sound("splash", -13.0, 1.5)
		puff(to + Vector3(0, 0.25, 0), 22, 40.0, 3.2)
		_prey.hide()
		_prey_time = -1.0
		return
	if t - delta / 1.05 < 1.0:
		sound("boing", -9.0, 1.2)
	# it stays there till the end of the trip: a hat!
	_prey.global_position = to + Vector3(0, 0.10, 0)
	_prey.rotation = Vector3(0, who.rotation.y + PI / 2.0, 0.22 * sin(_time * (16.0 if _prey.name == "Catch" else 3.0)))
	if _phase == Phase.MOORED:
		_leap_out(_prey.name, to, spot(0.4, 2.6), false)
		_prey_from = to


# --- penguins ---

func _play(who: Resident, hurry: bool) -> void:
	var speed := 1.9 if hurry else 1.25
	var seat := -1
	if _phase == Phase.MOORED and not (users().size() <= 1 and randf() < 0.35 and not hurry):
		for i in 3:
			if not _sails(i) or _crew[i] == who:
				seat = i
				break
	walk(who, -1.3, 0.1, speed)
	enter(who)
	who.steps.append({"call": sound.bind("creak", -14.0, randf_range(1.1, 1.4))})
	if seat >= 0:
		_crew[seat] = who
		_aboard[seat] = false
		_go_sailing(who, seat, speed)
	else:
		_go_diving(who, speed)


func _go_sailing(who: Resident, seat: int, speed: float) -> void:
	var start := point("pier0")
	var edge := Vector3(point("moor").x + [0.45, 0.0, -0.45][seat], start.y, start.z + 0.15)
	who.steps.append({"way": PackedVector3Array([start, edge]), "speed": speed})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:  # missed it: waits and waves
		if _phase != Phase.MOORED and not who.busy:
			who.trick("wave")
		return _phase == Phase.MOORED or time > 16.0})
	var trip := {"number": 0}
	who.steps.append({"call": func() -> void:
		trip.number = _trips
		_aboard[seat] = true
		_alone = 0.0
		_rock = 0.8
		sound("jump", -10.0, 0.9 + 0.1 * seat)})
	ride(who, _boat, ABOARD[seat], func(time: float) -> bool:
		if time > 0.5:
			who.wings = 0.30 + 0.30 * sin(time * 4.0 + seat) if _phase != Phase.MOORED else 0.1
			who.beak = 0.8 if _phase == Phase.FISHING and _fished > 0.9 and _fished < 1.6 else 0.0
		return _trips > trip.number, 0.0, false)
	who.steps.append({"call": func() -> void:
		_aboard[seat] = false
		who.wings = 0.0
		who.beak = 0.0
		who.quack()})
	leave(who, -0.8 - 0.75 * seat, 2.6 - 0.5 * (seat % 2), ["dance", "flap", "wobble"][seat])


func _go_diving(who: Resident, speed: float) -> void:
	var head := point("pier2")
	var water := spot(DIVE.x, DIVE.y)
	water.y = map.water
	who.steps.append({"way": PackedVector3Array([point("pier0"), point("pier1"), head]), "speed": speed})
	who.steps.append({"face": 0.5})
	who.steps.append({"trick": ["flap", "stretch", "wave"].pick_random()})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:  # not onto the boat
		if not who.busy and time > 0.4:
			who.trick("wobble")
		return Vector2(_boat.position.x, _boat.position.z).distance_to(DIVE) > 1.9 or time > 6.0})
	who.steps.append({"call": func() -> void:
		who.quack()
		sound("boing", -8.0, 0.9)})
	var flips := 1 + randi() % 2
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var t := clampf(time / 1.25, 0.0, 1.0)
		who.eyes = "happy"
		who.wings = 0.9
		Toys._tumble(who, head.lerp(water, t) + Vector3(0, 8.4 * t * (1.0 - t), 0), flips * TAU * smoothstep(0.05, 0.95, t))
		who.rotation.y = lerp_angle(who.rotation.y, 1.0, 0.15)
		return t >= 1.0})
	who.steps.append({"call": func() -> void:
		who.rotation.x = 0.0
		who.position = water
		who.wings = 0.0
		sound("splash", -4.0, 0.9)
		puff(water + Vector3(0, 0.1, 0), 60, 45.0, 6.0)
		puff(water + Vector3(0, 0.1, 0), 30, 80.0, 3.0, Color.WHITE, 0.09)})
	var laps := PackedVector3Array()
	for at: Vector2 in [Vector2(4.1, 3.5), Vector2(5.0, 3.3), Vector2(4.5, 2.1)]:
		laps.append(position + Vector3(at.x, map.water, at.y))
	who.steps.append({"way": laps, "stance": "swim", "speed": 1.5})
	leave(who, 4.5, 0.6, "shake")
