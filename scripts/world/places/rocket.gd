extends Place
## One penguin climbs into the rocket and looks out of the window; five lamps count down, the rocket flies away, comes back on a
## parachute, and out staggers a proud astronaut. The others cheer. The rocket flies by itself (_fly): when its passenger is called
## away, it simply comes home.

enum Phase { READY, COUNT, UP, AWAY, DOWN, HOME }

const SKY := 19.0  # so high it is out of sight
const HIDE := 8.0  # above this the passenger is not shown any more
const BEAT := 0.5  # of the countdown
const FALL := 3.8  # seconds under the parachute

var _phase := Phase.READY
var _clock := 0.0  # in this phase
var _height := 0.0
var _rocket: Node3D
var _door: Node3D
var _arm: Node3D
var _flame: Node3D
var _chute: Node3D
var _lamp: Node3D
var _lights: Array[Node3D] = []
var _rest: Vector3
var _lit := 0  # lamps of the countdown
var _open := 0.0  # the door
var _tap := 9.0
var _passenger: Resident
var _aboard := false
## Those who watch: on the left, on the right.
var _crowd: Array[Resident] = [null, null]


func _build() -> void:
	seats = 3
	guests = 3
	rest = 18.0
	tall = 5.9
	_rocket = node("Rocket")
	_door = node("Door")
	_arm = node("Arm")
	_flame = node("Flame")
	_chute = node("Chute")
	_lamp = node("Lamp")
	_rest = _rocket.position
	for i in 5:
		_lights.append(node("Light%d" % i))
	_flame.hide()
	_chute.hide()
	(_chute as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(delta: float) -> void:
	super(delta)
	_fly(delta)


func _tapped() -> void:
	_tap = 0.0
	sound("beep", -8.0, 1.2)


func _live(delta: float) -> void:
	_tap += delta
	_lamp.visible = fposmod(_time, 1.4) < 0.7
	for i in 5:
		var on := i < _lit
		if _phase == Phase.READY:
			on = int(_tap * 14.0) % 5 == i if _tap < 1.1 else int(_time * 1.6) % 9 == i  # a small light runs round while it waits
		elif _phase == Phase.HOME:
			on = int(_time * 6.0) % 2 == i % 2
		_lights[i].visible = on
	var away := _phase in [Phase.UP, Phase.AWAY, Phase.DOWN] or (_phase == Phase.COUNT and _clock > BEAT * 1.5)
	_arm.rotation.y = move_toward(_arm.rotation.y, 1.35 if away else 0.0, delta * 0.9)
	var visitor := _busy(_passenger) and _passenger.away and not _aboard
	_open = move_toward(_open, 1.0 if visitor and _phase in [Phase.READY, Phase.HOME] else 0.0, delta * 3.5)
	_door.rotation.y = 2.0 * smoothstep(0.0, 1.0, _open)


# --- the rocket ---

func _go(phase: Phase) -> void:
	_phase = phase
	_clock = 0.0


func _fly(delta: float) -> void:
	for i in _crowd.size():
		if _crowd[i] and not _busy(_crowd[i]):  # called away: does not stare at the sky any more
			_crowd[i].watch = Vector2.INF
			_crowd[i] = null
	if not _busy(_passenger):
		_passenger = null
		_aboard = false
	var before := _clock
	_clock += delta
	var shake := 0.0
	var fire := 0.0
	match _phase:
		Phase.READY:
			if _aboard:
				_go(Phase.COUNT)
		Phase.COUNT:
			if not _aboard:
				_lit = 0
				_go(Phase.READY)
				return
			if int(_clock / BEAT) != int(before / BEAT) and _lit < 5:
				_lit += 1
				sound("beep", -5.0, 0.8 if _lit < 5 else 1.3)
			shake = 0.012 * _lit
			if _clock > BEAT * 5.6:
				_go(Phase.UP)
				sound("rocket", -2.0)
				sound("snow_boom", -8.0, 0.8)
		Phase.UP:
			# trembles, thinks about it, and off it goes
			var t := maxf(0.0, _clock - 0.55)
			_height = 0.10 * smoothstep(0.0, 0.5, _clock) + 1.2 * t * t + 1.9 * t * t * t
			shake = 0.045 * (1.0 - smoothstep(0.0, 1.4, t))
			fire = smoothstep(0.0, 0.25, _clock) * (1.0 + t * 0.4)
			if int(_clock * 11.0) != int(before * 11.0) and _clock < 1.6:
				_smoke(1.0)
			if _height > SKY:
				_go(Phase.AWAY)
		Phase.AWAY:
			_lit = 0
			if before < 0.7 and _clock >= 0.7:  # a twinkle high up
				var far := _world(Vector3(0, 0, -1.0)) + Vector3.UP * 7.2
				puff(far, 10, 180.0, 1.0, Color("#fff6b0"), 0.06, 0.6, Vector3.UP, 0.0)
				sound("crystal", -9.0, 1.7)
			if _clock > 1.7:
				_go(Phase.DOWN)
				sound("whistle", -13.0, 0.7)
		Phase.DOWN:
			var t := clampf(_clock / FALL, 0.0, 1.0)
			_height = SKY * pow(1.0 - t, 1.7)
			fire = 0.45 * smoothstep(0.82, 0.88, t) * (1.0 - smoothstep(0.985, 1.0, t))
			if int(_clock * 8.0) != int(before * 8.0) and t > 0.84:
				_smoke(0.6)
			if t >= 1.0:
				_go(Phase.HOME)
				sound("snow_boom", -4.0)
				sound("fanfare", -7.0)
				_smoke(1.2)
				_smoke(1.2)
		Phase.HOME:
			if _clock > 1.2 and not _aboard and _passenger == null:
				_go(Phase.READY)
	if not seen:
		return
	_rocket.position = _rest + Vector3(randf_range(-shake, shake), _height, randf_range(-shake, shake))
	_rocket.visible = _phase != Phase.AWAY
	var swing := sin(_clock * 2.3) * 0.13 * (1.0 - smoothstep(0.75, 1.0, _clock / FALL)) if _phase == Phase.DOWN else 0.0
	_rocket.rotation = Vector3(swing * 0.4, 0, swing)
	if _phase == Phase.HOME:  # bounces softly on its fins
		var squash := exp(-_clock * 5.0) * cos(_clock * 22.0) * 0.10
		_rocket.scale = Vector3(1.0 + squash, 1.0 - squash, 1.0 + squash)
	else:
		_rocket.scale = Vector3.ONE
	_flame.visible = fire > 0.02
	if _flame.visible:
		_flame.scale = Vector3(1.0 + 0.12 * sin(_time * 47.0), fire * (1.0 + 0.2 * sin(_time * 61.0)), 1.0 + 0.12 * sin(_time * 53.0))
	_chute.visible = _phase == Phase.DOWN or (_phase == Phase.HOME and _clock < 0.8)
	if _chute.visible:
		var out := 1.0 if _phase == Phase.DOWN else 1.0 - smoothstep(0.1, 0.8, _clock)
		_chute.scale = Vector3(0.4 + 0.6 * out + 0.03 * sin(_time * 7.0), maxf(0.05, out), 0.4 + 0.6 * out + 0.03 * sin(_time * 7.0))


## A point of the place, measured from the foot of the resting rocket, in the world.
func _world(at: Vector3) -> Vector3:
	return position + _rest + at


## Clouds that roll away over the pad.
func _smoke(much: float) -> void:
	puff(_world(Vector3(0, 0.15, 0)), int(14 * much), 88.0, 5.5 * much, Color("#f3f1ee"), 0.26, 1.0, Vector3.UP, -7.0)
	puff(_world(Vector3(0, 0.15, 0)), int(8 * much), 88.0, 4.0 * much, Color("#ffd9a0"), 0.17, 0.7, Vector3.UP, -6.0)


# --- the penguins ---

func _busy(who: Resident) -> bool:
	return is_instance_valid(who) and who.toy == id


func _play(who: Resident, hurry: bool) -> void:
	if _passenger == who:
		_passenger = null
		_aboard = false
	if not _busy(_passenger) and _phase in [Phase.READY, Phase.HOME]:
		_passenger = who
		_aboard = false
		_ride(who, hurry)
	else:
		_cheer(who, hurry)


## The size at which a penguin fits into the cabin.
func _small(who: Resident) -> float:
	return minf(0.96 / float(Penguin.SHAPES[who.species]["head_z"]), 0.86)


func _ride(who: Resident, hurry: bool) -> void:
	var small := _small(who)
	var stairs := point("steps%d" % (0 if who.position.x < _world(Vector3.ZERO).x else 1))
	var pad := point("pad")
	var inside := point("door")
	walk(who, stairs.x - position.x, stairs.z - position.z, 2.0 if hurry else 1.3)
	enter(who)
	leap(who, pad, 0.6, 0.6)
	who.steps.append({"act": func(time: float, delta: float) -> bool:  # goodbye!
		who.rotation.y = lerp_angle(who.rotation.y, 0.0 if time < 0.8 else PI, 1.0 - exp(-11.0 * delta))
		who.wings = 0.7 + 0.3 * sin(time * 20.0) if time < 0.8 else 0.0
		who.eyes = "happy"
		return time > 1.1})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var t := clampf(time / 0.5, 0.0, 1.0)
		who.position = pad.lerp(inside, t) + Vector3.UP * sin(t * PI) * 0.45
		who.scale = Vector3.ONE * lerpf(1.0, small * 0.9, smoothstep(0.3, 1.0, t))
		return t >= 1.0})
	who.steps.append({"call": func() -> void:
		who.hide()
		sound("click", -6.0, 0.6)
		_aboard = _passenger == who})
	# at the window: from the countdown until the rocket is home
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var there := _rocket.global_transform * (_world(Vector3.ZERO).direction_to(point("window")) * _world(Vector3.ZERO).distance_to(point("window")))
		var show_ := time > 0.35 and _height < HIDE and _phase != Phase.AWAY and seen
		who.visible = show_
		who.position = there if _height < HIDE else pad
		who.position.y -= float(Penguin.SHAPES[who.species]["head_z"]) * small + 0.07
		who.scale = Vector3.ONE * small
		who.rotation = Vector3(0, sin(time * 1.3) * 0.25, 0)
		who.eyes = "happy" if _phase in [Phase.READY, Phase.COUNT] and _lit < 5 else "open"
		who.beak = 0.9 if _phase == Phase.UP else 0.0
		return _passenger != who or (_phase == Phase.HOME and _clock > 1.0) or time > 24.0})
	# out again, everything spins
	var out := point("pad")
	who.steps.append({"call": func() -> void:
		_aboard = false
		who.beak = 0.0
		who.position = inside
		who.rotation = Vector3.ZERO
		who.scale = Vector3.ONE * small
		who.show()})
	who.steps.append({"wait": 0.35})
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var t := clampf(time / 0.45, 0.0, 1.0)
		who.position = inside.lerp(out, t) + Vector3.UP * sin(t * PI) * 0.4
		who.scale = Vector3.ONE * lerpf(small, 1.0, t)
		return t >= 1.0})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var dizzy := 1.0 - smoothstep(1.3, 1.9, time)
		who.position = out + Vector3(sin(time * 3.4) * 0.32 * dizzy, 0, absf(sin(time * 2.1)) * 0.10)
		who.rotation.y = sin(time * 2.6) * 0.9 * dizzy
		who.lean = Vector2(cos(time * 4.1) * 0.16, sin(time * 4.1) * 0.24) * dizzy
		who.waddle = dizzy
		who.walked += delta * 1.0 * dizzy
		who.wings = 0.5 * dizzy
		who.eyes = "sleep" if int(time * 3.0) % 2 == 0 and dizzy > 0.5 else "open"
		if int(time * 5.0) != int((time - delta) * 5.0) and dizzy > 0.3:  # little stars round the head
			puff(who.position + Vector3(sin(time * 9.0) * 0.4, who.tall() + 0.1, cos(time * 9.0) * 0.3), 3, 180.0, 0.6, Color("#ffd93b"), 0.05, 0.6, Vector3.UP, 0.0)
		return time > 1.9})
	who.steps.append({"call": func() -> void:
		who.lean = Vector2.ZERO
		who.quack()
		for color: Color in [Color("#ff5f6d"), Color("#ffd93b"), Color("#49a8ff")]:
			puff(who.position + Vector3(0, who.tall(), 0), 14, 50.0, 4.4, color, 0.06, 1.2)})
	leave(who, 0.9, 2.3, "signature")


