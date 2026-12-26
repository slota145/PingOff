extends FurnitureStory
## The sink: water, foam and dishes. Tapped: the doors below creak open, a crab comes out, dances, and goes home.

const LONG := 5.4

var _water: Node3D
var _foam: Node3D
var _handles: Array[Node3D] = []
var _doors: Array[Node3D] = []
var _crab: Node3D
var _plates: Node3D
var _cup: Node3D
var _next := 2.0
var _running := 0.0


func setup() -> void:
	stay = Vector2(5.5, 8.0)
	_water = part("Water")
	_foam = part("Foam")
	_handles = [part("HandleL"), part("HandleR")]
	_doors = [part("DoorL"), part("DoorR")]
	_crab = part("Crab")
	_plates = part("Plates")
	_cup = part("Cup")


func live(delta: float) -> void:
	var busy := used()
	_running = lerpf(_running, 1.0 if busy or telling(LONG) or fmod(time, 11.0) < 4.5 else 0.0, 1.0 - exp(-7.0 * delta))
	_water.visible = _running > 0.05
	_water.scale = Vector3(_running * (1.0 + 0.14 * sin(time * 31.0)), 1.0, _running * (1.0 + 0.14 * cos(time * 27.0)))
	for i in 2:
		_handles[i].rotation.y = 0.9 * _running * (1.0 if i == 0 else -1.0)
	_foam.scale = Vector3(1, 1.0 + 0.05 * sin(time * 2.1) + 0.35 * _running * float(busy), 1)
	_next -= delta
	if _next <= 0.0:
		_next = randf_range(0.35, 0.8) if busy else randf_range(2.0, 4.0)
		puff(_foam.position + Vector3(randf_range(-0.2, 0.2), 0.15, 0), 1, Color("#eefaff"), 0.055, 1.0, 0.5)
	# the crab under the sink
	var open := swell(0.1, LONG, 0.4)
	_doors[0].rotation.y = -1.9 * open
	_doors[1].rotation.y = 1.9 * open
	_crab.visible = open > 0.02
	var out := swell(0.6, LONG - 0.5, 0.5)
	var dance := swell(1.3, 4.3, 0.2)
	_crab.position = rest[_crab] + Vector3(0.22 * sin(clock * 5.0) * dance, 0.10 * absf(sin(clock * 10.0)) * dance, 0.52 * out)
	_crab.rotation = Vector3(0, TAU * smoothstep(3.2, 3.9, clock) if telling(LONG) else 0.0, 0.22 * sin(clock * 10.0) * dance)
	if past(0.1):
		Sounds.play(self, "creak", -13.0, 1.5)
	if past(1.2):
		Sounds.play(self, "pet_crab", -7.0)
	for k in 4:
		if past(1.6 + 0.63 * k):
			Sounds.play(self, "click", -14.0, 1.5 + 0.1 * k)
	if past(LONG - 0.15):
		Sounds.play(self, "click", -8.0, 0.7)
		hop(_plates, 0.10, 0.3)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	super(who, slot, t, delta)
	who.lean.x = 0.08
	if slot == stands[0]:
		who.wings = 0.20 + 0.16 * sin(t * 9.0)  # scrubs
		if beat(t, delta, 1.5, 0.9):
			Sounds.play(self, "scrub", -17.0, 1.3)
			puff(_foam.position + Vector3(0, 0.12, 0.05), 9, Color("#e2f6ff"), 0.045, 2.4, -3.0)
	elif beat(t, delta, 1.9, 1.0):  # dries what is in the rack
		var what: Node3D = _cup if randf() < 0.5 else _plates
		hop(what, 0.32, 0.55)
		Sounds.play(self, "crystal", -17.0, randf_range(1.5, 1.9))
		twinkle(what.position + Vector3(0, 0.4, 0.1), 0.12)


func play() -> void:
	if not telling(LONG):
		begin()
	else:
		hop(_cup, 0.3)
	super()
