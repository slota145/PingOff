class_name FloeLand
extends RefCounted
## The ground of "the last one on the floe", no pictures: heights, water, what one cannot walk through, breaking ice. The rules, the computer players
## and the picture all ask here. Metres; x to the right of the map, z towards the viewer, y up; the sea is at 0.

enum Ground {SNOW, ICE, SAND, WOOD, WARM}

const WIDE := 248
const LONG := 144
## The corner of the grid.
const FROM := Vector2(-124, -72)
const SEA := 0.0
## Middle and size of every place (names: FLOE_<ID> in the translations).
const PLACES: Dictionary[String, Array] = {
	"mountain": [Vector2(6, -13), 19.0], "town": [Vector2(-19, -37), 20.0], "forest": [Vector2(38, -29), 22.0], "candy": [Vector2(-50, -6), 20.0],
	"pirate": [Vector2(-36, 31), 20.0], "crystal": [Vector2(25, 26), 20.0], "harbor": [Vector2(57, 5), 17.0],
	"park": [Vector2(-97, -12), 22.0], "volcano": [Vector2(80, 42), 21.0], "space": [Vector2(90, -44), 21.0],
}
## Pieces of ice that break off: a grid of cells with wavy edges.
const CELL := 5.0
const CELLS := Vector2i(50, 30)
const SINK := 2.6
const SOLID_GRID := 4.0

## "" = the big island; castle, port, candy: the small arenas (FloeArena).
var map := ""
var data: FloeData
## What stands around: {at: Vector2, turn, half: Vector2 (a box) or r (round), low, top}. A ramp also has lean (how much the top rises for every metre
## along its own x; top is then the height of the middle) and perhaps thick (a plank: free under it). push: Vector2, metres a second for who stands on it.
var solids: Array[Dictionary] = []
## Doors that lift one up: {at: Vector2, base: height of the sill, to: Vector3}.
var lifts: Array[Dictionary] = []
var _near: Dictionary[Vector2i, PackedInt32Array] = {}
## 0 = firm, up to 1 = under water; and cells which tremble already (-1..0).
var sunk := PackedFloat32Array()


func _init(map_ := "") -> void:
	map = map_
	data = load("res://assets/floe/land%s.res" % ("_" + map if map else ""))
	sunk.resize(CELLS.x * CELLS.y)


# --- height ---

## The snow itself, without anything built on it.
func snow(at: Vector2) -> float:
	var p := at - FROM
	var x := clampi(int(p.x), 0, WIDE - 2)
	var y := clampi(int(p.y), 0, LONG - 2)
	var fx := clampf(p.x - x, 0.0, 1.0)
	var fy := clampf(p.y - y, 0.0, 1.0)
	var i := y * WIDE + x
	var high := lerpf(lerpf(data.heights[i], data.heights[i + 1], fx), lerpf(data.heights[i + WIDE], data.heights[i + WIDE + 1], fx), fy)
	var gone := sunk[cell_index(at)]
	return high if gone <= 0.0 else high - (maxf(high, 0.0) + SINK) * gone


## Where feet stand: the snow or the top of something the feet are not lower than.
func ground(at: Vector2, feet: float) -> float:
	var best := snow(at)
	var gone := sunk[cell_index(at)]
	for i in near(at):
		var solid := solids[i]
		if gone > 0.35:
			break
		var top := top_at(solid, at)
		if top > best and top <= feet + 0.55 and _within(solid, at, 0.0):
			best = top
	return best


## The height of its top there; beside it: at its nearest edge.
static func top_at(solid: Dictionary, at: Vector2) -> float:
	if not solid.has("lean"):
		return solid.top
	var half: Vector2 = solid.half
	return float(solid.top) + float(solid.lean) * clampf((at - (solid.at as Vector2)).rotated(-float(solid.turn)).x, -half.x, half.x)


static func low_at(solid: Dictionary, at: Vector2) -> float:
	return top_at(solid, at) - float(solid.thick) if solid.has("thick") else float(solid.low)


## The thing somebody stands on, or an empty one.
func under(at: Vector2, feet: float) -> Dictionary:
	for i in near(at):
		if absf(top_at(solids[i], at) - feet) < 0.12 and _within(solids[i], at, 0.0):
			return solids[i]
	return {}


func made_of(at: Vector2) -> Ground:
	var p := Vector2i(at - FROM)
	return data.grounds[clampi(p.y, 0, LONG - 1) * WIDE + clampi(p.x, 0, WIDE - 1)] as Ground


