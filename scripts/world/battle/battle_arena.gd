class_name BattleArena
extends RefCounted
## The snowball arena as the rules see it: where one can walk, what stops a snowball, bushes to hide in, slippery puddles.
## Read from the json written together with the model (tools/blender/arena.py). x = right, y = towards the camera.

const FILE := "res://assets/models/battle/arena_%d.json"
const MODEL := "res://assets/models/battle/arena_%d.glb"
## Used until the model is there.
const STAND_IN := "res://assets/models/battle/stand_in.json"
const CELL := 0.5

class Wall:
	var at: Vector2
	var half: Vector2
	var along: Vector2  # its own x direction
	var radius := 0.0  # above zero: round
	var high: float

	## The nearest point outside for somebody of this size; the same point = not touching.
	func push(point: Vector2, size: float) -> Vector2:
		var to := point - at
		if radius > 0.0:
			var far := to.length()
			if far >= radius + size:
				return point
			return at + (to / far if far > 0.001 else Vector2.RIGHT) * (radius + size)
		var side := Vector2(-along.y, along.x)
		var x := to.dot(along)
		var y := to.dot(side)
		if absf(x) >= half.x + size or absf(y) >= half.y + size:
			return point
		var near := Vector2(clampf(x, -half.x, half.x), clampf(y, -half.y, half.y))
		var out := Vector2(x, y) - near
		var gap := out.length()
		if gap >= size:
			return point
		if gap > 0.001:
			out = near + out / gap * size
		elif half.x - absf(x) < half.y - absf(y):
			out = Vector2(signf(x) * (half.x + size), y)
		else:
			out = Vector2(x, signf(y) * (half.y + size))
		return at + along * out.x + side * out.y

var data: Dictionary
var edge := PackedVector2Array()
var walls: Array[Wall] = []
## x, y, radius
var bushes := PackedVector3Array()
var puddles := PackedVector3Array()
## Water nobody walks on (snowballs fly over it): polygons and the boxes around them.
var water: Array[PackedVector2Array] = []
var _water_boxes: Array[Rect2] = []
var hole: Vector2
var hole_radius: float
## Where the penguins start: blue, orange.
var spawns: Array[PackedVector2Array] = []
var size := Vector2(13, 8.5)
var _middle: Vector2
## Inside this part of the oval nobody touches the edge.
var _deep := 1.0
var _grid := AStarGrid2D.new()
## Cells of the grid with something near: elsewhere nothing has to be measured.
var _busy := PackedByteArray()


## Which arenas are ready.
static func numbers() -> Array[int]:
	var out: Array[int] = []
	for i in range(1, 10):
		if ResourceLoader.exists(MODEL % i) and FileAccess.file_exists(FILE % i):
			out.append(i)
	return out


## 0 = the stand-in.
func _init(number := 0) -> void:
	var file := FILE % number if number > 0 else STAND_IN
	data = JSON.parse_string(FileAccess.get_file_as_string(file))
	var box := Rect2(_point(data.edge[0]), Vector2.ZERO)
	for at: Array in data.edge:
		edge.append(_point(at))
		box = box.expand(_point(at))
	size = box.size / 2.0
	_middle = box.get_center()
	for i in edge.size():
		var near := Geometry2D.get_closest_point_to_segment(Vector2.ZERO, _flat(edge[i]), _flat(edge[(i + 1) % edge.size()]))
		_deep = minf(_deep, near.length())
	_deep -= 0.12
	for one: Dictionary in data.walls:
		var wall := Wall.new()
		wall.at = _point(one.at)
		wall.high = one.get("high", 1.0)
		if one.has("round"):
			wall.radius = one.round
		else:
			wall.half = _point(one.size) / 2.0
			wall.along = Vector2.from_angle(-deg_to_rad(one.get("turn", 0.0)))  # as rotation.y turns it
		walls.append(wall)
	for one: Dictionary in data.bushes:
		bushes.append(Vector3(one.at[0], one.at[1], one.round))
	for one: Dictionary in data.puddles:
		puddles.append(Vector3(one.at[0], one.at[1], one.round))
	for one: Array in data.get("water", []):
		var shore := PackedVector2Array()
		for at: Array in one:
			shore.append(_point(at))
		var around := Rect2(shore[0], Vector2.ZERO)
		for at in shore:
			around = around.expand(at)
		water.append(shore)
		_water_boxes.append(around.grow(0.5))
	hole = _point(data.hole.at)
	hole_radius = data.hole.round
	for team: String in ["blue", "orange"]:
		var places := PackedVector2Array()
		for at: Array in data.bases[team].spawn:
			places.append(_point(at))
		spawns.append(places)
	_grid.region = Rect2i(Vector2i(floori(box.position.x / CELL), floori(box.position.y / CELL)), Vector2i(ceili(box.size.x / CELL) + 1, ceili(box.size.y / CELL) + 1))
	_grid.cell_size = Vector2(CELL, CELL)
	_grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grid.update()
	_busy.resize(_grid.region.size.x * _grid.region.size.y)
	_busy.fill(1)
	for y in range(_grid.region.position.y, _grid.region.end.y):
		for x in range(_grid.region.position.x, _grid.region.end.x):
			var at := Vector2(x, y) * CELL
			_busy[_spot(at)] = int(not roomy(at, 0.95))
	for x in range(_grid.region.position.x, _grid.region.end.x):
		for y in range(_grid.region.position.y, _grid.region.end.y):
			_grid.set_point_solid(Vector2i(x, y), not roomy(Vector2(x, y) * CELL, 0.46))


