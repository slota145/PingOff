class_name SeaShore
extends RefCounted
## Keeps ships off the islands: closed lines round everything that sticks out of the water.


class Land:
	var id := ""
	var line := PackedVector2Array()
	var middle := Vector2.ZERO
	var far := 0.0
	## A broken iceberg: nothing is there.
	var gone := false


var lands: Array[Land] = []


func _init() -> void:
	for id: String in SeaChart.PLACES:
		if SeaChart.PLACES[id].has("flat"):
			continue
		var shape := SeaChart.shape(SeaChart.PLACES[id].model)
		var lines: Array = shape.get("outlines", [])
		if lines.is_empty():
			lines = [shape.get("outline", [])]
		for one: Array in lines:
			var land := Land.new()
			land.id = id
			if one.size() < 3:  # not known yet: a circle
				for i in 16:
					land.line.append(SeaChart.out_at(id, Vector2.from_angle(TAU * i / 16.0) * SeaChart.radius(id)))
			else:
				for p: Array in one:
					land.line.append(SeaChart.out_at(id, Vector2(p[0], p[1])))
			for p in land.line:
				land.middle += p / land.line.size()
			for p in land.line:
				land.far = maxf(land.far, p.distance_to(land.middle))
			lands.append(land)


## Metres to the nearest shore (negative on land) and the way away from it.
func off(here: Vector2, within := 60.0) -> Dictionary:
	var best := within
	var way := Vector2.ZERO
	var id := ""
	for land in lands:
		if land.gone or here.distance_to(land.middle) > land.far + best:
			continue
		var near := INF
		var point := Vector2.ZERO
		for i in land.line.size():
			var p := Geometry2D.get_closest_point_to_segment(here, land.line[i], land.line[(i + 1) % land.line.size()])
			var d := here.distance_squared_to(p)
			if d < near:
				near = d
				point = p
		near = sqrt(near)
		var inside := Geometry2D.is_point_in_polygon(here, land.line)
		if inside:
			near = -near
		if near < best:
			best = near
			way = (point - here if inside else here - point).normalized()
			id = land.id
	return {"far": best, "way": way, "id": id}


## An iceberg in pieces (or whole again).
func crack(id: String, gone := true) -> void:
	for land in lands:
		if land.id == id:
			land.gone = gone


## Is the straight way free for a ship so wide?
func open(from: Vector2, to: Vector2, wide: float) -> bool:
	for land in lands:
		if land.gone or Geometry2D.get_closest_point_to_segment(land.middle, from, to).distance_to(land.middle) > land.far + wide:
			continue
		if Geometry2D.is_point_in_polygon(from, land.line) or Geometry2D.is_point_in_polygon(to, land.line):
			return false
		for i in land.line.size():
			var ends := Geometry2D.get_closest_points_between_segments(from, to, land.line[i], land.line[(i + 1) % land.line.size()])
			if ends[0].distance_to(ends[1]) < wide:
				return false
	return true
