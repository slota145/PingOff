extends SceneTree
## A plan of the island from above: ground, what stands there (dark), chests (yellow), sledges (red), where the computer cannot walk (reddish).
## godot --headless --path . -s res://tools/floe/plan.gd -> build/floe_plan.png


func _initialize() -> void:
	const ZOOM := 8
	var species: Array[String] = []
	species.assign(Catalog.RARITY.keys().slice(0, 20))
	var game := FloeRound.new(species, 0.5, 1)
	var land := game.land
	var image := Image.create(FloeLand.WIDE * ZOOM, FloeLand.LONG * ZOOM, false, Image.FORMAT_RGB8)
	for y in image.get_height():
		for x in image.get_width():
			var p := FloeLand.FROM + Vector2(x + 0.5, y + 0.5) / ZOOM
			var high := land.snow(p)
			var c := Color("#2a7fb8") if high < 0.0 else Color(0.70 + high * 0.012, 0.76 + high * 0.012, 0.85).lerp(Color.from_hsv(FloeLand.PLACES.keys().find(land.place(p)) / 10.0, 0.6, 1.0), 0.2)
			if high >= 0.0:
				c = c.darkened(clampf(land.slope(p).length() * 0.35, 0.0, 0.6))
				if game.grid.is_point_solid(FloeRound.grid_cell(p)):
					c = c.lerp(Color.RED, 0.25)
			for i in land.near(p):
				if FloeLand._within(land.solids[i], p, 0.0):
					c = Color(0.25, 0.2, 0.3) if land.solids[i].kind != "slide" else Color.ORANGE
			for chest in FloeLayout.CHESTS:
				if chest.distance_to(p) < 0.8:
					c = Color.YELLOW
			for one in FloeLayout.SLEDGES:
				if Vector2(one.x, one.y).distance_to(p) < 1.4:
					c = Color.RED
			image.set_pixel(x, y, c)
	image.save_png("res://build/floe_plan.png")
	for chest in game.chests:
		if not chest.easy:
			print("hard to reach: ", chest.at)
	game.close()
	quit()
