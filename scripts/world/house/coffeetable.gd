extends Furniture
## The small table: cocoa that steams and a fish biscuit.

var _mug: Node3D
var _plate: Node3D
var _next := 0.5


func setup() -> void:
	stay = Vector2(3.5, 5.5)
	_mug = node("Mug")
	_plate = node("Plate")


func live(delta: float) -> void:
	_next -= delta
	if _next <= 0.0:
		_next = 0.7
		puff(_mug.position + Vector3(0, 0.22, 0), 1, Color(1, 1, 1), 0.035, 0.5, 0.5)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	who.beak = maxf(0.0, sin(t * 13.0)) if fmod(t, 2.2) > 1.1 else 0.0
	if fmod(t, 2.2) < delta and t > 1.0:
		Sounds.play(self, "munch", -13.0, who.pitch)
		puff(_plate.position + Vector3(0, 0.1, 0), 5, Color("#e6b271"), 0.025, 1.4)


func leave(who: Resident, _slot: Node3D) -> void:
	who.beak = 0.0


func play() -> void:
	hop(_mug, 0.22, 0.4)
	hop(_plate, 0.30, 0.55)
	Sounds.play(self, "crystal", -14.0, 1.6)
	super()
