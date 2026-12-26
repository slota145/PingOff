extends Place
## The playground: two swings that go higher and higher, a seesaw (it calls a friend when nobody sits on the other side) and
## a climbing dome with a hop on its top.

enum Seat {SWING_L, SWING_R, SAW_L, SAW_R, DOME}

## Where one stands on the seesaw, from its middle.
const ARM := 1.42
const TILT := 0.30

var _seats: Array[Resident] = [null, null, null, null, null]
## The frame in which somebody was last seen on each seat: nobody has to say goodbye.
var _last := PackedInt64Array([-9, -9, -9, -9, -9])
var _swings: Array[Node3D] = []
var _wide := PackedFloat32Array([0.10, 0.07])
var _phase := PackedFloat32Array([0.0, 1.4])
var _saw: Node3D
var _dome: Node3D
var _ball: Node3D
var _tilt := -TILT
var _beat := 0.0
var _press := 0.0
var _hop := 0.0


func _build() -> void:
	seats = 5
	guests = 4
	tall = 3.6
	rest = 9.0
	for i in 2:
		_swings.append(node("Swing%d" % i))
	_saw = node("Seesaw")
	_dome = node("Dome")
	_ball = node("Ball")


func _live(delta: float) -> void:
	for i in 2:
		var used := _on(i)
		var before := sin(_phase[i])
		_wide[i] = move_toward(_wide[i], 0.98 if used else 0.06, delta * (0.15 if used else 0.30))
		_phase[i] += delta * 2.55
		_swings[i].rotation.x = sin(_phase[i]) * _wide[i]
		if used and _wide[i] > 0.25 and before * sin(_phase[i]) <= 0.0:
			sound("creak", -22.0 + 8.0 * _wide[i], 0.95 + 0.25 * i + 0.1 * signf(cos(_phase[i])))
	_move_saw(delta)
	# the dome gives way under the hops
	_press = move_toward(_press, 0.0, delta * 2.2)
	var bend := 0.09 * _press * cos((1.0 - _press) * 16.0)
	_dome.scale = Vector3(1.0 + bend * 0.5, 1.0 - bend, 1.0 + bend * 0.5)
	if _hop > 0.0:
		_hop = maxf(0.0, _hop - delta)
		var t := fmod(1.8 - _hop, 0.6) / 0.6
		_ball.position.y = map.height_at(position + _ball.position) + 0.23 + 4.0 * t * (1.0 - t) * 0.42 * _hop
		_ball.rotate_y(delta * 5.0)


func _move_saw(delta: float) -> void:
	var left := _on(Seat.SAW_L)
	var right := _on(Seat.SAW_R)
	var before := _tilt
	if left and right:
		_beat += delta * 3.3
		_tilt = TILT * clampf(1.35 * sin(_beat), -1.0, 1.0)
		if absf(_tilt) >= TILT and absf(before) < TILT:
			sound("boing", -13.0, 0.85 if _tilt > 0.0 else 1.1)
			puff(_saw.global_transform * Vector3(-1.8 * signf(_tilt), 0, 0), 8, 70.0, 1.6, Color.WHITE, 0.05, 0.5)
	elif left or right:
		_tilt = move_toward(_tilt, TILT if left else -TILT, delta * 1.6)  # down where it sits
		_beat = asin(clampf(_tilt / TILT, -1.0, 1.0) / 1.35)
	else:
		_tilt = move_toward(_tilt, -TILT, delta * 0.6)
	_saw.rotation.z = _tilt


func _on(seat: int) -> bool:
	return Engine.get_process_frames() - _last[seat] <= 2


func _tapped() -> void:
	for i in 2:
		_wide[i] = maxf(_wide[i], 0.42)
	sound("boing", -9.0, 1.2)
	_press = 1.0
	_hop = 1.8
	puff(point("dome"), 16, 70.0, 3.0, Color("#ffd23c"), 0.06)


## The seat stays with this penguin as long as it plays here.
func _taken(seat: int) -> bool:
	return is_instance_valid(_seats[seat]) and _seats[seat].toy == id


func _choose(who: Resident) -> int:
	for i in 5:
		if _seats[i] == who:
			_seats[i] = null
	var free: Array = range(5).filter(func(seat: int) -> bool: return not _taken(seat))
	for pair: Array in [[Seat.SAW_L, Seat.SAW_R], [Seat.SAW_R, Seat.SAW_L]]:  # somebody waits for a friend
		if _taken(pair[0]) and pair[1] in free:
			return pair[1]
	return free.pick_random() if not free.is_empty() else -1


