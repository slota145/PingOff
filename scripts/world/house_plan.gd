class_name HousePlan
extends RefCounted
## Where furniture may stand in a room of the ice house and where penguins may walk between it. The measures of the room come from tools/blender/house.py.
## A place is {room, x, z, turn}: metres and steps of 45 degrees; on the wall x = the angle from the back and z = the height.

const CELL := 0.25
## Half a penguin: so far from furniture and walls they walk.
const PENGUIN := 0.34
## Heights of things on the wall, and how far to the sides they may hang.
const HANG := Vector2(1.15, 2.7)
const SIDE := 1.42

static var ROOM: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/house/room.json"))

## Everything standing here: id -> place, and how tall it is.
var places: Dictionary[String, Dictionary] = {}
var tall: Dictionary[String, float] = {}
var _grid := AStarGrid2D.new()
## Cells penguins can reach (the biggest free piece of the floor).
var _land: Array[Vector2i] = []


## The radius of the room at a height (the dome comes closer above).
static func wide(height: float) -> float:
	var row: Array = ROOM.wide
	var at := clampf(height / float(ROOM.step), 0.0, row.size() - 1.001)
	return lerpf(row[int(at)], row[int(at) + 1], at - int(at))


## The doorstep: a place that is always free.
static func door() -> Vector3:
	var a: float = (float(ROOM.door[0]) + float(ROOM.door[1])) / 2.0
	return Vector3(sin(a), 0, cos(a)) * (float(ROOM.radius) + 0.35)


static func layer(id: String) -> String:
	return Catalog.FURNITURE[id].on


static func spot(id: String, place: Dictionary) -> Transform3D:
	if layer(id) == "wall":
		var a: float = place.x
		return Transform3D(Basis(Vector3.UP, -a), Vector3(sin(a), 0, -cos(a)) * (wide(place.z) - 0.03) + Vector3(0, place.z, 0))
	return Transform3D(Basis(Vector3.UP, float(place.turn) * PI / 4.0), Vector3(place.x, 0, place.z))


# --- furniture ---

## Whether a piece fits there: inside the room and not into another piece of the same layer.
func fits(id: String, place: Dictionary) -> bool:
	var size: Vector2 = Catalog.FURNITURE[id].size
	if layer(id) == "wall":
		return _hangs(size, place, id)
	var turn := float(place.turn) * PI / 4.0
	var middle := Vector2(place.x, place.z)
	var limit := wide(minf(tall.get(id, 1.0), 3.0)) - 0.06
	var across := Vector2(cos(turn), -sin(turn)) * size.x / 2.0
	var along := Vector2(sin(turn), cos(turn)) * size.y / 2.0
	for corner: Vector2 in [across + along, across - along]:
		if (middle + corner).length() > limit or (middle - corner).length() > limit:
			return false
	for other in places:
		if other != id and layer(other) == layer(id) and _overlap(middle, across, along, other):
			return false
	return true


func _hangs(size: Vector2, place: Dictionary, id: String) -> bool:
	var radius := float(ROOM.radius)
	var half := size.x / 2.0 / radius
	if absf(place.x) + half > SIDE or place.z < HANG.x - 0.001 or place.z > HANG.y + 0.001:
		return false
	var window: Array = ROOM.window
	var off := Vector2((place.x - float(window[0])) * radius, place.z - float(window[1]))
	if absf(off.x) < size.x / 2.0 + float(window[2]) + 0.12 and absf(off.y) < size.y / 2.0 + float(window[2]) + 0.15:
		return false
	for other in places:
		if other != id and layer(other) == "wall":
			var big: Vector2 = Catalog.FURNITURE[other].size
			if absf(places[other].x - place.x) * radius < (big.x + size.x) / 2.0 and absf(places[other].z - place.z) < (big.y + size.y) / 2.0:
				return false
	return true


## Two turned rectangles: there is no line between them.
func _overlap(middle: Vector2, across: Vector2, along: Vector2, other: String) -> bool:
	var place := places[other]
	var size: Vector2 = Catalog.FURNITURE[other].size
	var to := Vector2(place.x, place.z) - middle
	if to.length() > across.length() + along.length() + size.length() / 2.0:
		return false
	var turn := float(place.turn) * PI / 4.0
	var a := Vector2(cos(turn), -sin(turn)) * size.x / 2.0
	var b := Vector2(sin(turn), cos(turn)) * size.y / 2.0
	for axis: Vector2 in [across.normalized(), along.normalized(), a.normalized(), b.normalized()]:
		if absf(to.dot(axis)) >= absf(across.dot(axis)) + absf(along.dot(axis)) + absf(a.dot(axis)) + absf(b.dot(axis)) - 0.02:
			return false
	return true


