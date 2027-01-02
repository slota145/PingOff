class_name HeroCity
extends RefCounted
## Where everything stands in the city of the heroes, and what is solid: no nodes and no pictures here. Streets run every PITCH metres, blocks are SLAB wide;
## north (the mountains) is -z, the bay +z. Houses: tools/blender/city_houses.py, things: city_street.py.

const PITCH := 56.0
const SLAB := 22.0
const SIDE := 10
const KERB := 0.18
const SEA := -1.4
## The last row of pavement; behind it the bay.
const SHORE := 292.0
const EDGE := 292.0
const BRIDGE := Vector2(56.0, 290.0)
const LIGHTHOUSE := Vector2(-150.0, 415.0)
const PARK := 50.0
const POND := Vector3(27.0, -24.0, 13.5)
## North on top. Letters: BLOCKS.
const MAP: Array[String] = [
	"fbGfbfqfbf",
	"bfYfhMfbfc",
	"qMfLfRLfYf",
	"fbRWSTLMfb",
	"HfTFPPYRbf",
	"fYLBPPUWfq",
	"bfMRTFLfYf",
	"fXfYLfMfhb",
	"cfbfhbYfbf",
	"fhfqfcfrfq"]
const FLATS: Array[String] = ["h_flat_yellow", "h_flat_mint", "h_flat_coral", "h_flat_lilac", "h_flat_sky", "h_flat_rose", "h_brick"]
const TOWERS: Dictionary[String, String] = {"S": "h_star", "R": "h_round", "W": "h_twist", "T": "h_twin", "F": "h_fish"}
const TALL: Dictionary[String, String] = {"Y": "h_tall_yellow", "M": "h_tall_mint", "L": "h_tall_lilac"}
const PLACES: Dictionary[String, String] = {"G": "h_station", "H": "h_hospital", "B": "h_bank", "U": "h_museum", "X": "h_fire"}
const CELL := 14.0
## On the roofs of town houses, one after another.
const ROOFS: Array[String] = ["watertower", "fan", "garden", "", "dish", "trampoline", "garden", "watertower", "fan", ""]

## {id, at, turn (quarters), block}
var houses: Array[Dictionary] = []
## {id, at, turn (radians), size, block}
var props: Array[Dictionary] = []
var fans: Array[Vector3] = []
var trampolines: Array[Vector3] = []
## Flat boxes: x0, y0, z0, x1, y1, z1, and x, z, r, y0, y1 of round things.
var boxes := PackedFloat32Array()
var rounds := PackedFloat32Array()
## Snowmen may stand here.
var places: Array[Vector3] = []
var _cells: Dictionary[Vector2i, PackedInt32Array] = {}
var _next := 0


static func middle(i: int, j: int) -> Vector3:
	return Vector3((i - 4.5) * PITCH, KERB, (j - 4.5) * PITCH)


static func letter(i: int, j: int) -> String:
	return MAP[j][i] if i >= 0 and j >= 0 and i < SIDE and j < SIDE else ""


func _init() -> void:
	for j in SIDE:
		for i in SIDE:
			_block(i, j)
	_park()
	_bay()


