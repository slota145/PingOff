extends Furniture
## The fluffy rug: a good place to lie down and look at the ceiling.

func setup() -> void:
	stay = Vector2(5.0, 8.0)


func arrive(_who: Resident, slot: Node3D) -> void:
	puff(slot.position + Vector3(0, 0.1, 0), 12, Color("#fff4dc"), 0.045, 1.6, -3.0)


func at_work(who: Resident, _slot: Node3D, t: float, _delta: float) -> void:
	who.eyes = "happy"
	if who.stance == "lie":  # it rolls from side to side
		who.rotate_object_local(Vector3.FORWARD, 0.22 * sin(t * 2.4) * minf(1.0, maxf(0.0, t - 0.7)))


func play() -> void:
	puff(Vector3(0, 0.1, 0), 26, Color("#fff4dc"), 0.05, 2.6, -3.5)
	Sounds.play(self, "brush", -10.0, 1.2)
	super()
