extends SlideMoment
## A shot into the sky: into a cannon (a volcano, a rocket...), a moment in the dark, bang, up to the clouds, once round on them and back down on a rainbow.

const DOOR := 12.0
## Where the origin of the model is, and how the barrel leans.
const GUN := 14.83
const LEAN := deg_to_rad(60.0)
const BARREL := 7.5
const SKY := 37.0
const R := 10.0
const RAINBOW: Array[Color] = [Color("#ff5250"), Color("#ff9a35"), Color("#ffdf3e"), Color("#5cd868"), Color("#43b0ff"), Color("#9d74ff")]

var _in := 0.0
var _out := 0.0
var _on := 0.0
var _off := 0.0
var _middle := Vector3.ZERO


func shape() -> void:
	speed = 22.0
	grip = 75.0
	var base: Vector3 = track.place(from, 0.0)
	var points := PackedVector3Array()
	var x := 0.0
	while x < GUN - 5.0 * sin(LEAN):
		points.append(Vector3(base.x, base.y, -(from + x)))
		x += 0.3
	for k in 21:
		var a := LEAN * k / 20.0
		points.append(Vector3(base.x, base.y + 5.0 * (1.0 - cos(a)), -(from + GUN - 5.0 * sin(LEAN) + 5.0 * sin(a))))
	var foot := points[-1]
	for k in range(1, 26):
		points.append(foot + Vector3(0, sin(LEAN), -cos(LEAN)) * BARREL * k / 25.0)
	_in = 0.0
	var muzzle := points[-1]
	# up and over to the clouds
	var sky := Vector3(base.x, base.y + SKY, -(from + 42.0))
	var a_ := Vector3(0, sin(LEAN), -cos(LEAN)) * 52.0
	var b_ := Vector3(0, -0.10, -1.0) * 34.0
	for k in range(1, 121):
		var t := k / 120.0
		points.append((2 * t * t * t - 3 * t * t + 1) * muzzle + (t * t * t - 2 * t * t + t) * a_ + (3 * t * t - 2 * t * t * t) * sky + (t * t * t - t * t) * b_)
	# once round
	_middle = sky + Vector3(side * R, 0, 0)
	for k in range(1, 181):
		var a := TAU * k / 180.0
		points.append(_middle + Vector3(-side * R * cos(a), -6.5 * smoothstep(0.0, 1.0, k / 180.0), -R * sin(a)))
	# and down
	var high := points[-1].y - base.y
	var rest := to - from - 42.0
	for k in range(1, 221):
		var t := k / 220.0
		points.append(Vector3(base.x, base.y + high * (1.0 - smoothstep(0.0, 1.0, t) * 0.75 - t * 0.25 * (2.0 - t)), -(from + 42.0 + rest * t)))
	points = _soft(points, 6)
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var gone := 0.0
	var long_ := 0.0
	for k in points.size() - 1:
		long_ += points[k].distance_to(points[k + 1])
	for k in points.size():
		if k > 0:
			gone += points[k].distance_to(points[k - 1])
		var way := (points[mini(k + 1, points.size() - 1)] - points[maxi(k - 1, 0)]).normalized()
		var bank := Vector3.ZERO
		if points[k].y > base.y + SKY - 9.0 and absf(points[k].x - base.x) > 0.01:
			bank = (_middle - points[k]) * Vector3(1, 0, 1) / R * 0.42 * smoothstep(0.0, 5.0, absf(points[k].x - base.x))
		ups.append((Vector3.UP + bank).slide(way).normalized())
		halves.append(lerpf(ROAD, 2.3, smoothstep(0.0, DOOR - 2.0, gone)) if gone < 60.0 else lerpf(2.9, ROAD, smoothstep(long_ - 26.0, long_ - 4.0, gone)))
	_line(points, ups, halves)
	_in = DOOR
	_out = _find(-from - GUN - BARREL * cos(LEAN))
	_on = _find(-from - 40.5)
	_off = _find(-from - 42.5, _on + 45.0)
	gaps = [Vector2(_in, _on)]
	events = [[_in, "load"], [_out - 0.6, "boom"], [_on - 2.0, "clouds"], [_off + 2.0, "rainbow"]]


## Never backwards, also while it goes round.
func s_at(q: float) -> float:
	if q > _on and q < _off:
		return from + lerpf(40.5, 42.5, (q - _on) / (_off - _on))
	return clampf(-frame(clampf(q, 0.0, long)).origin.z, from, to)


func air(q: float) -> bool:
	return q > _in and q < _on


func hidden(q: float) -> bool:
	return q > _in + 0.8 and q < _out - 0.4


