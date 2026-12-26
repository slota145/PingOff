extends Place
## Penguins dig for bones and throw them to the skeleton, which loves them like a puppy. One slides down its back and tail, and
## the ribs play like a xylophone. A tap wakes the dinosaur: it roars and everybody jumps.

const TURN := -0.9076  # where the snout looks, as in dino.py
const ROAR := 2.6  # seconds
const SNOW := Color("#f4faff")

var _skull: Node3D
var _jaw: Node3D
var _tail: Node3D
var _eyes: Node3D
var _bone: Node3D
var _side := Vector3(cos(TURN), 0, -sin(TURN))  # the axis on which the jaw hangs
var _since := 99.0  # since the last roar
var _voice := 1.0  # a giggle is shorter and higher
var _chewed := 99.0
var _joy := 0.0  # it sees a bone: the tail wags
var _mouth := 0.0
var _twitch := 5.0
var _spots: Array[Resident] = [null, null, null]
var _rider: Resident
var _line: PackedVector3Array = []  # the back, then the tail
var _bones := 0  # of the line that do not move


func _build() -> void:
	seats = 4
	guests = 3
	tall = 2.9
	_skull = node("Skull")
	_jaw = node("Jaw")
	_tail = node("Tail")
	_eyes = node("Eyes")
	_bone = node("Bone")
	_eyes.hide()
	_bone.hide()
	for part: String in ["back", "tail"]:
		var i := 0
		while _data.points.has(part + str(i)):
			_line.append(point(part + str(i)))
			i += 1
		if part == "back":
			_bones = i


func _live(delta: float) -> void:
	_since += delta
	_chewed += delta
	_twitch -= delta
	if _twitch < -0.7:
		_twitch = randf_range(4.0, 9.0)
	var hungry := users().any(func(who: Resident) -> bool: return is_instance_valid(who.carried))
	_joy = move_toward(_joy, 1.0 if hungry else 0.0, delta * 3.0)
	var long := ROAR / _voice
	var wild := smoothstep(0.0, 0.18, _since) * (1.0 - smoothstep(long - 0.6, long, _since))
	var chew := (1.0 - smoothstep(0.9, 1.1, _chewed)) * absf(sin(_chewed * 13.0))
	var dream := maxf(0.0, sin(clampf(-_twitch / 0.7, 0.0, 1.0) * PI))
	_mouth = lerpf(_mouth, maxf(maxf(wild * (0.62 + 0.10 * sin(_time * 31.0)), _joy * (0.34 + 0.08 * sin(_time * 9.0))), chew * 0.3), 1.0 - exp(-22.0 * delta))
	_jaw.basis = Basis(_side, _mouth)
	_skull.basis = Basis(Vector3.UP, wild * 0.26 * sin(_since * 17.0) + 0.05 * sin(_time * 1.1) + _joy * 0.10 * sin(_time * 6.0)) \
		* Basis(_side, -0.40 * wild - 0.20 * _joy + 0.03 * sin(_time * 1.7) - 0.05 * chew)
	var wag := wild * 0.24 * sin(_since * 15.0) + _joy * 0.17 * sin(_time * 19.0) + dream * 0.10 * sin(_time * 24.0)
	_tail.basis = Basis(Vector3.UP, wag) * Basis(Vector3.BACK, 0.05 * wild)
	_eyes.visible = wild > 0.1 or _joy > 0.1 or dream > 0.0
	if _eyes.visible:
		_eyes.scale = Vector3.ONE * (1.0 + 0.25 * wild)


func _tapped() -> void:
	_roar()


## The skeleton comes alive; whoever stands here jumps, then laughs.
func _roar(voice := 1.0) -> void:
	_since = 0.0
	_voice = voice
	sound("roar", -5.0 if voice <= 1.0 else -9.0, 1.1 * voice)
	puff(_skull.global_position + Basis(Vector3.UP, TURN) * Vector3(0, 0.1, 1.5), 16, 35.0, 3.0, SNOW, 0.06, 0.7, Basis(Vector3.UP, TURN) * Vector3(0, 0.2, 1.0), -2.0)
	for who in enclosure.residents:
		if who.toy != "" or who.away or who.held or enclosure.island.at(who.position) != self:
			continue
		who.stop()
		who.quack()
		who.steps.append({"wait": randf_range(0.0, 0.15)})
		leap(who, who.position, randf_range(0.6, 1.0), 0.5)
		who.steps.append({"wait": 0.5, "eyes": "happy"})
		who.steps.append({"trick": ["hop", "flap", "wobble"].pick_random()})