func _cheer(who: Resident, hurry: bool) -> void:
	# their own places, away from the smoke and not in front of each other
	if who in _crowd:
		_crowd[_crowd.find(who)] = null
	var place := 1 if _busy(_crowd[0]) else 0
	_crowd[place] = who
	var side := -1.0 if place == 0 else 1.0
	var x := -2.7 if side < 0.0 else 3.0
	walk(who, x, 1.7, 1.8 if hurry else 1.2)
	who.steps.append({"face": 0.5 * -side})
	var state := {"beat": 0, "hop": 9.0, "idle": 0.0, "foot": Vector3.ZERO}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			state.foot = who.position
		state.hop += delta
		state.idle = state.idle + delta if _phase == Phase.READY else 0.0
		var to_pad := PI - 0.75 * -side
		var facing := 0.5 * -side
		who.eyes = "open"
		who.wings = 0.0
		who.watch = Vector2.INF
		match _phase:
			Phase.COUNT:  # a hop for every number
				if _lit != state.beat:
					state.beat = _lit
					state.hop = 0.0
				who.wings = 0.9 * maxf(0.0, 1.0 - state.hop * 2.5)
				who.eyes = "happy"
			Phase.UP:
				facing = to_pad
				who.watch = Vector2(0, -0.45)
				who.wings = 0.8 + 0.2 * sin(time * 24.0)
				who.beak = 0.8
				state.beat = 0
			Phase.AWAY, Phase.DOWN:
				facing = to_pad
				who.watch = Vector2(0.35 * sin(time * 1.6), -0.45 if _height > 2.0 else -0.1)
				who.wings = 0.7 + 0.3 * sin(time * 15.0) if _phase == Phase.DOWN else 0.0
				who.eyes = "happy" if _phase == Phase.DOWN else "open"
				who.beak = 0.0
			Phase.HOME:
				state.hop = fposmod(time, 0.55)
				who.wings = 0.9
				who.eyes = "happy"
		who.rotation.y = lerp_angle(who.rotation.y, facing, 1.0 - exp(-7.0 * delta))
		who.position = (state.foot as Vector3) + Vector3.UP * maxf(0.0, sin(clampf(state.hop / 0.42, 0.0, 1.0) * PI)) * 0.4
		return (_phase == Phase.HOME and _clock > 2.6) or (state.idle > 9.0) or (state.idle > 2.0 and _passenger == null) or time > 26.0})
	who.steps.append({"call": func() -> void:
		who.watch = Vector2.INF
		who.beak = 0.0
		who.position = map.free_near(who.position)})
	leave(who, x * 0.75, 2.1)
