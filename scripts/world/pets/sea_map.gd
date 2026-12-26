class_name SeaMap
extends RefCounted
## Where animals may swim in the water of the bay: how far every point is from the ice (also of the big island), ways round the ice,
## and places where one gets from the snow into the water. Made anew when the bay or the island grows.

const CELL := 0.25
## The part of the sea the player sees round the pool: x, z.
const AREA := Rect2(-1.6, -1.4, 11.0, 6.4)
## The sea behind the bay, where big animals rest while others are near.
const FAR := Rect2(-3.6, -11.4, 14.6, 7.0)
## The end of the slide and the ice floes (tools/blender/enclosure.py): x, z, radius.
const ROCKS: Array[Vector3] = [Vector3(-0.5, 0.0, 0.75), Vector3(4.6, 5.2, 0.55), Vector3(9.6, 3.2, 0.85), Vector3(5.9, 6.4, 0.55),
	Vector3(5.8, -7.2, 1.08), Vector3(-4.0, -7.6, 1.25), Vector3(-5.8, -7.0, 0.85), Vector3(12.5, -7.6, 1.25)]

## The near sea and the far one.
static var _made: Array[SeaMap] = [null, null]

var water := -0.62
var _key := Vector3i.ZERO
var _area := AREA
var _size := Vector2i.ZERO
var _room := PackedFloat32Array()
var _grids: Dictionary[float, AStarGrid2D] = {}
## A free place on the snow, a place in the water next to it, and the edge of the ice between them.
var _shore: Array[PackedVector3Array] = []


## The map of the present sea (far = the one behind the bay). While the bay is growing it is already the future one.
static func of(bay: Enclosure, far := false) -> SeaMap:
	var key := Vector3i(bay.get_instance_id() & 0xffffff, mini(Save.bay, 2) * 100 + bay.map.bay, bay.island.places.size())
	if _made[int(far)] == null or _made[int(far)]._key != key:
		_made[int(far)] = SeaMap.new(bay, far)
		_made[int(far)]._key = key
	return _made[int(far)]


func _init(bay: Enclosure, far: bool) -> void:
	_area = FAR if far else AREA
	_size = Vector2i(int(_area.size.x / CELL) + 1, int(_area.size.y / CELL) + 1)
	var now := bay.map if bay.map.bay == mini(Save.bay, 2) else BayMap.new(Save.bay)
	var lands: Array[BayMap] = [bay.map, now]
	for place: Place in bay.island.places.values():
		if absf(place.position.x - _area.get_center().x) < 16.0 and absf(place.position.z - _area.get_center().y) < 14.0:
			lands.append(place.map)
	water = now.water
	var rocks := ROCKS.duplicate()
	if far:  # under a bridge there is no room for a long neck
		for bridge: Node3D in bay.island._bridges.values():
			for i in 5:
				var pile := bridge.position + bridge.basis.x.normalized() * (i - 2.0) * 0.8
				rocks.append(Vector3(pile.x, pile.z, 0.85))
	_measure(lands, rocks)
	if not far:
		_find_shore(now)


## The distance of every point to the ice (two sweeps over the grid).
func _measure(lands: Array[BayMap], rocks: Array[Vector3]) -> void:
	var known: Array[Rect2] = []
	for land in lands:  # past the edge of its map there is only water
		known.append(Rect2(land._origin, Vector2(land._heights[0].size() - 1, land._heights.size() - 1) * land._cell).grow(0.6))
	_room.resize(_size.x * _size.y)
	for y in _size.y:
		for x in _size.x:
			var at := _at(x, y)
			var wet := x > 0 and y > 0 and x < _size.x - 1 and y < _size.y - 1
			for i in lands.size():
				wet = wet and (not known[i].has_point(Vector2(at.x, at.z)) or lands[i].height_at(at) < -0.9)
			for rock in rocks:
				wet = wet and Vector2(at.x - rock.x, at.z - rock.y).length() > rock.z
			_room[y * _size.x + x] = 99.0 if wet else 0.0
	for back: bool in [false, true]:
		var way := -1 if back else 1
		for j in _size.y:
			for i in _size.x:
				var x := _size.x - 1 - i if back else i
				var y := _size.y - 1 - j if back else j
				var best := _room[y * _size.x + x]
				for step: Vector2i in [Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1), Vector2i(1, -1)]:
					var a := x + step.x * way
					var b := y + step.y * way
					if a >= 0 and b >= 0 and a < _size.x and b < _size.y:
						best = minf(best, _room[b * _size.x + a] + CELL * (1.0 if step.x == 0 or step.y == 0 else 1.414))
				_room[y * _size.x + x] = best


