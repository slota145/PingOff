class_name KartTrack
extends RefCounted
## A baked kart track as numbers: s = metres along the road (goes on growing lap after lap), u = metres to the right of its middle. No pictures.
## The shortcut is a second road (cut = true in the questions below): its s are those of the main road beside it, so everybody can be compared with everybody;
## on it one metre of driving is more than one metre of s (see pace).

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

# --- the shortcut ---
var has_cut := false
## 1 = it leaves to the right, -1 = to the left.
var side := 1
var cut_half := 0.0
## Metres: here it begins to touch the main road, here a wall comes between the two, here the wall ends, here it is gone.
var cut_from := 0.0
var split := 0.0
var join := 0.0
var cut_to := 0.0
var cut_ramps: Array[float] = []
## Driven the other way round: every ramp of the model is then a slope downwards that ends its hill here (metres). KartRamp builds the slope up to it.
var back := false
var downs: Array[float] = []
var cut_downs: Array[float] = []
## Fresh ones for every race.
var _movers: Array = []
var _main := Line.new()
var _cut := Line.new()
var _cut_s := PackedFloat32Array()
## sample of the main road -> how far one can drive on the side of the shortcut.
var _open: Dictionary[int, float] = {}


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
		strips.append({"s": one[0] * metre, "u": float(one[1]), "cut": false})
	for one: float in data.cubes:
		for u in ROW:
			cubes.append({"s": one * metre, "u": u, "id": cubes.size()})
	if data.has("jump"):
		jump = Vector2(data.jump[0], data.jump[1]) * metre
	if data.has("cut"):
		_read_cut(data.cut)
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
	if has_cut:
		side = -side
		var was := [cut_from, split, join, cut_to]
		cut_from = long - float(was[3])
		split = long - float(was[2])
		join = long - float(was[1])
		cut_to = long - float(was[0])
		_cut.at.reverse()
		_cut.way.reverse()
		_cut.half.reverse()
		_cut.bend.reverse()
		_cut_s.reverse()
		for i in _cut_s.size():
			_cut_s[i] = long - _cut_s[i]
			_cut.way[i] = -_cut.way[i]
			_cut.bend[i] = -_cut.bend[i]
		for i in cut_ramps.size():
			cut_ramps[i] = long - cut_ramps[i]
		cut_downs = cut_ramps.duplicate()
		var open: Dictionary[int, float] = {}
		for i in _open:
			open[(count - i) % count] = _open[i]
		_open = open
	for one: Dictionary in strips + cubes + coins:
		one.s = long - float(one.s)
		one.u = -float(one.u)
		one.s = _off_the_hill(one.s, one.get("cut", false))
	var turned: Array = []
	for one: Array in _movers:
		turned.append([one[0], count - one[2], count - one[1]] if one.size() > 2 else [one[0], count - one[1]])
	_movers = turned


static func _swap(list: Variant, i: int, k: int) -> void:
	var one: Variant = list[i]
	list[i] = list[k]
	list[k] = one


## Nothing lies in the slopes: it moves behind the hill.
func _off_the_hill(s: float, cut: bool) -> float:
	for i in (cut_ramps if cut else ramps).size():
		var up: float = (cut_ramps if cut else ramps)[i]
		var down: float = (cut_downs if cut else downs)[i]
		var far := ramp_long * pace(down, cut)
		if s > up - far - 3.0 and s < down + far + 4.0:
			return down + far + 16.0
	return s


## Has one just driven over the top of a hill?
func crest(before: float, s: float, cut := false) -> bool:
	if not back:
		return false
	var on := fposmod(s, long)
	var was := on - (s - before)
	return (cut_downs if cut else downs).any(func(down: float) -> bool: return was < down and on >= down)


func movers() -> Array[KartMover]:
	var out: Array[KartMover] = []
	for one: Array in _movers:
		out.append(KartMover.new(one, out.size(), metre))
	return out


func _read_cut(data: Dictionary) -> void:
	has_cut = true
	side = int(data.side)
	cut_half = data.half
	cut_from = data.from * metre
	cut_to = data.to * metre
	split = data.split * metre
	join = data.join * metre
	for one: Array in data.samples:
		_cut.at.append(Vector3(one[0], one[1], one[2]))
		_cut.way.append(Vector2(one[3], one[4]))
		_cut.half.append(cut_half)
		_cut.bend.append(one[5])
		_cut_s.append(one[6] * metre)
	for one: Array in data.open:
		_open[int(one[0])] = one[1]
	for one: float in data.ramps:
		cut_ramps.append(_cut_s[int(one)])
	for one: Array in data.strips:
		strips.append({"s": _cut_s[int(one[0])], "u": float(one[1]), "cut": true})
	for one: float in data.coins:
		for k in LINE:
			var i := clampi(int(one + (k - 2) * GAP), 0, _cut_s.size() - 1)
			coins.append({"s": _cut_s[i], "u": 0.0, "id": coins.size(), "cut": true})


## Lines of coins that lead through the lap: from side to side, on the inside of the bends, over the ramps; never on the presents.
func _lay_coins() -> void:
	var s := 22.0
	var turn := 0
	while s < long - 20.0:
		var middle := s + LINE * GAP * 0.5
		if cubes.all(func(one: Dictionary) -> bool: return absf(float(one.s) - middle) > 11.0) and not (jump != Vector2.ZERO and middle > jump.x - 12.0 and middle < jump.y + 8.0):
			var bend := bend_at(middle)
			var u: float = signf(bend) * 4.2 if absf(bend) > 0.012 else [-3.4, 0.0, 3.4, 0.0][turn % 4]
			for ramp in ramps:
				if absf(ramp - middle) < 9.0:
					u = 0.0
			for k in LINE:
				coins.append({"s": s + k * GAP, "u": u, "id": coins.size(), "cut": false})
			turn += 1
		s += 48.0


