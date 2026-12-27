class_name FloeNav
extends RefCounted
## Ways for the computer in the small arenas, where one can walk on several floors: under a gate, on the wall above it, down a slide. Calculated once
## (tools/floe/bake.gd) by trying out every step, kept in FloeData.

const STEP := 1.5
const DROP := 3.4

var spots: PackedVector3Array
var _stars := AStar3D.new()
var _cells: Dictionary[Vector2i, PackedInt32Array] = {}


func _init(data: FloeData) -> void:
	spots = data.spots
	for i in spots.size():
		_stars.add_point(i, spots[i])
		var cell := cell_of(Vector2(spots[i].x, spots[i].z))
		if not _cells.has(cell):
			_cells[cell] = PackedInt32Array()
		_cells[cell].append(i)
	for k in range(0, data.links.size(), 2):
		_stars.connect_points(data.links[k], data.links[k + 1], false)


static func cell_of(at: Vector2) -> Vector2i:
	return Vector2i((at / STEP).round())


func walkable(at: Vector2) -> bool:
	return _cells.has(cell_of(at))


## The nearest place to walk on, the same floor if possible; -1 = none near.
func nearest(at: Vector3) -> int:
	var middle := cell_of(Vector2(at.x, at.z))
	var best := -1
	var near := INF
	for far in 7:
		for x in range(-far, far + 1):
			for y in range(-far, far + 1):
				if maxi(absi(x), absi(y)) != far:
					continue
				for i in _cells.get(middle + Vector2i(x, y), PackedInt32Array()):
					var off := spots[i] - at
					var value := Vector2(off.x, off.z).length() + absf(off.y) * 2.5
					if value < near:
						near = value
						best = i
		if best >= 0 and near < (far + 1) * STEP:
			break
	return best


func path(from: Vector3, to: Vector3) -> PackedVector2Array:
	var out_ := PackedVector2Array()
	var a := nearest(from)
	var b := nearest(to)
	if a >= 0 and b >= 0:
		for i in _stars.get_id_path(a, b, true):
			out_.append(Vector2(spots[i].x, spots[i].z))
	return out_.slice(1) if out_.size() > 1 else out_


# --- once, for the file ---

static func bake(land: FloeLand, data: FloeData) -> void:
	data.spots.clear()
	data.links.clear()
	var cells: Dictionary[Vector2i, PackedInt32Array] = {}
	var wide := Vector2i(FloeArena.EDGE / STEP)
	for x in range(-wide.x, wide.x + 1):
		for y in range(-wide.y, wide.y + 1):
			var at := Vector2(x, y) * STEP
			var floors: Array[float] = []
			if land.snow(at) > -0.2 and land.slope(at).length() < 1.3:
				floors.append(land.snow(at))
			for i in land.near(at):
				var solid := land.solids[i]
				if FloeLand._within(solid, at, -0.25) and FloeLand.top_at(solid, at) > maxf(land.snow(at), 0.0) + 0.02:
					floors.append(FloeLand.top_at(solid, at))
			for high in floors:
				if land.keep_out(at, high, 0.35).distance_to(at) > 0.01 or absf(land.ground(at, high) - high) > 0.1:
					continue
				if data.spots.size() > 0 and not cells.get(Vector2i(x, y), PackedInt32Array()).is_empty() and absf(data.spots[-1].y - high) < 0.3:
					continue
				if not cells.has(Vector2i(x, y)):
					cells[Vector2i(x, y)] = PackedInt32Array()
				cells[Vector2i(x, y)].append(data.spots.size())
				data.spots.append(Vector3(at.x, high, at.y))
	for cell in cells:
		for step: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
			for a in cells[cell]:
				for b in cells.get(cell + step, PackedInt32Array()):
					if _goes(land, data.spots[a], data.spots[b]):
						data.links.append_array([a, b])


## Does one get from here to there by simply walking straight on (or dropping down)?
static func _goes(land: FloeLand, from: Vector3, to: Vector3) -> bool:
	if from.y - to.y > DROP or to.y - from.y > 2.0:
		return false
	var feet := from.y
	var a := Vector2(from.x, from.z)
	var b := Vector2(to.x, to.z)
	var parts := 12
	for i in range(1, parts + 1):
		var at := a.lerp(b, float(i) / parts)
		var high := land.ground(at, feet)
		if land.keep_out(at, feet, 0.38).distance_to(at) > 0.02 or high - feet > 0.24 or high < -0.3:
			return false
		var under := land.under(at, high)
		if under.has("push") and under.kind == "slide" and (b - a).dot(under.push) < 0.0:
			return false
		feet = high
	return absf(feet - to.y) < 0.3