## Where the snow ends without a fence: round the pool.
func _find_shore(land: BayMap) -> void:
	for side in land.banks.size():
		for at in land.places(side):
			if at.x < -1.6 or at.x > 6.4 or at.z < -1.9 or at.z > 3.8 or at.distance_to(land.banks[side][0]) < 0.65:
				continue
			for i in 12:
				var way := Vector3(sin(i * TAU / 12.0), 0, cos(i * TAU / 12.0))
				var far := 0.7
				while far < 1.4 and room(at + way * far) < 0.02:
					far += 0.1
				var wet := at + way * (far + 0.62)
				if far > 1.35 or room(wet) < 0.5:
					continue
				var edge := at + way * (far - 0.45)
				if Catalog.TOYS.values().any(func(toy: Dictionary) -> bool: return Vector2(edge.x - toy.at.x, edge.z - toy.at.z).length() < toy.radius + 0.25):
					continue
				wet.y = water
				edge.y = land.height_at(edge)
				_shore.append(PackedVector3Array([at, wet, edge]))
				break


func _at(x: int, y: int) -> Vector3:
	return Vector3(_area.position.x + x * CELL, water, _area.position.y + y * CELL)


## Metres from here to the ice; 0 = not in the water.
func room(at: Vector3) -> float:
	var x := (at.x - _area.position.x) / CELL
	var y := (at.z - _area.position.y) / CELL
	if x < 0.0 or y < 0.0 or x > _size.x - 1.01 or y > _size.y - 1.01:
		return 0.0
	var i := int(y) * _size.x + int(x)
	return lerpf(lerpf(_room[i], _room[i + 1], x - int(x)), lerpf(_room[i + _size.x], _room[i + _size.x + 1], x - int(x)), y - int(y))


## Whether there is any place with so much room.
func has_room(need: float) -> bool:
	for room_ in _room:
		if room_ >= need:
			return true
	return false


## The direction away from the ice.
func away(at: Vector3) -> Vector3:
	var slope := Vector3(room(at + Vector3(0.3, 0, 0)) - room(at - Vector3(0.3, 0, 0)), 0, room(at + Vector3(0, 0, 0.3)) - room(at - Vector3(0, 0, 0.3)))
	return slope.normalized()


## The nearest place with so much room.
func near(at: Vector3, need: float) -> Vector3:
	var best := Vector3(3.6, water, 2.8)
	var closest := INF
	for y in _size.y:
		for x in _size.x:
			var there := _at(x, y)
			var far := Vector2(there.x - at.x, there.z - at.z).length_squared()
			if far < closest and _room[y * _size.x + x] >= need:
				closest = far
				best = there
	return best


## Any place with so much room in this part of the sea (x, z).
func spot(part: Rect2, need: float) -> Vector3:
	var at := Vector3.ZERO
	for i in 40:
		at = Vector3(randf_range(part.position.x, part.end.x), water, randf_range(part.position.y, part.end.y))
		if room(at) >= need:
			return at
	return near(at, need)


## A place on the snow, one in the water next to it, and the edge; close = as close to there as possible. Empty when there is none.
func shore(land: BayMap, side: int, close := Vector3.INF) -> PackedVector3Array:
	var best := PackedVector3Array()
	var closest := INF
	for i in mini(_shore.size(), 24):
		var pair: PackedVector3Array = _shore.pick_random()
		var far := pair[0].distance_to(close) if close != Vector3.INF else randf()
		if far < closest and land.is_free(pair[0]) and (side < 0 or land.land_at(pair[0]) == side):
			closest = far
			best = pair
	return best


## A way through the water with so much room on both sides.
func way(from: Vector3, to: Vector3, need: float) -> PackedVector3Array:
	if not _grids.has(need):
		var fresh := AStarGrid2D.new()
		fresh.region = Rect2i(Vector2i.ZERO, _size)
		fresh.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		fresh.update()
		for y in _size.y:
			for x in _size.x:
				fresh.set_point_solid(Vector2i(x, y), _room[y * _size.x + x] < need)
		_grids[need] = fresh
	var a := near(from, need)
	var b := near(to, need)
	var cells := _grids[need].get_id_path(_cell(a), _cell(b))
	var out := PackedVector3Array()
	var i := 0
	while i < cells.size() - 1:  # straight over the open water
		var j := cells.size() - 1
		while j > i + 1 and not _open(cells[i], cells[j], need):
			j -= 1
		out.append(_at(cells[j].x, cells[j].y))
		i = j
	return out


func _cell(at: Vector3) -> Vector2i:
	return Vector2i(roundi((at.x - _area.position.x) / CELL), roundi((at.z - _area.position.y) / CELL))


func _open(a: Vector2i, b: Vector2i, need: float) -> bool:
	var steps := int((b - a).length() * 2.0)
	for i in range(1, steps):
		if room(_at(a.x, a.y).lerp(_at(b.x, b.y), float(i) / steps)) < need * 0.98:
			return false
	return true
