extends SlideMoment
## The way splits in two: on the left calmly on under the sky, on the right through a gate into quite another place (slide_inside.gd), with ramps
## and more coins. Four pieces, each a way of its own that the penguin takes one after another: "split" (this is the one the track knows), then "left"
## or "right", then "join". Where one ends the next begins in the same place, so nobody sees the change.

## Metres of the track that the pieces take, and how far the middles of the two ways are from the middle where they part.
const SPLIT := 24.0
const JOIN := 20.0
const HALVE := 4.4
## How high above the usual ice it all lies.
const HIGH := 2.7
## Inside of the halls: half of the width, and how far away the other way has to be.
const ROOM := 8.4
const APART := 17.2
## A ramp and the flight behind it: metres along the way.
const RAMP := 5.0
const FLIGHT := 14.0
const LIFT := 1.25

var role := "split"
## The metres of the track this piece takes.
var s0 := 0.0
var s1 := 0.0
var before: SlideMoment
var left: SlideMoment
var right: SlideMoment
var join: SlideMoment
## The hall: from and to in q, only on the right.
var hall := Vector2.ZERO
## Where the ramps begin (q), only on the right.
var ramps: Array[float] = []
## In a cave the other place is behind the wall of the cave.
var deep := false
var _chosen := 1.0
## The flight behind a ramp with turbo.
var _far := FLIGHT


func shape() -> void:
	deep = track.theme_at(from).id == "cave"
	s0 = from
	s1 = from + SPLIT
	left = _piece("left", s1, to - JOIN)
	right = _piece("right", s1, to - JOIN)
	join = _piece("join", to - JOIN, to)
	left.before = self
	right.before = self
	_wide()
	left.lay()
	right.lay()
	join.lay()
	right.find_hall()


func _piece(what: String, begin: float, end: float) -> SlideMoment:
	var one: SlideMoment = (get_script() as GDScript).new()
	one.kind = kind
	one.role = what
	one.track = track
	one.from = from
	one.to = to
	one.s0 = begin
	one.s1 = end
	one.middle = middle
	one.deep = deep
	return one


func parts() -> Array[SlideMoment]:
	return [self, left, right, join]


func lay() -> void:
	if role == "join":
		_wide()
	else:
		_road()


## The wide piece: it opens before the ways part, and closes where they meet.
func _wide() -> void:
	speed = 17.0
	grip = 26.0
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var many := int((s1 - s0) * 3.0)
	for k in many + 1:
		var s := lerpf(s0, s1, float(k) / many)
		var open := _open(s)
		var up := smoothstep(0.0, 0.92, (s - s0) / (s1 - s0)) if role == "split" else 1.0 - smoothstep(0.08, 1.0, (s - s0) / (s1 - s0))
		points.append(Vector3(middle, track.place(s, 0.0).y * (1.0 - up) + _level() * up, -s))
		ups.append(Vector3.UP)
		halves.append(lerpf(ROAD, HALVE + ROAD, open))
	_line(points, ups, halves)


## How far the wide piece is open: 0 = like the track, 1 = room for both ways.
func _open(s: float) -> float:
	return smoothstep(0.10, 0.80, (s - s0) / (s1 - s0)) if role == "split" else 1.0 - smoothstep(0.20, 0.90, (s - s0) / (s1 - s0))


func _level() -> float:
	return track.place(from, 0.0).y * 0.5 + track.place(to, 0.0).y * 0.5 + HIGH


## Metres to the right of the middle of the track.
func _aside(s: float) -> float:
	var t := clampf((s - s0) / (s1 - s0), 0.0, 1.0)
	var bump := sin(PI * t)
	bump *= bump
	if role == "left":
		return -HALVE + ((0.6 if deep else -1.6) + 0.9 * sin(TAU * 2.0 * t)) * bump
	return HALVE + ((37.0 if deep else 25.0) + 1.6 * sin(TAU * 2.0 * t)) * bump


func _road() -> void:
	speed = 16.5
	grip = 26.0
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var many := int((s1 - s0) * 3.0)
	for k in many + 1:
		var s := lerpf(s0, s1, float(k) / many)
		var t := float(k) / many
		var bump := sin(PI * t) * sin(PI * t)
		var up := (-1.1 + 0.4 * sin(TAU * 3.0 * t)) * bump if role == "left" else 0.45 * sin(TAU * 2.0 * t) * bump
		points.append(Vector3(middle + _aside(s), _level() + up, -s))
		ups.append(Vector3.UP)
		halves.append(ROAD)
	_line(points, ups, halves)