## How high a penguin at work hops, because of the roar.
func _fright() -> float:
	if _voice > 1.0 or _since < 0.12 or _since > 0.6:
		return 0.0
	return sin((_since - 0.12) / 0.48 * PI) * 0.75


func _busy(who: Resident) -> bool:
	return is_instance_valid(who) and who.toy == id


func _play(who: Resident, hurry: bool) -> void:
	if _rider == who:
		_rider = null
	for i in _spots.size():
		if _spots[i] == who or not _busy(_spots[i]):
			_spots[i] = null
	var place := _spots.find(null)
	if not _busy(_rider) and (place < 0 or users().size() == 2 or randf() < 0.35):
		_rider = who
		_slide(who)
	else:
		_spots[maxi(place, 0)] = who
		_dig(who, maxi(place, 0), hurry)


# --- digging ---

func _dig(who: Resident, place: int, hurry: bool) -> void:
	var heap := point("dig%d" % place)
	var foot := heap + Vector3(-0.72, 0, 0.12)
	foot.y = map.height_at(foot)
	walk(who, foot.x - position.x, foot.z - position.z, 1.7 if hurry else 1.2)
	leap(who, foot, 0.25, 0.3)
	who.steps.append({"face": 1.25})
	var long := randf_range(2.0, 3.0) + place * 0.5
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var scratch := sin(time * 15.0)
		var up := _fright()
		who.position = foot + Vector3.UP * up
		who.lean.x = 0.50 + 0.12 * scratch if up <= 0.0 else 0.0
		who.wings = 1.0 if up > 0.0 else 0.25 + 0.25 * scratch
		who.eyes = "happy" if _since < 2.2 and _since > 0.6 else "open"
		if up <= 0.0 and int(time * 4.5) != int((time - delta) * 4.5):
			puff(heap + Vector3(-0.1, 0.12, 0.05), 14, 22.0, 5.2, Color("#d3ebfa"), 0.075, 0.8, Vector3(-0.7, 1.1, 0.35), -9.0)
			if int(time * 4.5) % 3 == 0:
				sound("dig", -13.0, randf_range(0.9, 1.2))
		return time > long})
	who.steps.append({"call": _find.bind(who, heap)})
	# look what I have got!
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.position = foot + Vector3.UP * (absf(sin(time * 8.0)) * 0.16)
		who.rotation.y = lerp_angle(who.rotation.y, 0.1, 0.15)
		who.wings = 1.0
		who.eyes = "happy"
		var bone := who.carried
		if is_instance_valid(bone):
			var t := smoothstep(0.0, 0.4, time)
			bone.global_position = heap.lerp(who.position + Vector3(0, who.tall() + 0.18, 0), t) + Vector3.UP * sin(t * PI) * 0.5
			bone.rotation = Vector3(0, (1.0 - t) * 9.0, 0.12 * sin(time * 11.0))
		return time > 1.7})
	who.steps.append({"face": -2.2})
	var flight := {"from": Vector3.ZERO}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var bone := who.carried
		if not is_instance_valid(bone):
			return true
		if time <= delta * 1.5:
			flight.from = bone.global_position
			sound("jump", -12.0, 1.3)
		var t := clampf(time / 0.75, 0.0, 1.0)
		who.wings = 1.0 - t
		who.eyes = "happy"
		bone.global_position = (flight.from as Vector3).lerp(_maw(), t) + Vector3.UP * sin(t * PI) * 1.0
		bone.rotation = Vector3(0, TURN * t, t * TAU * 2.0)
		if t >= 1.0:
			_eat(who)
		return t >= 1.0})
	who.steps.append({"wait": 0.9, "eyes": "happy"})
	leave(who, foot.x - position.x + 0.2, 2.6, ["hop", "flap", "dance"].pick_random())


