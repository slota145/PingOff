extends FurnitureStory
## The giant bath duck: bobs as if it swam. Tapped: it is squeezed flat, squeaks, and throws its rider up.

const LONG := 3.4

var _body: Node3D
var _head: Node3D
var _jaw: Node3D
var _wings: Array[Node3D] = []
var _tail: Node3D
var _rock := 0.0


func setup() -> void:
	stay = Vector2(6.0, 9.0)
	_body = part("Body")
	_head = part("Head")
	_jaw = part("Jaw")
	_wings = [part("WingL"), part("WingR")]
	_tail = part("Tail")


func live(delta: float) -> void:
	_rock = move_toward(_rock, 1.0 if here(sits[0]) else 0.0, delta)
	var press_ := swell(0.0, 0.5, 0.14)
	var ring := clock - 0.45
	var tall := 1.0 - 0.42 * press_ + (0.28 * sin(ring * 13.0) * exp(-2.4 * ring) if ring > 0.0 and ring < 5.0 else 0.0) + 0.012 * sin(time * 2.0)
	_body.scale = Vector3(1.0 / sqrt(tall), tall, 1.0 / sqrt(tall))
	_body.position = Vector3(0, 0.03 * _rock * absf(sin(time * 3.4)), 0)
	_body.rotation = Vector3((0.02 + 0.10 * _rock) * sin(time * 3.4), 0, 0.03 * sin(time * 1.3))
	_head.rotation = Vector3(0.05 * sin(time * 1.7) - 0.25 * swell(0.5, 1.6), 0.18 * sin(time * 0.7) + 0.35 * sin(clock * 10.0) * swell(1.4, 2.8), 0.06 * sin(time * 1.1))
	var talk := swell(0.45, 0.95, 0.1) + swell(1.3, 1.6, 0.08) + swell(1.8, 2.1, 0.08)
	_jaw.rotation.x = 0.55 * talk
	var flap := swell(0.5, 3.0, 0.3)
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		_wings[i].rotation.z = side * (0.05 + 0.05 * sin(time * 2.0) + (0.45 + 0.45 * sin(clock * 19.0)) * flap)
	_tail.rotation.y = 0.12 * sin(time * 2.3) + 0.6 * sin(clock * 21.0) * flap
	if past(0.05):
		Sounds.play(self, "bubbles", -16.0, 1.6)
	if past(0.45):
		Sounds.play(self, "horn", -13.0, 1.9)
		puff(_mouth(), 9, Color("#c9efff"), 0.06, 2.4, -3.0)
	if past(1.3) or past(1.8):
		Sounds.play(self, "quack_2", -8.0, 0.62)


func _mouth() -> Vector3:
	return to_local(_jaw.global_position) + Vector3(0, 0, 0.2)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	if slot == sits[0]:
		var air := way(0.4, 1.35)
		who.position.y += 1.25 * 4.0 * air * (1.0 - air)
		if air > 0.0 and air < 1.0:
			who.rotate_object_local(Vector3.RIGHT, -TAU * smoothstep(0.1, 0.9, air))
		who.wings = 0.85 * swell(0.4, 1.4) + 0.12 + 0.10 * sin(t * 6.8)
		who.lean.x = 0.10 * sin(time * 3.4 + 0.5)
		if past(1.35):
			Sounds.play(self, "boing", -9.0, 1.2)
			who.quack()
	elif beat(t, delta, 2.6, 1.0) and not telling(LONG):  # strokes it
		who.trick("wave")
		MenuBay.hearts(house, who, 1)


func play() -> void:
	if not telling(LONG):
		begin()
	super()
