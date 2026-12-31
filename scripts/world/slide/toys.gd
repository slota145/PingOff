extends SlidePainted
## The room with the toys (docs/references/slide_worlds.jpg on the right): the ice runs over a wooden floor between blocks, crayons and a great teddy bear,
## a train goes round on its rails and beyond everything stand the walls with windows and shelves. In the way stand robots of tin: after a bump one
## spins round and marches away (Hatchling). Two rows of dominoes fall along the way and throw coins on it (slide.gd: _dominoes()).

const SCENES: Array[String] = ["blocks", "crayons", "ball", "top", "bricks", "rabbit", "drum", "house"]
## Metres of the climate where three arches of the wooden rainbow begin.
const BOWS: Array[float] = [64.0, 214.0]
const RAILS := 44.0

var _bag: Array[String] = []


func _init() -> void:
	pillar = "BlocksA"
	pillar_size = 1.6
	gun = "GunToys"
	ball = "BallToys"
	chasm = "Rift"
	chasm_color = Color("#a06cff")
	pillow = Color("#ffe07a")
	heap = "Teddy"
	heap_size = 1.2
	trim = Color("#ef5350")
	snow = Color("#f6f9ff")
	ground = Color("#e0ad70")
	rim = Color("#d9a464")
	bed = Color("#9fdcf5")
	wall = Color("#6bb4e6")
	closer = 3.0
	dry = true
	arches = [Vector2(BOWS[0], BOWS[0] + 15.0), Vector2(BOWS[1], BOWS[1] + 15.0)]
	surprises = [116.0]
	surprise = "dominoes"
	visitor = "robot"
	rough = 0.55
	fog_begin = 60.0
	fog_end = 168.0
	moods = [
		[Color(1.00, 0.95, 0.80), Color(0.99, 0.89, 0.68), Color(1.00, 0.95, 0.86), 0.74, Color(0.86, 0.84, 0.98)],
		[Color(1.00, 0.84, 0.74), Color(0.99, 0.78, 0.60), Color(1.00, 0.88, 0.76), 0.74, Color(0.90, 0.78, 0.96)],
	]
	sea = [Color(0.86, 0.66, 0.42), Color(0.92, 0.74, 0.50), Color(1.0, 0.94, 0.84)]
	quick = 0.5
	crumbs = Color("#ffcf4a")


func scenery(track: SlideTrack, from: float, to: float) -> void:
	audience(track, from, to)
	ground_floor(track, from, to, 1)
	var r := track.random
	for begin in BOWS:
		for place in every(track, from, to, 9999.0, begin):
			for k in 3:
				var at := place + k * 7.5
				put(["BowA", "BowB", "BowC"][k], Transform3D(Basis(Vector3.UP, -track.heading(at)) * Basis.from_scale(HIGHER), track.place(at, 0.0)))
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
		if calm(track, s + 7.0, -side, 5.0):
			by(track, ["BlocksA", "Bricks", "Crayons"][r.randi_range(0, 2)], s + 7.0, -side, r.randf_range(3.2, 4.2), r.randf_range(0.65, 0.9), r.randf_range(-0.4, 0.5))
		side = -side
		s += r.randf_range(12.0, 16.0)
	_floor_things(track, from, to)
	plant_all(track, to)


