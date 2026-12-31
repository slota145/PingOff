extends SlideMoment
## A long steep hill: rockets push the penguin up to a snowy top, a moment of silence, and down it goes, faster than anywhere else.
## It is a part of the track: its shape is in high(), and SlideTrack._rise() adds it.

const HIGH := 32.0
const CLIMB := 38.0
const TOP := 8.0
## With turbo it leaps from the top right over the slope, so high.
const LEAP := 8.5

var _leap := 0.0
var _touch := 0.0


## Height of the hill, x = metres from where it begins, wide = how long it is.
static func high(x: float, wide: float) -> float:
	if x <= 0.0 or x >= wide:
		return 0.0
	return HIGH * _ramp(x / CLIMB) * (1.0 - _ramp((x - CLIMB - TOP) / (wide - CLIMB - TOP)))


## From 0 to 1, straight in the middle and round at both ends.
static func _ramp(t: float) -> float:
	const SOFT := 0.22
	t = clampf(t, 0.0, 1.0)
	var all := 1.0 - SOFT
	if t < SOFT:
		return t * t / (2.0 * SOFT) / all
	if t > 1.0 - SOFT:
		return 1.0 - (1.0 - t) * (1.0 - t) / (2.0 * SOFT) / all
	return (t - SOFT / 2.0) / all


func shape() -> void:
	ground = true
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var many := int((to - from) * 2.0)
	for k in many + 1:
		points.append(track.place(lerpf(from, to, float(k) / many), 0.0))
		ups.append(Vector3.UP)
		halves.append(ROAD)
	_line(points, ups, halves)
	_leap = _find(-(from + CLIMB + TOP * 0.8))
	_touch = _find(-(from + 101.0))


func s_at(q: float) -> float:
	return clampf(-frame(clampf(q, 0.0, long)).origin.z, from, to)


func pace(q: float) -> float:
	var x := s_at(q) - from
	if x < CLIMB + TOP * 0.5:
		return lerpf(22.0, 8.5, smoothstep(CLIMB * 0.45, CLIMB + TOP * 0.4, x))
	return lerpf(8.5, 37.0, smoothstep(CLIMB + TOP * 0.5, CLIMB + TOP + 40.0, x))


func _flown(q: float) -> float:
	return (q - _leap) / (_touch - _leap)


func lift(q: float) -> float:
	var t := _flown(q)
	return 4.0 * LEAP * t * (1.0 - t) if turbo and t > 0.0 and t < 1.0 else 0.0


func air(q: float) -> bool:
	return turbo and q > _leap and q < _touch


## Two somersaults, and one more like a screw.
func spin(q: float) -> Vector3:
	return Vector3(-2.0 * TAU * smoothstep(0.08, 0.85, _flown(q)), 0, 0) if turbo else Vector3.ZERO


func lights() -> Array[Array]:
	return [[0.0, _leap + 2.0, 0.92, 0.07, false], [_touch - 1.0, long, 0.92, 0.07, false]]


func rings() -> Array[float]:
	var all: Array[float] = []
	for k in 7:
		all.append(lerpf(_leap, _touch, (k + 0.6) / 7.4))
	return all


func _change() -> void:
	events = [[_leap, "leap"], [_touch, "bang"]]


func coins() -> Array[Array]:
	if turbo:
		return _more_coins()
	var all: Array[Array] = []
	var x := 4.0
	var q := 4.0
	while q < long * 0.36:
		all.append([q, 0.0, 0.0, 1])
		q += 4.2
	# three long rows, one after another, and a double one at the end
	var rest := long - q - 4.0
	var many := int(rest / 2.6)
	for k in many:
		var t := float(k) / many
		var row := 0.0 if t < 0.22 else side * 2.1 if t < 0.48 else -side * 2.1 if t < 0.76 else 0.0
		if t >= 0.76:
			for way: float in [-0.8, 0.8]:
				all.append([q + k * 2.6, way, 0.0, 5 if k == many - 1 else 1])
		else:
			all.append([q + k * 2.6, row, 0.0, 5 if k % 9 == 8 else 1])
	return all


func _more_coins() -> Array[Array]:
	var all: Array[Array] = []
	for k in 9:
		for way: float in [-0.8, 0.8]:
			all.append([4.0 + k * 4.4, way, 0.0, 1])
	for k in 20:
		var q := lerpf(_leap, _touch, (k + 0.8) / 20.8)
		all.append([q, 1.8 * side * sin(k * 0.33), lift(q), 5 if k % 4 == 3 else 1])
	var q_ := _touch + 5.0
	while q_ < long - 2.0:
		for way: float in [-0.8, 0.8]:
			all.append([q_, way, 0.0, 1])
		q_ += 2.8
	return all


func view(q: float, u: float, h: float) -> Array[Vector3]:
	var both := super(q, u, h)
	# over the top it already looks down into the valley
	var x := s_at(q) - from
	var peek := smoothstep(CLIMB * 0.75, CLIMB + TOP, x) * (1.0 - smoothstep(CLIMB + TOP + 6.0, CLIMB + TOP + 26.0, x))
	var up := lift(q)
	return [both[0] + Vector3(0, 1.1 * peek + 0.75 * up, -0.14 * up), both[1] + Vector3(0, -1.2 * peek + 0.9 * up, 0)]


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"Flag": [], "Boost": []}
	for k in 5:
		all["Boost"].append(on(5.0 + k * 9.0, 0.0))
	var q := 3.0
	while q < long:
		for way: float in [-1.0, 1.0]:
			var here := frame(q)
			all["Flag"].append(Transform3D(Basis.IDENTITY, here.origin + Vector3(way * (ROAD + 1.5), 0.55, 0)))
		q += 8.0
	return all
