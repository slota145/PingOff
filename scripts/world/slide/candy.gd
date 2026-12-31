extends SlidePainted
## The land of sweets (docs/references/battle_arena_3.jpg): a sea of pink milk with biscuits and great cakes; on the icing lollipops, canes,
## trees of candy floss, ponds of chocolate, gingerbread houses, dancing gummy bears and a doughnut that rolls about.

const SCENES: Array[String] = ["lollies", "bears", "cupcakes", "house", "grove", "donut", "pond", "canes"]
const LOLLIES: Array[String] = ["Lolly", "LollyBlue", "LollyGreen"]

var _bag: Array[String] = []


func _init() -> void:
	pillar = "Cake"
	pillar_size = 0.5
	gun = "GunCandy"
	ball = "BallCandy"
	cloud = Color("#ffd3e6")
	pillow = Color("#ffd7e8")
	heap = "Cake"
	heap_size = 0.42
	trim = Color("#ff6fb0")
	snow = Color("#fff4f9")
	ground = Color("#ffe6f0")
	bed = Color("#ff9fc6")
	wall = Color("#ea5f9a")
	closer = 2.5
	rough = 0.42
	moods = [
		[Color(0.46, 0.60, 0.98), Color(1.00, 0.85, 0.93), Color(1.00, 0.93, 0.88), 0.74, Color(0.90, 0.80, 0.98)],
		[Color(0.52, 0.38, 0.86), Color(1.00, 0.74, 0.80), Color(1.00, 0.84, 0.76), 0.76, Color(0.86, 0.72, 0.98)],
	]
	sea = [Color(0.96, 0.55, 0.74), Color(1.00, 0.70, 0.82), Color(1.0, 0.94, 0.97)]
	crumbs = Color("#fff0f7")


func scenery(track: SlideTrack, from: float, to: float) -> void:
	audience(track, from, to)
	var r := track.random
	var s := maxf(from, 2.0)
	var side := -1.0 if r.randf() < 0.5 else 1.0
	while s < to - 3.0:
		if _bag.is_empty():
			_bag.assign(SCENES)
			for k in range(_bag.size() - 1, 0, -1):
				var other := r.randi_range(0, k)
				var kept := _bag[k]
				_bag[k] = _bag[other]
				_bag[other] = kept
		_scene(track, _bag.pop_back(), s + 3.0, side)
		if r.randf() < 0.55:  # something tall on the other side frames the way
			by(track, "CottonBlue" if r.randf() < 0.5 else "Lolly", s + r.randf_range(3.0, 8.0), -side, r.randf_range(4.2, 5.6), r.randf_range(0.8, 1.15), 0.2)
		side = -side
		s += r.randf_range(12.0, 17.0)
	_sprinkle(track, from, to)
	_milk(track, from, to)
	plant_all(track, to)


func _scene(track: SlideTrack, what: String, s: float, side: float) -> void:
	var near := calm(track, s, side)
	var r := track.random
	match what:
		"lollies":
			var first := r.randi_range(0, 2)
			for k in 3:
				by(track, LOLLIES[(first + k) % 3], s + k * 1.9, side, [3.4, 5.2, 2.4 if near else 4.4][k], [1.25, 0.85, 0.62][k], r.randf_range(0.1, 0.4))
			if near:
				by(track, "Gumdrops", s + 6.0, side, 2.6, 0.9)
		"bears":
			var many := 3 if near else 2
			for k in many:
				var at := track.beside(s + k * 2.2, side * (track.half_at(s) + (2.2 if near else 4.8) + 0.6 * (k % 2)), 1.0, -side * 0.45)
				_dance(alive(track, ["BearGreen", "BearRed", "BearYellow"][k], at, s + 9.0), k)
			by(track, "Marshmallows", s + 6.6, side, 3.2 if near else 5.2, 1.0, 0.3)
		"cupcakes":
			by(track, "Cupcake", s, side, 4.9, 1.25)
			by(track, "CupcakeCocoa", s + 3.6, side, 3.0 if near else 5.4, 0.8)
		"house":
			by(track, "House", s + 2.0, side, 5.2, 1.15, 0.6)
			by(track, "Cane", s - 1.4, side, 3.0 if near else 4.6, 0.9, 0.2)
			by(track, "Gumdrops", s + 5.0, side, 3.2 if near else 5.2, 0.8)
		"grove":
			for k in 3:
				by(track, "Cotton" if k % 2 else "CottonBlue", s + k * 2.7, side, 3.4 + 1.3 * (k % 2) + (0.0 if near else 1.0), r.randf_range(0.8, 1.25))
		"donut":
			var path := PackedVector3Array()
			for k in 9:
				var u := side * (track.half_at(s) + lerpf(2.6 if near else 4.4, 7.2, k / 8.0))
				var at := track.place(s, u)
				at.y = track.snow_level(s, u) + 1.38
				path.append(at)
			var wheel := alive(track, "Donut", Transform3D(Basis(Vector3.UP, -track.heading(s)), path[0]), s + 6.0)
			_roll(wheel, path, side)
			by(track, "Cane", s + 3.0, side, 5.6, 1.1, 0.2)
		"pond":
			by(track, "Puddle", s, side, 3.9 if near else 5.0, 1.05, 0.0)
			by(track, "Marshmallows", s + 3.2, side, 3.4 if near else 5.4, 1.1, 0.3)
			by(track, "Lolly", s + 2.0, side, 5.8, 0.9, 0.2)
		"canes":
			for k in 2:
				by(track, "Cane", s + k * 0.2, side, 4.2 + 1.3 * k, 1.3 - 0.35 * k, PI if (side > 0.0) == (k == 0) else 0.0)
			by(track, "Gumdrops", s + 2.4, side, 2.8 if near else 4.8, 1.15)


