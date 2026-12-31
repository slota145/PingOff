extends "res://tests/slide_land.gd"
## The merry castle on the belly slide (scripts/world/slide/ghosts.gd): lamps that light the snow, ghosts who throw coins, a ghost out of a pumpkin.


func run() -> void:
	models("ghosts", ["Ghost", "GhostPink", "Pumpkins", "PumpkinBig", "PumpkinFar", "TreeA", "TreeB", "TreeFar", "Grass", "Bush", "Rocks", "Candles", "Lamp", "Fence", "Cauldron", "Bat", "BatWings", "BowA", "BowB", "BowC", "Castle",
			"FarCastle", "FarHills", "FarMoon"])
	var track: Node3D = load("res://scripts/world/slide_track.gd").new()
	root.add_child(track)
	var theme := SlideTheme.make("ghosts")
	track.themes.append(theme)
	track.build(3)
	var begin: float = track.border(1.0) - SlideTrack.LEVEL
	var lit := theme.glow(track, begin + 12.0, -track.half_at(begin + 12.0) - 1.3)
	check(lit.r > 0.5 and lit.r > lit.b, "a warm light under a lamp")
	check(theme.glow(track, begin + 21.0, 0.0).r < 0.1, "and night between the lamps")
	root.remove_child(track)
	track.free()
	await ride_through("ghosts", 25, true)
	await bump("ghosts", 80)
	await _under()


## Who flies goes lower under the arches, in every land that has them.
func _under() -> void:
	for id: String in ["ghosts", "reef", "space"]:
		load("res://scripts/world/slide.gd").first_climate = SlideTheme.ORDER.find(id)
		change_scene_to_file(game.SLIDE)
		await wait_frames(5)
		var ride := current_scene
		var row: Vector2 = ride.track.theme_at(1.0).arches[0]
		row += Vector2.ONE * (ride.track.border(1.0) - SlideTrack.LEVEL)
		check(ride.kit.height_at(row.x) < 1.8 and ride.kit.height_at(row.y) < 1.8 and ride.kit.height_at(row.y + 30.0) > 2.0, "%s: lower under the arches" % id)