func _scene(track: SlideTrack, what: String, s: float, side: float) -> void:
	var out := 2.8 if calm(track, s, side) else 4.4
	match what:
		"blocks":
			by(track, "BlocksA", s, side, out + 0.3, 1.0, 0.4)
			by(track, "Bricks", s + 3.6, side, out + 0.4, 0.8, 0.2)
		"house":
			by(track, "BlocksB", s, side, out + 0.7, 1.15, 0.5)
			by(track, "BlocksA", s + 3.8, side, out + 0.4, 0.65, 0.1)
		"crayons":
			by(track, "Crayons", s, side, out + 0.7, 1.2, 0.3)
			by(track, "Rings", s + 3.6, side, out + 0.2, 0.75, 0.0)
		"ball":
			_bounce(track, track.beside(s + 1.0, side * (track.half_at(s) + out + 0.4), 0.85, 0.0), s + 9.0)
			by(track, "BlocksA", s + 4.2, side, out + 0.4, 0.75, 0.3)
		"top":
			_spin(track, track.beside(s + 1.0, side * (track.half_at(s) + out + 0.3), 1.0, 0.0), s + 9.0)
			by(track, "Crayons", s + 4.4, side, out + 0.7, 0.9, -0.3)
		"bricks":
			by(track, "Bricks", s, side, out + 0.5, 1.1, 0.5)
			_balloons(track, track.beside(s + 3.2, side * (track.half_at(s) + out), 1.0, 0.0), s + 10.0)
		"rabbit":
			by(track, "Rabbit", s, side, out + 0.2, 1.1, 0.5)
			by(track, "BlocksA", s + 3.0, side, out + 0.6, 0.7, 0.2)
		"drum":
			by(track, "Drum", s, side, out + 0.2, 1.05, 0.3)
			by(track, "Rings", s + 2.6, side, out + 0.3, 0.8, 0.0)


func _bounce(track: SlideTrack, at: Transform3D, to: float) -> void:
	var node := alive(track, "Ball", at, to)
	node.create_tween().set_loops().tween_method(func(t: float) -> void:
		var up := absf(sin(t))
		var flat := 1.0 - 0.18 * maxf(0.0, 1.0 - up * 6.0)
		node.transform = Transform3D(Basis.from_scale(Vector3(0.85 / sqrt(flat), 0.85 * flat, 0.85 / sqrt(flat))) * Basis(Vector3(0.8, 0.0, 0.6), t * 1.0), at.origin + Vector3(0, 0.83 * flat + 1.7 * up, 0)), 0.0, TAU, 2.6)


## Turns and wobbles.
func _spin(track: SlideTrack, at: Transform3D, to: float) -> void:
	var node := alive(track, "SpinTop", at, to)
	node.create_tween().set_loops().tween_method(func(t: float) -> void:
		node.basis = Basis(Vector3.UP, t * 2.0) * Basis(Vector3.RIGHT, 0.17) * Basis(Vector3.UP, t * 5.0) * Basis.from_scale(Vector3.ONE * 1.05), 0.0, TAU, 2.4)


func _balloons(track: SlideTrack, at: Transform3D, to: float) -> void:
	var node := alive(track, "Balloons", at, to)
	node.create_tween().set_loops().tween_method(func(t: float) -> void:
		node.basis = Basis(Vector3.BACK, 0.07 * sin(t)) * Basis(Vector3.RIGHT, 0.05 * cos(t * 2.0)), 0.0, TAU, 3.0)


## The floor beside the way: the train, the bear on its rug, and big toys as far as one can see.
func _floor_things(track: SlideTrack, from: float, to: float) -> void:
	var r := track.random
	for place in every(track, from, to, 104.0, 30.0):
		var k := roundi((place - track.border(place) + SlideTrack.LEVEL - 30.0) / 104.0)
		_train(track, place, -1.0 if k % 2 else 1.0)
	for place in every(track, from, to, 104.0, 52.0):
		var k := roundi((place - track.border(place) + SlideTrack.LEVEL - 52.0) / 104.0)
		var side := 1.0 if k % 2 else -1.0
		var at := on_floor(track, place, side, 9.0, 1.7, 0.35)
		at.origin.y += 0.06
		put("Rug", at)
		at.origin.y += 0.10
		put("Teddy", at)
		put("BlocksA", on_floor(track, place - 9.0, side, 7.0, 1.7, 0.2))
	var s := from
	while s < to:
		for side: float in [-1.0, 1.0]:
			var which: String = ["BlocksA", "BlocksB", "Bricks", "BlocksA", "Crayons", "Ball", "Rings", "Drum"][r.randi_range(0, 7)]
			var size := r.randf_range(1.7, 3.2)
			var at := on_floor(track, s + r.randf_range(-3.0, 3.0), side, r.randf_range(13.0, 42.0), size, r.randf_range(-0.6, 0.6))
			if which == "Ball":
				at.origin.y += size * 0.95
			put(which, at)
			put(["BlocksA", "Crayons", "Bricks"][r.randi_range(0, 2)], on_floor(track, s + 6.0, side, r.randf_range(16.0, 60.0), r.randf_range(2.0, 4.0), r.randf_range(-0.6, 0.6)))
		s += r.randf_range(12.0, 17.0)