func _find(who: Resident, heap: Vector3) -> void:
	var bone := _bone.duplicate() as Node3D
	add_child(bone)
	bone.global_position = heap
	bone.show()
	who.carried = bone  # stop() throws it away
	who.quack()
	sound("success", -9.0)
	puff(heap + Vector3(0, 0.2, 0), 22, 60.0, 3.6, SNOW, 0.07)


## The middle of the open mouth.
func _maw() -> Vector3:
	return _skull.global_transform * (Basis(Vector3.UP, TURN) * Vector3(0, -0.12, 1.25))


func _eat(who: Resident) -> void:
	puff(_maw(), 14, 70.0, 2.4, Color("#efe3c4"), 0.05)
	sound("munch", -5.0, 0.8)
	_chewed = 0.0
	who.carried.queue_free()
	who.carried = null


# --- the slide ---

## A point of the back or the tail as it is now; along = 0 at the neck, 1 at the end of the tail.
func _back(along: float) -> Vector3:
	var u := clampf(along, 0.0, 1.0) * (_line.size() - 1)
	var i := mini(int(u), _line.size() - 2)
	var p := _line[i].cubic_interpolate(_line[i + 1], _line[maxi(i - 1, 0)], _line[mini(i + 2, _line.size() - 1)], u - i)
	if i >= _bones:
		var rest := _line[_bones]
		p = rest + _tail.basis * (p - rest)
	return p


func _slide(who: Resident) -> void:
	var foot := point("ladder")
	var top := point("ladder_top")
	walk(who, foot.x - position.x, foot.z - position.z, 1.7)
	enter(who)
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var t := clampf(time / 1.5, 0.0, 1.0)
		who.rotation.y = lerp_angle(who.rotation.y, atan2(top.x - foot.x, top.z - foot.z), 0.2)
		who.position = foot.lerp(top, t) + Vector3.UP * absf(sin(t * PI * 6.0)) * 0.06
		who.waddle = 0.8
		who.walked += delta * 1.2
		who.wings = 0.4 + 0.3 * sin(time * 16.0)
		if int(t * 6.0) != int((time - delta) / 1.5 * 6.0):
			sound("click", -14.0, 0.8 + t * 0.6)
		return t >= 1.0})
	leap(who, _line[0] + Vector3(0.2, 0.15, 0), 0.9, 0.85)
	var long := 2.3
	who.steps.append({"call": func() -> void:
		sound("slide", -9.0)
		who.quack()})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var t := clampf(time / long, 0.0, 1.0)
		var along := lerpf(t, t * t, 0.45)
		var here := _back(along)
		var ahead := _back(minf(1.0, along + 0.03)) - _back(maxf(0.0, along - 0.03))
		who.stance = "belly"
		who.eyes = "happy"
		who.wings = 0.5 + 0.3 * sin(time * 9.0)
		who.position = who.position.lerp(here, clampf(time * 6.0, 0.1, 1.0)) + Vector3.UP * absf(sin(along * 22.0 * PI)) * 0.05
		who.rotation.y = lerp_angle(who.rotation.y, atan2(ahead.x, ahead.z), 1.0 - exp(-12.0 * delta))
		who.lean.x = lerpf(who.lean.x, atan2(-ahead.y, Vector2(ahead.x, ahead.z).length()), 1.0 - exp(-12.0 * delta))
		var before := clampf((time - delta) / long, 0.0, 1.0)
		if int(along * 16.0) != int(lerpf(before, before * before, 0.45) * 16.0):  # the bones play
			sound("crystal", -15.0, 1.9 - along * 1.1)
		return t >= 1.0})
	who.steps.append({"call": func() -> void:
		who.stance = "stand"
		who.lean = Vector2.ZERO
		_roar(1.6)})  # that tickles
	leave(who, 2.4, 1.9, "flop")
	who.steps.append({"trick": "hop"})
