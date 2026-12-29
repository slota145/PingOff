extends "res://tests/test_base.gd"
## The side roads of the kart tracks, forwards and the other way round: always on, never a jerk; the shortcut is quicker, a second road takes as long as the main one.

const Ways := preload("res://tools/kart/ways_balance.gd")


func run() -> void:
	for id: String in Catalog.KART_TRACKS:
		for back: bool in [false, true]:
			var track := KartTrack.new(id, back)
			for k in track.sides.size():
				var road := track.sides[k]
				var main := 0.0
				var side := 0.0
				var jerk := 0.0
				var rub := 0
				var there := 999
				for i in 3:
					main += float(Ways.drive(id, back, k + 1, false, i * 7 + 5).time) / 3.0
					var one := Ways.drive(id, back, k + 1, true, i * 7 + 5)
					side += float(one.time) / 3.0
					jerk = maxf(jerk, one.jerk)
					rub = maxi(rub, one.rub)
					there = mini(there, one.there)
				var well := side < main - 0.1 if road.kind == "" else absf(side - main) < 0.65
				check(there > 25 and jerk < 1.0 and well and rub < 30, "%s%s: the %s is smooth (%.1f m, %d at the barrier) and takes %.1f s instead of %.1f s" % [id, " back" if back else "", road.kind if road.kind != "" else "shortcut", jerk, rub, side, main])
			for i in track.sides.size():
				for k in range(i + 1, track.sides.size()):
					var one := track.sides[i]
					var two := track.sides[k]
					check(one.to < two.from or two.to < one.from, "%s: the side roads %d and %d do not meet" % [id, i, k])
