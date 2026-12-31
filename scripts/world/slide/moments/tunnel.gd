extends SlideMoment
## A tunnel of ice with crystals that glow. The ice goes round nearly to the top: the finger takes the penguin up the walls, where the coins are.

const R := 3.75
## The angle of the edge of the ice from below.
const AROUND := 2.42
const EASE := 15.0
const HOOPS := 6.0


func shape() -> void:
	speed = 27.0
	var ground: Vector3 = track.place(from, 0.0)
	var points := PackedVector3Array()
	var ups := PackedVector3Array()
	var halves := PackedFloat32Array()
	var many := int((to - from) * 3.0)
	for k in many + 1:
		var t := float(k) / many
		var calm := smoothstep(0.0, 0.2, t) * (1.0 - smoothstep(0.8, 1.0, t))
		points.append(Vector3(ground.x + side * 4.2 * sin(t * TAU * 1.5) * calm, ground.y + 1.5 * (1.0 - cos(t * TAU * 2.0)) * calm, -lerpf(from, to, t)))
		ups.append(Vector3.UP)
		halves.append(ROAD)
	_line(points, ups, halves)


## 0 = flat ice, 1 = a tube.
func _closed(q: float) -> float:
	return smoothstep(0.0, EASE, q) * (1.0 - smoothstep(long - EASE, long, q))


func across(q: float, a: float, half_: float) -> Vector2:
	var part := _closed(q)
	var angle := a * AROUND
	return super(q, a, half_).lerp(Vector2(R * sin(angle), R * (1.0 - cos(angle))), part)


func columns() -> int:
	return 23


## Every hoop has its colour, and its light lies on the ice round it.
func shine(q: float) -> Color:
	var k := roundf((q - 10.0) / HOOPS)
	var near := 1.0 - smoothstep(0.4, 3.0, absf(q - 10.0 - k * HOOPS))
	return Color.from_hsv(fposmod(k * 0.17 + 0.52, 1.0), 0.75, 0.85) * near * _closed(q) * 0.55


func pace(q: float) -> float:
	return lerpf(21.0, 33.0, smoothstep(0.0, 0.8, q / long))


func coins() -> Array[Array]:
	var all: Array[Array] = []
	var many := int((long - 12.0) / 3.0)
	for k in many:
		all.append([5.0 + k * 3.0, 2.9 * sin(k * 0.30) * smoothstep(0.0, 5.0, k), 0.0, 5 if k % 12 == 11 else 1])
		if turbo:  # a second row winds round the other way
			all.append([6.5 + k * 3.0, -2.9 * sin((k + 0.5) * 0.30) * smoothstep(0.0, 5.0, k), 0.0, 5 if k % 12 == 5 else 1])
	return all


func tail() -> float:
	return 48.0


## Every hoop.
func rings() -> Array[float]:
	var all: Array[float] = []
	var q := 10.0
	while q < long - 9.0:
		all.append(q)
		q += HOOPS
	return all


func _change() -> void:
	events = [[long - 7.0, "bang"]]


func view(q: float, u: float, _h: float) -> Array[Vector3]:
	var back := frame(q - 5.6)
	var ahead := frame(q + 6.0)
	var part := _closed(q)
	var here := place(q, u) - frame(q).origin
	return [back.origin + Vector3(lerpf(u * 0.7, here.x * 0.22, part), 2.95 + 0.25 * part, 0),
			ahead.origin + Vector3(lerpf(u * 0.55, here.x * 0.45, part), lerpf(0.6, 1.5 + here.y * 0.22, part), 0)]


func sway(q: float, u: float) -> float:
	return u / ROAD * 0.45 * _closed(q)


func props() -> Dictionary[String, Array]:
	var all: Dictionary[String, Array] = {"HoopA": [], "HoopB": []}
	var q := 10.0
	var k := 0
	while q < long - 9.0:
		var here := frame(q)
		all["HoopA" if k % 2 else "HoopB"].append(Transform3D(here.basis, here.origin + here.basis.y * R))
		q += HOOPS
		k += 1
	return all


func clear_of(_s: float, x: float) -> bool:
	return absf(x) < 10.5
