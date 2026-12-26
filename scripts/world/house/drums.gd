extends Furniture
## The drums: a solo with sticks that know the way.

enum { BASS, FLOOR, LOW, HIGH, SNARE, CYMBAL, REST }
const STEP := 0.165
const SOLO: Array[int] = [BASS, SNARE, REST, SNARE, BASS, HIGH, LOW, FLOOR, BASS, SNARE, SNARE, REST, HIGH, HIGH, LOW, CYMBAL,
	BASS, REST, SNARE, HIGH, BASS, LOW, FLOOR, FLOOR, SNARE, SNARE, HIGH, HIGH, LOW, LOW, FLOOR, CYMBAL]
const PARTS: Array[String] = ["Bass", "Floor", "TomL", "TomR", "Snare", "Cymbal"]
## Where a stick hits.
const TOPS: Array[Vector3] = [Vector3.ZERO, Vector3(-0.62, 0.80, -0.26), Vector3(-0.24, 1.31, -0.25), Vector3(0.28, 1.35, -0.27), Vector3(0.62, 1.00, -0.36), Vector3(-0.66, 1.56, 0.26)]

var _parts: Array[Node3D] = []
var _hit := PackedFloat32Array([0, 0, 0, 0, 0, 0])
var _kick: Node3D
var _pedal: Node3D
var _sticks: Array[Node3D] = []
var _rest: Array[Vector3] = []
## From the end that is held to the tip.
var _reach: Array[Vector3] = [Vector3(-0.38, 0, -0.17), Vector3(-0.36, 0, -0.21)]
var _goal: Array[Vector3] = []
var _until := 0.0
var _beat := 0
var _next := 0.0
var _hand := 0
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(8.0, 12.0)
	for part in PARTS:
		_parts.append(node(part))
	_kick = node("Kick")
	_pedal = node("Pedal")
	_sticks = [node("StickL"), node("StickR")]
	for stick in _sticks:
		_rest.append(stick.position)
		_goal.append(stick.position)


func live(delta: float) -> void:
	var playing := time < _until or time < _here
	for i in 6:
		_hit[i] *= exp(-(3.0 if i == CYMBAL else 9.0) * delta)
		var h := _hit[i]
		if i == CYMBAL:
			_parts[i].rotation = Vector3(0.30 * h * sin(time * 13.0) + 0.02 * sin(time * 1.4), 0, 0.22 * h * cos(time * 11.0))
		else:
			_parts[i].scale = Vector3(1.0 + 0.07 * h, 1.0 - 0.10 * h, 1.0 + 0.07 * h)
			_parts[i].rotation.z = 0.06 * h * sin(time * 45.0)
	_kick.rotation.x = 0.45 * (1.0 - _hit[BASS])
	_pedal.rotation.x = 0.16 * _hit[BASS]
	for i in 2:
		var lift := Vector3(0, 0.05 + 0.10 * absf(sin(time * PI / STEP)), 0) if playing else Vector3.ZERO
		_sticks[i].position = _sticks[i].position.lerp((_goal[i] if playing else _rest[i]) + lift, 1.0 - exp(-22.0 * delta))
	if playing and time >= _next:
		_next = time + STEP
		strike(SOLO[_beat % SOLO.size()])
		_beat += 1


func strike(what: int) -> void:
	if what == REST:
		return
	_hit[what] = 1.0
	if what != BASS:
		_goal[_hand] = TOPS[what] - _reach[_hand] - _parts[SNARE].position
		_hand = 1 - _hand
	match what:
		BASS: Sounds.play(self, "snow_boom", -13.0, 1.7)
		CYMBAL: Sounds.play(self, "crystal", -13.0, 1.7)
		SNARE: Sounds.play(self, "scrub", -15.0, 2.6)
		_: Sounds.play(self, "egg_land", -13.0, 1.0 + 0.35 * what)


func arrive(_who: Resident, _slot: Node3D) -> void:
	_beat = 0
	_next = time + 0.4


func at_work(who: Resident, _slot: Node3D, _t: float, delta: float) -> void:
	_here = time + 0.25
	who.wings = lerpf(who.wings, 0.42 + 0.30 * absf(sin(time * PI / STEP / 2.0)), 1.0 - exp(-20.0 * delta))
	who.lean = Vector2(0.07 * absf(sin(time * PI / STEP / 2.0)), 0.07 * sin(time * PI / STEP / 4.0))


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO
	strike(CYMBAL)
	strike(BASS)
	MenuBay.hearts(house, who, 3)


func play() -> void:
	if guests().is_empty():
		_beat = 16
		_until = time + STEP * 16.0
	else:
		strike(CYMBAL)
		for i in 4:
			twinkle(TOPS[i + 1] + Vector3(0, 0.35, 0.2), 0.2)
	super()
