class_name BattleArena
extends RefCounted
## The snowball arena as the rules see it: where one can walk, what stops a snowball, bushes to hide in, slippery puddles.
## Read from the json written together with the model (tools/blender/arena.py). x = right, y = towards the camera.

const FILE := "res://assets/models/battle/arena_%d.json"
const MODEL := "res://assets/models/battle/arena_%d.glb"
const CELL := 0.5
## The big maps (tools/blender/land_*.py) have the numbers from FIRST_LAND on.
const LANDS: Array[String] = ["meadow", "factory", "sea", "castle", "pirates"]
const FIRST_LAND := 11
## Walls so near a cell are known to it.
const AROUND := 1.5

## A moving wall: a hay bale or a cart that goes round and round. Its Wall is among the others, behind the standing ones.
class Mover:
	var wall: Wall
	var path := PackedVector2Array()  # closed
	var long := 0.0
	var fast := 1.5
	var gone := 0.0
	var way := Vector2.RIGHT

	func step(delta: float) -> void:
		gone = fmod(gone + fast * delta, long)
		var far := gone
		for i in path.size():
			var next := path[(i + 1) % path.size()]
			var one := path[i].distance_to(next)
			if far <= one:
				wall.at = path[i].lerp(next, far / one)
				way = way.lerp((next - path[i]) / one, 1.0 - exp(-4.0 * delta)).normalized()
				return
			far -= one

## A belt that carries whoever stands on it; a pad that throws whoever steps on it high over everything to its goal.
class Belt:
	var at: Vector2
	var half: Vector2
	var along: Vector2
	var fast := 2.4

	func has(point: Vector2) -> bool:
		var to := point - at
		return absf(to.dot(along)) < half.x and absf(to.dot(along.orthogonal())) < half.y

class Pad:
	var at: Vector2
	var radius := 0.8
	var to: Vector2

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
## What moves on the big maps.
var movers: Array[Mover] = []
var belts: Array[Belt] = []
var pads: Array[Pad] = []
## x, y, radius: hearts come back faster here.
var springs := PackedVector3Array()
## Places all round the edge where the teams of a big map start.
var starts := PackedVector2Array()
## The patch each bush belongs to: high grass is many bushes, and who hides in one is hidden in all.
var patches := PackedInt32Array()
var _standing := 0
var _near: Dictionary[int, PackedInt32Array] = {}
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


## The big maps that are ready.
static func lands() -> Array[int]:
	var out: Array[int] = []
	for i in LANDS.size():
		if ResourceLoader.exists("res://assets/models/battle/land_%s.glb" % LANDS[i]) and FileAccess.file_exists("res://assets/models/battle/land_%s.json" % LANDS[i]):
			out.append(FIRST_LAND + i)
	return out


## The name of its files.
static func id_of(number: int) -> String:
	return "land_" + LANDS[number - FIRST_LAND] if number >= FIRST_LAND else "arena_%d" % number


