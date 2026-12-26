extends Furniture
## A heap of cushions: whoever plops in makes them jump, and sometimes one lands on its head.

const FEATHER := Color("#fffaf0")

var _pillows: Array[Node3D] = []
## The cushion on somebody's head: how long it stays there.
var _hat := 0.0
var _hat_rest: Transform3D


func setup() -> void:
	stay = Vector2(6.0, 10.0)
	for i in 12:
		_pillows.append(node("Pillow%d" % i))
	_hat_rest = _pillows[7].transform


## Sitting and lying are the same hollow: there is room for one.
func free_slot() -> Node3D:
	if user_of(sits[0]) or user_of(lies[0]):
		return null
	return sits[0] if randf() < 0.65 else lies[0]


func live(delta: float) -> void:
	for i in 12:
		if i != 7:
			_pillows[i].scale.y = 1.0 + 0.02 * sin(time * 1.7 + i * 1.3)
	if _hat <= 0.0:
		return
	_hat -= delta
	var who := HouseBits.here(self, sits[0])
	if who == null or _hat <= 0.0:
		_hat = 0.0
		var home := _pillows[7].create_tween()
		home.tween_property(_pillows[7], "transform", _hat_rest, 0.35).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
		return
	var on := to_local(who.global_position) + Vector3(0, who.tall() + 0.02, 0)
	var pillow := _pillows[7]  # its pivot is not in its middle: lay it flat on the head
	var turn := Basis(Vector3.RIGHT, -0.9 + 0.08 * sin(time * 7.0))
	pillow.position = pillow.position.lerp(on - turn * Vector3(0, 0.28, -0.02), 1.0 - exp(-11.0 * delta))
	pillow.quaternion = pillow.quaternion.slerp(turn.get_rotation_quaternion(), 1.0 - exp(-11.0 * delta))


func arrive(who: Resident, _slot: Node3D) -> void:
	_jump(0.16, 0.4)
	Sounds.play(self, "boing", -12.0, 0.6 * who.pitch)
	puff(Vector3(0, 0.6, 0), 16, FEATHER, 0.045, 2.2, -2.0)


func at_work(who: Resident, _slot: Node3D, t: float, _delta: float) -> void:
	who.eyes = "happy" if _hat <= 0.0 else "open"
	if t > 0.8:  # snuggles in
		who.rotate_object_local(Vector3.BACK, 0.06 * sin(t * 2.2))


func _jump(low: float, high: float) -> void:
	for i in 12:
		if i != 7 or _hat <= 0.0:
			hop(_pillows[i], randf_range(low, high) * (1.0 if i > 5 else 0.6), randf_range(0.45, 0.75))


func play() -> void:
	if _hat <= 0.0 and HouseBits.here(self, sits[0]):
		if _pillows[7].has_meta("hop"):
			(_pillows[7].get_meta("hop") as Tween).kill()
		_hat = 3.0
	_jump(0.4, 1.1)
	Sounds.play(self, "boing", -10.0, 0.8)
	Sounds.play(self, "brush", -14.0, 1.3)
	puff(Vector3(0, 0.6, 0.1), 34, FEATHER, 0.05, 3.4, -2.2)
	super()
