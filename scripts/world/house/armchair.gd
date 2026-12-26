extends Furniture
## The armchair: so soft that one falls asleep in it. The golden fish of its cloth can swim away for a while.

const SCHOOL := 7

var _seat: Node3D
var _low := 0.0
var _fish: Array[MeshInstance3D] = []
var _swim := 0.0


func setup() -> void:
	stay = Vector2(8.0, 12.0)
	_seat = node("Seat")
	var mesh := HouseBits.flat("fish", HouseBits.FISH, Color("#ffcf5a"))
	for i in SCHOOL:
		_fish.append(HouseBits.show(mesh, 0.26, self))
		_fish[i].hide()


func live(delta: float) -> void:
	var sitting := HouseBits.here(self, sits[0]) != null
	_low = lerpf(_low, 1.0 if sitting else 0.0, 1.0 - exp(-9.0 * delta))
	_seat.scale = Vector3(1.0 + 0.03 * _low, 1.0 - 0.24 * _low + 0.02 * sin(time * 2.0) * _low, 1.0 + 0.02 * _low)
	if _swim <= 0.0:
		return
	_swim = maxf(0.0, _swim - delta)
	var out := smoothstep(0.0, 0.8, minf(_swim, 5.0 - _swim))
	for i in SCHOOL:  # round and round the chair, in a wave
		var a := time * 1.9 + TAU * i / SCHOOL
		var far := (0.55 + 0.75 * out)
		_fish[i].visible = _swim > 0.0
		_fish[i].position = Vector3(cos(a) * far, 1.0 + 0.35 * out + 0.28 * sin(a * 2.0 + i), sin(a) * far)
		_fish[i].rotation = Vector3(0, -a - PI / 2 + 0.35 * sin(time * 11.0 + i), 0.25 * cos(a * 2.0 + i))
		_fish[i].scale = Vector3.ONE * (0.04 + 0.26 * out)


func arrive(who: Resident, _slot: Node3D) -> void:
	Sounds.play(self, "boing", -15.0, 0.6 * who.pitch)
	puff(Vector3(0, 0.7, 0.2), 8, Color("#ffe1b8"), 0.04, 1.4, -2.0)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	if t < 4.0 or _swim > 0.0:
		who.eyes = "happy"
		return
	who.eyes = "sleep"  # nods off
	who.lean = Vector2(0.10 + 0.06 * sin(t * 1.4), 0.10)
	if fmod(t, 2.4) < delta:
		puff(to_local(who.global_position) + Vector3(0.2, who.tall() + 0.1, 0), 2, Color("#dff1ff"), 0.06, 0.8, 0.8)


func leave(who: Resident, _slot: Node3D) -> void:
	who.lean = Vector2.ZERO


func play() -> void:
	hop(_seat, 0.18)
	if _swim <= 0.8:
		_swim = 5.0
		Sounds.play(self, "bubbles", -11.0, 1.2)
	else:
		for i in 3:
			twinkle(_fish[randi() % SCHOOL].position, 0.2)
	Sounds.play(self, "boing", -12.0, 0.9)
	var who := HouseBits.here(self, sits[0])
	if who:
		who.lean = Vector2.ZERO
	super()