## number = which arena.
func _init(number := 1) -> void:
	var file := "res://assets/models/battle/%s.json" % id_of(number)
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
		patches.append(int(one.get("patch", -bushes.size())))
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
	if data.has("hole"):
		hole = _point(data.hole.at)
		hole_radius = data.hole.round
	_standing = walls.size()
	for one: Dictionary in data.get("movers", []):
		var mover := Mover.new()
		for at: Array in one.path:
			mover.path.append(_point(at))
		for i in mover.path.size():
			mover.long += mover.path[i].distance_to(mover.path[(i + 1) % mover.path.size()])
		mover.fast = one.fast
		mover.gone = mover.long * float(one.get("from", 0.0))
		mover.wall = Wall.new()
		mover.wall.radius = one.round
		mover.wall.high = one.high
		walls.append(mover.wall)
		for i in 40:  # looks where it goes
			mover.step(0.1)
		movers.append(mover)
	for one: Dictionary in data.get("belts", []):
		var belt := Belt.new()
		belt.at = _point(one.at)
		belt.half = _point(one.size) / 2.0
		belt.along = Vector2.from_angle(-deg_to_rad(one.turn))
		belt.fast = one.get("fast", 2.4)
		belts.append(belt)
	for one: Dictionary in data.get("pads", []):
		var pad := Pad.new()
		pad.at = _point(one.at)
		pad.radius = one.round
		pad.to = _point(one.to)
		pads.append(pad)
	for one: Array in data.get("springs", []):
		springs.append(Vector3(one[0], one[1], one[2]))
	for team: String in ["blue", "orange"] if data.has("bases") else []:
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
	for i in _standing:
		var far := (walls[i].radius if walls[i].radius > 0.0 else walls[i].half.length()) + AROUND + CELL
		var from := Vector2i(((walls[i].at - Vector2(far, far)) / CELL).floor())
		var to := Vector2i(((walls[i].at + Vector2(far, far)) / CELL).ceil())
		for y in range(from.y, to.y + 1):
			for x in range(from.x, to.x + 1):
				var spot := _spot(Vector2(x, y) * CELL)
				if spot >= 0 and walls[i].push(Vector2(x, y) * CELL, AROUND + CELL) != Vector2(x, y) * CELL:
					if not _near.has(spot):
						_near[spot] = PackedInt32Array()
					_near[spot].append(i)
	for y in range(_grid.region.position.y, _grid.region.end.y):
		for x in range(_grid.region.position.x, _grid.region.end.x):
			var at := Vector2(x, y) * CELL
			_busy[_spot(at)] = int(not roomy(at, 0.95))
	for x in range(_grid.region.position.x, _grid.region.end.x):
		for y in range(_grid.region.position.y, _grid.region.end.y):
			var cell := Vector2i(x, y)
			var at := Vector2(cell) * CELL
			_grid.set_point_solid(cell, not roomy(at, 0.46))
			for pad in pads:  # nobody is thrown about by mistake
				if at.distance_to(pad.at) < pad.radius + 0.4:
					_grid.set_point_weight_scale(cell, 9.0)
	for i in 24 if not data.has("bases") else 0:
		var way_ := Vector2.from_angle(PI + i * TAU / 24.0)
		var best := Vector2.INF
		for deep: float in [0.88, 0.84, 0.92, 0.80, 0.76, 0.72]:
			if best == Vector2.INF and roomy(_middle + way_ * size * deep, 0.9) and _open(_middle + way_ * size * deep):
				best = _middle + way_ * size * deep
		if best != Vector2.INF:
			starts.append(best)
	if starts.is_empty() and spawns.is_empty():
		starts.append(Vector2(_cell(_middle)) * CELL)


## Everything that moves goes on.
func step(delta: float) -> void:
	for mover in movers:
		mover.step(delta)


## Something round stands here from now on: nobody looks for a way through it (its Wall is added by whoever puts it there).
func stand(at: Vector2, radius: float) -> void:
	var far := radius + 0.46
	for y in range(floori((at.y - far) / CELL), ceili((at.y + far) / CELL) + 1):
		for x in range(floori((at.x - far) / CELL), ceili((at.x + far) / CELL) + 1):
			if _grid.is_in_boundsv(Vector2i(x, y)) and (Vector2(x, y) * CELL).distance_to(at) < far:
				_grid.set_point_solid(Vector2i(x, y))


## No belt, pad or moving thing comes here.
func _open(at: Vector2) -> bool:
	for pad in pads:
		if at.distance_to(pad.at) < pad.radius + 1.0:
			return false
	for mover in movers:
		for i in mover.path.size():
			if Geometry2D.get_closest_point_to_segment(at, mover.path[i], mover.path[(i + 1) % mover.path.size()]).distance_to(at) < mover.wall.radius + 0.8:
				return false
	return true


## The walls that may touch something of this size here.
func _walls(at: Vector2, radius: float) -> PackedInt32Array:
	if radius <= AROUND:
		var spot := _spot(at)
		if spot >= 0:
			return _near.get(spot, PackedInt32Array())
	var all := PackedInt32Array()
	for i in _standing:
		all.append(i)
	return all


## Which bushes belong together: the same number.
func patch_of(bush: int) -> int:
	return patches[bush] if bush >= 0 else 0


## The pad under somebody, or null.
func pad_at(at: Vector2) -> Pad:
	for pad in pads:
		if pad.at.distance_squared_to(at) < pad.radius * pad.radius:
			return pad
	return null


## Where the belts carry somebody, metres in a second.
func drift(at: Vector2) -> Vector2:
	for belt in belts:
		if belt.has(at):
			return belt.along * belt.fast
	return Vector2.ZERO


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
	for i in range(_standing, walls.size()):
		at = walls[i].push(at, radius)
	if radius < 0.6 and _calm(at):
		return at
	for i in _walls(at, radius):
		at = walls[i].push(at, radius)
	for i in water.size():
		if _water_boxes[i].has_point(at):
			at = _ashore(water[i], at, radius * 0.4)
	var from_hole := at - hole
	var rim := hole_radius + radius * 0.6
	if hole_radius > 0.0 and from_hole.length_squared() < rim * rim:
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
	for i in range(_standing, walls.size()):
		if walls[i].high > height and walls[i].push(at, radius) != at:
			return i
	if _calm(at):
		return -1
	for i in _walls(at, radius):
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
		for k in _walls(at, radius):
			if walls[k].high > 0.6 and walls[k].push(at, radius) != at:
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
