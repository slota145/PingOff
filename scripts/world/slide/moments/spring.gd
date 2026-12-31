extends SlideMoment
## The way is wound up like a lying spring (an idea of the author): round and round and forwards. The camera flies through the middle of it.

const R := 5.6
const PITCH := 8.2
const TURNS := 4
const THIN := 2.15
const EASE := 13.0

var _begin := 0.0
var _end := 0.0
var _axis := Vector3.ZERO


func shape() -> void:
	speed = 25.0
	var ground: Vector3 = track.place(from, 0.0)
	_axis = Vector3(ground.x, ground.y + R, 0.0)
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var s := from
	while s < from + 11.0:
		points.append(Vector3(ground.x, ground.y, -s))
		ups.append(Vector3.UP)
		halves.append(lerpf(ROAD, THIN, smoothstep(0.0, 11.0, s - from)))
		s += 0.25
	_begin = 11.0
	# the way turns from straight on to round and round, stays so, and turns back
	var steep := atan2(TAU * R, PITCH)
	var step := 0.05
	var ease_turn := 0.0
	var l := 0.0
	while l < EASE:
		ease_turn += sin(steep * smoothstep(0.0, EASE, l)) * step / R
		l += step
	var even := (TAU * TURNS - 2.0 * ease_turn) / sin(steep) * R
	var all := even + 2.0 * EASE
	var a := 0.0
	l = 0.0
	var k := 0
	while l < all:
		if k % 5 == 0:
			points.append(Vector3(ground.x + side * R * sin(a), ground.y + R * (1.0 - cos(a)), -s))
			ups.append(Vector3(-side * sin(a), cos(a), 0))
			halves.append(THIN)
		var turn := steep * smoothstep(0.0, EASE, l) * (1.0 - smoothstep(all - EASE, all, l))
		a += sin(turn) * step / R
		s += cos(turn) * step
		l += step
		k += 1
	_end = _begin + all
	var last := s
	while s < to:
		points.append(Vector3(ground.x, ground.y, -s))
		ups.append(Vector3.UP)
		halves.append(lerpf(THIN, ROAD, smoothstep(0.0, minf(12.0, to - last - 0.5), s - last)))
		s += 0.25
	points.append(Vector3(ground.x, ground.y, -to))
	ups.append(Vector3.UP)
	halves.append(ROAD)
	_line(points, ups, halves)


func s_at(q: float) -> float:
	return clampf(-frame(clampf(q, 0.0, long)).origin.z, from, to)


func coins() -> Array[Array]:
	var all: Array[Array] = [[4.0, 0.0, 0.0, 1], [7.5, 0.0, 0.0, 1]]
	var many := int((_end - _begin - 6.0) / 4.4)
	for k in many:
		all.append([_begin + 5.0 + k * 4.4, 1.7 * sin(k * 0.55), 0.0, 5 if k % 10 == 9 else 1])
		if turbo:
			all.append([_begin + 7.2 + k * 4.4, -1.7 * sin((k + 0.5) * 0.55), 0.0, 5 if k % 10 == 4 else 1])
	return all


func tail() -> float:
	return 75.0


## Two in every round.
func rings() -> Array[float]:
	var all: Array[float] = []
	for k in TURNS * 2:
		all.append(lerpf(_begin + 8.0, _end - 4.0, float(k) / (TURNS * 2 - 1)))
	return all


func _change() -> void:
	events = [[_end, "bang"]]


func view(q: float, u: float, _h: float) -> Array[Vector3]:
	var here := place(q, u, 0.4)
	var s := -here.z
	var plain := Vector3(lerpf(_axis.x, here.x, 0.7), _axis.y - R + 2.95, -(s - 5.0))
	var plain_look := Vector3(lerpf(_axis.x, here.x, 0.5), _axis.y - R + 0.6, -(s + 5.5))
	var inside := smoothstep(_begin - 6.0, _begin + 9.0, q) * (1.0 - smoothstep(_end - 12.0, _end + 3.0, q))
	var core := Vector3(_axis.x, _axis.y, -(s - 9.0)) + Vector3(here.x - _axis.x, here.y - _axis.y, 0) * 0.16
	var look := Vector3(_axis.x, _axis.y, -(s + 3.0)) + Vector3(here.x - _axis.x, here.y - _axis.y, 0) * 0.34
	return [plain.lerp(core, inside), plain_look.lerp(look, inside)]


func sway(q: float, u: float) -> float:
	return clampf((place(q, u).x - _axis.x) / R, -1.0, 1.0) * -0.16 * smoothstep(_begin, _begin + 9.0, q) * (1.0 - smoothstep(_end - 9.0, _end, q))


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"Stump": [], "Flag": []}
	var ground := _axis.y - R
	for k in 3:
		for way: float in [-1.0, 1.0]:
			all["Stump"].append(Transform3D(Basis(Vector3.UP, 0.0 if way > 0.0 else PI) * Basis.from_scale(Vector3.ONE * 1.1), Vector3(_axis.x + way * 6.2, ground - 0.7, -(from + 20.0 + k * 12.0 + way * 3.0))))
	for k in 6:
		for way: float in [-1.0, 1.0]:
			all["Flag"].append(Transform3D(Basis.IDENTITY, Vector3(_axis.x + way * 8.2, ground - 0.45, -(from + 3.0 + k * (to - from - 6.0) / 5.0))))
	return all


func clear_of(_s: float, x: float) -> bool:
	return absf(x) < 9.5
