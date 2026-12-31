extends SlideMoment
## A giant funnel (an idea of the author): rockets push the penguin up to its rim, round and round it goes in smaller and smaller circles, through the hole
## and straight down. One steers while falling, collects coins and lands on a steep piece of ice that leads back to the track.

const TOP := 44.0
const DEEP := 10.0
## The rim, where the ice begins to slope, and the hole.
const RIM := 12.4
const FLAT := 11.6
const HOLE := 1.9
const NECK := 2.0
const ENTER := 10.0
const CENTER := 70.0
const LAND := 9.0

var _center := Vector3.ZERO
var _rim := 0.0
var _neck := 0.0
var _fall := 0.0
var _touch := 0.0


## The inside: how high it is so far from the middle, and how steep.
static func _y(r: float) -> float:
	var x := clampf((FLAT - r) / (FLAT - HOLE), 0.0, 1.0)
	return -DEEP * (0.45 * x * x + 0.55 * pow(x, 5.0))


static func _steep(r: float) -> float:
	var x := clampf((FLAT - r) / (FLAT - HOLE), 0.0, 1.0)
	return DEEP / (FLAT - HOLE) * (0.9 * x + 2.75 * pow(x, 4.0))


func shape() -> void:
	speed = 25.0
	grip = 34.0
	var base: Vector3 = track.place(from, 0.0)
	_center = Vector3(base.x, base.y + TOP, -(from + CENTER))
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var x := 0.0
	while x < CENTER:  # up, and to the side where the funnel begins
		var up_ := _climbed(x / (CENTER - 13.0))
		var here := Vector3(base.x + side * ENTER * smoothstep(0.0, 1.0, x / (CENTER - 14.0)), base.y + TOP * up_, -(from + x))
		var far := (here - _center) * Vector3(1, 0, 1)
		if x > CENTER - 14.0:
			here.y += _y(far.length())
		points.append(here)
		ups.append((Vector3.UP - far.normalized() * _steep(far.length())).normalized() if x > CENTER - 14.0 else Vector3.UP)
		x += 0.3 if x < CENTER - 14.0 else 0.15
	# round and round; at the end it goes over the edge of the hole, right behind the middle
	const LAST := 5.5 * PI
	const EASE := 7.0
	var turned := 0.0
	var l := 0.0
	var begin := 0.98
	while l < EASE:
		turned += cos(lerpf(begin, PI / 2.0, smoothstep(0.0, EASE, l))) * 0.05 / (HOLE - 0.35)
		l += 0.05
	var many := 900
	var a := 0.0
	for k in range(1, many + 1):
		var t := float(k) / many
		a = (LAST - turned) * t
		var r := lerpf(ENTER, HOLE - 0.35, pow(t, 1.25))
		var out := Vector3(side * cos(a), 0, -sin(a))
		var wall_ := r + 0.35 * smoothstep(0.5, 1.0, t)  # where it touches the funnel
		points.append(_center + out * r + Vector3(0, _y(wall_), 0))
		ups.append((Vector3.UP - out * _steep(wall_)).normalized())
	l = 0.0
	var y := points[-1].y
	while l < EASE:
		var turn := lerpf(begin, PI / 2.0, smoothstep(0.0, EASE, l))
		a += cos(turn) * 0.05 / (HOLE - 0.35)
		y -= sin(turn) * 0.05
		l += 0.05
		var out := Vector3(side * cos(a), 0, -sin(a))
		points.append(Vector3(_center.x, y, _center.z) + out * (HOLE - 0.35))
		ups.append(-out)
	var hole := points[-1]
	while y > base.y + LAND:
		y -= 0.15
		points.append(Vector3(hole.x, y, hole.z))
		ups.append(Vector3.FORWARD)
	for k in range(1, 61):
		var b := PI / 2.0 * k / 60.0
		points.append(Vector3(lerpf(hole.x, base.x, k / 60.0), base.y + LAND * (1.0 - sin(b)), hole.z - LAND * (1.0 - cos(b))))
		ups.append(Vector3(0, sin(b), -cos(b)))
	var z := points[-1].z
	while z > -to:
		z = maxf(-to, z - 0.3)
		points.append(Vector3(base.x, base.y, z))
		ups.append(Vector3.UP)
	points = _soft(points, 9)
	ups = _soft(ups, 9)
	var halves := PackedFloat32Array()
	var drop := base.y + TOP - DEEP - NECK
	for i in points.size():
		var p := points[i]
		var far := Vector2(p.x - _center.x, p.z - _center.z).length()
		var wide := ROAD
		if p.y > base.y + 0.5 and -p.z < from + CENTER - 8.0 and p.y > 0.0 and i < 260:
			wide = lerpf(ROAD, 2.2, smoothstep(0.0, 14.0, -p.z - from))
		elif i > 200 and p.y > drop + 3.0:
			wide = lerpf(0.9, 2.2, smoothstep(HOLE, 7.0, far))
		elif p.y > base.y + LAND:
			wide = lerpf(5.4, 0.9, smoothstep(drop - 6.0, drop + 3.0, p.y))
		elif p.y > base.y + 0.05:
			wide = lerpf(ROAD, 5.4, smoothstep(0.0, LAND, p.y - base.y))
		halves.append(wide)
	_line(points, ups, halves)
	_rim = _find(-(from + CENTER - sqrt(RIM * RIM - ENTER * ENTER)) + 0.2)
	for i in _at.size():
		var q := i * long / (_at.size() - 1)
		if _neck == 0.0 and q > _rim + 30.0 and _at[i].y < _center.y - DEEP:
			_neck = q
		if _fall == 0.0 and _neck > 0.0 and _at[i].y < drop - 0.5:
			_fall = q
		if _touch == 0.0 and _fall > 0.0 and _at[i].y < base.y + LAND + 0.6:
			_touch = q
	gaps = [Vector2(_rim + 0.8, _touch)]
	events = [[_rim, "round"], [_neck, "fall"], [_touch + 6.0, "flop"]]


