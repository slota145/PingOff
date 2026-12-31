extends SlideMoment
## A long steep hill: rockets push the penguin up to a snowy top, a moment of silence, and down it goes, faster than anywhere else.
## It is a part of the track: its shape is in high(), and SlideTrack._rise() adds it.

const HIGH := 32.0
const CLIMB := 38.0
const TOP := 8.0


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


func s_at(q: float) -> float:
	return clampf(-frame(clampf(q, 0.0, long)).origin.z, from, to)


func pace(q: float) -> float:
	var x := s_at(q) - from
	if x < CLIMB + TOP * 0.5:
		return lerpf(22.0, 8.5, smoothstep(CLIMB * 0.45, CLIMB + TOP * 0.4, x))
	return lerpf(8.5, 37.0, smoothstep(CLIMB + TOP * 0.5, CLIMB + TOP + 40.0, x))


func coins() -> Array[Array]:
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


func view(q: float, u: float, h: float) -> Array[Vector3]:
	var both := super(q, u, h)
	# over the top it already looks down into the valley
	var x := s_at(q) - from
	var peek := smoothstep(CLIMB * 0.75, CLIMB + TOP, x) * (1.0 - smoothstep(CLIMB + TOP + 6.0, CLIMB + TOP + 26.0, x))
	return [both[0] + Vector3(0, 1.1 * peek, 0), both[1] + Vector3(0, -1.2 * peek, 0)]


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
