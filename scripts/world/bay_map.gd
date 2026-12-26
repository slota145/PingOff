class_name BayMap
extends RefCounted
## Where penguins may go in the enclosure. The data comes from tools/blender/enclosure.py together with the model.

const FILE := "res://assets/models/enclosure.json"

var water := 0.0
var slide: PackedVector3Array = []
var climb: PackedVector3Array = []
## For every bank: a place on the ice and a place in the water next to it.
var banks: Array[PackedVector3Array] = []
var _cell := 0.3
var _origin := Vector2.ZERO
var _grid := AStarGrid2D.new()
var _heights: Array = []
## Cells of each piece of land; index = number of the bank.
var _land: Array[Array] = []


func _init() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	_cell = data.cell
	_origin = Vector2(data.origin[0], data.origin[1])
	water = data.water
	_heights = data.height
	slide = _points(data.slide)
	climb = _points(data.climb)
	var rows: Array = data.free
	_grid.region = Rect2i(0, 0, str(rows[0]).length(), rows.size())
	_grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grid.update()
	for y in rows.size():
		for x in str(rows[y]).length():
			_grid.set_point_solid(Vector2i(x, y), rows[y][x] == "0")
	for bank: Array in data.banks:
		var ice := Vector3(bank[0][0], 0, bank[0][1])
		ice.y = height_at(ice)
		banks.append(PackedVector3Array([ice, Vector3(bank[1][0], water, bank[1][1])]))
		_land.append(_flood(_nearest(ice)))


static func _points(list: Array) -> PackedVector3Array:
	var out := PackedVector3Array()
	for p: Array in list:
		out.append(Vector3(p[0], p[1], p[2]))
	return out


func _to_cell(at: Vector3) -> Vector2i:
	return Vector2i(roundi((at.x - _origin.x) / _cell), roundi((at.z - _origin.y) / _cell))


func _to_world(cell: Vector2i) -> Vector3:
	var at := Vector3(_origin.x + cell.x * _cell, 0, _origin.y + cell.y * _cell)
	at.y = height_at(at)
	return at


func height_at(at: Vector3) -> float:
	var x := clampf((at.x - _origin.x) / _cell, 0.0, _heights[0].size() - 1.001)
	var y := clampf((at.z - _origin.y) / _cell, 0.0, _heights.size() - 1.001)
	var i := int(x)
	var j := int(y)
	return lerpf(lerpf(_heights[j][i], _heights[j][i + 1], x - i), lerpf(_heights[j + 1][i], _heights[j + 1][i + 1], x - i), y - j) / 100.0


func _nearest(at: Vector3) -> Vector2i:
	var from := _to_cell(at)
	if _grid.is_in_boundsv(from) and not _grid.is_point_solid(from):
		return from
	var best := from
	var closest := INF
	for y in _grid.region.size.y:
		for x in _grid.region.size.x:
			var cell := Vector2i(x, y)
			var far := (cell - from).length_squared()
			if far < closest and not _grid.is_point_solid(cell):
				closest = far
				best = cell
	return best


func _flood(from: Vector2i) -> Array:
	var seen := {from: true}
	var queue: Array[Vector2i] = [from]
	while not queue.is_empty():
		var cell: Vector2i = queue.pop_back()
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var next := cell + step
			if _grid.is_in_boundsv(next) and not _grid.is_point_solid(next) and not seen.has(next):
				seen[next] = true
				queue.append(next)
	return seen.keys()


## The number of the piece of land (and of its bank) nearest to this place.
func land_at(at: Vector3) -> int:
	var cell := _nearest(at)
	for i in _land.size():
		if cell in _land[i]:
			return i
	return 0


## Whether a penguin can stand here.
func is_free(at: Vector3) -> bool:
	var cell := _to_cell(at)
	return _grid.is_in_boundsv(cell) and not _grid.is_point_solid(cell)


## Places round a point with a good view of it and out of the player's way: beside and behind it, never in front.
func seats(centre: Vector3, count: int) -> Array[Vector3]:
	var free: Array[Vector3] = []
	for land in _land:
		for cell: Vector2i in land:
			var at := _to_world(cell)
			var side := absf(at.x - centre.x)
			var back := centre.z - at.z
			# those behind stand further to the side, so that nobody hides behind the egg
			if back > -0.25 and back < 3.4 and side > 1.45 + back * 0.12 and side < 3.1 + back * 0.35:
				free.append(at)
	free.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_to(centre) < b.distance_to(centre))
	var out: Array[Vector3] = []
	for gap: float in [1.05, 0.8]:
		for at in free:
			if out.size() < count and out.all(func(other: Vector3) -> bool: return other.distance_to(at) > gap):
				out.append(at)
	return out


func random_place(land: int) -> Vector3:
	return _to_world(_land[land].pick_random())


## A way over the ice between two places on the same land.
func way(from: Vector3, to: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	var cells := _grid.get_id_path(_nearest(from), _nearest(to))
	for i in cells.size():
		# only the corners matter
		if i == 0 or i == cells.size() - 1 or cells[i] - cells[i - 1] != cells[i + 1] - cells[i]:
			out.append(_to_world(cells[i]))
	return out
