extends "res://tests/slide_land.gd"
## The bottom of the sea on the belly slide (scripts/world/slide/reef.gd): a wall of water, bubbles, no holes, a submarine with coins.


func run() -> void:
	models("reef", ["ShoalA", "ShoalB", "ShoalC", "Jelly", "JellyBlue", "Ray", "Turtle", "FlipR", "FlipL", "CoralA", "CoralB", "CoralC", "Kelp", "KelpLow", "Weeds", "Rocks", "Shells", "Clam", "ClamLid", "Chest", "Wreck", "BowA", "BowB",
			"BowC", "SubFly", "SubScrew", "FarReef", "FarKelp"])
	await ride_through("reef", 30, true)
	check(not current_scene._murmur.playing, "the sea is quiet again behind the second wall of water")
	await bump("reef", 80)
	check(current_scene._bubbles.emitting and not current_scene._spray.emitting, "bubbles instead of snow")