func _play(who: Resident, _hurry: bool) -> void:
	var seat := _choose(who)
	if seat < 0:  # cannot happen, but nobody should stand here for ever
		who.toy = ""
		return
	_seats[seat] = who
	if seat <= Seat.SWING_R:
		_swing(who, seat)
	elif seat == Seat.DOME:
		_climb(who)
	else:
		_balance(who, seat)


# --- the swing ---

func _swing(who: Resident, i: int) -> void:
	var at := _swings[i].position.x
	walk(who, at, 0.1)
	enter(who)
	who.steps.append({"face": 0.0})
	var long := randf_range(9.0, 12.0)
	ride(who, _swings[i], Vector3(0, -2.49, 0), func(time: float) -> bool:
		_last[i] = Engine.get_process_frames()
		# pushes with the whole body
		who.wings = 0.25 + 0.55 * maxf(0.0, sin(_phase[i])) * _wide[i]
		who.lean.x = 0.22 * cos(_phase[i]) * _wide[i]
		if time > 6.0 and int(time * 2.0) != int((time - 0.034) * 2.0) and randf() < 0.3:
			puff(who.position + Vector3.UP * who.tall(), 5, 60.0, 1.6, Color("#ff8fd0"), 0.05, 0.7, Vector3.UP, 1.0)
		# off with the swing in front: the farthest leap
		return time > long and sin(_phase[i]) < -0.8, 0.0, false)
	# it flies from the swing and turns over in the air
	_fly(who, spot(at * 0.55 + 0.7, 2.6 - 0.3 * i), 1.3, 1.0, 1)
	leave(who, at * 0.55 + 0.7, 2.6 - 0.3 * i, ["flop", "wave", "flap"].pick_random())


## A flight with somersaults round the middle of the body.
func _fly(who: Resident, to: Vector3, high: float, time: float, turns: int) -> void:
	var way := {"from": Vector3.ZERO, "to": Vector3.ZERO, "yaw": 0.0}
	who.steps.append({"act": func(now: float, delta: float) -> bool:
		if now <= delta * 1.5:
			way.from = who.position
			way.to = map.free_near(to)
			way.yaw = atan2(way.to.x - way.from.x, way.to.z - way.from.z)
			sound("jump", -8.0)
		var t := clampf(now / time, 0.0, 1.0)
		var foot := (way.from as Vector3).lerp(way.to, t) + Vector3.UP * sin(t * PI) * high
		who.eyes = "happy"
		who.wings = 1.0 - t
		who.rotation = Vector3(lerpf(0.0, TAU * turns, smoothstep(0.05, 0.95, t)), lerp_angle(who.rotation.y, way.yaw, 0.2), 0)
		var centre := Vector3(0, who.tall() * 0.45, 0)
		who.position = foot + centre - who.basis.orthonormalized() * centre
		if t < 1.0:
			return false
		who.rotation.x = 0.0
		who.position = way.to
		puff(who.position, 16, 80.0, 2.2, Color("#f4faff"), 0.07)
		return true})


# --- the seesaw ---

