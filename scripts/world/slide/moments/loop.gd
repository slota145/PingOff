extends SlideMoment
## The great loop: once round over the head. The camera steps aside to show it, that is nicer than turning over with the penguin.

const R := 7.6
const SHIFT := 2.75
const THIN := 2.05

var _first := 0.0
var _round := 0.0
var _center := Vector3.ZERO


func shape() -> void:
	speed = 20.0
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var ground: Vector3 = track.place(from, 0.0)
	var foot := from + 21.0
	var x := func(part: float) -> float: return side * SHIFT * (2.0 * part - 1.0)
	for k in 53:
		var s := from + 21.0 * k / 52.0
		var t := smoothstep(0.0, 17.0, s - from)
		points.append(Vector3(ground.x + t * float(x.call(0.0)), ground.y, -s))
		ups.append(Vector3.UP)
		halves.append(lerpf(ROAD, THIN, t))
	for k in range(1, 120):
		var a := TAU * k / 120.0
		points.append(Vector3(ground.x + float(x.call(k / 120.0 - sin(a) / TAU * 0.4)), ground.y + R * (1.0 - cos(a)), -foot - R * sin(a)))
		ups.append(Vector3(0, cos(a), sin(a)))
		halves.append(THIN)
	for k in 61:
		var s := lerpf(foot, to, k / 60.0)
		var t := smoothstep(2.0, to - foot, s - foot)
		points.append(Vector3(ground.x + (1.0 - t) * float(x.call(1.0)), ground.y, -s))
		ups.append(Vector3.UP)
		halves.append(lerpf(THIN, ROAD, t))
	_line(points, ups, halves)
	_first = 21.15
	_round = TAU * R
	_center = Vector3(ground.x, ground.y + R, -foot)


## How far round, 0..1 (less and more = before it and behind it).
func _turn(q: float) -> float:
	return (q - _first) / _round


func pace(q: float) -> float:
	var p := clampf(_turn(q), 0.0, 1.0)
	return speed + 2.0 - 6.5 * pow(sin(p * PI), 2.0)


func coins() -> Array[Array]:
	var all: Array[Array] = []
	for k in 5:
		all.append([4.0 + k * 3.2, 0.0, 0.0, 1])
	for k in 15:
		all.append([_first + _round * (0.06 + k * 0.063), 1.5 * sin(k * 0.9), 0.0, 5 if k == 7 else 1])
	return all


func view(q: float, u: float, _h: float) -> Array[Vector3]:
	var p := _turn(q)
	var here := place(q, u, 0.5)
	# where the camera would be on the flat ice, reckoned from the penguin
	var s := s_flat(q)
	var plain := Vector3(here.x * 0.8 + _center.x * 0.2, _center.y - R + 2.95, -(s - 5.0))
	var plain_look := Vector3(here.x * 0.6 + _center.x * 0.4, _center.y - R + 0.6, -(s + 5.5))
	var stand := _center + Vector3(-side * 12.5, -0.8, 10.0)
	var out := smoothstep(-0.38, 0.22, p)
	var along := out * (1.0 - smoothstep(0.70, 1.10, p))
	var aside := out * (1.0 - smoothstep(0.86, 1.30, p))
	var at := Vector3(lerpf(plain.x, stand.x, aside), lerpf(plain.y, stand.y, along), lerpf(plain.z, stand.z, along))
	return [at, plain_look.lerp(_center.lerp(here, 0.5 + 0.4 * smoothstep(0.55, 0.85, p)), out * (1.0 - smoothstep(0.72, 1.20, p)))]


func s_flat(q: float) -> float:
	var p := _turn(q)
	return from + q if p < 0.0 else -_center.z if p < 1.0 else to - (long - q)


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"Stump": [], "Flag": []}
	var ground := _center.y - R
	all["Stump"].append(Transform3D(Basis(Vector3.UP, 0.0 if side > 0.0 else PI) * Basis.from_scale(Vector3.ONE * 1.25), Vector3(_center.x + side * 6.0, ground - 1.0, _center.z)))  # only where it hides nothing
	for way: float in [-1.0, 1.0]:
		for k in 5:
			all["Flag"].append(Transform3D(Basis(Vector3.UP, 0.0), Vector3(_center.x + way * (ROAD + 1.7), ground - 0.7, -(from + 1.0 + k * (to - from - 2.0) / 4.0))))
	return all


## On the side of the camera nothing may stand in the way.
func clear_of(s: float, x: float) -> bool:
	return absf(x) < 8.0 or x * side < 0.0 and absf(x) < 26.0