## The number of the cell in _busy, or -1 outside.
func _spot(at: Vector2) -> int:
	var x := roundi(at.x / CELL) - _grid.region.position.x
	var y := roundi(at.y / CELL) - _grid.region.position.y
	if x < 0 or y < 0 or x >= _grid.region.size.x or y >= _grid.region.size.y:
		return -1
	return y * _grid.region.size.x + x


## Nothing within a step of here.
func _calm(at: Vector2) -> bool:
	var spot := _spot(at)
	return spot >= 0 and _busy[spot] == 0


static func _point(at: Array) -> Vector2:
	return Vector2(at[0], at[1])


## The oval as a circle of radius one.
func _flat(at: Vector2) -> Vector2:
	return (at - _middle) / size


## Is there room for somebody of this size?
func roomy(at: Vector2, radius: float) -> bool:
	return Geometry2D.is_point_in_polygon(at, edge) and keep(at, radius).distance_squared_to(at) < 0.0001


## Moves somebody out of walls, the ice hole and the edge.
func keep(at: Vector2, radius: float) -> Vector2:
	if radius < 0.6 and _calm(at):
		return at
	for wall in walls:
		at = wall.push(at, radius)
	for i in water.size():
		if _water_boxes[i].has_point(at):
			at = _ashore(water[i], at, radius * 0.4)
	var from_hole := at - hole
	var rim := hole_radius + radius * 0.6
	if from_hole.length_squared() < rim * rim:
		at = hole + (from_hole.normalized() if from_hole != Vector2.ZERO else Vector2.RIGHT) * rim
	return keep_in(at, radius)


## Out of the water.
static func _ashore(shore: PackedVector2Array, at: Vector2, radius: float) -> Vector2:
	var inside := Geometry2D.is_point_in_polygon(at, shore)
	var near := at
	var best := INF
	for i in shore.size():
		var one := Geometry2D.get_closest_point_to_segment(at, shore[i], shore[(i + 1) % shore.size()])
		var far := one.distance_squared_to(at)
		if far < best:
			best = far
			near = one
	if not inside and best >= radius * radius:
		return at
	var way := (near - at).normalized() if inside else (at - near).normalized()
	return near + way * (radius + 0.001)


func outside(at: Vector2) -> bool:
	return not Geometry2D.is_point_in_polygon(at, edge)


## Only the edge.
func keep_in(at: Vector2, radius: float) -> Vector2:
	var deep := maxf(0.0, _deep - radius / size.y)
	if _flat(at).length_squared() < deep * deep:
		return at
	for turn in 2:  # corners need two pushes
		var inside := Geometry2D.is_point_in_polygon(at, edge)
		var best := INF
		var near := at
		for i in edge.size():
			var one := Geometry2D.get_closest_point_to_segment(at, edge[i], edge[(i + 1) % edge.size()])
			var far := one.distance_squared_to(at)
			if far < best:
				best = far
				near = one
		if inside and best >= radius * radius:
			return at
		var way := (at - near).normalized() if inside else (near - at).normalized()
		if way == Vector2.ZERO:
			way = (_middle - near).normalized()
		at = near + way * (radius + 0.001)
	return at


## What a flying snowball touches: -1 nothing, -2 the edge, otherwise the number of the wall.
func touched(at: Vector2, radius: float, height := 0.6) -> int:
	if _calm(at):
		return -1
	for i in walls.size():
		if walls[i].high > height and walls[i].push(at, radius) != at:
			return i
	if _flat(at).length_squared() > _deep * _deep and not Geometry2D.is_point_in_polygon(at, edge):
		return -2
	return -1


## Can a snowball fly straight from here to there?
func clear(from: Vector2, to: Vector2, radius := 0.2) -> bool:
	var steps := ceili(from.distance_to(to) / 0.4)
	for i in range(1, steps):
		var at := from.lerp(to, float(i) / steps)
		if _calm(at):
			continue
		for wall in walls:
			if wall.high > 0.6 and wall.push(at, radius) != at:
				return false
	return true


func bush_at(at: Vector2) -> int:
	return _round_at(bushes, at)


func slippery(at: Vector2) -> bool:
	return _round_at(puddles, at) >= 0


static func _round_at(places: PackedVector3Array, at: Vector2) -> int:
	for i in places.size():
		var one := places[i]
		if Vector2(one.x, one.y).distance_squared_to(at) < one.z * one.z:
			return i
	return -1


## A way round everything; empty when there is none.
func way(from: Vector2, to: Vector2) -> PackedVector2Array:
	var a := _cell(from)
	var b := _cell(to)
	if a == b:
		return PackedVector2Array([to])
	return _grid.get_point_path(a, b, true)


## The nearest free cell.
func _cell(at: Vector2) -> Vector2i:
	var cell := Vector2i((at / CELL).round()).clamp(_grid.region.position, _grid.region.end - Vector2i.ONE)
	if not _grid.is_point_solid(cell):
		return cell
	var best := cell
	var nearest := INF
	for x in range(-3, 4):
		for y in range(-3, 4):
			var one := cell + Vector2i(x, y)
			if _grid.is_in_boundsv(one) and not _grid.is_point_solid(one):
				var far := (Vector2(one) * CELL).distance_squared_to(at)
				if far < nearest:
					nearest = far
					best = one
	return best