## The hill up there, 0..1.
static func _climbed(t: float) -> float:
	const SOFT := 0.25
	t = clampf(t, 0.0, 1.0)
	var all := 1.0 - SOFT
	return t * t / (2.0 * SOFT) / all if t < SOFT else 1.0 - (1.0 - t) * (1.0 - t) / (2.0 * SOFT) / all if t > 1.0 - SOFT else (t - SOFT / 2.0) / all


func s_at(q: float) -> float:
	if q > _rim and q < _touch + 5.0:
		return from + lerpf(CENTER - 7.0, CENTER + 2.0, (q - _rim) / (_touch + 5.0 - _rim))
	return clampf(-frame(clampf(q, 0.0, long)).origin.z, from, to) if q < _rim else clampf(-frame(clampf(q, 0.0, long)).origin.z, from + CENTER + 2.0, to)


func air(q: float) -> bool:
	return q > _fall and q < _touch


func rockets(q: float) -> bool:
	return q < _rim - 12.0


## The circles get small: not more than two of them in a second.
func limit(q: float) -> float:
	if q < _rim or q > _neck:
		return super(q)
	var far := (frame(q).origin - _center) * Vector3(1, 0, 1)
	return clampf(far.length() * 13.0, 26.0, 62.0)


func pace(q: float) -> float:
	if q < _rim:
		return 27.0
	if q < _neck:
		return lerpf(22.0, 27.0, smoothstep(_rim, _neck, q))
	return lerpf(13.0, 25.0, smoothstep(_neck + 3.0, _touch, q))


func across(q: float, a: float, half_: float) -> Vector2:
	if q > _rim and q < _fall:  # hollow like the funnel
		var r := maxf(HOLE, Vector2(frame(q).origin.x - _center.x, frame(q).origin.z - _center.z).length())
		return Vector2(a * half_, 0.10 + a * a * half_ * half_ / (2.6 * r))
	return Vector2(a * half_, (0.05 if q <= _rim and q > _rim - 9.0 else 0.0) + 0.304 * a * a)


func spin(q: float) -> Vector3:
	return Vector3(0, 0, side * TAU * smoothstep(0.10, 0.62, (q - _fall) / (_touch - _fall)))


