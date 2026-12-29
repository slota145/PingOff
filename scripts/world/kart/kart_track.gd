class_name KartTrack
extends RefCounted
## A baked kart track as numbers: s = metres along the road (goes on growing lap after lap), u = metres to the right of its middle. No pictures.
## Beside it are side roads: the shortcut and the second roads that take as long as the main one (sides). cut in the questions below = 0 for the main road, 1, 2 ... for
## sides[cut - 1]. Their s are those of the main road beside them, so everybody can be compared with everybody; on them one metre of driving is not one metre of s (see pace).

const FILE := "res://assets/models/kart/track_%s.json"
## The presents of one row, metres to the side.
const ROW: Array[float] = [-5.2, -2.6, 0.0, 2.6, 5.2]
## Coins stand in lines of so many, this far apart.
const LINE := 5
const GAP := 2.4


## A road as a line of samples.
class Line:
	var at := PackedVector3Array()
	var way := PackedVector2Array()
	var half := PackedFloat32Array()
	var bend := PackedFloat32Array()


## A road that leaves the main one and comes back.
class Road:
	extends Line
	## What it leads through ("" = the shortcut), see KartShape.WAYS.
	var kind := ""
	## 1 = it leaves to the right, -1 = to the left.
	var side := 1
	var broad := 0.0
	## Metres: here it begins to touch the main road, here a wall comes between the two, here the wall ends, here it is gone.
	var from := 0.0
	var split := 0.0
	var join := 0.0
	var to := 0.0
	## So much quicker everybody is on it, so that it takes as long as the main road.
	var quick := 1.0
	var ramps: Array[float] = []
	var downs: Array[float] = []
	var s := PackedFloat32Array()
	## sample of the main road -> how far one can drive on the side of this road.
	var open: Dictionary[int, float] = {}


var id := ""
var count := 0
var metre := 1.0
## Length of the lap in metres.
var long := 0.0
var ramps: Array[float] = []
var ramp_long := 10.0
var ramp_high := 1.5
## {s, u, cut}: inside one lap.
var strips: Array[Dictionary] = []
## {s, u, id}
var cubes: Array[Dictionary] = []
## {s, u, id, cut}
var coins: Array[Dictionary] = []
## Strips that only shine in the last lap.
var late: Array[Dictionary] = []
## Here is no road at all, but a ramp before it: from, to (metres).
var jump := Vector2.ZERO

## The shortcut first, then the second roads.
var sides: Array[Road] = []
## Driven the other way round: every ramp of the model is then a slope downwards that ends its hill here (metres). KartRamp builds the slope up to it.
var back := false
var downs: Array[float] = []
## Fresh ones for every race.
var _movers: Array = []
var _main := Line.new()


func _init(which: String, other_way := false) -> void:
	id = which if FileAccess.file_exists(FILE % which) else "town"
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FILE % id))
	metre = data.metre
	for one: Array in data.samples:
		_main.at.append(Vector3(one[0], one[1], one[2]))
		_main.way.append(Vector2(one[3], one[4]))
		_main.half.append(one[5])
		_main.bend.append(one[6])
	count = _main.at.size()
	long = count * metre
	ramp_long = data.ramp[0]
	ramp_high = data.ramp[1]
	for one: float in data.ramps:
		ramps.append(one * metre)
	for one: Array in data.strips:
		strips.append({"s": one[0] * metre, "u": float(one[1]), "cut": 0})
	for one: float in data.cubes:
		for u in ROW:
			cubes.append({"s": one * metre, "u": u, "id": cubes.size(), "cut": 0})
	if data.has("jump"):
		jump = Vector2(data.jump[0], data.jump[1]) * metre
	if data.has("cut"):
		_read_side(data.cut, other_way)
	for one: Dictionary in data.get("ways", []):
		_read_side(one, other_way)
	_movers = data.get("movers", [])
	if other_way:
		_turn_round()
	_lay_coins()
	_lay_late()


