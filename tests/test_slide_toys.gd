extends "res://tests/slide_land.gd"
## The room with the toys on the belly slide (scripts/world/slide/toys.gd): a train, robots who march away and dominoes that throw coins.


func run() -> void:
	models("toys", ["BlocksA", "BlocksB", "Bricks", "Crayons", "Ball", "Rings", "SpinTop", "Teddy", "Rabbit", "Drum", "Balloons", "Rails", "Engine", "WagonA", "WagonB", "Tunnel", "Rug", "BowA", "BowB", "BowC", "Domino", "Plane", "FarRoom"])
	await ride_through("toys", 25, true)
	await bump("toys", 62)
