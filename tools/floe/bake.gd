extends SceneTree
## Calculates the island of "the last one on the floe" (FloeShape) into assets/floe/land.res and draws a map: build/floe_map.png.
## godot --headless --path . -s res://tools/floe/bake.gd


func _initialize() -> void:
	var data := FloeData.new()
	var image := Image.create(FloeLand.WIDE, FloeLand.LONG, false, Image.FORMAT_RGB8)
	for y in FloeLand.LONG:
		for x in FloeLand.WIDE:
			var p := FloeLand.FROM + Vector2(x, y)
			var one := FloeShape.at(p)
			data.heights.append(one[0])
			data.grounds.append(one[1])
			data.zones.append(FloeShape.place_of(p))
	for y in FloeLand.LONG:
		for x in FloeLand.WIDE:
			var i := y * FloeLand.WIDE + x
			var h := data.heights[i]
			var steep := absf(h - data.heights[maxi(0, i - 1)]) + absf(h - data.heights[maxi(0, i - FloeLand.WIDE)])
			var c := Color("#2a7fb8") if h < 0.0 else Color(0.80 + h * 0.012, 0.86 + h * 0.008, 0.95).darkened(clampf(steep * 0.3, 0.0, 0.6))
			if h >= 0.0:
				c = c.lerp(Color.from_hsv(data.zones[i] / 7.0, 0.6, 1.0), 0.18)
				if data.grounds[i] == FloeLand.Ground.ICE:
					c = Color("#8fdcf5")
				elif data.grounds[i] == FloeLand.Ground.SAND:
					c = Color("#eed9a0")
			image.set_pixel(x, y, c)
	ResourceSaver.save(data, "res://assets/floe/land.res", ResourceSaver.FLAG_COMPRESS)
	# the small map in the corner of the screen
	var small := Image.create(FloeLand.WIDE, FloeLand.LONG, false, Image.FORMAT_RGBA8)
	var colors: Array[Color] = [Color("#b9c4d2"), Color("#ffd9a0"), Color("#9fd8a4"), Color("#ff9fc6"), Color("#ffe08a"), Color("#b9a6ff"), Color("#c3ccd6")]
	for y in FloeLand.LONG:
		for x in FloeLand.WIDE:
			var i := y * FloeLand.WIDE + x
			var h := data.heights[i]
			var c := colors[data.zones[i]].lerp(Color.WHITE, clampf(0.35 + h * 0.03, 0.0, 0.9))
			if data.grounds[i] == FloeLand.Ground.ICE:
				c = Color("#7fd3f2")
			small.set_pixel(x, y, Color(c, 1.0 if h >= 0.0 else 0.0))
	small.save_png("res://assets/ui/floe_map.png")
	image.resize(FloeLand.WIDE * 6, FloeLand.LONG * 6, Image.INTERPOLATE_NEAREST)
	image.save_png("res://build/floe_map.png")
	print("land ", data.heights.size(), " highest ", Array(data.heights).max())
	quit()
