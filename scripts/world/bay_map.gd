class_name BayMap
extends RefCounted
## Where penguins may go in the enclosure. The data comes from tools/blender/enclosure.py together with the model.

## Data, model and shore of the bay of each size.
const FILES := "res://assets/models/enclosure%s"

## 0 = the first bay, 1 = with the meadow, 2 = with the hot spring too (the big island has a map for every place).
var bay := 0
var shore_size := 24.0
## The ends of the land.
var left := 0.0
var right := 0.0
var laps := Rect2()
## The middle of the hot spring and (as the size) its radius; empty when there is none.
var spring := AABB()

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


static func file(size: int, ending: String) -> String:
	return FILES % (("_%d" % size if size > 0 else "") + ending)


## With other = the data of a place on the big island and its middle: a map of that place, in the coordinates of the whole world.
func _init(size := 0, other := {}, middle := Vector3.ZERO) -> void:
	bay = mini(size, 2)
	var data: Dictionary = other if not other.is_empty() else JSON.parse_string(FileAccess.get_file_as_string(file(bay, ".json")))
	_read_grid(data, middle)
	if other.is_empty():
		_read_bay(data)
	_find_land()


func _read_bay(data: Dictionary) -> void:
	shore_size = data.shore_size
	left = data.left
	right = data.right
	laps = Rect2(data.laps[0], data.laps[2], data.laps[1] - data.laps[0], data.laps[3] - data.laps[2])
	if data.has("spring"):
		spring = AABB(Vector3(data.spring[0], data.spring[1], data.spring[2]), Vector3.ONE * float(data.spring[3]))
	slide = _points(data.slide)
	climb = _points(data.climb)


func _read_grid(data: Dictionary, middle: Vector3) -> void:
	_cell = data.cell
	_origin = Vector2(data.origin[0] + middle.x, data.origin[1] + middle.z)
	water = data.water
	_heights = data.height
	var rows: Array = data.free
	_grid.region = Rect2i(0, 0, str(rows[0]).length(), rows.size())
	_grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grid.update()
	for y in rows.size():
		for x in str(rows[y]).length():
			_grid.set_point_solid(Vector2i(x, y), rows[y][x] == "0")
	for bank: Array in data.banks:
		var ice := Vector3(bank[0][0], 0, bank[0][1]) + middle
		ice.y = height_at(ice)
		banks.append(PackedVector3Array([ice, Vector3(bank[1][0] + middle.x, water, bank[1][1] + middle.z)]))


func _find_land() -> void:
	_land.clear()
	for bank in banks:
		_land.append(_flood(_nearest(bank[0])))


## A toy stands here: penguins walk round it.
func block(at: Vector3, radius: float) -> void:
	for y in _grid.region.size.y:
		for x in _grid.region.size.x:
			if Vector2(_origin.x + x * _cell - at.x, _origin.y + y * _cell - at.z).length() < radius + 0.25:
				_grid.set_point_solid(Vector2i(x, y))
	_find_land()


## All free places on a piece of land.
func places(land: int) -> Array[Vector3]:
	var all: Array[Vector3] = []
	for cell: Vector2i in _land[land]:
		all.append(_to_world(cell))
	return all


## Whether the land stays in one piece with something standing here.
func can_block(at: Vector3, radius: float) -> bool:
	var other := BayMap.new(bay)
	other._grid = AStarGrid2D.new()
	other._grid.region = _grid.region
	other._grid.diagonal_mode = _grid.diagonal_mode
	other._grid.update()
	var here := 0
	for y in _grid.region.size.y:
		for x in _grid.region.size.x:
			var solid := _grid.is_point_solid(Vector2i(x, y))
			other._grid.set_point_solid(Vector2i(x, y), solid)
			if not solid and Vector2(_origin.x + x * _cell - at.x, _origin.y + y * _cell - at.z).length() < radius + 0.25:
				here += 1
	other.block(at, radius)
	var before := 0
	var after := 0
	for i in _land.size():
		before += _land[i].size()
		after += other._land[i].size()
	return after >= before - here


## The free place nearest to a point, on the land penguins can reach.
func free_near(at: Vector3) -> Vector3:
	var best := banks[0][0]
	for land in _land:
		for cell: Vector2i in land:
			var place := Vector3(_origin.x + cell.x * _cell, at.y, _origin.y + cell.y * _cell)
			if Vector2(place.x - at.x, place.z - at.z).length_squared() < Vector2(best.x - at.x, best.z - at.z).length_squared():
				best = place
	best.y = height_at(best)
	return best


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