## The same road from its end to its start. Metre 0 stays where the gate is; right becomes left.
func _turn_round() -> void:
	back = true
	for i in range(1, (count + 1) / 2):
		var k := count - i
		_swap(_main.at, i, k)
		_swap(_main.way, i, k)
		_swap(_main.half, i, k)
		_swap(_main.bend, i, k)
	for i in count:
		_main.way[i] = -_main.way[i]
		_main.bend[i] = -_main.bend[i]
	for ramp in ramps:
		downs.append(long - ramp)
	ramps.clear()
	for down in downs:
		ramps.append(long - jump.y if jump != Vector2.ZERO and absf(long - down - jump.x) < 1.0 else down)
	jump = Vector2(long - jump.y, long - jump.x) if jump != Vector2.ZERO else jump
	for one in sides:
		one.side = -one.side
		var was := [one.from, one.split, one.join, one.to]
		one.from = long - float(was[3])
		one.split = long - float(was[2])
		one.join = long - float(was[1])
		one.to = long - float(was[0])
		one.at.reverse()
		one.way.reverse()
		one.bend.reverse()
		one.s.reverse()
		for i in one.s.size():
			one.s[i] = long - one.s[i]
			one.way[i] = -one.way[i]
			one.bend[i] = -one.bend[i]
		for i in one.ramps.size():
			one.ramps[i] = long - one.ramps[i]
		one.downs = one.ramps.duplicate()
		var open: Dictionary[int, float] = {}
		for i in one.open:
			open[(count - i) % count] = one.open[i]
		one.open = open
	for one: Dictionary in strips + cubes + coins:
		one.s = long - float(one.s)
		one.u = -float(one.u)
		one.s = _off_the_hill(one.s, one.cut)
	var turned: Array = []
	for one: Array in _movers:
		turned.append([one[0], count - one[2], count - one[1]] if one.size() > 2 else [one[0], count - one[1]])
	_movers = turned


static func _swap(list: Variant, i: int, k: int) -> void:
	var one: Variant = list[i]
	list[i] = list[k]
	list[k] = one


## Nothing lies in the slopes: it moves behind the hill.
func _off_the_hill(s: float, cut: int) -> float:
	for i in ramps_of(cut).size():
		var up := ramps_of(cut)[i]
		var down := downs_of(cut)[i]
		var far := ramp_long * pace(down, cut)
		if s > up - far - 3.0 and s < down + far + 4.0:
			return down + far + 16.0
	return s


func ramps_of(cut: int) -> Array[float]:
	return sides[cut - 1].ramps if cut > 0 else ramps


func downs_of(cut: int) -> Array[float]:
	return sides[cut - 1].downs if cut > 0 else downs


## Has one just driven over the top of a hill?
func crest(before: float, s: float, cut := 0) -> bool:
	if not back:
		return false
	var on := fposmod(s, long)
	var was := on - (s - before)
	return downs_of(cut).any(func(down: float) -> bool: return was < down and on >= down)


func movers() -> Array[KartMover]:
	var out: Array[KartMover] = []
	for one: Array in _movers:
		out.append(KartMover.new(one, out.size(), metre))
	return out


func _read_side(data: Dictionary, other_way: bool) -> void:
	var one := Road.new()
	sides.append(one)
	var cut := sides.size()
	one.kind = data.get("kind", "")
	one.quick = data.quick[1 if other_way else 0] if data.has("quick") else 1.0
	one.side = int(data.side)
	one.broad = data.half
	one.from = data.from * metre
	one.to = data.to * metre
	one.split = data.split * metre
	one.join = data.join * metre
	for sample: Array in data.samples:
		one.at.append(Vector3(sample[0], sample[1], sample[2]))
		one.way.append(Vector2(sample[3], sample[4]))
		one.bend.append(sample[5])
		one.s.append(sample[6] * metre)
	for part: Array in data.open:
		one.open[int(part[0])] = part[1]
	for ramp: float in data.ramps:
		one.ramps.append(one.s[int(ramp)])
	for strip: Array in data.strips:
		strips.append({"s": one.s[int(strip[0])], "u": float(strip[1]), "cut": cut})
	for row: float in data.get("cubes", []):
		for u: float in [-2.8, 0.0, 2.8]:
			cubes.append({"s": one.s[int(row)], "u": u, "id": cubes.size(), "cut": cut})
	for line: float in data.coins:
		for k in LINE:
			var i := clampi(int(line + (k - 2) * GAP), 0, one.s.size() - 1)
			coins.append({"s": one.s[i], "u": 0.0, "id": coins.size(), "cut": cut})


