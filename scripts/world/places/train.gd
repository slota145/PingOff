extends Place
## The little railway: one penguin drives, two sit in the wagons, and after a whistle they ride two laps round the shelter.
## Whoever stands on the track hops aside; whoever comes too late waves and runs along.

## The track, as in tools/blender/lands/train.py: half of a straight piece, the half circles and their middle line.
const HALF := 1.5
const BEND := 2.4
const DEEP := -0.55
const LONG := 4.0 * HALF + TAU * BEND
const STOP := 2.95
const LAPS := 2.0
const FAST := 3.5
const BEHIND: Array[float] = [0.0, 1.70, 3.02]
## Where they stand in the cab and in the wagons.
const PLACES: Array[Vector3] = [Vector3(-0.62, 0.55, 0), Vector3(0, 0.54, 0), Vector3(0, 0.54, 0)]
const SMOKE: Array[Color] = [Color("#ffffff"), Color("#e8eef6"), Color("#d5dde8")]

var _seats: Array[Resident] = [null, null, null]
## The frame in which somebody was last seen on each seat: nobody has to say goodbye.
var _last := PackedInt64Array([-9, -9, -9])
var _cars: Array[Node3D] = []
## Wheels with their radius.
var _wheels: Dictionary[Node3D, float] = {}
var _rod: Node3D
var _rod_at := Vector3.ZERO
var _went := 0.0
var _speed := 0.0
var _running := false
var _wait := 0.0
var _puff := 0.0
var _whistled := -9.0
var _shake := 0.0
var _boost := 0.0
var _chug: AudioStreamPlayer


func _build() -> void:
	seats = 3
	guests = 3
	tall = 3.7
	rest = 16.0
	for part: String in ["Engine", "WagonA", "WagonB"]:
		_cars.append(node(part))
	_wheels = {node("EngineBig"): 0.30, node("EngineSmall0"): 0.20, node("EngineSmall1"): 0.20}
	for part: String in ["WagonAWheel0", "WagonAWheel1", "WagonBWheel0", "WagonBWheel1"]:
		_wheels[node(part)] = 0.18
	_rod = node("Rod")
	_rod_at = _rod.position
	_chug = loop("chug", -11.0)
	_place_cars()


## A point of the track so many metres from its beginning (the train goes to the left in front).
static func track(s: float) -> Vector3:
	s = fposmod(s, LONG)
	if s < 2.0 * HALF:
		return Vector3(HALF - s, 0, DEEP + BEND)
	s -= 2.0 * HALF
	if s < PI * BEND:
		return Vector3(-HALF - BEND * sin(s / BEND), 0, DEEP + BEND * cos(s / BEND))
	s -= PI * BEND
	if s < 2.0 * HALF:
		return Vector3(s - HALF, 0, DEEP - BEND)
	s = (s - 2.0 * HALF) / BEND
	return Vector3(HALF + BEND * sin(s), 0, DEEP - BEND * cos(s))


## The front and the back wheels stand on the track, the body lies between them.
func _place_cars() -> void:
	for i in 3:
		var s := STOP + _went - BEHIND[i]
		var axle := 0.5 if i == 0 else 0.33
		var front := track(s + axle)
		var back := track(s - axle)
		var way := front - back
		_cars[i].position = (front + back) / 2.0
		_cars[i].rotation = Vector3(0, atan2(-way.z, way.x), 0)
		var shake := _shake * sin(_time * 34.0 + i * 1.7) * 0.02 + 0.012 * sin(_went * 7.0 + i * 2.0) * minf(_speed, 1.0)
		_cars[i].position.y = maxf(0.0, shake)
		_cars[i].rotation.x = shake * 0.8
	for wheel in _wheels:
		wheel.rotation.z = -_went / _wheels[wheel]
	var turn := -_went / 0.30
	_rod.position = _rod_at + Vector3(cos(turn), sin(turn), 0) * 0.12


func _process(delta: float) -> void:
	super(delta)
	_drive(delta)  # also when nobody looks: the passengers want to arrive


func _aboard(seat: int) -> bool:
	return Engine.get_process_frames() - _last[seat] <= 2


func _drive(delta: float) -> void:
	_shake = move_toward(_shake, 0.0, delta * 1.5)
	_boost = move_toward(_boost, 0.0, delta)
	if not _running:
		var here := range(3).filter(func(seat: int) -> bool: return _aboard(seat)).size()
		_wait = _wait + delta if here > 0 else 0.0
		if here > 0 and _wait > 0.7 and (here == users().size() or _wait > 7.0):
			_running = true
			_went = 0.0
			_speed = 0.0
			_whistle(-7.0)
			_chug.play()
		elif seen and _shake <= 0.0:  # a breath of steam now and then
			_puff -= delta
			if _puff < 0.0:
				_puff = 1.3
				_smoke(2, 0.8)
		if _shake > 0.0:
			_place_cars()
		return
	var left := LAPS * LONG - _went
	_speed = minf(move_toward(_speed, FAST + 1.3 * minf(_boost, 1.0), delta * 1.7), sqrt(maxf(0.0, 3.4 * left)) + 0.08)
	var before := _went
	_went = minf(_went + _speed * delta, LAPS * LONG)
	_chug.pitch_scale = clampf(0.55 + _speed * 0.16, 0.5, 1.4)
	_puff -= delta * maxf(0.5, _speed)
	if _puff < 0.0:
		_puff = 0.62
		_smoke(3, 1.4)
	if before < LONG * 0.94 and _went >= LONG * 0.94:
		_whistle(-10.0)
	_clear_way()
	_place_cars()
	if _went >= LAPS * LONG:
		_running = false
		_speed = 0.0
		_wait = 0.0
		_chug.stop()
		sound("bell", -10.0)
		for side: float in [-0.5, 0.5]:
			puff(_cars[0].global_transform * Vector3(0.4, 0.3, side), 8, 40.0, 1.6, Color.WHITE, 0.10, 0.6, Vector3(0, 0.3, signf(side)), 0.5)