func _block(i: int, j: int) -> void:
	var what := letter(i, j)
	var at := middle(i, j)
	var block := j * SIDE + i
	if what == "P":
		return
	if TOWERS.has(what):
		_house(TOWERS[what], at, 0 if (i + j) % 2 == 0 else 2, block)
		_corners(at, 18.6, block, i + j)
		if what == "T":
			for s: float in [-1.0, 1.0]:
				_prop("bench", at + Vector3(0, 0, 9.5 * s), PI / 2.0 * (1.0 - s) + PI, 1.0, block)
				_prop("garden", at + Vector3(0, 0, 15.5 * s), 0.0, 1.0, block)
	elif TALL.has(what):
		var east := (i + j) % 2 == 0
		_house(TALL[what], at + Vector3(-7.5 if east else 7.5, 0, 0), 0, block)
		_flat(at + Vector3(11.5 if east else -11.5, 0, 10.0), 0, block)
		_flat(at + Vector3(11.5 if east else -11.5, 0, -10.0), 2, block)
		_corners(at, 18.8, block, i, [0, 3] if east else [1, 2])
	elif PLACES.has(what):
		_house(PLACES[what], at + Vector3(0, 0, -2.0 if what != "G" else 0.0), 0, block)
		_corners(at, 19.6, block, i + j)
		places.append(at + Vector3(0, 0, 19.0))
	elif what == "q":
		_square(at, block, i)
	else:
		var inner := ""
		match what:
			"h": inner = "h_hotel"
			"c": inner = "h_cinema"
			"r": inner = "h_restaurant"
		for k in 4:
			var way := Vector3(-10.2 if k % 2 == 0 else 10.2, 0, 10.2 if k < 2 else -10.2)
			if inner and k < 2:
				if k == 0:
					_house(inner, at + Vector3(-9.5, 0, 9.6), 0, block)
				else:
					_flat(at + way + Vector3(0.6, 0, 0), 0, block)
			elif what == "r" and k == 2:
				_prop("kiosk", at + way, PI, 1.0, block)
				_prop("tree", at + way + Vector3(6, 0, 4), 0.0, 1.0, block)
				trampoline(at + way + Vector3(-5, 0, 3), block)
			else:
				_flat(at + way, 0 if k < 2 else 2, block)
		if what == "b":
			places.append(at + Vector3(0, 0, 0))
	# along the kerb
	for k in 4:
		var turn := PI / 2.0 * k
		var out := Vector3(sin(turn), 0, cos(turn))
		var along := Vector3(out.z, 0, -out.x)
		_prop("lamp", at + out * 21.2 + along * 7.5, turn, 1.0, block)
		if (i * 3 + j * 5 + k) % 3 == 0:
			_prop("bench", at + out * 20.9 - along * 9.0, turn, 1.0, block)
		elif (i + j + k) % 5 == 1:
			_prop("hydrant", at + out * 21.3 - along * 4.0, turn, 1.0, block)
		elif (i * 2 + j + k) % 7 == 2:
			_prop("fir", at + out * 20.6 - along * 1.0, turn, 0.62, block)
	if (i + 2 * j) % 3 == 0:
		_prop("light", at + Vector3(21.2, 0, 21.2), PI / 4.0, 1.0, block)
		_prop("light", at + Vector3(-21.2, 0, -21.2), PI / 4.0, 1.0, block)
	if (i + j) % 2 == 0:
		places.append(at + Vector3(20.0, 0, 14.0 if i % 2 == 0 else -14.0))


func _corners(at: Vector3, far: float, block: int, seed_: int, only: Array = [0, 1, 2, 3]) -> void:
	for k: int in only:
		var way := Vector3(-far if k % 2 == 0 else far, 0, far if k < 2 else -far)
		_prop("tree" if (seed_ + k) % 2 == 0 else "fir", at + way * 0.97, float(k) * 1.3, 0.85 + 0.1 * (k % 3), block)


func _flat(at: Vector3, turn: int, block: int) -> void:
	_next += 1
	var id := FLATS[(_next * 3 + block) % FLATS.size()]
	_house(id, at, turn, block)
	var roof := ground(at.x - 3.0, at.z, 100.0)
	var on := ROOFS[_next % ROOFS.size()]
	var place := Vector3(at.x - 2.6, roof, at.z + (1.5 if turn == 0 else -1.5))
	if on == "trampoline":
		trampoline(place, block)
	elif on:
		_prop(on, place, 0.4 * (_next % 5), 1.0, block)
	if on == "" or _next % 4 == 1:
		places.append(Vector3(at.x + 2.5, roof, at.z - 3.0))


func trampoline(at: Vector3, block: int) -> void:
	_prop("trampoline", at, 0.0, 1.0, block)
	trampolines.append(at)


