extends Place
## A royal reception: guests come over the carpet two by two, bow, the golden gate opens, and they come out on the balcony with
## crowns on their heads. They wave, fireworks burst over the domes, and everybody here dances the royal dance together.
## The place leads the ceremony (_phase, _clock); every guest only does what belongs to this moment (_perform).

enum Phase { IDLE, GATHER, BOW, ENTER, WAVE, DANCE, DOWN }

const SMALL := 0.80  # guests on the balcony
const DANCE := 5.2
const GOLD := Color("#ffd95e")
const COLORS: Array[Color] = [Color("#ff5f6d"), Color("#ffd93b"), Color("#5fe0ff"), Color("#7dff8a"), Color("#ff8fe8")]

var _phase := Phase.IDLE
var _clock := 0.0  # in this phase
## The guests by their place in the procession; null = nobody.
var _guests: Array[Resident] = [null, null, null, null]
var _there: Array[bool] = [false, false, false, false]
var _wings: Array[Node3D] = []
var _flags: Array[Node3D] = []
var _crown: Node3D
var _domes: Array[Vector3] = []
var _open := 0.0
var _tap := 9.0
var _next_shine := 0.0


func _build() -> void:
	seats = 4
	guests = 4
	rest = 22.0
	tall = 7.0
	_wings = [node("GateL"), node("GateR")]
	_flags = [node("FlagL"), node("FlagR")]
	_crown = node("Crown")
	_crown.hide()
	var i := 0
	while _data.points.has("dome%d" % i):
		_domes.append(point("dome%d" % i))
		i += 1


func _process(delta: float) -> void:
	super(delta)
	_lead(delta)


func _live(delta: float) -> void:
	var before := _tap
	_tap += delta
	for i in _domes.size():  # a wave of light over the domes after a tap
		if before < 0.1 + i * 0.09 and _tap >= 0.1 + i * 0.09:
			_shine(i, 12)
	_next_shine -= delta
	if _next_shine <= 0.0:
		_next_shine = randf_range(0.25, 0.7) if _phase < Phase.WAVE else 0.12
		_shine(randi() % _domes.size(), 3)
	_open = move_toward(_open, 1.0 if _phase == Phase.ENTER or (_phase == Phase.BOW and _clock > 1.1) else 0.0, delta * 1.8)
	var rattle := 0.10 * maxf(0.0, 1.0 - _tap * 1.6) * absf(sin(_tap * 26.0))
	for side in 2:
		_wings[side].rotation.y = (1.0 if side == 0 else -1.0) * (1.75 * smoothstep(0.0, 1.0, _open) + rattle)
		var gust := 1.0 + 1.5 * maxf(0.0, 1.0 - _tap)
		_flags[side].rotation = Vector3(0, 0.25 * sin(_time * 2.1 + side) + 0.12 * gust * sin(_time * 7.3 + side * 2.0), 0.04 * sin(_time * 5.1 + side))


func _tapped() -> void:
	_tap = 0.0
	sound("crystal", -6.0, 1.2)
	sound("choir", -10.0)


## Little stars round a golden dome.
func _shine(dome: int, amount: int) -> void:
	var wide := 0.75 if dome == _domes.size() - 1 else 0.4
	var at := _domes[dome] + Vector3(randf_range(-wide, wide), randf_range(-0.9, 0.1) * wide * 1.8, wide * 0.8)
	puff(at, amount, 180.0, 0.9, Color("#fff8cf"), 0.045, 0.7, Vector3.UP, 0.0)


# --- the ceremony ---

func _busy(who: Resident) -> bool:
	return is_instance_valid(who) and who.toy == id


func _go(phase: Phase) -> void:
	_phase = phase
	_clock = 0.0


func _lead(delta: float) -> void:
	var before := _clock
	_clock += delta
	var last := -1
	var waiting := false
	for i in 4:
		if not _busy(_guests[i]):
			_guests[i] = null
			_there[i] = false
		else:
			last = i
			waiting = waiting or not _there[i]
	if last < 0:
		if _phase != Phase.IDLE:
			_go(Phase.IDLE)
		return
	match _phase:
		Phase.IDLE:
			_go(Phase.GATHER)
		Phase.GATHER:
			if (not waiting and _clock > 0.4) or (_clock > 7.0 and _there.has(true)):
				_go(Phase.BOW)
				sound("fanfare", -4.0)
		Phase.BOW:
			if before < 1.1 and _clock >= 1.1:
				sound("creak", -10.0, 1.2)
			if _clock > 1.6:
				_go(Phase.ENTER)
		Phase.ENTER:
			if _clock > 2.1 + last * 0.4:
				_go(Phase.WAVE)
				sound("choir", -5.0)
		Phase.WAVE:
			_burst(before, 0.42)
			if before < 0.5 and _clock >= 0.5:
				sound("fireworks", -5.0)
			if _clock > 3.8:
				_go(Phase.DANCE)
				sound("fanfare", -9.0, 1.12)
				_invite_all()
		Phase.DANCE:
			_burst(before, 0.8)
			if _clock > DANCE:
				_go(Phase.DOWN)
				sound("cheer", -8.0)
		Phase.DOWN:
			if _clock > 6.0:
				_go(Phase.IDLE)