## Lines of coins that lead through the lap: from side to side, on the inside of the bends, over the ramps; never on the presents.
func _lay_coins() -> void:
	var s := 22.0
	var turn := 0
	while s < long - 20.0:
		var middle := s + LINE * GAP * 0.5
		if cubes.all(func(one: Dictionary) -> bool: return one.cut > 0 or absf(float(one.s) - middle) > 11.0) and not (jump != Vector2.ZERO and middle > jump.x - 12.0 and middle < jump.y + 8.0):
			var bend := bend_at(middle)
			var u: float = signf(bend) * 4.2 if absf(bend) > 0.012 else [-3.4, 0.0, 3.4, 0.0][turn % 4]
			for ramp in ramps:
				if absf(ramp - middle) < 9.0:
					u = 0.0
			for k in LINE:
				coins.append({"s": s + k * GAP, "u": u, "id": coins.size(), "cut": 0})
			turn += 1
		s += 48.0


## In the middle between two rows of presents.
func _lay_late() -> void:
	var rows: Array[float] = []
	for cube in cubes:
		if cube.u == 0.0 and cube.cut == 0:
			rows.append(cube.s)
	for i in rows.size():
		var next := rows[i + 1] if i + 1 < rows.size() else rows[0] + long
		var s := fposmod((rows[i] + next) / 2.0 + 14.0, long)
		if ramp_at(s) > 0.0 or ramp_at(s + 4.0) > 0.0 or (jump != Vector2.ZERO and s > jump.x - 14.0 and s < jump.y + 6.0) or strips.any(func(one: Dictionary) -> bool: return one.cut == 0 and absf(float(one.s) - s) < 10.0):
			continue
		for u: float in [-3.0, 3.0]:
			late.append({"s": s, "u": u, "cut": 0})
	for i in range(1, sides.size()):  # and one on every second road
		var one := sides[i]
		var s := lerpf(one.split, one.join, 0.8 if back else 0.2)
		while ramps_of(i + 1).any(func(ramp: float) -> bool: return absf(ramp - s) < ramp_long + 4.0) and s < one.join - 4.0:
			s += 2.0
		late.append({"s": s, "u": 0.0, "cut": i + 1})


## The two samples around and the part between them.
func _spot(s: float, cut: int) -> Array:
	if cut == 0:
		var t := fposmod(s, long) / metre
		var i := int(t) % count
		return [i, (i + 1) % count, t - floorf(t)]
	var on := fposmod(s, long)
	var its := sides[cut - 1].s
	var k := clampi(its.bsearch(on) - 1, 0, its.size() - 2)
	return [k, k + 1, clampf((on - its[k]) / maxf(its[k + 1] - its[k], 0.001), 0.0, 1.0)]


## How many metres of a side road (as it was built, so also when one drives the other way round) lie before this place.
func metre_on(s: float, cut: int) -> float:
	var k := _spot(s, cut)
	var m: float = k[0] + k[2]
	return sides[cut - 1].s.size() - 1 - m if back else m


func half_at(s: float, cut := 0) -> float:
	if cut > 0:
		return sides[cut - 1].broad
	var k := _spot(s, 0)
	return lerpf(_main.half[k[0]], _main.half[k[1]], k[2])


## How far one can drive to this side (1 = right): more than half of the road where the shortcut begins and ends.
func room_at(s: float, to: float, cut := 0) -> float:
	var half := half_at(s, cut)
	if cut > 0:
		return half
	var k := _spot(s, 0)
	for one in sides:
		if to * one.side > 0.0 and (one.open.has(k[0]) or one.open.has(k[1])):
			return lerpf(one.open.get(k[0], half), one.open.get(k[1], half), k[2])
	return half