## Rails beside the way from one gate of blocks to another; the engine pulls two wagons out of one and into the other.
func _train(track: SlideTrack, s: float, side: float) -> void:
	var wide := 0.0
	for k in 12:
		wide = maxf(wide, track.shore(s + k * 4.0, side))
	wide += 2.6
	var line: Array[Vector3] = []
	var pieces := roundi(RAILS / 2.0)
	for k in pieces + 1:
		var at := track.place(s + k * 2.0, side * wide)
		at.y = FLOOR + 0.02
		line.append(at)
	for k in pieces:
		var way := line[k + 1] - line[k]
		put("Rails", Transform3D(Basis.looking_at(way) * Basis.from_scale(Vector3(1.5, 1.5, way.length() / 2.0)), (line[k] + line[k + 1]) * 0.5))
	for k: int in [0, pieces]:
		var way := line[mini(k + 1, pieces)] - line[mini(k, pieces - 1)]
		put("Tunnel", Transform3D(Basis.looking_at(way) * Basis.from_scale(Vector3.ONE * 1.5), line[k]))
	var cars: Array[MeshInstance3D] = []
	for which: String in ["Engine", "WagonA", "WagonB"]:
		cars.append(alive(track, which, Transform3D(Basis.IDENTITY, line[0]), s + RAILS + 4.0))
	var first := cars[0]
	first.create_tween().set_loops().tween_method(func(t: float) -> void:
		for k in 3:
			var car := cars[k]
			if not is_instance_valid(car):
				return
			var m := RAILS + 1.0 - t + k * 2.75  # they come towards the penguin
			var here := clampf(m, 0.0, RAILS - 0.01)
			var i := int(here / 2.0)
			var way := line[i + 1] - line[i]
			var size := clampf(minf(m - 0.0, RAILS - m) * 1.2, 0.0, 1.0)
			car.visible = size > 0.0
			if car.visible:
				car.transform = Transform3D(Basis.looking_at(way) * Basis.from_scale(Vector3.ONE * 1.5 * maxf(size, 0.05)), line[i].lerp(line[i + 1], here / 2.0 - i) + Vector3(0, 0.05 * absf(sin(t * 4.0 + k)), 0)), 0.0, RAILS + 9.0, 7.0)


# --- round the camera ---

func around() -> Node3D:
	var all := Node3D.new()
	var low := Node3D.new()
	all.add_child(low)
	horizon(low, "FarRoom", [[0.0, 0.0, 0.0, 1.0]])
	all.add_child(Node3D.new())
	for i in 2:
		all.add_child(SlidePaint.far(mesh("Plane")))
	return all


func breathe(node: Node3D, part: float, time: float) -> void:
	super(node, part, time)
	for i in 2:  # paper planes
		var plane := node.get_child(2 + i) as Node3D
		var a := time * (0.42 + 0.07 * i) + i * 2.6
		plane.visible = part > 0.6
		plane.position = Vector3(17.0 * sin(a), 8.0 + 2.5 * i + 1.6 * sin(a * 2.0), -34.0 + 13.0 * cos(a))
		var way := Vector3(17.0 * cos(a), 3.2 * cos(a * 2.0), -13.0 * sin(a))
		plane.basis = Basis.looking_at(way, Vector3.UP, true) * Basis(Vector3.BACK, 0.45 * sin(a)) * Basis.from_scale(Vector3.ONE * 1.7)
