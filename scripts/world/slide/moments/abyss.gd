extends SlideMoment
## A jump over an abyss: a long ramp, a flight with a slow moment at the top, an arc of coins, and always the other side.

const TAKE_OFF := 32.0
const LANDING := 82.0
const HIGH := 13.0
const HIGH_2 := 15.0
const RAMP := 0.66
const DROP := -0.62

var _off := 0.0
var _down := 0.0


## How deep the land lies under the flight, x = metres from where it begins.
static func deep(x: float) -> float:
	return 30.0 * smoothstep(TAKE_OFF - 2.5, TAKE_OFF, x) * (1.0 - smoothstep(LANDING, LANDING + 2.5, x))


func _high(x: float) -> float:
	if x < TAKE_OFF:
		var p := RAMP * TAKE_OFF / HIGH
		return HIGH * pow(x / TAKE_OFF, p)
	if x > LANDING:
		var rest := to - from - LANDING
		var down := (x - LANDING) / rest
		return (2 * down * down * down - 3 * down * down + 1) * HIGH_2 + (down * down * down - 2 * down * down + down) * DROP * rest
	var wide := LANDING - TAKE_OFF
	var t := (x - TAKE_OFF) / wide
	return (2 * t * t * t - 3 * t * t + 1) * HIGH + (t * t * t - 2 * t * t + t) * RAMP * wide + (3 * t * t - 2 * t * t * t) * HIGH_2 + (t * t * t - t * t) * DROP * wide


func shape() -> void:
	speed = 27.0
	var base: Vector3 = track.place(from, 0.0)
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var many := int((to - from) * 3.0)
	for k in many + 1:
		var x := (to - from) * k / many
		points.append(Vector3(base.x, base.y + _high(x), -(from + x)))
		ups.append(Vector3.UP)
		halves.append(ROAD * lerpf(1.0, 0.82, smoothstep(4.0, 16.0, x) * (1.0 - smoothstep(TAKE_OFF, TAKE_OFF + 8.0, x))))
	_line(_soft(points, 5), ups, halves)
	_off = _find(-(from + TAKE_OFF))
	_down = _find(-(from + LANDING))
	gaps = [Vector2(_off, _down)]
	events = [[_off, "jump"], [lerpf(_off, _down, 0.42), "top"], [_down + 0.5, "flop"]]


func s_at(q: float) -> float:
	return clampf(-frame(clampf(q, 0.0, long)).origin.z, from, to)


func air(q: float) -> bool:
	return q > _off and q < _down


func rockets(q: float) -> bool:
	return q < _off - 2.0


func pace(q: float) -> float:
	if q < _off:
		return lerpf(23.0, 30.0, smoothstep(0.0, _off, q))
	var t := (q - _off) / (_down - _off)
	return lerpf(28.0, 12.5, smoothstep(0.05, 0.36, t) * (1.0 - smoothstep(0.55, 0.95, t))) if t < 1.0 else 27.0


func spin(q: float) -> Vector3:
	var t := clampf((q - _off) / (_down - _off), 0.0, 1.0)
	if turbo:
		return Vector3(-2.0 * TAU * smoothstep(0.08, 0.85, t), 0, 0)
	return Vector3(-TAU * smoothstep(0.30, 0.66, t), 0, 0)  # head over heels while everything is slow


## With turbo it flies much higher and comes down like a comet.
func lift(q: float) -> float:
	var t := (q - _off) / (_down - _off)
	return 4.0 * 9.0 * t * (1.0 - t) if turbo and t > 0.0 and t < 1.0 else 0.0


func lights() -> Array[Array]:
	return [[0.0, _off, 0.92, 0.07, false], [_down, long, 0.92, 0.07, false]]


func rings() -> Array[float]:
	var all: Array[float] = []
	for k in 7:
		all.append(lerpf(_off, _down, (k + 0.6) / 7.4))
	return all


func _change() -> void:
	events.append([_down + 0.4, "bang"])


func coins() -> Array[Array]:
	var all: Array[Array] = []
	for k in 6:
		all.append([5.0 + k * 4.6, 0.0, 0.0, 1])
	var many := 26 if turbo else 17
	for k in many:
		var t := (k + 1.0) / (many + 1.0)
		all.append([lerpf(_off, _down, t), 1.9 * sin(t * TAU) * side, lift(lerpf(_off, _down, t)), 5 if k % (4 if turbo else 6) == 3 else 1])
	for k in 5:
		all.append([_down + 6.0 + k * 3.0, 0.0, 0.0, 1])
	return all


func view(q: float, u: float, h: float) -> Array[Vector3]:
	var both := super(q, u, h)
	var over := smoothstep(_off - 6.0, _off + 14.0, q) * (1.0 - smoothstep(_down - 10.0, _down + 8.0, q))
	var here := place(q, u, lift(q))
	var stand := here + Vector3(-side * 4.8, 5.6, 6.4)
	return [both[0].lerp(stand, over), both[1].lerp(here + Vector3(side * 0.6, -2.2, -3.4), over)]


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"Tower": [], "Flag": [], "Boost": [], "Chasm": []}
	var base := _at[0].y - 1.5
	for x: float in [17.0, 25.0, 90.0, 98.0]:
		var here := frame(_find(-(from + x)))
		for way: float in [-1.0, 1.0]:
			all["Tower"].append(Transform3D(Basis.from_scale(Vector3(1.0, here.origin.y - base - 1.0, 1.0)), Vector3(here.origin.x + way * 2.5, base, here.origin.z)))
	for x: float in [TAKE_OFF - 1.5, LANDING + 2.2]:  # the last ones stand on the edge and go down into the abyss
		var here := frame(_find(-(from + x)))
		for way: float in [-1.0, 1.0]:
			all["Tower"].append(Transform3D(Basis.from_scale(Vector3(1.5, here.origin.y - base + 22.9, 1.5)), Vector3(here.origin.x + way * 2.2, base - 24.5, here.origin.z)))
			all["Flag"].append(Transform3D(Basis.from_scale(Vector3.ONE * 1.4), here.origin + Vector3(way * (ROAD + 0.6), 0.6, 0)))
	for k in 4:
		all["Boost"].append(on(5.0 + k * 7.5, 0.0))
	var floats: bool = track.theme_at(from).floats
	all["Chasm"].append(Transform3D(Basis.from_scale(Vector3(22, 10, 21) if floats else Vector3(22, 1, 25)), Vector3(_at[0].x + (side * 13.0 if floats else 0.0), base - (13.0 if floats else -0.35), -(from + (TAKE_OFF + LANDING) / 2.0 + (13.0 if floats else 0.0)))))
	return all


func clear_of(s: float, x: float) -> bool:
	return absf(x) < 8.0 or s > from + TAKE_OFF - 4.0 and s < from + LANDING + 4.0 and absf(x) < 24.0