func pace(q: float) -> float:
	if q < _in:
		return 20.0
	if q < _out - 0.6:
		return 7.0
	if q < _on:
		return lerpf(46.0, 19.0, smoothstep(0.0, 0.75, (q - _out) / (_on - _out)))
	return lerpf(19.0, 31.0, smoothstep(_off, _off + 30.0, q))


func spin(q: float) -> Vector3:
	return Vector3(0, 0, side * 2.0 * TAU * smoothstep(0.05, 0.75, (q - _out) / (_on - _out)))


func coins() -> Array[Array]:
	var all: Array[Array] = []
	for k in 3:
		all.append([2.5 + k * 3.0, 0.0, 0.0, 1])
	for k in 9:
		all.append([_out + 5.0 + k * 4.2, 0.0, 0.0, 5 if k == 8 else 1])
	var q := _on + 4.0
	while q < _off - 2.0:
		all.append([q, 1.8 * sin(q * 0.16), 0.0, 1])
		q += 3.3
	var k_ := 0
	while q < long - 8.0:
		all.append([q, 2.0 * sin(k_ * 0.42), 0.0, 5 if k_ % 7 == 6 else 1])
		q += 3.4
		k_ += 1
	return all


## White as a cloud up there, and then all the colours.
func tint(q: float, usual: Color, a := 0.0) -> Color:
	if q < _on:
		return usual
	var k := clampf((a + 1.0) * 0.5 * 6.0 - 0.5, 0.0, 5.0)
	var color := RAINBOW[int(k)].lerp(RAINBOW[mini(int(k) + 1, 5)], smoothstep(0.3, 0.7, k - int(k)))
	return Color("#f4f9ff").lerp(color, smoothstep(_off - 9.0, _off + 3.0, q)).lerp(usual, smoothstep(long - 16.0, long - 2.0, q))


func columns() -> int:
	return 25


func view(q: float, u: float, h: float) -> Array[Vector3]:
	var both := super(q, u, h)
	var aside := smoothstep(2.0, _in + 1.0, q) * (1.0 - smoothstep(_out + 1.0, _out + 20.0, q))
	var gun := Vector3(_at[0].x, _at[0].y, -(from + GUN))
	var stand := gun + Vector3(-side * 11.0, 4.6, 12.0)
	var look := gun + Vector3(0, 6.2, -1.2)
	return [both[0].lerp(stand, aside), both[1].lerp(look, aside)]


func sway(q: float, _u: float) -> float:
	return -side * 0.20 * smoothstep(_on - 3.0, _on + 8.0, q) * (1.0 - smoothstep(_off - 10.0, _off, q))


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"Shot": [], "CloudA": [], "CloudB": [], "Rainbow": [], "Flag": []}
	all["Shot"].append(Transform3D(Basis.IDENTITY, Vector3(_at[0].x, _at[0].y - 0.1, -(from + GUN))))
	for way: float in [-1.0, 1.0]:
		for x: float in [2.0, 7.0]:
			all["Flag"].append(Transform3D(Basis.IDENTITY, Vector3(_at[0].x + way * (ROAD + 1.7), _at[0].y - 0.7, -(from + x))))
	var q := _on + 0.5
	var k := 0
	while q < _off + 6.0:  # the way lies on clouds
		var here := frame(q)
		for way: float in [-1.0, 1.0]:
			var size := 0.85 + 0.25 * sin(k * 2.3 + way)
			all["CloudA"].append(Transform3D(Basis(Vector3.UP, k * 1.7 + way) * Basis.from_scale(Vector3.ONE * size), here.origin + here.basis.x * way * (half(q) + 0.75) - here.basis.y * (0.75 + 0.2 * size)))
		q += 3.1
		k += 1
	for i in 16:  # and others drift around
		var a := i * 2.4
		var far := 23.0 + 3.4 * (i % 6)
		if absf(_middle.x + cos(a) * far - _at[0].x) < 9.0:
			continue  # not where the penguin flies
		all["CloudB"].append(Transform3D(Basis(Vector3.UP, a) * Basis.from_scale(Vector3.ONE * (1.1 + 0.2 * (i % 4))), _middle + Vector3(cos(a) * far, -9.0 + 3.7 * (i % 5), sin(a) * far - 8.0)))
	var first := frame(_off + 7.0)
	all["Rainbow"].append(Transform3D(Basis.from_scale(Vector3.ONE * 0.62), first.origin + Vector3(0, -1.6, 0)))
	return all


func clear_of(s: float, x: float) -> bool:
	return absf(x) < 8.0 or s < from + 26.0 and (absf(x) < 11.0 or x * side < 0.0 and absf(x) < 18.0)