## A gummy bear hops and turns from side to side, soft like jelly.
static func _dance(bear: MeshInstance3D, number: int) -> void:
	var low := bear.position.y + 0.12
	var turn := bear.rotation.y
	var beat := 0.24 + 0.02 * number
	var tween := bear.create_tween().set_loops()
	for way: float in [1.0, -1.0]:
		tween.tween_property(bear, "scale", Vector3(1.16, 0.84, 1.16), beat * 0.5)
		tween.tween_property(bear, "position:y", low + 0.7, beat).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tween.parallel().tween_property(bear, "scale", Vector3(0.92, 1.12, 0.92), beat)
		tween.parallel().tween_property(bear, "rotation:y", turn + 0.5 * way, beat * 2.0)
		tween.tween_property(bear, "position:y", low, beat).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)


## The doughnut rolls towards the ice and back again, its hole always to the penguin.
static func _roll(wheel: MeshInstance3D, path: PackedVector3Array, side: float) -> void:
	var stand := wheel.basis
	var long := path[0].distance_to(path[8])
	var go := func(t: float) -> void:
		var k := clampf(t * 8.0, 0.0, 7.999)
		wheel.position = path[int(k)].lerp(path[int(k) + 1], k - int(k))
		wheel.basis = stand * Basis(Vector3.BACK, -side * t * long / 1.57)
	go.call(0.0)
	var tween := wheel.create_tween().set_loops()
	tween.tween_method(go, 0.0, 1.0, 1.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_method(go, 1.0, 0.0, 1.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


## Sprinkles: big ones on the icing of the banks, thin ones in the glaze of the ice (flat, nothing to run into).
func _sprinkle(track: SlideTrack, from: float, to: float) -> void:
	var r := track.random
	var s := maxf(from, 4.0)
	while s < to:
		for side: float in [-1.0, 1.0]:
			_lay_flat(track, "Crumbs", s + r.randf_range(-1.0, 1.0), side * (track.half_at(s) + r.randf_range(2.6, 4.4)), 0.02)
		_lay_flat(track, "Sprinkles", s, r.randf_range(-0.7, 0.7) * track.half_at(s), 0.012)
		s += 4.5


## Flat on the snow or on the ice, tilted like it.
func _lay_flat(track: SlideTrack, thing: String, s: float, u: float, high: float) -> void:
	var on := func(a: float, b: float) -> Vector3:
		var at := track.place(a, b)
		if absf(b) > track.half_at(a):
			at.y = track.snow_level(a, b)
		return at
	var middle: Vector3 = on.call(s, u)
	var right: Vector3 = ((on.call(s, u + 0.5) as Vector3) - (on.call(s, u - 0.5) as Vector3)).normalized()
	var back: Vector3 = ((on.call(s - 0.8, u) as Vector3) - (on.call(s + 0.8, u) as Vector3)).normalized()
	var up := back.cross(right).normalized()
	put(thing, Transform3D(Basis(right, up, right.cross(up)), middle + up * high))


# --- the sea ---

func _milk(track: SlideTrack, from: float, to: float) -> void:
	var r := track.random
	var s := from
	while s < to:
		for side: float in [-1.0, 1.0]:
			put("Iceberg", afloat(track, s + r.randf_range(0.0, 12.0), side, r.randf_range(7.0, 38.0), r.randf_range(0.7, 1.6), INF))
		s += r.randf_range(34.0, 48.0)
	# a cake like a hill, then a mountain of ice cream, now on the left, now on the right
	for place in every(track, from, to, 104.0, 34.0):
		var side := 1.0 if int(place / 104.0) % 2 else -1.0
		put("Cake", afloat(track, place, side, r.randf_range(6.5, 8.5), 1.15, 0.45))
	for place in every(track, from, to, 104.0, 82.0):
		var side := -1.0 if int(place / 104.0) % 2 else 1.0
		put("IceCream", afloat(track, place, side, r.randf_range(8.0, 11.0), 1.15, r.randf_range(-0.3, 0.5)))


# --- the sky ---

func around() -> Node3D:
	var all := Node3D.new()
	var low := Node3D.new()
	all.add_child(low)
	horizon(low, "FarSweets", [[-40.0, 210.0, 0.0, 1.15], [2.0, 230.0, 0.0, 0.9], [40.0, 210.0, 0.0, 1.2], [80.0, 205.0, 0.0, 1.0], [-80.0, 205.0, 0.0, 1.0]])
	var high := Node3D.new()
	all.add_child(high)
	horizon(high, "Cloud", [[-52.0, 235.0, 66.0, 1.5], [-24.0, 240.0, 84.0, 1.1], [8.0, 240.0, 66.0, 1.3], [34.0, 235.0, 88.0, 1.5], [62.0, 235.0, 62.0, 1.3]])
	return all