## The free place nearest to the wanted one, turned the same way; empty = the piece does not fit anywhere.
func nearest(id: String, wanted: Dictionary) -> Dictionary:
	var place := wanted.duplicate()
	var step := 0.1
	if layer(id) == "wall":
		var limit: float = SIDE - float(Catalog.FURNITURE[id].size.x) / 2.0 / float(ROOM.radius)
		place.x = clampf(place.x, -limit, limit)
		place.z = clampf(place.z, HANG.x, HANG.y)
		step = 0.05
	place.x = snappedf(place.x, step)
	place.z = snappedf(place.z, step)
	if fits(id, place):
		return place
	var from := Vector2(place.x, place.z)
	for ring in range(1, 50):
		var far := ring * (0.2 if step > 0.05 else 0.08)
		var count := mini(8 + ring * 3, 32)
		for i in count:
			var at := from + Vector2.from_angle(TAU * (i + 0.5 * (ring % 2)) / count) * far
			if at.length() > 5.0:
				continue
			place.x = snappedf(at.x, step)
			place.z = snappedf(at.y, step)
			if fits(id, place):
				return place
	return {}


## A place for a new piece: as near as possible to the middle of the room, turned to the player if it can be.
func free_place(id: String, room: String) -> Dictionary:
	var wanted := {"room": room, "x": 0.0, "z": 0.6, "turn": 0}
	if layer(id) == "wall":
		wanted = {"room": room, "x": 0.55, "z": 2.3, "turn": 0}
	for turn: int in [0, 1, 7, 2, 6]:
		wanted.turn = turn
		var place := nearest(id, wanted)
		if not place.is_empty() or layer(id) == "wall":
			return place
	return {}


# --- penguins ---

## Marks what stands in the way. Call it after every change of places.
func refresh() -> void:
	var half := int(ceilf(float(ROOM.radius) / CELL))
	if _grid.region.size.x == 0:
		_grid.region = Rect2i(-half, -half, half * 2 + 1, half * 2 + 1)
		_grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		_grid.update()
	for y in range(-half, half + 1):
		for x in range(-half, half + 1):
			_grid.set_point_solid(Vector2i(x, y), Vector2(x, y).length() * CELL > float(ROOM.radius) - 0.42)
	for id in places:
		if layer(id) != "floor":
			continue
		var turn := float(places[id].turn) * PI / 4.0
		var middle := Vector2(places[id].x, places[id].z)
		var size: Vector2 = Catalog.FURNITURE[id].size / 2.0 + Vector2.ONE * PENGUIN * 0.8
		var reach := size.length()
		for y in range(floori((middle.y - reach) / CELL), ceili((middle.y + reach) / CELL) + 1):
			for x in range(floori((middle.x - reach) / CELL), ceili((middle.x + reach) / CELL) + 1):
				var off := (Vector2(x, y) * CELL - middle).rotated(turn)
				if absf(off.x) < size.x and absf(off.y) < size.y and _grid.is_in_bounds(x, y):
					_grid.set_point_solid(Vector2i(x, y))
	_find_land(half)


func _find_land(half: int) -> void:
	_land.clear()
	var seen := {}
	for y in range(-half, half + 1):
		for x in range(-half, half + 1):
			var from := Vector2i(x, y)
			if seen.has(from) or _grid.is_point_solid(from):
				continue
			seen[from] = true
			var part: Array[Vector2i] = [from]
			var i := 0
			while i < part.size():
				for way_: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
					var next := part[i] + way_
					if not seen.has(next) and _grid.is_in_boundsv(next) and not _grid.is_point_solid(next):
						seen[next] = true
						part.append(next)
				i += 1
			if part.size() > _land.size():
				_land = part


static func _to_world(cell: Vector2i) -> Vector3:
	return Vector3(cell.x, 0, cell.y) * CELL


static func _to_cell(at: Vector3) -> Vector2i:
	return Vector2i(roundi(at.x / CELL), roundi(at.z / CELL))


func is_free(at: Vector3) -> bool:
	var cell := _to_cell(at)
	return _grid.is_in_boundsv(cell) and not _grid.is_point_solid(cell)


## The nearest place where a penguin can stand; when furniture is everywhere, the doorstep.
func free_near(at: Vector3) -> Vector3:
	var best := door()
	var closest := INF
	for cell in _land:
		var place := _to_world(cell)
		var far := Vector2(place.x - at.x, place.z - at.z).length_squared()
		if far < closest:
			closest = far
			best = place
	return best


func random_place() -> Vector3:
	return _to_world(_land.pick_random()) if not _land.is_empty() else door()


## A way on foot; empty = there is none.
func way(from: Vector3, to: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	if not is_free(from) or not is_free(to):
		return out
	var cells := _grid.get_id_path(_to_cell(from), _to_cell(to))
	if cells.is_empty():
		return out
	var here := 0
	while here < cells.size() - 1:  # straight on as far as one can see
		var next := mini(here + 1, cells.size() - 1)
		for look in range(cells.size() - 1, here + 1, -1):
			if _clear(cells[here], cells[look]):
				next = look
				break
		out.append(_to_world(cells[next]))
		here = next
	if out.is_empty():
		out.append(to)
	return out


func _clear(from: Vector2i, to: Vector2i) -> bool:
	var steps := ceili(Vector2(to - from).length() * 2.0)
	for i in range(1, steps):
		if _grid.is_point_solid(Vector2i((Vector2(from).lerp(to, float(i) / steps)).round())):
			return false
	return true