## The hall is where the two ways are far enough from each other; two ramps in it.
func find_hall() -> void:
	var begin := -1.0
	var end := 0.0
	for i in _at.size():
		var at := _at[i]
		var apart := at.x - middle - (6.6 if deep else (head_left(-at.z) - middle))
		if apart > (ROOM if deep else APART):
			end = i * long / (_at.size() - 1)
			begin = end if begin < 0.0 else begin
	hall = Vector2(begin, end)
	var room := end - begin
	for part: float in [0.22, 0.62]:
		var q := begin + room * part
		ramps.append(q)
		gaps.append(Vector2(q + RAMP + 0.6, q + RAMP + FLIGHT - 4.0))
		events.append([q + RAMP, "hop"])
		events.append([q + RAMP + FLIGHT, "land"])
	_far = clampf(minf(ramps[1] - ramps[0], end - ramps[1]) - RAMP - 4.0, FLIGHT, 30.0)
	events.append([begin - 1.0, "inside"])
	events.append([end + 1.0, "outside"])
	events.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


func head_left(s: float) -> float:
	return middle + (before as SlideMoment).left._aside(s)


# --- the ride ---

func s_at(q: float) -> float:
	return lerpf(s0, s1, clampf(q / long, 0.0, 1.0))


## Straight on where a piece has ended: the pieces are straight there.
func frame(q: float) -> Transform3D:
	if q < 0.0 and role != "split":
		var first := super(0.0)
		first.origin += first.basis.z * -q
		return first
	if q > long and role != "join":
		var last := super(long)
		last.origin -= last.basis.z * (q - long)
		return last
	return super(q)


## The narrow ways begin a little under the wide pieces, so nobody sees a crack.
func pieces() -> Array[Vector2]:
	var all := super()
	if role == "left" or role == "right":
		all[0].x = -0.7
		all[-1].y = long + 0.7
	return all


## Where the ways part the ice is already hollow twice.
func across(q: float, a: float, wide: float) -> Vector2:
	var usual := 0.304 * a * a
	if role == "left" or role == "right":
		return Vector2(a * wide, usual)
	var twice := smoothstep(long - 9.0, long - 1.0, q) if role == "split" else 1.0 - smoothstep(1.0, 9.0, q)
	if twice <= 0.0:
		return Vector2(a * wide, usual)
	var own := (absf(a * wide) - HALVE) / ROAD
	return Vector2(a * wide, lerpf(usual, 0.304 * minf(own * own, 1.0), twice))


func columns() -> int:
	return 25 if role in ["split", "join"] else 13


## Nobody can run into the snow where the ways part: it pushes to the side one is on.
func guide(q: float, u: float) -> float:
	if role != "split" or q < long - 13.0:
		return u
	if q < long - 12.0 or signf(u) * _chosen < 0.0 and absf(u) > 0.02:
		_chosen = 1.0 if u >= 0.0 else -1.0
	var least := 1.25 * smoothstep(long - 13.0, long - 1.0, q)
	return _chosen * maxf(absf(u), least / half(q) * ROAD)


## The piece that comes next for who is here.
func next(u: float) -> SlideMoment:
	match role:
		"split":
			return right if u >= 0.0 else left
		"left", "right":
			return before.join
	return null


## The same place to the side, counted on this piece: x = metres from the middle of the track.
func aside_of(x: float) -> float:
	match role:
		"left":
			return clampf(x + HALVE, -ROAD, ROAD)
		"right":
			return clampf(x - HALVE, -ROAD, ROAD)
	return clampf(x / (HALVE + ROAD) * ROAD, -ROAD, ROAD)


## The place to the side where this piece ends, in metres from the middle of the track.
func x_at_end(u: float) -> float:
	return u + HALVE * (-1.0 if role == "left" else 1.0) if role in ["left", "right"] else u / ROAD * (HALVE + ROAD)


