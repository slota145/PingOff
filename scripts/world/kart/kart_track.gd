class_name KartTrack
extends RefCounted
## A baked kart track as numbers: s = metres along the road (goes on growing lap after lap), u = metres to the right of its middle. No pictures.

const FILE := "res://assets/models/kart/track_%s.json"
## The presents of one row, metres to the side.
const ROW: Array[float] = [-5.2, -2.6, 0.0, 2.6, 5.2]
## Coins stand in lines of so many, this far apart.
const LINE := 5
const GAP := 2.4

var id := ""
var count := 0
var metre := 1.0
## Length of the lap in metres.
var long := 0.0
var ramps: Array[float] = []
var ramp_long := 10.0
var ramp_high := 1.5
## {s, u}: inside one lap.
var strips: Array[Dictionary] = []
## {s, u, id}
var cubes: Array[Dictionary] = []
var coins: Array[Dictionary] = []
var _at := PackedVector3Array()
var _way := PackedVector2Array()
var _half := PackedFloat32Array()
var _bend := PackedFloat32Array()


func _init(which: String) -> void:
	id = which if FileAccess.file_exists(FILE % which) else "town"
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FILE % id))
	metre = data.metre
	for one: Array in data.samples:
		_at.append(Vector3(one[0], one[1], one[2]))
		_way.append(Vector2(one[3], one[4]))
		_half.append(one[5])
		_bend.append(one[6])
	count = _at.size()
	long = count * metre
	ramp_long = data.ramp[0]
	ramp_high = data.ramp[1]
	for one: float in data.ramps:
		ramps.append(one * metre)
	for one: Array in data.strips:
		strips.append({"s": one[0] * metre, "u": float(one[1])})
	for one: float in data.cubes:
		for u in ROW:
			cubes.append({"s": one * metre, "u": u, "id": cubes.size()})
	_lay_coins()


## Lines of coins that lead through the lap: from side to side, on the inside of the bends, over the ramps; never on the presents.
func _lay_coins() -> void:
	var s := 22.0
	var turn := 0
	while s < long - 20.0:
		var middle := s + LINE * GAP * 0.5
		if cubes.all(func(one: Dictionary) -> bool: return absf(float(one.s) - middle) > 11.0):
			var bend := bend_at(middle)
			var u: float = signf(bend) * 4.2 if absf(bend) > 0.012 else [-3.4, 0.0, 3.4, 0.0][turn % 4]
			for ramp in ramps:
				if absf(ramp - middle) < 9.0:
					u = 0.0
			for k in LINE:
				coins.append({"s": s + k * GAP, "u": u, "id": coins.size()})
			turn += 1
		s += 48.0


func _spot(s: float) -> Array:
	var t := fposmod(s, long) / metre
	var i := int(t) % count
	return [i, (i + 1) % count, t - floorf(t)]


func half_at(s: float) -> float:
	var k := _spot(s)
	return lerpf(_half[k[0]], _half[k[1]], k[2])


## 1 / radius, plus = to the right.
func bend_at(s: float) -> float:
	var k := _spot(s)
	return lerpf(_bend[k[0]], _bend[k[1]], k[2])


## The way of the road, seen from above.
func way_at(s: float) -> Vector2:
	var k := _spot(s)
	return _way[k[0]].lerp(_way[k[1]], k[2]).normalized()


## How high the ramp is here, 0 = no ramp.
func ramp_at(s: float) -> float:
	var on := fposmod(s, long)
	for ramp in ramps:
		var t := (on - ramp + ramp_long) / ramp_long
		if t > 0.0 and t <= 1.0:
			return ramp_high * pow(t, 1.6)
	return 0.0


## The road itself, without ramps.
func at(s: float, u: float) -> Vector3:
	var k := _spot(s)
	var way := way_at(s)
	return _at[k[0]].lerp(_at[k[1]], k[2]) + Vector3(-way.y, 0, way.x) * u


## Up or down: metres of height for every metre of the road (without ramps).
func slope_at(s: float) -> float:
	return (at(s + 2.0, 0.0).y - at(s - 2.0, 0.0).y) / 4.0


## From one place to the other the short way round, plus = in front.
func ahead(from: float, to: float) -> float:
	return wrapf(to - from, -long / 2.0, long / 2.0)