func _burst(before: float, gap: float) -> void:
	if int(_clock / gap) == int(before / gap):
		return
	var side := -1.0 if int(_clock / gap) % 2 == 0 else 1.0
	var at := position + Vector3(side * randf_range(1.9, 4.3), randf_range(4.4, 6.4), randf_range(-3.2, -1.8))
	var color := COLORS.pick_random() as Color
	puff(at, 46, 180.0, 4.2, color, 0.085, 1.1, Vector3.UP, -1.6)
	puff(at, 16, 180.0, 2.0, color.lerp(Color.WHITE, 0.6), 0.06, 0.8, Vector3.UP, -1.0)


## Whoever stands round the palace dances too.
func _invite_all() -> void:
	for who in enclosure.residents:
		if who.toy != "" or who.away or who.held or enclosure.island.at(who.position) != self:
			continue
		who.stop()
		var foot := who.position
		who.steps.append({"act": func(_time_: float, _delta: float) -> bool:
			if _phase != Phase.DANCE:
				return true
			_minuet(who, foot, _clock)
			return false})
		who.steps.append({"call": func() -> void:
			who.position = foot
			who.lean = Vector2.ZERO})
		who.steps.append({"trick": ["hop", "flap"].pick_random()})


## The royal dance: a bow, two steps to each side, a twirl, and hops with the wings up. The same for everybody.
func _minuet(who: Resident, foot: Vector3, t: float) -> void:
	who.position = foot
	who.rotation.y = lerp_angle(who.rotation.y, 0.0, 0.2)
	who.lean = Vector2.ZERO
	who.eyes = "happy"
	if t < 1.0:
		var bow := sin(t * PI)
		who.lean.x = 0.5 * bow
		who.wings = 0.45 * bow
	elif t < 2.6:
		var sway := sin((t - 1.0) / 1.6 * TAU)
		who.position.x += 0.16 * sway * who.scale.x
		who.position.y += 0.07 * absf(sin((t - 1.0) / 0.4 * PI))
		who.lean.y = 0.22 * sway
		who.wings = 0.35 + 0.2 * absf(sway)
	elif t < 3.6:
		var turn := smoothstep(0.0, 1.0, t - 2.6)
		who.rotation.y = turn * TAU
		who.position.y += 0.22 * sin((t - 2.6) * PI)
		who.wings = 0.8 * sin((t - 2.6) * PI)
	else:
		var hop := absf(sin((t - 3.6) / 0.4 * PI))
		who.position.y += 0.26 * hop
		who.lean.y = 0.16 * (1.0 if int((t - 3.6) / 0.4) % 2 == 0 else -1.0) * hop
		who.wings = 0.6 + 0.4 * hop


# --- the guests ---

func _play(who: Resident, hurry: bool) -> void:
	if who in _guests:
		var old := _guests.find(who)
		_guests[old] = null
		_there[old] = false
	for i in 4:
		if not _busy(_guests[i]):
			_guests[i] = null
			_there[i] = false
	var place := _guests.find(null)
	if place < 0 or _phase > Phase.GATHER:  # too late for this reception: claps and dances beside the carpet
		_applaud(who, hurry)
		return
	_guests[place] = who
	var x := -0.46 if place % 2 == 0 else 0.46
	walk(who, x, 1.5 if place < 2 else 2.6, 1.9 if hurry else 1.2)
	who.steps.append({"face": PI})
	enter(who)
	var state := {"in": false, "from": Vector3.ZERO, "crowned": false}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			state.from = who.position
			if _phase <= Phase.BOW:
				state["in"] = true
				_there[place] = true
		return _perform(who, place, state)})
	who.steps.append({"call": func() -> void:
		who.lean = Vector2.ZERO
		who.scale = Vector3.ONE
		if is_instance_valid(who.carried):
			who.carried.queue_free()
			who.carried = null
			puff(who.position + Vector3(0, who.tall() + 0.2, 0), 14, 180.0, 1.6, GOLD, 0.05, 0.7, Vector3.UP, 0.0)})
	leave(who, x * 4.6, 2.5 if place < 2 else 1.7, ["wave", "flop", "flap", "hop"][place])