func coins() -> Array[Array]:
	var all: Array[Array] = []
	for k in 8:
		all.append([5.0 + k * 7.0, 0.0, 0.0, 1])
	var q := _rim + 5.0
	var k_ := 0
	while q < _neck - 4.0:
		all.append([q, 1.4 * sin(k_ * 0.5) * smoothstep(_neck, _neck - 40.0, q), 0.0, 5 if k_ % (3 if turbo else 9) == 2 else 1])
		q += 5.0
		k_ += 1
	q = _fall + 3.0
	k_ = 0
	while q < _touch - 1.0:  # those in the air want to be steered to
		all.append([q, 2.3 * sin(k_ * 0.45) * side, 0.0, 5 if k_ % 5 == 4 else 1])
		if turbo:
			all.append([q + 1.0, -2.3 * sin(k_ * 0.45) * side, 0.0, 1])
		q += 2.1
		k_ += 1
	for k in 4:
		all.append([_touch + 13.0 + k * 2.6, 0.0, 0.0, 1])
	return all


## The whole spiral stays there.
func tail() -> float:
	return 170.0


func lights() -> Array[Array]:
	return [[0.0, _rim, 0.92, 0.07, false], [_rim - 3.0, _fall - 1.0, 0.95, 0.13, false], [_touch + 1.0, long, 0.92, 0.07, false]]


func rings() -> Array[float]:
	var all: Array[float] = []
	for k in 6:  # one in every half round
		all.append(lerpf(_rim + 6.0, _neck - 3.0, k / 5.0))
	for k in 4:
		all.append(lerpf(_fall, _touch, (k + 0.5) / 4.0))
	return all


func _change() -> void:
	events.append([_touch + 5.0, "bang"])


func view(q: float, u: float, h: float) -> Array[Vector3]:
	var both := super(q, u, h)
	var here := place(q, u, 0.4)
	var rel := here - _center
	var p := clampf((q - _rim) / (_neck - _rim), 0.0, 1.0)
	# above the funnel, it turns with the penguin only a little
	var bowl := _center + Vector3(rel.x * 0.30, lerpf(8.0, 4.0, p), lerpf(12.0, 5.5, smoothstep(0.2, 1.0, p)) + rel.z * 0.25)
	var bowl_look := _center + Vector3(rel.x * 0.55, rel.y * 0.75 - 1.0, rel.z * 0.5)
	var over := smoothstep(_rim - 20.0, _rim + 10.0, q)
	var at := both[0].lerp(bowl, over)
	var look := both[1].lerp(bowl_look, over)
	# after it through the hole
	var out_ := smoothstep(_fall + 9.5, _fall + 18.0, q)  # until then the camera is still in the hole
	var dive := smoothstep(_neck - 16.0, _fall + 1.0, q)
	# always straight ahead, so that left stays left
	var over_ := Vector3(lerpf(here.x, _center.x, lerpf(0.95, 0.5, out_)), here.y + 6.8, here.z + lerpf(-0.8, 3.0, out_))
	at = at.lerp(over_, dive)
	look = look.lerp(over_ + Vector3(0, -11.8, -3.4), dive)
	var out := smoothstep(_touch - 7.0, _touch + 13.0, q)
	return [at.lerp(both[0] + Vector3(0, 1.0, 0) * (1.0 - out), out), look.lerp(both[1], out)]


func tint(q: float, usual: Color, _a := 0.0) -> Color:
	if q < _rim:
		return usual
	return track.theme_at(from).pillow.lerp(usual, smoothstep(_touch + 12.0, long - 2.0, q))


func others() -> Array[Callable]:
	return [_cone.bind(0), _cone.bind(1)]