func place(at: Vector2) -> String:
	var p := Vector2i(at - FROM)
	return PLACES.keys()[data.zones[clampi(p.y, 0, LONG - 1) * WIDE + clampi(p.x, 0, WIDE - 1)]]


func slope(at: Vector2) -> Vector2:
	return Vector2(snow(at + Vector2(0.5, 0)) - snow(at - Vector2(0.5, 0)), snow(at + Vector2(0, 0.5)) - snow(at - Vector2(0, 0.5)))


# --- things in the way ---

func add_solid(solid: Dictionary) -> void:
	var i := solids.size()
	solids.append(solid)
	var far: float = solid.r if solid.has("r") else (solid.half as Vector2).length()
	var from := _tile((solid.at as Vector2) - Vector2.ONE * (far + 1.2))
	var to := _tile((solid.at as Vector2) + Vector2.ONE * (far + 1.2))
	for x in range(from.x, to.x + 1):
		for y in range(from.y, to.y + 1):
			var key := Vector2i(x, y)
			if not _near.has(key):
				_near[key] = PackedInt32Array()
			_near[key].append(i)


static func _tile(at: Vector2) -> Vector2i:
	return Vector2i((at / SOLID_GRID).floor())


func near(at: Vector2) -> PackedInt32Array:
	return _near.get(_tile(at), PackedInt32Array())


static func _within(solid: Dictionary, at: Vector2, more: float) -> bool:
	var q: Vector2 = at - solid.at
	if solid.has("r"):
		return q.length() < float(solid.r) + more
	q = q.rotated(-float(solid.turn))
	var half: Vector2 = solid.half
	return absf(q.x) < half.x + more and absf(q.y) < half.y + more


## Pushes a round body out of everything it cannot stand on.
func keep_out(at: Vector2, feet: float, radius: float) -> Vector2:
	for i in near(at):
		var solid := solids[i]
		if not _within(solid, at, radius) or top_at(solid, at) <= feet + 0.55 or low_at(solid, at) > feet + 1.1:
			continue
		var q: Vector2 = at - solid.at
		if solid.has("r"):
			at = (solid.at as Vector2) + (q.normalized() if q.length() > 0.01 else Vector2.RIGHT) * (float(solid.r) + radius)
			continue
		q = q.rotated(-float(solid.turn))
		var half: Vector2 = (solid.half as Vector2) + Vector2.ONE * radius
		if half.x - absf(q.x) < half.y - absf(q.y):
			q.x = half.x * (1.0 if q.x > 0.0 else -1.0)
		else:
			q.y = half.y * (1.0 if q.y > 0.0 else -1.0)
		at = (solid.at as Vector2) + q.rotated(float(solid.turn))
	return at


## Is this point inside snow or something solid?
## eaves: the roof of a house sticks out over its walls (for the camera).
func blocked(p: Vector3, eaves := false) -> bool:
	var at := Vector2(p.x, p.z)
	if p.y < snow(at):
		return true
	for i in near(at):
		var solid := solids[i]
		if _within(solid, at, 0.0) and p.y < top_at(solid, at) and p.y > low_at(solid, at):
			return true
		if eaves and solid.kind == "house" and p.y > float(solid.low) + 1.7 and p.y < float(solid.top) + 1.6 and _within(solid, at, 0.95):
			return true
	return false


## Nothing between two points (eyes, not feet).
func sees(a: Vector3, b: Vector3) -> bool:
	var steps := maxi(2, int(a.distance_to(b) / 0.9))
	for i in range(1, steps):
		if blocked(a.lerp(b, float(i) / steps)):
			return false
	return true


# --- the breaking ice ---

static func cell_of(at: Vector2) -> Vector2i:
	var p := at + Vector2(1.1 * sin(at.y * 0.9 + 0.3 * at.x) + 0.6 * sin(at.y * 2.1), 1.1 * sin(at.x * 0.8 - 0.35 * at.y) + 0.6 * sin(at.x * 1.9))
	p = (p - FROM) / CELL
	var row := floori(p.y)
	return Vector2i(clampi(floori(p.x + 0.5 * (row & 1)), 0, CELLS.x - 1), clampi(row, 0, CELLS.y - 1))


static func cell_index(at: Vector2) -> int:
	var c := cell_of(at)
	return c.y * CELLS.x + c.x


static func cell_middle(i: int) -> Vector2:
	var y := i / CELLS.x
	return FROM + Vector2(i % CELLS.x + 0.5 - 0.5 * (y & 1), y + 0.5) * CELL


## Water deep enough to swim.
func wet(at: Vector2) -> bool:
	return snow(at) < SEA - 0.45