## What a guest does in this moment of the ceremony; true = it is over.
func _perform(who: Resident, place: int, state: Dictionary) -> bool:
	if not state["in"]:
		if _phase == Phase.DANCE:
			_minuet(who, state.from, _clock)
		return _phase in [Phase.DOWN, Phase.IDLE, Phase.GATHER]
	var gate := point("gate")
	var hall := point("hall")
	var spot_ := point("balcony%d" % place)
	who.waddle = 0.0
	match _phase:
		Phase.IDLE:
			return true
		Phase.GATHER:
			who.eyes = "happy"
			who.wings = 0.12 + 0.1 * sin(_clock * 9.0 + place)
		Phase.BOW:
			var bow := sin(clampf(_clock / 1.35, 0.0, 1.0) * PI)
			who.lean.x = 0.62 * bow
			who.wings = 0.55 * bow
		Phase.ENTER:
			who.lean = Vector2.ZERO
			var t := clampf((_clock - place * 0.4) / 1.6, 0.0, 1.0)
			var before := who.position
			var from: Vector3 = state.from
			who.position = from.lerp(gate, t / 0.6) if t < 0.6 else gate.lerp(hall, (t - 0.6) / 0.4)
			who.walked += Vector2(who.position.x - before.x, who.position.z - before.z).length()
			who.waddle = 1.0 if t > 0.0 and t < 1.0 else 0.0
			who.wings = 0.0
			who.scale = Vector3.ONE * lerpf(1.0, SMALL, smoothstep(0.3, 0.7, t))
			who.visible = t < 1.0
		Phase.WAVE:
			if not state.crowned:
				state.crowned = true
				_put_crown(who)
			var t := clampf((_clock - 0.15 - place * 0.16) / 0.5, 0.0, 1.0)
			who.visible = t > 0.0
			who.scale = Vector3.ONE * SMALL
			who.rotation.y = 0.25 * sin(_clock * 1.9 + place)
			who.position = Vector3(spot_.x * 0.3 + position.x * 0.7, spot_.y, position.z - 0.5).lerp(spot_, t) + Vector3.UP * sin(t * PI) * 0.45
			who.wings = 0.75 + 0.25 * sin(_clock * 13.0 + place * 1.7)
			who.eyes = "happy" if t >= 1.0 else "open"
		Phase.DANCE:
			who.visible = true
			who.scale = Vector3.ONE * SMALL
			_minuet(who, spot_, _clock)
		Phase.DOWN:  # one brave leap after another
			var t := clampf((_clock - place * 0.3) / 0.85, 0.0, 1.0)
			var to := map.free_near(spot(spot_.x - position.x + signf(spot_.x - position.x) * 0.6, 1.5 if place < 2 else 1.8))
			who.position = spot_.lerp(to, t) + Vector3.UP * sin(t * PI) * 1.0
			who.scale = Vector3.ONE * lerpf(SMALL, 1.0, t)
			who.rotation.y = 0.0
			who.lean = Vector2.ZERO
			who.wings = 0.3 if t <= 0.0 else 1.0
			who.eyes = "happy"
			if t >= 1.0:
				puff(to, 18, 80.0, 2.6, Color("#f4faff"), 0.07)
				sound("jump", -12.0, 0.8 + place * 0.1)
				return true
	return false


## A crown of its own; Resident.stop() takes it away when the guest is called.
func _put_crown(who: Resident) -> void:
	var shape: Dictionary = Penguin.SHAPES[who.species]
	var head := float(shape["head"])
	var hat := float(shape["top"]) - float(shape["head_z"])
	var crown := _crown.duplicate() as Node3D
	who.part("Head").add_child(crown)
	crown.position = Vector3(0, maxf(head * 0.80, hat - 0.10), 0)
	crown.rotation = Vector3(-0.06, 0.4, 0.10)
	crown.scale = Vector3.ONE * clampf(head / 0.34, 0.85, 1.25)
	crown.show()
	who.carried = crown


func _applaud(who: Resident, hurry: bool) -> void:
	var side := -1.0 if who.position.x < position.x else 1.0
	walk(who, side * randf_range(1.9, 3.0), randf_range(1.5, 2.6), 1.8 if hurry else 1.2)
	who.steps.append({"face": 0.0})
	var foot := {"at": Vector3.ZERO}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			foot.at = who.position
		if _phase == Phase.DANCE:
			_minuet(who, foot.at, _clock)
		else:
			who.eyes = "happy"
			who.lean = Vector2.ZERO
			who.wings = 0.5 + 0.4 * sin(time * 17.0)
			who.position = (foot.at as Vector3) + Vector3.UP * 0.12 * absf(sin(time * 7.0))
		return time > 14.0 or (time > 1.5 and _phase in [Phase.IDLE, Phase.GATHER, Phase.DOWN])})
	who.steps.append({"call": func() -> void: who.lean = Vector2.ZERO})
	leave(who, side * 2.6, 2.2)