func _balance(who: Resident, seat: int) -> void:
	var side := -1.0 if seat == Seat.SAW_L else 1.0
	var other := Seat.SAW_R if seat == Seat.SAW_L else Seat.SAW_L
	var near := _saw.transform * Vector3(side * 2.5, 0, 0.5)
	walk(who, near.x, near.z)
	enter(who)
	var state := {"alone": 0.0, "together": 0.0, "called": false, "met": false, "up": 0.0, "v": 0.0}
	ride(who, _saw, Vector3(side * ARM, 0.16, 0), func(time: float) -> bool:
		var delta := get_process_delta_time()
		if time < 0.45:
			return false
		_last[seat] = Engine.get_process_frames()
		if _on(other):
			state.met = true
			state.together += delta
			who.watch = Vector2(0, 0.1)
			# thrown up a little from the upper end
			if _tilt * -side >= TILT and state.up <= 0.0:
				pass
			elif _tilt * -side < -TILT * 0.95 and state.up <= 0.0 and state.v == 0.0:
				state.v = 2.6
		else:
			if state.met:  # the friend went away
				return true
			state.alone += delta
			# looks round for somebody: left, right, up
			who.watch = Vector2(sin(state.alone * 2.6) * 0.9, 0.1)
			who.eyes = "open"
			if state.alone > 1.3 and not state.called:
				state.called = true
				who.quack()
				_call_friend(seat)
			if state.alone > 5.0 and state.up <= 0.0 and state.v == 0.0:  # then alone: hop, hop
				state.v = 3.0
				sound("boing", -13.0, 1.2)
			if state.alone > 9.5:
				return true
		state.up += state.v * delta
		state.v -= 9.0 * delta
		if state.up <= 0.0:
			state.up = 0.0
			state.v = 0.0
		who.position.y += state.up
		who.wings = clampf(state.up * 2.5, 0.0, 0.9)
		return state.together > 9.0 and _tilt * -side < -TILT * 0.9 if side > 0.0 else state.together > 9.6, -side * PI / 2.0)
	who.steps.append({"call": func() -> void:
		who.watch = Vector2.INF
		if state.met and side > 0.0:  # the last push sends it to the sky
			sound("boing", -6.0, 0.7)
			puff(who.position, 24, 60.0, 4.0, Color("#ffd23c"), 0.06)})
	if side > 0.0:
		_fly(who, spot(1.2, 1.9), 2.6, 1.3, 2)
		leave(who, 1.2, 1.9, "admire")
	else:
		leave(who, -3.0, 2.3, ["hop", "wave"].pick_random())


## Somebody without a job from the neighbourhood comes to the other side.
func _call_friend(seat: int) -> void:
	if users().size() >= seats:
		return
	var best: Resident = null
	for who in enclosure.residents:
		if who.toy == "" and not who.away and not who.held and _seats[seat] != who and enclosure.island.at(who.position) == self:
			if best == null or who.position.distance_to(point("saw")) < best.position.distance_to(point("saw")):
				best = who
	if best:
		best.stop()
		best.quack()
		invite(best, true)


# --- the dome ---

func _climb(who: Resident) -> void:
	var foot := point("dome_foot")
	var top := point("dome")
	var angle := randf_range(-0.7, 0.2)  # where it climbs, 0 = towards the player
	var out := Vector3(sin(angle), 0, cos(angle))
	walk(who, foot.x - position.x + out.x * 1.9, foot.z - position.z + out.z * 1.9)
	enter(who)
	who.steps.append({"face": angle + PI})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		_last[Seat.DOME] = Engine.get_process_frames()
		# up from bar to bar, one wing after the other; near the top a foot slips
		var goes := time * 0.45
		if goes > 0.62:
			goes = maxf(0.38, 0.62 - (time - 1.378) * 1.4) if time < 1.65 else minf(1.0, 0.38 + (time - 1.9) * 0.55 if time > 1.9 else 0.38)
		if time >= 1.378 and time - delta < 1.378:
			sound("creak", -8.0, 1.6)
			_press = 0.7
		var a := goes * PI / 2.0
		var r := 1.55 - 0.15 * goes
		var to := foot + out * cos(a) * r + Vector3.UP * (sin(a) * (top.y - foot.y))
		who.position = who.position.lerp(to, 1.0 - exp(-16.0 * delta))
		who.rotation = Vector3(-0.12 + 0.35 * goes * (1.0 - goes), angle + PI, sin(time * 9.0) * 0.10)
		who.wings = 0.45 + 0.4 * sin(time * 9.0)
		if goes < 1.0:
			return false
		who.position = top
		return true})
	who.steps.append({"call": func() -> void: who.rotation = Vector3(0, who.rotation.y, 0)})
	who.steps.append({"face": 0.15})
	for i in 4:
		who.steps.append({"act": func(time: float, delta: float) -> bool:
			_last[Seat.DOME] = Engine.get_process_frames()
			var high := 0.35 + 0.28 * i
			var long := 2.0 * sqrt(2.0 * high / 10.0)
			var t := minf(time / long, 1.0)
			who.position = top + Vector3.UP * (4.0 * high * t * (1.0 - t))
			who.rotation.y = 0.15 + (TAU * smoothstep(0.0, 1.0, t) if i == 3 else 0.0)
			who.eyes = "happy"
			who.wings = sin(t * PI)
			if t < 1.0:
				return false
			_press = 1.0
			sound("boing", -10.0, 0.9 + 0.12 * i)
			return true})
	who.steps.append({"trick": ["wave", "dance", "admire"].pick_random()})
	leave(who, 1.2 if angle < -0.3 else 2.6, 1.6, "flop")
