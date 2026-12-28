extends SceneTree
## Calculates the island of "the last one on the floe" (FloeShape) and the small arenas (FloeArena) into assets/floe/land*.res and draws a map: build/floe_map.png.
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
				c = c.lerp(Color.from_hsv(data.zones[i] / float(FloeLand.PLACES.size()), 0.6, 1.0), 0.18)
				if data.grounds[i] == FloeLand.Ground.ICE:
					c = Color("#8fdcf5")
				elif data.grounds[i] == FloeLand.Ground.SAND:
					c = Color("#eed9a0")
			image.set_pixel(x, y, c)
	ResourceSaver.save(data, "res://assets/floe/land.res", ResourceSaver.FLAG_COMPRESS)
	# the small map in the corner of the screen
	var small := Image.create(FloeLand.WIDE, FloeLand.LONG, false, Image.FORMAT_RGBA8)
	var colors: Array[Color] = [Color("#b9c4d2"), Color("#ffd9a0"), Color("#9fd8a4"), Color("#ff9fc6"), Color("#ffe08a"), Color("#b9a6ff"), Color("#c3ccd6"), Color("#ffb3dd"), Color("#e39a6a"), Color("#a9c0dd")]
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
	for map: String in FloeArena.MAPS + [FloeArena.BOSS]:
		_arena(map)
	quit()


## A small arena: its ground, its ways and its map (assets/ui/floe_map_<id>.png).
func _arena(map: String) -> void:
	var data := FloeData.new()
	for y in FloeLand.LONG:
		for x in FloeLand.WIDE:
			var one := FloeArena.at(map, FloeLand.FROM + Vector2(x, y))
			data.heights.append(one[0])
			data.grounds.append(one[1])
			data.zones.append(0)
	var file := "res://assets/floe/land_%s.res" % map
	ResourceSaver.save(data, file, ResourceSaver.FLAG_COMPRESS)
	data.take_over_path(file)  # what FloeLand reads now
	var land := FloeLand.new(map)
	land.data = data
	FloeLayout.build(land)
	FloeNav.bake(land, data)
	ResourceSaver.save(data, file, ResourceSaver.FLAG_COMPRESS)
	var wide := Vector2i(FloeArena.EDGE) * 2
	const ZOOM := 4
	var image := Image.create(wide.x * ZOOM, wide.y * ZOOM, false, Image.FORMAT_RGBA8)
	var snow: Color = {"castle": Color("#eaf4fc"), "port": Color("#f3dda2"), "candy": Color("#fbe3b4"), "boss": Color("#f2f8fd")}[map]
	for y in image.get_height():
		for x in image.get_width():
			var p := Vector2(x + 0.5, y + 0.5) / ZOOM - FloeArena.EDGE
			var high := land.snow(p)
			var c := snow
			if map == "boss":
				c = Color("#8ed6f1") if p.length() < 9.6 else snow
			elif high > 1.9:
				c = snow.lerp(FloeScenery.TEAMS[0 if p.x < 0.0 else 1], 0.45)
			for i in land.near(p):
				var solid := land.solids[i]
				if FloeLand._within(solid, p, 0.0) and not solid.kind == "banner":
					high = maxf(high, FloeLand.top_at(solid, p))
					c = c.lerp({"castle": Color("#7fb9dd"), "port": Color("#a06a3c"), "candy": Color("#ff8fb4"), "boss": Color("#ff8fc0") if (solid.kind as String).begins_with("jelly") else Color("#f0b040") if solid.kind == "throne" else Color("#7fb9dd")}[map], 0.6 if not solid.has("push") else 0.35)
			var water := 0.0 if high < 0.0 else 1.0
			if map == "candy" and high < 0.0 and FloeArena.inside(p) > 1.0:
				c = Color("#8a5232")
				water = 1.0
			image.set_pixel(x, y, Color(c, water))
	image.save_png("res://assets/ui/floe_map_%s.png" % map)
	print(map, ": ", data.spots.size(), " places to walk, ", data.links.size() / 2, " ways")
