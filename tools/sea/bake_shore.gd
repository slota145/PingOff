extends SceneTree
## How far every place of the sea is from land (for the foam): assets/models/sea/shore.png. Run after changing SeaChart.PLACES or islands.json:
## godot --headless --path . -s res://tools/sea/bake_shore.gd


func _initialize() -> void:
	var shore := SeaShore.new()
	var edge := SeaChart.EDGE
	var step := 2.0
	var picture := Image.create(int(edge.size.x / step), int(edge.size.y / step), false, Image.FORMAT_L8)
	picture.fill(Color.WHITE)
	for land in shore.lands:
		var from := Vector2i(((land.middle - edge.position - Vector2.ONE * (land.far + 31.0)) / step).floor()).max(Vector2i.ZERO)
		var to := Vector2i(((land.middle - edge.position + Vector2.ONE * (land.far + 31.0)) / step).ceil()).min(picture.get_size())
		for y in range(from.y, to.y):
			for x in range(from.x, to.x):
				var here := edge.position + Vector2(x + 0.5, y + 0.5) * step
				var far := INF
				for i in land.line.size():
					far = minf(far, here.distance_to(Geometry2D.get_closest_point_to_segment(here, land.line[i], land.line[(i + 1) % land.line.size()])))
				if Geometry2D.is_point_in_polygon(here, land.line):
					far = 0.0
				picture.set_pixel(x, y, Color.from_hsv(0, 0, minf(picture.get_pixel(x, y).v, far / 30.0)))
	picture.save_png("res://assets/models/sea/shore.png")
	print("shore ", picture.get_size())
	quit()
