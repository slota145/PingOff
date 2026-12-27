class_name SeaDeck
extends RefCounted
## Where one can stand and walk on a ship: a net of heights (ships.json, "walk"). Everything in metres of the ship itself.

const NO := -90.0

var step := 0.25
var from := Vector2.ZERO
var size := Vector2i.ZERO
var heights := PackedFloat32Array()
var _ways: AStarGrid2D


func _init(walk: Dictionary) -> void:
	step = float(walk.get("step", 0.25))
	from = Vector2(float(walk.get("x0", -1.5)), float(walk.get("z0", -3.0)))
	size = Vector2i(int(walk.get("w", 12)), int(walk.get("h", 24)))
	for one: float in walk.get("y", []):
		heights.append(one)
	while heights.size() < size.x * size.y:  # nothing known: a flat raft
		heights.append(0.8)


## Something new stands here.
func block(at: Vector2, wide: float) -> void:
	for y in size.y:
		for x in size.x:
			if place(Vector2i(x, y)).distance_to(at) < wide:
				heights[y * size.x + x] = -99.0
	_ways = null


func cell(at: Vector2) -> Vector2i:
	return Vector2i(((at - from) / step).round())


func place(one: Vector2i) -> Vector2:
	return from + Vector2(one) * step


func height_of(one: Vector2i) -> float:
	if one.x < 0 or one.y < 0 or one.x >= size.x or one.y >= size.y:
		return -99.0
	return heights[one.y * size.x + one.x]


## The floor here (smooth between the points of the net) or -99.
func height(at: Vector2) -> float:
	var here := height_of(cell(at))
	if here < NO:
		return -99.0
	var part := (at - from) / step
	var low := Vector2i(part.floor())
	var t := part - Vector2(low)
	var sum := 0.0
	var weight := 0.0
	for i in 4:
		var one := low + Vector2i(i % 2, i >> 1)
		var h := height_of(one)
		if h > NO and absf(h - here) < 0.6:
			var w := (t.x if i % 2 else 1.0 - t.x) * (t.y if i >> 1 else 1.0 - t.y)
			sum += h * w
			weight += w
	return sum / weight if weight > 0.001 else here


## One step of somebody who walks: slides along rails.
func walk(at: Vector2, by: Vector2) -> Vector2:
	var here := height(at)
	for way: Vector2 in [by, Vector2(by.x, 0), Vector2(0, by.y), by.rotated(0.7) * 0.7, by.rotated(-0.7) * 0.7]:
		if way.length_squared() < 0.0000001:
			continue
		var h := height(at + way)
		if h > NO and absf(h - here) < 0.55:
			return at + way
	return at


## The same, but something small in the way (the wheel, a mast, the corner of the stairs) is walked round.
func stroll(at: Vector2, by: Vector2) -> Vector2:
	var next := walk(at, by)
	if (next - at).dot(by) > by.length_squared() * 0.45:
		return next
	for far: float in [1.0, 1.5, 2.0, 2.5, 3.0, 3.5]:
		var goal := at + by.normalized() * far
		if height(goal) < NO:
			continue
		var path := way(at, goal)
		if path.size() > 1 and path.size() * step < far * 2.6:
			var to := path[1] - at
			return at + to.limit_length(by.length())
	return next


## The nearest place where one can stand.
func nearest(at: Vector2) -> Vector2:
	var middle := cell(at)
	if height_of(middle) > NO:
		return at
	var best := Vector2.INF
	var least := INF
	for y in size.y:
		for x in size.x:
			if heights[y * size.x + x] > NO:
				var there := place(Vector2i(x, y))
				var far := there.distance_squared_to(at)
				if far < least:
					least = far
					best = there
	return best if best != Vector2.INF else at


## The way from one place to another, in metres.
func way(at: Vector2, to: Vector2) -> PackedVector2Array:
	if _ways == null:
		_ways = AStarGrid2D.new()
		_ways.region = Rect2i(Vector2i.ZERO, size)
		_ways.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		_ways.update()
		for y in size.y:
			for x in size.x:
				_ways.set_point_solid(Vector2i(x, y), heights[y * size.x + x] < NO)
	var out := PackedVector2Array()
	for one in _ways.get_id_path(cell(nearest(at)).clamp(Vector2i.ZERO, size - Vector2i.ONE), cell(nearest(to)).clamp(Vector2i.ZERO, size - Vector2i.ONE), true):
		out.append(place(one))
	return out