## 1 / radius, plus = to the right.
func bend_at(s: float, cut := 0) -> float:
	var road: Line = sides[cut - 1] if cut > 0 else _main
	var k := _spot(s, cut)
	return lerpf(road.bend[k[0]], road.bend[k[1]], k[2])


## The way of the road, seen from above.
func way_at(s: float, cut := 0) -> Vector2:
	var road: Line = sides[cut - 1] if cut > 0 else _main
	var k := _spot(s, cut)
	return road.way[k[0]].lerp(road.way[k[1]], k[2]).normalized()


## So many metres of s for one metre of driving.
func pace(s: float, cut := 0) -> float:
	if cut == 0:
		return 1.0
	var k := _spot(s, cut)
	return maxf(sides[cut - 1].s[k[1]] - sides[cut - 1].s[k[0]], 0.2)


## Where one is after so many metres: in small steps, because the numbers of the shortcut run quicker and slower.
func go(s: float, metres: float, cut := 0) -> float:
	if cut == 0:
		return s + metres
	for i in 8:
		s += metres / 8.0 * pace(s, cut)
	return s


## How high the ramp is here, 0 = no ramp.
func ramp_at(s: float, cut := 0) -> float:
	var on := fposmod(s, long)
	for ramp in ramps_of(cut):
		var from := ramp_long * pace(ramp - 1.0, cut)
		var t := (on - ramp + from) / from
		if t > 0.0 and t <= 1.0:
			return ramp_high * pow(t, 1.6)
	if back:
		for down in downs_of(cut):
			var to := ramp_long * pace(down + 1.0, cut)
			var t := 1.0 - (on - down) / to
			if t > 0.0 and t <= 1.0:
				return ramp_high * pow(t, 1.6)
	return 0.0


## Over the canyon.
func no_road(s: float) -> bool:
	var on := fposmod(s, long)
	return jump != Vector2.ZERO and on > jump.x and on < jump.y


## The road itself, without ramps.
func at(s: float, u: float, cut := 0) -> Vector3:
	var road: Line = sides[cut - 1] if cut > 0 else _main
	var k := _spot(s, cut)
	var way := road.way[k[0]].lerp(road.way[k[1]], k[2]).normalized()
	return road.at[k[0]].lerp(road.at[k[1]], k[2]) + Vector3(-way.y, 0, way.x) * u


## Up or down: metres of height for every metre of the road (without ramps).
func slope_at(s: float, cut := 0) -> float:
	var by := 2.0 * pace(s, cut)
	return (at(s + by, 0.0, cut).y - at(s - by, 0.0, cut).y) / 4.0


## From one place to the other the short way round, plus = in front.
func ahead(from: float, to: float) -> float:
	return wrapf(to - from, -long / 2.0, long / 2.0)


## The side road that begins next (within so many metres) or whose mouth is here: 0 = none.
func next_side(s: float, near: float) -> int:
	var on := fposmod(s, long)
	for i in sides.size():
		if on > sides[i].from - near and on < sides[i].split:
			return i + 1
	return 0


## How much quicker it goes where a second road leaves the main one or comes back to it.
func quick_at(s: float, u: float) -> float:
	var on := fposmod(s, long)
	for one in sides:
		if one.quick > 1.0 and on > one.from and on < one.to and u * one.side > half_at(s) - 1.0:
			return one.quick
	return 1.0


## Where a side road lies on the main road (metres to the right), as long as the two touch.
func door(s: float, cut: int) -> float:
	return other_road(fposmod(s, long), 0.0, cut, 0).y


## The same place, told for another road: s and u there.
func other_road(s: float, u: float, from: int, to: int) -> Vector2:
	var here := at(s, u, from)
	var on := s
	for i in 12:
		var there := at(on, 0.0, to)
		var way := way_at(on, to)
		on += ((here.x - there.x) * way.x + (here.z - there.z) * way.y) * pace(on, to)
	var last := at(on, 0.0, to)
	var way := way_at(on, to)
	return Vector2(on, (here.x - last.x) * -way.y + (here.z - last.z) * way.x)


## So much has the nose to turn when it changes from one road to the other.
func turn_between(s: float, from: int, there: float, to: int) -> float:
	return way_at(there, to).angle_to(way_at(s, from))