## The funnel itself: inside, rim and outside, turned round its middle. In two halves.
func _cone(box: Array, part: int) -> void:
	var bed: Color = track._tint(from, &"bed")
	var wall: Color = track._tint(from, &"wall")
	var trim: Color = track._tint(from, &"trim")
	var profile: Array[Array] = []  # radius, height, colour, ice, goes down for the road
	profile.append([HOLE, -DEEP - NECK, bed, 1.0, false])
	var many := 16
	for k in many + 1:
		var r := lerpf(HOLE, FLAT, pow(float(k) / many, 1.35))
		profile.append([r, _y(r), bed, 1.0, false])
	for point: Array in [[RIM, 0.0, bed, 1.0], [RIM, 0.0, wall, 0.6], [RIM + 0.10, 0.45, wall, 0.6], [RIM + 0.10, 0.45, trim, -1.0], [RIM + 0.15, 0.72, trim, -1.0], [RIM + 0.35, 0.84, trim, -1.0],
			[RIM + 0.58, 0.72, trim, -1.0], [RIM + 0.64, 0.45, trim, -1.0], [RIM + 0.64, 0.45, wall, 0.6]]:
		profile.append(point + [true])
	profile.append([RIM + 0.55, -0.45, wall, 0.6, false])
	for k in range(many, -1, -1):
		var r := lerpf(HOLE, FLAT, pow(float(k) / many, 1.35))
		var lean_ := atan(_steep(r))
		profile.append([r + 0.45 * sin(lean_), _y(r) - 0.45 * cos(lean_), wall, 0.6, false])
	profile.append([HOLE + 0.45, -DEEP - NECK, wall, 0.6, false])
	profile.append([HOLE, -DEEP - NECK, wall, 0.6, false])
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_custom_format(0, SurfaceTool.CUSTOM_RGBA8_UNORM)
	const AROUND := 40
	var light: Color = track.theme_at(from).glow(track, from, 0.0) + Color(0.17, 0.19, 0.22)
	var road := atan2(side * ENTER, sqrt(RIM * RIM - ENTER * ENTER))  # where the way comes in, reckoned like a below
	for j in AROUND + 1:
		var a := PI * part + PI * j / AROUND
		var out := Vector3(sin(a), 0, cos(a))
		var open := 1.0 - smoothstep(0.24, 0.36, absf(angle_difference(a, road)))
		for i in profile.size():
			var point := profile[i]
			var color: Color = point[2]
			if i <= many + 1:  # a white band winds down
				color = color.lerp(wall, 0.85 * smoothstep(0.35, 0.65, 0.5 + 0.5 * sin(a * 2.0 * side + sqrt(maxf(0.0, float(point[0]))) * 7.0)))
			var kind_: float = point[3]
			tool.set_color(Color(color.r, color.g, color.b, maxf(0.0, kind_)))
			tool.set_uv(Vector2(float(point[0]), a * RIM))
			tool.set_custom(0, Color(light.r, light.g, light.b, 1.0 if kind_ < 0.0 else 0.0))
			tool.add_vertex(_center + out * float(point[0]) + Vector3(0, float(point[1]) * (1.0 - open if point[4] else 1.0), 0))
	var width := profile.size()
	for j in AROUND:
		for i in width - 1:
			var p := j * width + i
			for k: int in [p, p + 1, p + width, p + 1, p + width + 1, p + width]:
				tool.add_index(k)
	tool.generate_normals()
	box.append(tool.commit_to_arrays())


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"Tower": [], "Flag": [], "Boost": [], "Heap": []}
	var base := _at[0].y - 1.5
	for x: float in [18.0, 27.0, 36.0, 45.0, 54.0]:
		var here := frame(_find(-(from + x)))
		all["Tower"].append(Transform3D(Basis.from_scale(Vector3(1.0, here.origin.y - base - 1.7, 1.0)), Vector3(here.origin.x, base, here.origin.z)))
	for k in 4:
		var a := PI / 4.0 + PI / 2.0 * k
		var out := Vector3(sin(a), 0, cos(a)) * 12.6
		all["Tower"].append(Transform3D(Basis.from_scale(Vector3(1.1, TOP + 1.0, 1.1)), Vector3(_center.x + out.x, base, _center.z + out.z)))
	for k in 6:
		all["Boost"].append(on(5.0 + k * 9.0, 0.0))
	for k in 12:
		var a := TAU * k / 12.0 + 0.2
		var road := atan2(side * ENTER, sqrt(RIM * RIM - ENTER * ENTER))
		if absf(angle_difference(a, road)) > 0.45:
			all["Flag"].append(Transform3D(Basis.IDENTITY, _center + Vector3(sin(a), 0, cos(a)) * (RIM + 0.4) + Vector3(0, 0.8, 0)))
	for way: float in [-1.0, 1.0]:  # something soft where one comes down
		for k in 4:
			all["Heap"].append(Transform3D(Basis(Vector3.UP, k * 1.3 + way), Vector3(_center.x + way * (6.6 + 0.9 * (k % 2)), base + 0.6, _center.z + 1.0 - k * 3.4)))
	return all


func clear_of(_s: float, x: float) -> bool:
	return absf(x) < 13.5