func _smoke(amount: int, speed: float) -> void:
	puff(_cars[0].global_transform * Vector3(0.52, 2.0, 0), amount, 22.0, speed, SMOKE.pick_random(), 0.15, 1.3, Vector3.UP, 0.5)


func _whistle(volume: float) -> void:
	if _time - _whistled < 1.0:
		return
	_whistled = _time
	sound("whistle", volume, randf_range(0.95, 1.05))
	puff(_cars[0].global_transform * Vector3(0.10, 1.55, 0), 10, 12.0, 3.4, Color.WHITE, 0.07, 0.6, Vector3.UP, 1.0)


## Penguins on the track right before the engine hop aside.
func _clear_way() -> void:
	for ahead: float in [1.2, 2.0]:
		var at := position + track(STOP + _went + ahead)
		for who in enclosure.residents:
			if who.away or who.held or Vector2(who.position.x - at.x, who.position.z - at.z).length() > 1.05:
				continue
			var out := who.position - position - Vector3(clampf(who.position.x - position.x, -HALF, HALF), 0, DEEP)
			out.y = 0.0
			var to := who.position + out.normalized() * 1.5
			if out.length() < BEND - 0.25 or map.free_near(to).distance_to(at) < 1.1:
				to = who.position - out.normalized() * 1.5
			who.stop()
			who.away = true  # until it has landed
			who.quack()
			who.steps.append({"jump": map.free_near(to), "high": 1.1, "time": 0.5})
			who.steps.append({"call": func() -> void: who.away = false})
			who.steps.append({"trick": ["wobble", "flap", "wave"].pick_random()})
			_whistle(-10.0)


func _tapped() -> void:
	_shake = 1.0
	_whistled = -9.0
	_whistle(-5.0)
	_smoke(12, 3.0)
	if _running:
		_boost = 3.0


# --- the passengers ---

## Nobody goes to a train that has left.
func tempting() -> bool:
	return super() and not _running


func _play(who: Resident, hurry: bool) -> void:
	for i in 3:
		if _seats[i] == who:
			_seats[i] = null
	if _running:
		_too_late(who)
		return
	var seat := -1
	for i in 3:
		if not (is_instance_valid(_seats[i]) and _seats[i].toy == id):
			seat = i
			break
	if seat < 0:
		who.toy = ""
		return
	_seats[seat] = who
	var small := minf(0.88, (1.42 if seat == 0 else 1.55) / who.tall())
	var door := track(STOP - BEHIND[seat] + (0.62 if seat == 0 else 0.0))
	if hurry:  # the player and the driver are waiting
		leap(who, map.free_near(spot(door.x, 2.9)), 1.3, 0.7)
	else:
		walk(who, door.x, 2.9)
	who.steps.append({"call": func() -> void:
		if _running:
			who.steps.resize(1)  # this step; the rest of the plan has left with the train
			_too_late(who)
		else:
			who.away = true})
	who.steps.append({"face": PI})
	var at := position + door + Vector3(0, PLACES[seat].y, 0)
	var state := {"rode": false, "hands": false}
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.scale = Vector3.ONE * lerpf(1.0, small, minf(time / 0.3, 1.0))
		return time >= 0.3})
	leap(who, at, 1.0, 0.5)
	who.steps.append({"call": func() -> void:
		_shake = 0.6
		sound("boing", -16.0, 1.3)})
	ride(who, _cars[seat], PLACES[seat], func(time: float) -> bool:
		_last[seat] = Engine.get_process_frames()
		state.rode = state.rode or _running
		var bend := absf(track(STOP + _went - BEHIND[seat]).x) > HALF
		if seat == 0:
			who.wings = 0.25 + 0.15 * sin(time * 7.0) if _running else 0.9 * absf(sin(time * 5.0))
			who.watch = Vector2(-0.35 if bend else 0.0, 0.05)
		else:  # hands up in the bends
			who.wings = move_toward(who.wings, 0.95 if bend and _speed > 1.5 else 0.15, 0.09)
			who.lean.y = (0.16 if bend else 0.0) * minf(_speed / 3.0, 1.0)
		return state.rode and not _running, PI / 2.0)
	who.steps.append({"call": func() -> void:
		who.watch = Vector2.INF
		who.lean = Vector2.ZERO
		who.quack()})
	who.steps.append({"wait": 0.15 + 0.3 * seat, "eyes": "happy"})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.scale = Vector3.ONE * lerpf(small, 1.0, minf(time / 0.2, 1.0))
		return time >= 0.2})
	leave(who, door.x - 0.3 + 0.3 * seat, 2.9, ["wave", "flap", "spin", "hop"].pick_random())


## The train is gone: it runs along the track, waves, and tries again another time.
func _too_late(who: Resident) -> void:
	if who in _seats:
		_seats[_seats.find(who)] = null
	walk(who, randf_range(-2.0, 1.4), 3.0, 2.4)
	who.steps.append({"face": PI})
	who.steps.append({"trick": "hop"})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var way := _cars[2].global_position - who.position  # looks after it
		who.rotation.y = lerp_angle(who.rotation.y, atan2(way.x, way.z), 1.0 - exp(-6.0 * delta))
		who.wings = 0.5 + 0.45 * sin(time * 11.0)
		return time > 3.0})
	who.steps.append({"call": func() -> void:
		who.toy = ""
		who.wings = 0.0})
	who.steps.append({"trick": "wave"})