## The same two for who follows: from the beginning of this piece back to the end of the one before.
func x_at_begin(u: float) -> float:
	return x_at_end(u)


func back(x: float) -> float:
	return aside_of(x)


func _flight() -> float:
	return _far if turbo else FLIGHT


func _change() -> void:
	for event in events:
		if event[1] == "land":
			event[0] += _far - FLIGHT
			event[1] = "bang"


func lights() -> Array[Array]:
	if role != "right":
		return [[0.0, long, 0.92, 0.07, false]]
	var all: Array[Array] = []
	var begin := 0.0
	for at in ramps:
		all.append([begin, at, 0.92, 0.07, false])
		begin = at + RAMP + _far
	all.append([begin, long, 0.92, 0.07, false])
	return all


func rings() -> Array[float]:
	var all: Array[float] = []
	if role == "left":
		for k in 7:
			all.append(6.0 + k * (long - 12.0) / 6.0)
	for at in ramps:
		for k in 4:
			all.append(at + RAMP + _far * (0.15 + 0.23 * k))
	return all


## How high the penguin is on a ramp and behind it.
func lift(q: float) -> float:
	for at in ramps:
		if q > at and q < at + RAMP:
			return LIFT * pow((q - at) / RAMP, 1.5)
		if q >= at + RAMP and q < at + RAMP + _flight():
			var t := (q - at - RAMP) / _flight()
			return LIFT * (1.0 - t) + (13.5 if turbo else 7.2) * t * (1.0 - t)
	return 0.0


func air(q: float) -> bool:
	return lift(q) > 0.05 and ramps.any(func(at: float) -> bool: return q > at + RAMP and q < at + RAMP + _flight())


## A somersault over the gap.
func spin(q: float) -> Vector3:
	for i in ramps.size():
		var t := (q - ramps[i] - RAMP) / _flight()
		var round_ := TAU * (2.0 if turbo else 1.0)
		if t > 0.0 and t < 1.0:
			return Vector3(-round_ * smoothstep(0.1, 0.85, t), 0, 0) if i == 0 else Vector3(0, 0, round_ * smoothstep(0.1, 0.85, t))
	return Vector3.ZERO


func view(q: float, u: float, _h: float) -> Array[Vector3]:
	var x := across(q, clampf(u / ROAD, -1.0, 1.0), half(clampf(q, 0.0, long))).x
	# close to the places where the pieces meet the camera keeps to the penguin, not to the middle of a way
	var near := 1.0
	match role:
		"split":
			near = smoothstep(4.0, long - 2.0, q)
		"join":
			near = 1.0 - smoothstep(2.0, long - 4.0, q)
		_:
			near = maxf(1.0 - smoothstep(0.0, 14.0, q), smoothstep(long - 14.0, long, q))
	var back := frame(q - 5.0)
	var ahead := frame(q + 5.5)
	var up := lift(q)
	return [back.origin + Vector3(0, 2.95 + 0.55 * up, 0) + back.basis.x * x * lerpf(0.6, 1.0, near), ahead.origin + Vector3(0, 0.6 + 0.45 * up, 0) + ahead.basis.x * x * lerpf(0.45, 1.0, near)]


func inside(q: float) -> float:
	return smoothstep(hall.x - 3.0, hall.x + 4.0, q) * (1.0 - smoothstep(hall.y - 16.0, hall.y - 3.0, q)) if role == "right" else 0.0


# --- what lies there ---