func _square(at: Vector3, block: int, i: int) -> void:
	_prop("kiosk", at + Vector3(-8, 0, -6), 0.0, 1.0, block)
	trampoline(at + Vector3(6, 0, 2), block)
	for k in 9:
		var turn := TAU * k / 9.0 + 0.2
		_prop("tree" if k % 3 else "fir", at + Vector3(sin(turn) * 16.5, 0, cos(turn) * 16.5), turn, 0.9 + 0.12 * (k % 3), block)
	for k in 4:
		_prop("hedge", at + Vector3(-9 + 6 * k, 0, 11.0), 0.0, 1.0, block)
		_prop("garden", at + Vector3(-9 + 6 * k, 0, -13.0), 0.0, 1.0, block)
	places.append(at + Vector3(0, 0, 7))
	places.append(at + Vector3(10, 0, -5))


func _park() -> void:
	var block := 44
	_prop("fountain", Vector3(0, KERB, 0), 0.0, 1.0, block)
	_prop("kiosk", Vector3(-20, KERB, 24), 0.35, 1.0, block)
	_prop("kiosk", Vector3(-28, KERB, -20), 2.0, 1.0, block)
	trampoline(Vector3(20, KERB, 22), block)
	trampoline(Vector3(26, KERB, 28), block)
	trampoline(Vector3(-36, KERB, 2), block)
	for k in 46:
		var ring := 45.0 if k < 26 else 31.0
		var turn := TAU * k / 26.0 if k < 26 else TAU * (k - 26) / 20.0 + 0.1
		var at := Vector3(sin(turn), 0, cos(turn)) * ring
		if ring > 40.0:
			at = Vector3(clampf(at.x * 1.35, -46, 46), 0, clampf(at.z * 1.35, -46, 46))
		if absf(at.x) < 6.0 or absf(at.z) < 6.0 or Vector2(at.x - POND.x, at.z - POND.y).length() < POND.z + 3.0 or Vector2(at.x - 23, at.z - 25).length() < 8.0 \
				or Vector2(at.x + 20, at.z - 24).length() < 6.0 or Vector2(at.x + 28, at.z + 20).length() < 6.0:
			continue
		at.y = KERB
		_prop("fir" if k % 3 == 0 else "tree", at, k * 1.1, 0.9 + 0.13 * (k % 4), block + (1 if at.x > 0 else 0) + (10 if at.z > 0 else 0))
	for k in 8:
		var turn := TAU * (k + 0.5) / 8.0
		_prop("bench", Vector3(sin(turn) * 11.0, KERB, cos(turn) * 11.0), turn + PI, 1.0, block)
		_prop("garden", Vector3(sin(turn) * 16.0, KERB, cos(turn) * 16.0), turn, 1.0, block)
		_prop("lamp", Vector3(sin(turn) * 20.0, KERB, cos(turn) * 20.0), turn + PI, 1.0, block)
	for at: Vector3 in [Vector3(-12, KERB, 34), Vector3(12, KERB, -38), Vector3(-36, KERB, -34), Vector3(38, KERB, 10), Vector3(-38, KERB, 20)]:
		places.append(at)


func _bay() -> void:
	_prop("bridge", Vector3(BRIDGE.x, 0, BRIDGE.y), 0.0, 1.0, 105)
	_prop("lighthouse", Vector3(LIGHTHOUSE.x, SEA, LIGHTHOUSE.y), -0.6, 1.0, 102)
	for k in 7:
		var at := Vector3(-235.0 + 78.0 * k, SEA, 345.0 + 48.0 * sin(k * 2.3) + 40.0 * (k % 2))
		if k == 1:
			at = Vector3(-178.0, SEA, 344.0)
		if absf(at.x - BRIDGE.x) < 26.0:
			at.x += 42.0
		at.z = maxf(at.z, 314.0)
		var size := 1.0 + 0.3 * (k % 3)
		_prop("iceplate", at, k * 1.3, size, 100 + clampi(k, 0, 9))
		places.append(at + Vector3(2, 0.93 * size, 0))
	for k in 4:
		_prop("boat", Vector3(-205.0 + 130.0 * k, SEA, 312.0 + 62.0 * (k % 2)), 0.7 + k * 1.9, 1.0, 101 + 2 * k)
	# the other side of the bridge
	_prop("kiosk", Vector3(BRIDGE.x + 9, 9.0, 556), 0.0, 1.0, 106)
	for k in 6:
		_prop("fir", Vector3(BRIDGE.x - 24 + 9.5 * k, 9.0, 566 + 3 * (k % 2)), k, 1.4, 106)
	places.append(Vector3(BRIDGE.x - 9, 9.0, 556))
	for k in 20:  # along the water
		var x := -270.0 + 28.0 * k
		if absf(x - BRIDGE.x) > 9.0:
			_prop("lamp" if k % 2 == 0 else "bench", Vector3(x, KERB, 290.0), 0.0 if k % 2 == 0 else 0.0, 1.0, 90 + clampi(int((x + 280.0) / PITCH), 0, 9))
	for k in 30:  # firs at the foot of the mountains
		var a := -1.0 if k % 2 == 0 else 1.0
		var at := Vector3(a * (300.0 + 9.0 * (k % 3)), 0, 250.0 - 18.5 * k) if k % 5 else Vector3(-250.0 + 18.0 * k, 0, -302.0)
		at.y = land(at.x, at.z) - 0.1
		_prop("fir", at, k, 1.3 + 0.3 * (k % 4), (clampi(int((at.z + 280.0) / PITCH), 0, 9)) * SIDE + (0 if at.x < 0 else 9))