## In the middle between two rows of presents.
func _lay_late() -> void:
	var rows: Array[float] = []
	for cube in cubes:
		if cube.u == 0.0:
			rows.append(cube.s)
	for i in rows.size():
		var next := rows[i + 1] if i + 1 < rows.size() else rows[0] + long
		var s := fposmod((rows[i] + next) / 2.0 + 14.0, long)
		if ramp_at(s) > 0.0 or ramp_at(s + 4.0) > 0.0 or (jump != Vector2.ZERO and s > jump.x - 14.0 and s < jump.y + 6.0) or strips.any(func(one: Dictionary) -> bool: return not one.cut and absf(float(one.s) - s) < 10.0):
			continue
		for u: float in [-3.0, 3.0]:
			late.append({"s": s, "u": u, "cut": false})


## The two samples around and the part between them.
func _spot(s: float, cut: bool) -> Array:
	if not cut:
		var t := fposmod(s, long) / metre
		var i := int(t) % count
		return [i, (i + 1) % count, t - floorf(t)]
	var on := fposmod(s, long)
	var k := clampi(_cut_s.bsearch(on) - 1, 0, _cut_s.size() - 2)
	return [k, k + 1, clampf((on - _cut_s[k]) / maxf(_cut_s[k + 1] - _cut_s[k], 0.001), 0.0, 1.0)]


func half_at(s: float, cut := false) -> float:
	if cut:
		return cut_half
	var k := _spot(s, false)
	return lerpf(_main.half[k[0]], _main.half[k[1]], k[2])


## How far one can drive to this side (1 = right): more than half of the road where the shortcut begins and ends.
func room_at(s: float, to: float, cut := false) -> float:
	var half := half_at(s, cut)
	if cut or not has_cut or to * side < 0.0:
		return half
	var k := _spot(s, false)
	if not _open.has(k[0]) and not _open.has(k[1]):
		return half
	return lerpf(_open.get(k[0], half), _open.get(k[1], half), k[2])


## 1 / radius, plus = to the right.
func bend_at(s: float, cut := false) -> float:
	var road := _cut if cut else _main
	var k := _spot(s, cut)
	return lerpf(road.bend[k[0]], road.bend[k[1]], k[2])


## The way of the road, seen from above.
func way_at(s: float, cut := false) -> Vector2:
	var road := _cut if cut else _main
	var k := _spot(s, cut)
	return road.way[k[0]].lerp(road.way[k[1]], k[2]).normalized()


## So many metres of s for one metre of driving.
func pace(s: float, cut := false) -> float:
	if not cut:
		return 1.0
	var k := _spot(s, true)
	return maxf(_cut_s[k[1]] - _cut_s[k[0]], 0.2)


## Where one is after so many metres: in small steps, because the numbers of the shortcut run quicker and slower.
func go(s: float, metres: float, cut := false) -> float:
	if not cut:
		return s + metres
	for i in 8:
		s += metres / 8.0 * pace(s, true)
	return s


## How high the ramp is here, 0 = no ramp.
func ramp_at(s: float, cut := false) -> float:
	var on := fposmod(s, long)
	for ramp: float in (cut_ramps if cut else ramps):
		var from := ramp_long * pace(ramp - 1.0, cut)
		var t := (on - ramp + from) / from
		if t > 0.0 and t <= 1.0:
			return ramp_high * pow(t, 1.6)
	if back:
		for down: float in (cut_downs if cut else downs):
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
func at(s: float, u: float, cut := false) -> Vector3:
	var road := _cut if cut else _main
	var k := _spot(s, cut)
	var way := road.way[k[0]].lerp(road.way[k[1]], k[2]).normalized()
	return road.at[k[0]].lerp(road.at[k[1]], k[2]) + Vector3(-way.y, 0, way.x) * u


## Up or down: metres of height for every metre of the road (without ramps).
func slope_at(s: float, cut := false) -> float:
	var by := 2.0 * pace(s, cut)
	return (at(s + by, 0.0, cut).y - at(s - by, 0.0, cut).y) / 4.0


## From one place to the other the short way round, plus = in front.
func ahead(from: float, to: float) -> float:
	return wrapf(to - from, -long / 2.0, long / 2.0)


## Where the shortcut lies on the main road (metres to the right), as long as the two touch.
func door(s: float) -> float:
	var here := other_road(fposmod(s, long), 0.0, true)
	return here.y


## The same place, told for the other road: s and u there. was_cut: the numbers given are those of the shortcut.
func other_road(s: float, u: float, was_cut: bool) -> Vector2:
	var here := at(s, u, was_cut)
	var to := s
	for i in 12:
		var there := at(to, 0.0, not was_cut)
		var way := way_at(to, not was_cut)
		to += ((here.x - there.x) * way.x + (here.z - there.z) * way.y) * pace(to, not was_cut)
	var last := at(to, 0.0, not was_cut)
	var on := way_at(to, not was_cut)
	return Vector2(to, (here.x - last.x) * -on.y + (here.z - last.z) * on.x)


## So much has the nose to turn when it changes to the other road.
func turn_between(s: float, to: float, was_cut: bool) -> float:
	return way_at(to, not was_cut).angle_to(way_at(s, was_cut))
