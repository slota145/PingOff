extends Furniture
## The train goes round and round; whoever sits in the middle is the station master.

const RING := 1.09

var _engine: Node3D
var _cars: Array[Node3D] = []
var _drive: Node3D
var _drive_at: Basis
var _chimney: Node3D
var _smoke: Node3D
var _speed := 0.4
var _angle := 0.0
var _until := 0.0
var _smoked := 0.0
var _start := 0.0
var _faced := 0.0
## Somebody is at it until then.
var _here := 0.0


func setup() -> void:
	stay = Vector2(9.0, 14.0)
	_engine = node("Engine")
	_cars = [node("Wagon0"), node("Wagon1")]
	_drive = node("Drive")
	_drive_at = _drive.basis
	_chimney = node("Chimney")
	_smoke = node("Smoke")
	var at := to_local(_smoke.global_position)
	_start = atan2(at.x, at.z)


func live(delta: float) -> void:
	var goal := 3.0 if time < _until else 1.15 if time < _here else 0.38
	_speed = move_toward(_speed, goal, delta * 2.0)
	_angle = fposmod(_angle + _speed * delta, TAU)
	var bump := 0.012 * minf(_speed, 2.0)
	_engine.rotation.y = _angle
	_engine.position.y = bump * absf(sin(_angle * 13.0))
	for i in 2:
		_cars[i].rotation.y = _angle
		_cars[i].position.y = bump * 1.6 * absf(sin(_angle * 13.0 - 1.1 * (i + 1)))
	_drive.basis = _drive_at * Basis(Vector3.BACK, _angle * roundf(RING / 0.118))
	_smoked += _speed * delta
	var beat := absf(sin(_smoked * 5.0))
	_chimney.scale = Vector3(1.0 + 0.10 * beat, 1.0 - 0.12 * beat, 1.0 + 0.10 * beat)
	if _smoked > (0.75 if _speed < 2.0 else 1.1):
		_smoked = 0.0
		puff(to_local(_smoke.global_position), 3 if _speed < 1.0 else 6, Color("#f4f6fa"), 0.09, 0.9, 1.4)


func arrive(who: Resident, slot: Node3D) -> void:
	_faced = _start + _angle
	if slot in sits:
		Sounds.play(self, "whistle", -13.0, 1.25)
		who.trick("wave")


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	_here = time + 0.25
	if slot in sits:  # looks after the engine all the time
		_faced = lerp_angle(_faced, _start + _angle, 1.0 - exp(-4.0 * delta))
		who.basis = transform.basis * Basis(Vector3.UP, _faced)
		who.wings = 0.8 + 0.2 * sin(t * 15.0) if _speed > 2.0 else 0.0
		who.lean.y = -0.10 * clampf(_speed - 1.0, 0.0, 1.5)
	elif fmod(t, 2.4) < delta:
		who.trick(["wave", "hop", "flap"].pick_random())


func leave(who: Resident, _slot: Node3D) -> void:
	who.wings = 0.0
	who.lean = Vector2.ZERO


func play() -> void:
	_until = time + 4.0
	Sounds.play(self, "whistle", -7.0, 1.15)
	Sounds.play(self, "chug", -12.0, 1.2)
	puff(to_local(_smoke.global_position), 16, Color("#ffffff"), 0.12, 2.0, 1.0)
	for i in 2:  # the wagons are full of sparks
		puff(Basis(Vector3.UP, _start + _angle - (0.62 if i == 0 else 1.17)) * Vector3(0, 0.55, RING), 12, COLORS[i], 0.06, 3.4)
	super()


const COLORS: Array[Color] = [Color("#f7d275"), Color("#ef8f86")]
