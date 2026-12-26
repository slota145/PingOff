extends Furniture
## The shelf on the wall: the bowls dance and ring.

func play() -> void:
	var i := 0
	for bowl: String in ["BowlL", "BowlR", "BowlTop"]:
		hop(node(bowl), 0.16 + 0.10 * i, 0.5 + 0.08 * i)
		i += 1
	Sounds.play(self, "bell", -14.0, 1.4)
	for k in 3:
		twinkle(Vector3(randf_range(-0.5, 0.5), randf_range(0.2, 0.5), 0.3), 0.12)
	house.cheer(2)
	super()
