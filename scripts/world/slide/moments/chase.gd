extends SlideMoment
## Away from the giant ball! It waits on a mound beside the way, and when the penguin has passed, it drops onto the ice and rolls after it (slide_chase.gd).
## Arrows make the penguin faster, small drifts slow it down. Seen from farther back, over the ball, so that both are in the picture.

## Where the mound is, and from where on the ball rolls behind the penguin.
const MOUND := 20.0
const AWAY := 8.8
const LAND := 33.0
const FIRST := 40.0
const GAP := 13.0
## The ball bursts when the penguin is so many metres before the end.
const REST := 15.0
const WIDE := 4.6
const HIGH := 4.4

## The arrows and the drifts: x = metres along the way, y = to the side.
var arrows: Array[Vector2] = []
var drifts: Array[Vector2] = []


## The ball wants to play its own game.
func wild() -> bool:
	return false


func shape() -> void:
	speed = 17.0
	grip = 30.0
	var begin: Vector3 = track.place(from, 0.0)
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var many := int((to - from) * 3.0)
	for k in many + 1:
		var t := float(k) / many
		var calm := smoothstep(0.0, 0.22, t) * (1.0 - smoothstep(0.78, 1.0, t))
		# up a little at first, and then down and down
		var up := HIGH * smoothstep(0.0, 0.16, t) * (1.0 - smoothstep(0.10, 1.0, t))
		points.append(Vector3(begin.x + side * WIDE * sin(t * TAU * 1.5) * calm, begin.y + up, -lerpf(from, to, t)))
		ups.append(Vector3.UP)
		halves.append(ROAD)
	_line(points, ups, halves)
	var quick := clampf(track.pace(from) / 21.0, 1.0, 1.7)  # more room between them for who is fast
	var q := FIRST
	var way := side
	while q < long - REST - 6.0:
		arrows.append(Vector2(q, way * 1.9))
		drifts.append(Vector2(q + 1.5, -way * 1.7))
		way = -way
		q += GAP * quick


## The last metres where the penguin can still be caught.
func late() -> float:
	return long - REST - 34.0


## Where the ball waits (its middle), if its radius is so big.
func waiting(big: float) -> Vector3:
	var at := frame(MOUND)
	return Vector3(at.origin.x + side * AWAY, _foot() + 3.25 + big, at.origin.z)


func _foot() -> float:
	return track.place(from, 0.0).y - 0.4


func coins() -> Array[Array]:
	var all: Array[Array] = []
	for k in 6:
		all.append([5.0 + k * 3.4, 0.0, 0.0, 1])
	for i in arrows.size():  # the coins lead onto the arrows
		var here := arrows[i]
		var last := arrows[i - 1].y if i > 0 else 0.0
		for k in 4:
			all.append([here.x - 6.6 + k * 2.2, lerpf(last, here.y, smoothstep(0.0, 1.0, minf(1.0, (k + 1) / 3.0))), 0.0, 1])
		all.append([here.x + 3.4, here.y, 0.0, 5 if i % 2 == 1 else 1])
	return all


func view(q: float, u: float, h: float) -> Array[Vector3]:
	var near := super(q, u, h)
	var far := smoothstep(MOUND - 7.0, LAND + 3.0, q) * (1.0 - smoothstep(long - REST + 6.0, long + 0.0, q))
	if far <= 0.0:
		return near
	var back := frame(q - 10.6)
	var ahead := frame(q + 5.0)
	return [near[0].lerp(back.origin + Vector3(0, 11.0, 0) + back.basis.x * u * 0.35, far), near[1].lerp(ahead.origin + Vector3(0, -0.2, 0) + ahead.basis.x * u * 0.35, far)]


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"Boost": [], "Bump": [], "Ledge": [], "Tower": [], "Flag": []}
	for one in arrows:
		all["Boost"].append(on(one.x, one.y))
	for one in drifts:
		all["Bump"].append(on(one.x, one.y))
	var wait := waiting(0.0)
	all["Ledge"].append(Transform3D(Basis(Vector3.UP, side), Vector3(wait.x, _foot(), wait.z)))
	var q := 12.0
	while q < long - 14.0:
		var here := frame(q)
		var high := here.origin.y - _foot() - 0.7
		if high > 1.0:
			all["Tower"].append(Transform3D(Basis.from_scale(Vector3(1.0, high, 1.0)), Vector3(here.origin.x, _foot() - 0.5, here.origin.z)))
		q += 11.0
	q = 6.0
	while q < long - 4.0:
		for way: float in [-1.0, 1.0]:
			if q > MOUND + 14.0 or way != side:
				all["Flag"].append(on(q, 0.0) * Transform3D(Basis.IDENTITY, Vector3(way * (ROAD + 0.5), 0.75, 0)))
		q += 13.0
	return all


func clear_of(s: float, x: float) -> bool:
	return absf(x) < 10.5 or x * side > 0.0 and x * side < 14.0 and absf(s - from - MOUND) < 8.0
