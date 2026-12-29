class_name KartArena
extends RefCounted
## An arena of the balloon battle, only numbers (assets/models/kart/arenas.json, tools/blender/kart_arena.py): the ground, what stands in the way,
## places for karts, presents and coins, and the net of ways the computer drives on. Points are (x, z), a direction is an angle: sin = x, cos = z.

const FILE := "res://assets/models/kart/arenas.json"
const ROOM := 1.15

static var _all: Dictionary = {}

var id := ""
var data: Dictionary
var radius := 46.0
var starts: Array[Vector3] = []
var boxes: Array[Vector2] = []
var coins: Array[Vector2] = []
var nav := AStar2D.new()
var _ground := PackedFloat32Array()
var _size := 0
var _step := 0.5
var _edge := PackedFloat32Array()
## middle, half size, cos and sin of the turn, round corner, top; a disc is a box of no size.
var _solids: Array[Dictionary] = []


static func ids() -> Array:
	return _read().keys()


static func _read() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _all


func _init(which: String) -> void:
	id = which
	data = _read()[which]
	radius = data.radius
	_step = data.step
	_size = int(data.size)
	for one: float in data.ground:
		_ground.append(one / 100.0)
	for one: float in data.get("edge", []):
		_edge.append(one)
	for one: Array in data.starts:
		starts.append(Vector3(one[0], one[1], one[2]))
	for one: Array in data.boxes:
		boxes.append(Vector2(one[0], one[1]))
	for one: Array in data.coins:
		coins.append(Vector2(one[0], one[1]))
	for i in (data.nav as Array).size():
		nav.add_point(i, Vector2(data.nav[i][0], data.nav[i][1]))
	for one: Array in data.links:
		nav.connect_points(int(one[0]), int(one[1]))
	for one: Array in data.solids:
		if one[0] == "disc":
			_solids.append({"at": Vector2(one[1], one[2]), "half": Vector2.ZERO, "turn": 0.0, "round": float(one[3]), "top": float(one[4]), "far": float(one[3])})
		else:
			var soft := minf(float(one[7]), minf(float(one[3]), float(one[4])))
			_solids.append({"at": Vector2(one[1], one[2]), "half": Vector2(one[3], one[4]) - Vector2(soft, soft), "turn": float(one[5]), "round": soft, "top": float(one[6]), "far": Vector2(one[3], one[4]).length()})


static func way(angle: float) -> Vector2:
	return Vector2(sin(angle), cos(angle))


## The height a kart drives on.
func height(at: Vector2) -> float:
	var x := clampf(at.x / _step + (_size - 1) / 2.0, 0.0, _size - 1.001)
	var z := clampf(at.y / _step + (_size - 1) / 2.0, 0.0, _size - 1.001)
	var i := int(x)
	var k := int(z) * _size
	var a := x - i
	var b := z - int(z)
	return lerpf(lerpf(_ground[k + i], _ground[k + i + 1], a), lerpf(_ground[k + _size + i], _ground[k + _size + i + 1], a), b)


## How steep the ground goes up towards this direction.
func slope(at: Vector2, to: Vector2) -> float:
	return (height(at + to * 1.1) - height(at - to * 1.1)) / 2.2


func edge(at: Vector2) -> float:
	if _edge.is_empty():
		return radius
	var x := fposmod(atan2(at.x, at.y) / TAU, 1.0) * _edge.size()
	var i := int(x) % _edge.size()
	return lerpf(_edge[i], _edge[(i + 1) % _edge.size()], x - floorf(x))


## Out of everything a disc of this size at this height touches. Returns where it can be; same as at = nothing there.
func push_out(at: Vector2, room: float, high: float) -> Vector2:
	var out := at
	var most := edge(at) - room
	if out.length() > most:
		out = out.normalized() * most
	for one in _solids:
		var from: Vector2 = out - (one.at as Vector2)
		var reach: float = one.far + room
		if high > float(one.top) - 0.25 or from.length_squared() > reach * reach:
			continue
		var here := _into(from, one.turn)
		var half: Vector2 = one.half
		var near := here.clamp(-half, half)
		var away := here - near
		var need: float = one.round + room
		if away.length_squared() >= need * need:
			continue
		if away.length_squared() > 0.000001:
			here = near + away.normalized() * need
		elif half.x - absf(here.x) < half.y - absf(here.y):
			here.x = (half.x + need) * (1.0 if here.x >= 0.0 else -1.0)
		else:
			here.y = (half.y + need) * (1.0 if here.y >= 0.0 else -1.0)
		out = (one.at as Vector2) + _out_of(here, one.turn)
	return out


## The turn of a box as in the models: about the upright axis, like a node's rotation.y.
static func _into(p: Vector2, turn: float) -> Vector2:
	return Vector2(p.x * cos(turn) - p.y * sin(turn), p.x * sin(turn) + p.y * cos(turn))


static func _out_of(p: Vector2, turn: float) -> Vector2:
	return _into(p, -turn)


## Can one go straight there? high = how high the thing flies (snowballs pass over low things).
func clear(from: Vector2, to: Vector2, room: float, high := 0.0) -> bool:
	var far := from.distance_to(to)
	var count := ceili(far / 1.2)
	for i in range(1, count):
		var at := from.lerp(to, float(i) / count)
		if push_out(at, room, maxf(high, height(at))) != at:
			return false
	return true


## From here to there along the net of ways: the next points to drive to.
func path(from: Vector2, to: Vector2) -> PackedVector2Array:
	if clear(from, to, ROOM + 0.3):
		return PackedVector2Array([to])
	var out := nav.get_point_path(_first(from), nav.get_closest_point(to))
	out.append(to)
	return out


## The nearest point of the net that can be seen.
func _first(from: Vector2) -> int:
	var best := nav.get_closest_point(from)
	var near := INF
	for i in nav.get_point_count():
		var far := from.distance_squared_to(nav.get_point_position(i))
		if far < near and far < 500.0 and clear(from, nav.get_point_position(i), ROOM):
			near = far
			best = i
	return best