# --- solid things ---

func _house(id: String, at: Vector3, turn: int, block: int) -> void:
	houses.append({"id": id, "at": at, "turn": turn, "block": block})
	_solid(CityKit.numbers(id), at, turn * PI / 2.0, 1.0)


func _prop(id: String, at: Vector3, turn: float, size: float, block: int) -> void:
	props.append({"id": id, "at": at, "turn": turn, "size": size, "block": block})
	if id == "fan":
		fans.append(at)
	_solid(CityKit.numbers(id), at, turn, size)


func _solid(numbers: Dictionary, at: Vector3, turn: float, size: float) -> void:
	var c := cos(turn)
	var s := sin(turn)
	for b: Array in numbers.get("boxes", []):
		var low := Vector2.INF
		var high := -Vector2.INF
		for k in 4:
			var x: float = b[0] if k % 2 == 0 else b[3]
			var z: float = b[2] if k < 2 else b[5]
			var p := Vector2(x * c + z * s, -x * s + z * c) * size
			low = low.min(p)
			high = high.max(p)
		if absf(sin(turn * 2.0)) > 0.1:  # turned askew: a little smaller than the box round it
			var mid := (low + high) / 2.0
			low = mid + (low - mid) * 0.78
			high = mid + (high - mid) * 0.78
		_box(at.x + low.x, at.y + float(b[1]) * size, at.z + low.y, at.x + high.x, at.y + float(b[4]) * size, at.z + high.y)
	for r: Array in numbers.get("rounds", []):
		var p := Vector2(float(r[0]) * c + float(r[1]) * s, -float(r[0]) * s + float(r[1]) * c) * size
		_round(at.x + p.x, at.z + p.y, float(r[2]) * size, at.y + float(r[3]) * size, at.y + float(r[4]) * size)


