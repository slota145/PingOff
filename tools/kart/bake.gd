extends SceneTree
## Writes the kart tracks: godot --headless --path . -s res://tools/kart/bake.gd


func _initialize() -> void:
	for id in KartShape.TRACKS:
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
	quit()
