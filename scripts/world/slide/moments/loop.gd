extends SlideMoment
## With turbo a second, larger loop of light unrolls in front of the penguin behind the first one.
## The great loop: once round over the head. The camera steps aside to show it, that is nicer than turning over with the penguin.

const R := 7.6
const SHIFT := 2.75
const THIN := 2.05

## The loop of light.
const R2 := 11.0
const OUT := 1.2

var _first := 0.0
var _round := 0.0
var _center := Vector3.ZERO
var _second := 0.0
var _round_2 := 0.0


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
	if turbo:
		for k in 171:
			var a := TAU * k / 170.0
			points.append(Vector3(ground.x + float(x.call(1.0)) + side * OUT * pow(sin(a / 2.0), 2.0), ground.y + R2 * (1.0 - cos(a)), -foot - R2 * sin(a)))
			ups.append(Vector3(0, cos(a), sin(a)))
			halves.append(THIN)
	for k in range(1 if turbo else 0, 61):
		var s := lerpf(foot, to, k / 60.0)
		var t := smoothstep(2.0, to - foot, s - foot)
		points.append(Vector3(ground.x + (1.0 - t) * float(x.call(1.0)), ground.y, -s))
		ups.append(Vector3.UP)
		halves.append(lerpf(THIN, ROAD, t))
	_line(points, ups, halves)
	_first = 21.15
	_round = TAU * R
	_second = _first + Vector2(_round, 2.0 * SHIFT).length()
	_round_2 = TAU * R2 + 0.2
	_center = Vector3(ground.x, ground.y + R, -foot)


## How far round, 0..1 (less and more = before it and behind it).
func _turn(q: float) -> float:
	return (q - _first) / _round


func has_twin() -> bool:
	return true


func lights() -> Array[Array]:
	return [[0.0, _second, 0.92, 0.07, false], [_second - 2.5, _second + _round_2 + 2.5, 0.98, 0.05, true], [_second + _round_2 - 2.0, long, 0.92, 0.07, false]]


func tail() -> float:
	return 60.0


func rings() -> Array[float]:
	var all: Array[float] = []
	for k in 4:
		all.append(_first + _round * (0.2 + 0.2 * k))
	for k in 6:
		all.append(_second + _round_2 * (0.1 + 0.16 * k))
	return all


func stands() -> bool:
	return true


func _change() -> void:
	events = [[_second - 6.0, "road"], [_second + _round_2 + 1.0, "bang"]]


func pace(q: float) -> float:
	var p := clampf(_turn(q), 0.0, 1.0)
	return speed + 2.0 - 6.5 * pow(sin(p * PI), 2.0)


func coins() -> Array[Array]:
	var all: Array[Array] = []
	for k in 5:
		all.append([4.0 + k * 3.2, 0.0, 0.0, 1])
	for k in 15:
		all.append([_first + _round * (0.06 + k * 0.063), 1.5 * sin(k * 0.9), 0.0, 5 if k == 7 else 1])
	if turbo:
		for k in 22:
			all.append([_second + _round_2 * (0.05 + k * 0.042), 1.3 * sin(k * 0.8), 0.0, 5 if k % 5 == 2 else 1])
	return all


func view(q: float, u: float, _h: float) -> Array[Vector3]:
	var p := _turn(q)
	var here := place(q, u, 0.5)
	# where the camera would be on the flat ice, reckoned from the penguin
	var s := s_flat(q)
	var plain := Vector3(here.x * 0.8 + _center.x * 0.2, _center.y - R + 2.95, -(s - 5.0))
	var plain_look := Vector3(here.x * 0.6 + _center.x * 0.4, _center.y - R + 0.6, -(s + 5.5))
	var over := 0.0  # over to the loop of light
	var center := _center
	var last := p
	if turbo:
		last = (q - _second) / _round_2
		over = smoothstep(-0.30, 0.18, last)
		center.y += (R2 - R) * over
	var stand := center + Vector3(-side * (12.5 + 6.5 * over), -0.8 + 0.6 * over, 10.0 + 4.5 * over)
	var out := smoothstep(-0.38, 0.22, p)
	var along := out * (1.0 - smoothstep(0.70, 1.10, last))
	var aside := out * (1.0 - smoothstep(0.86, 1.30, last))
	var at := Vector3(lerpf(plain.x, stand.x, aside), lerpf(plain.y, stand.y, along), lerpf(plain.z, stand.z, along))
	return [at, plain_look.lerp(center.lerp(here, 0.5 + 0.4 * smoothstep(0.55, 0.85, last)), out * (1.0 - smoothstep(0.72, 1.20, last)))]


func s_flat(q: float) -> float:
	var p := _turn(q)
	return from + q if p < 0.0 else -_center.z if q < (_second + _round_2 if turbo else _first + _round) else to - (long - q)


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