func _box(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> void:
	_mark(Rect2(x0, z0, x1 - x0, z1 - z0), boxes.size() / 6 * 2)
	boxes.append_array([x0, y0, z0, x1, y1, z1])


func _round(x: float, z: float, r: float, y0: float, y1: float) -> void:
	_mark(Rect2(x - r, z - r, r * 2.0, r * 2.0), rounds.size() / 5 * 2 + 1)
	rounds.append_array([x, z, r, y0, y1])


## Something new that stands in the city from now on.
func stand(at: Vector3, r: float, tall: float) -> void:
	_round(at.x, at.z, r, at.y, at.y + tall)


func _mark(where: Rect2, number: int) -> void:
	for i in range(floori(where.position.x / CELL), floori(where.end.x / CELL) + 1):
		for j in range(floori(where.position.y / CELL), floori(where.end.y / CELL) + 1):
			var cell := Vector2i(i, j)
			if not _cells.has(cell):
				_cells[cell] = PackedInt32Array()
			_cells[cell].append(number)


func _near(x: float, z: float) -> PackedInt32Array:
	return _cells.get(Vector2i(floori(x / CELL), floori(z / CELL)), PackedInt32Array())


## The bare ground without houses; below SEA = water.
static func land(x: float, z: float) -> float:
	var ax := absf(x)
	if z <= SHORE and ax <= EDGE and z >= -EDGE:
		var i := floorf(x / PITCH + 5.0) + 0.5 - 5.0
		var j := floorf(z / PITCH + 5.0) + 0.5 - 5.0
		if ax < PARK and absf(z) < PARK:
			return KERB
		return KERB if absf(x - i * PITCH) <= SLAB and absf(z - j * PITCH) <= SLAB or ax > 286.0 or absf(z) > 286.0 else 0.0
	var rough := 1.0 + 0.35 * sin(x * 0.031 + 1.0) * cos(z * 0.027) + 0.22 * sin(x * 0.071 + z * 0.053)
	if z <= SHORE:
		var far := Vector2(maxf(0.0, ax - EDGE), maxf(0.0, -EDGE - z)).length()
		return (KERB + 95.0 * (1.0 - exp(-maxf(0.0, far - 6.0) / 130.0)) * rough) * clampf((SHORE - z) / 60.0, 0.02, 1.0)
	var out := Vector2(x / 440.0, (z - SHORE) / 250.0).length() - 1.0
	var high := -7.0 if out < 0.0 else 80.0 * (1.0 - exp(-out * 2.4)) * rough - 3.0
	var end := Vector2(x - BRIDGE.x, z - 556.0).length()
	return lerpf(9.0, high, smoothstep(24.0, 60.0, end)) if z > 530.0 or high > -3.5 else high


## The height of the street going up to the bridge, or -1.
static func ramp(x: float, z: float) -> float:
	return clampf((z - 238.0) / 52.0, 0.0, 1.0) * 9.15 if absf(x - BRIDGE.x) < 6.0 and z > 238.0 and z < 291.0 else -1.0


## The highest thing to stand on that is not over top. The water is at SEA: nobody stands on it, except with ice.
func ground(x: float, z: float, top: float) -> float:
	var out := land(x, z)
	var slope := ramp(x, z)
	if slope >= 0.0 and slope > out and slope <= top + 0.3:
		out = slope
	for n in _near(x, z):
		var k := n >> 1
		if n & 1:
			k *= 5
			var high := rounds[k + 4]
			if high > out and high <= top and Vector2(x - rounds[k], z - rounds[k + 1]).length_squared() <= rounds[k + 2] * rounds[k + 2]:
				out = high
		else:
			k *= 6
			var high := boxes[k + 4]
			if high > out and high <= top and x >= boxes[k] and x <= boxes[k + 3] and z >= boxes[k + 2] and z <= boxes[k + 5]:
				out = high
	return out


## Is there something solid at this point?
func inside(at: Vector3, room := 0.0) -> bool:
	if at.y < land(at.x, at.z) - 0.05:
		return true
	for n in _near(at.x, at.z):
		var k := n >> 1
		if n & 1:
			k *= 5
			if at.y > rounds[k + 3] - room and at.y < rounds[k + 4] + room and Vector2(at.x - rounds[k], at.z - rounds[k + 1]).length() < rounds[k + 2] + room:
				return true
		else:
			k *= 6
			if at.x > boxes[k] - room and at.x < boxes[k + 3] + room and at.z > boxes[k + 2] - room and at.z < boxes[k + 5] + room and at.y > boxes[k + 1] - room and at.y < boxes[k + 4] + room:
				return true
	return false


## Somebody r wide and tall high, with the feet at at, is pushed out of the walls. Returns [place, normal of the wall or zero]; edges up to step high are no wall.
func push(at: Vector3, r: float, tall: float, step: float) -> Array:
	var normal := Vector3.ZERO
	for round_ in 2:
		for n in _around(at, r):
			var k := n >> 1
			if n & 1:
				k *= 5
				var low := rounds[k + 3]
				var high := rounds[k + 4]
				if at.y + tall <= low or at.y + step >= high:
					continue
				var way := Vector2(at.x - rounds[k], at.z - rounds[k + 1])
				var far := way.length()
				var deep := rounds[k + 2] + r - far
				if deep <= 0.0:
					continue
				var under := at.y + tall - low
				if under < deep and under < 1.6:
					at.y -= under
					normal = Vector3.DOWN
				else:
					way = way / far if far > 0.01 else Vector2.RIGHT
					at += Vector3(way.x, 0, way.y) * deep
					normal = Vector3(way.x, 0, way.y)
			else:
				k *= 6
				var low := boxes[k + 1]
				var high := boxes[k + 4]
				if at.y + tall <= low or at.y + step >= high:
					continue
				var left := at.x + r - boxes[k]
				var right := boxes[k + 3] - (at.x - r)
				var back := at.z + r - boxes[k + 2]
				var front := boxes[k + 5] - (at.z - r)
				var deep := minf(minf(left, right), minf(back, front))
				if deep <= 0.0:
					continue
				var under := at.y + tall - low
				if under < deep and under < 1.6:
					at.y -= under
					normal = Vector3.DOWN
				elif deep == left:
					at.x -= left
					normal = Vector3.LEFT
				elif deep == right:
					at.x += right
					normal = Vector3.RIGHT
				elif deep == back:
					at.z -= back
					normal = Vector3.FORWARD
				else:
					at.z += front
					normal = Vector3.BACK
		if normal == Vector3.ZERO:
			break
	return [at, normal]


func _around(at: Vector3, r: float) -> PackedInt32Array:
	var i0 := floori((at.x - r) / CELL)
	var i1 := floori((at.x + r) / CELL)
	var j0 := floori((at.z - r) / CELL)
	var j1 := floori((at.z + r) / CELL)
	if i0 == i1 and j0 == j1:
		return _cells.get(Vector2i(i0, j0), PackedInt32Array())
	var out := PackedInt32Array()
	for i in range(i0, i1 + 1):
		for j in range(j0, j1 + 1):
			for n in _cells.get(Vector2i(i, j), PackedInt32Array()) as PackedInt32Array:
				if not n in out:
					out.append(n)
	return out


## Where a straight line first meets a house: [part of the way 0..1, normal], or [] if it is free.
func ray(from: Vector3, to: Vector3) -> Array:
	var way := to - from
	var flat := Vector2(way.x, way.z).length()
	var best := 2.0
	var normal := Vector3.ZERO
	var seen: Dictionary[int, bool] = {}
	var steps := maxi(1, ceili(flat / (CELL * 0.5)))
	for s in steps + 1:
		var p := from + way * (float(s) / steps)
		for n in _near(p.x, p.z):
			if seen.has(n):
				continue
			seen[n] = true
			var k := n >> 1
			if n & 1:
				k *= 5
				var c := Vector2(from.x - rounds[k], from.z - rounds[k + 1])
				var d := Vector2(way.x, way.z)
				var a := d.length_squared()
				if a < 0.0001:
					continue
				var b := c.dot(d)
				var q := b * b - a * (c.length_squared() - rounds[k + 2] * rounds[k + 2])
				if q < 0.0:
					continue
				var t := (-b - sqrt(q)) / a
				if t < 0.0 or t >= best:
					continue
				var y := from.y + way.y * t
				if y >= rounds[k + 3] and y <= rounds[k + 4]:
					best = t
					var out := (c + d * t).normalized()
					normal = Vector3(out.x, 0, out.y)
			else:
				k *= 6
				var near := -1.0
				var far := 2.0
				var side := -1
				for axis in 3:
					var low := boxes[k + axis]
					var high := boxes[k + 3 + axis]
					if absf(way[axis]) < 0.00001:
						if from[axis] < low or from[axis] > high:
							near = 3.0
						continue
					var t0 := (low - from[axis]) / way[axis]
					var t1 := (high - from[axis]) / way[axis]
					if t0 > t1:
						var t := t0
						t0 = t1
						t1 = t
					if t0 > near:
						near = t0
						side = axis
					far = minf(far, t1)
				if near >= 0.0 and near <= far and near < best:
					best = near
					normal = Vector3.ZERO
					normal[side] = -signf(way[side])
		if best <= float(s) / steps:
			break
	return [best, normal] if best <= 1.0 else []