func coins() -> Array[Array]:
	var all: Array[Array] = []
	match role:
		"split":
			for k in 3:
				all.append([4.0 + k * 2.4, 0.0, 0.0, 1])
			for k in 4:
				for way: float in [-1.0, 1.0]:
					all.append([12.5 + k * 2.6, way * lerpf(0.7, 2.0, (k + 1) / 4.0), 0.0, 1])
		"left":
			for k in 14:
				var q := 6.0 + k * (long - 14.0) / 13.0
				all.append([q, 1.5 * sin(q * 0.16), 0.0, 5 if turbo and k % 3 == 1 else 1])
				if turbo:
					all.append([q + 2.0, -1.5 * sin(q * 0.16), 0.0, 1])
			all.append([long - 6.0, 0.0, 0.0, 0])  # 0 = a heart
		"right":
			var q := 4.0
			var k := 0
			while q < long - 4.0:
				if ramps.any(func(at: float) -> bool: return q > at - 1.0 and q < at + RAMP + _flight() + 1.0):
					q += 0.8
					continue
				all.append([q, 2.1 * sin(q * 0.21), 0.0, 5 if k % 9 == 8 else 1])
				q += 2.1
				k += 1
			for at in ramps:
				var many := 13 if turbo else 7
				for i in many:
					var there := at + RAMP + _flight() * (i + 0.7) / (many + 0.6)
					all.append([there, 0.0, lift(there), 5 if i in [2, 3] or turbo and i % 3 == 0 else 1])
		"join":
			for k in 4:
				all.append([4.0 + k * 3.4, 0.0, 0.0, 1])
	return all


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"Flag": [], "Tower": [], "SignLeft": [], "SignRight": [], "Nose": [], "ForkRamp": []}
	if role != "split":
		return all
	var foot := _level() - HIGH - 1.4
	for way: float in [-1.0, 1.0]:
		var at := on(15.5, way * ROAD)
		all["SignLeft" if way < 0.0 else "SignRight"].append(Transform3D(Basis(Vector3.UP, -way * 0.22).scaled(Vector3.ONE * 1.25), at.origin + Vector3(way * 2.1, -0.6, 0)))
	for way: float in [-1.0, 1.0]:  # the first pair, for who comes fast
		var early: Transform3D = track.beside(from - 42.0, way * (ROAD + 1.9))
		all["SignLeft" if way < 0.0 else "SignRight"].append(Transform3D(Basis(Vector3.UP, -way * 0.22).scaled(Vector3.ONE * 1.25), early.origin - Vector3(0, 0.3, 0)))
	all["Nose"].append(Transform3D(Basis.IDENTITY, Vector3(middle, _level(), -s1)))
	all["Nose"].append(Transform3D(Basis(Vector3.UP, PI), Vector3(middle, _level(), -join.s0)))
	for part: SlideMoment in parts():
		var q := 7.0
		while q < part.long - 1.0:
			var here := part.frame(q)
			var in_hall: bool = part.role == "right" and q > part.hall.x - 1.0 and q < part.hall.y + 1.0
			var x := here.origin.x - middle
			if not in_hall and here.origin.y - foot > 1.6:
				for place_: float in ([-HALVE, HALVE] if part.role in ["split", "join"] and part.half(q) > 6.0 else [0.0]):
					all["Tower"].append(Transform3D(Basis(Vector3.UP, -atan2(here.basis.z.x, here.basis.z.z)).scaled_local(Vector3(1.0, here.origin.y - foot - 0.7, 1.0)), Vector3(middle + x + place_, foot, here.origin.z)))
			q += 10.0
	q_flags(all)
	for at in right.ramps:
		all["ForkRamp"].append(right.on(at, 0.0))
	return all


func q_flags(all: Dictionary[String, Array]) -> void:
	var q := 8.0
	while q < left.long - 4.0:
		for way: float in [-1.0, 1.0]:
			all["Flag"].append(left.on(q, 0.0) * Transform3D(Basis.IDENTITY, Vector3(way * (ROAD + 0.5), 0.75, 0)))
		q += 13.0


func furnish(theme: SlideTheme) -> void:
	SlideInside.build(track, theme, right)


## Everything between the outer edge of the left way and the far wall of the hall.
func clear_of(s: float, x: float) -> bool:
	if s < s1 or s > join.s0:
		return absf(x) < 12.0
	if deep:
		return absf(x) < 7.0 or x > 0.0
	return x > left._aside(s) - 6.6 and x < maxf(right._aside(s), maxf(right._aside(s - 10.0), right._aside(s + 10.0))) + 13.0


## Is this point in the hall? (The cave has no wall there.)
func in_hall(at: Vector3) -> bool:
	var s := -at.z
	if s < right.s0 or s > right.s1 or at.y > _level() + 9.0:
		return false
	for step: float in [-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0]:
		var there := s + step
		if there > right.s_at(right.hall.x + 0.5) and there < right.s_at(right.hall.y - 0.5) and Vector2(middle + right._aside(there), there).distance_to(Vector2(at.x, s)) < 10.6 and at.x - middle > 4.5:
			return true
	return false
