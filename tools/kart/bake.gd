extends SceneTree
## Writes the kart tracks: godot --headless --path . -s res://tools/kart/bake.gd


func _initialize() -> void:
	var only := OS.get_cmdline_user_args()
	for id in KartShape.TRACKS:
		if not only.is_empty() and not id in only:
			continue
		var data := KartShape.bake(id)
		var file := FileAccess.open("res://assets/models/kart/track_%s.json" % id, FileAccess.WRITE)
		file.store_string(JSON.stringify(data) + "\n")
		var tight := 0.0
		var steep := 0.0
		var close := INF
		for i in data.samples.size():
			var one: Array = data.samples[i]
			tight = maxf(tight, absf(one[6]))
			steep = maxf(steep, absf(data.samples[(i + 1) % data.long][1] - one[1]))
			for k in range(i + 40, data.long - maxi(0, 40 - i)):
				var other: Array = data.samples[k]
				if absf(other[1] - one[1]) < 5.0:
					close = minf(close, Vector2(one[0], one[2]).distance_to(Vector2(other[0], other[2])))
		print("%s: %d m, tightest radius %.0f m, steepest %.2f, nearest other part %.0f m" % [id, data.long, 1.0 / tight, steep, close])
		for i: int in data.long:  # where the road crosses above itself
			for k in range(i + 60, data.long):
				if Vector2(data.samples[i][0], data.samples[i][2]).distance_to(Vector2(data.samples[k][0], data.samples[k][2])) < 0.75:
					print("   crossing: %d (%.1f) and %d (%.1f)" % [i, data.samples[i][1], k, data.samples[k][1]])
		if data.has("cut"):
			for ramp: int in data.ramps:
				if (ramp > data.cut.from - 4 and ramp < data.cut.split + 14) or (ramp > data.cut.join - 4 and ramp < data.cut.to + 14):
					print("   ERROR ramp %d is where the shortcut begins or ends" % ramp)
			var cut: Dictionary = data.cut
			var sharp := 0.0
			var up := 0.0
			for i in range(1, cut.samples.size()):
				sharp = maxf(sharp, absf(cut.samples[i][5]))
				up = maxf(up, absf(cut.samples[i][1] - cut.samples[i - 1][1]))
			print("   shortcut %d-%d: %d m instead of %d (split %d, join %d), radius %.0f m, steepest %.2f" % [cut.from, cut.to, cut.samples.size(), (cut.to - cut.from) * data.metre, cut.split, cut.join, 1.0 / sharp, up])
		var from_to: Array = []
		if data.has("cut"):
			from_to.append([data.cut.from, data.cut.to])
		for way: Dictionary in data.ways:
			for ramp: int in data.ramps:
				if (ramp > way.from - 4 and ramp < way.split + 11) or (ramp > way.join - 1 and ramp < way.to + 14):
					print("   ERROR ramp %d is where the way begins or ends" % ramp)
			for one: Array in from_to:
				if way.from < one[1] + 6 and way.to > one[0] - 6:
					print("   ERROR two side roads at the same place: %s and %s" % [[way.from, way.to], one])
			from_to.append([way.from, way.to])
			var sharp := 0.0
			var up := 0.0
			var beside := INF
			for i in range(1, way.samples.size()):
				var p: Array = way.samples[i]
				sharp = maxf(sharp, absf(p[5]))
				up = maxf(up, absf(p[1] - way.samples[i - 1][1]))
				if p[6] > way.split + 14 and p[6] < way.join - 14:
					for k in data.samples.size():
						var q: Array = data.samples[k]
						beside = minf(beside, Vector2(q[0] - p[0], q[2] - p[2]).length() - q[5] - way.half)
			print("   way %s %d-%d: %d m, %.2f times as long (split %d, join %d), radius %.0f m, steepest %.2f, nearest road %.1f m" % [way.kind, way.from, way.to, way.samples.size(), way.longer, way.split, way.join, 1.0 / sharp, up, beside])
	quit()
