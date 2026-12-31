extends SlidePainted
## The bay of the pirates (docs/references/battle_arena_2.jpg): a lagoon with great ships, islets and whales; on the snow palms, treasure,
## cannons, little ships, gangways and an octopus that lives in a barrel.

## Little scenes beside the track, all of them before any comes again.
const SCENES: Array[String] = ["treasure", "guns", "boat", "rock", "lookout", "pier", "grove", "octopus"]

var _bag: Array[String] = []
var _boat := 0


func _init() -> void:
	pillar = "Barrels"
	pillar_size = 1.8
	gun = "GunPirate"
	ball = "BallPirate"
	pillow = Color("#f7e2ae")
	heap = "Barrels"
	heap_size = 1.3
	trim = Color("#ff8a2a")
	snow = Color("#fffaf0")
	ground = Color("#fdf6ea")
	bed = Color("#8fe3ea")
	wall = Color("#35a9c4")
	closer = 3.0
	moods = [
		[Color(0.10, 0.52, 0.88), Color(0.70, 0.94, 0.95), Color(1.00, 0.93, 0.78), 0.84, Color(0.66, 0.80, 0.96)],
		[Color(0.30, 0.38, 0.78), Color(1.00, 0.80, 0.62), Color(1.00, 0.86, 0.70), 0.80, Color(0.68, 0.76, 1.00)],
	]
	sea = [Color(0.04, 0.62, 0.70), Color(0.26, 0.88, 0.84), Color(0.92, 1.0, 0.98)]


func scenery(track: SlideTrack, from: float, to: float) -> void:
	audience(track, from, to)
	var s := maxf(from, 2.0)
	var side := -1.0 if track.random.randf() < 0.5 else 1.0
	while s < to - 3.0:
		if _bag.is_empty():
			_bag.assign(SCENES)
			for k in range(_bag.size() - 1, 0, -1):
				var other := track.random.randi_range(0, k)
				var kept := _bag[k]
				_bag[k] = _bag[other]
				_bag[other] = kept
		_scene(track, _bag.pop_back(), s + 3.0, side)
		if track.random.randf() < 0.5:  # a palm on the other side, so that the way is framed
			by(track, "Palm", s + track.random.randf_range(3.0, 8.0), -side, track.random.randf_range(4.2, 5.6), track.random.randf_range(0.9, 1.35))
		side = -side
		s += track.random.randf_range(11.0, 16.5)
	_lagoon(track, from, to)
	plant_all(track, to)


func _scene(track: SlideTrack, what: String, s: float, side: float) -> void:
	var near := calm(track, s, side)
	var r := track.random
	match what:
		"treasure":
			_palms(track, s + 3.0, side, 4.8)
			by(track, "Chest", s, side, 2.3 if near else 4.6, 1.25, 0.55)
			if near:
				by(track, "Barrels", s + 3.4, side, 2.2, 0.9, r.randf_range(0.0, 0.8))
		"guns":
			for k in 2:
				by(track, "Cannon", s + k * 3.6, side, 2.4 if near else 4.6, 1.05, 0.75)
			by(track, "Lookout", s + 3.0, side, 5.6, 0.9, r.randf_range(-0.3, 0.3))
		"boat":
			_boat += 1
			by(track, "BoatBlue" if _boat % 2 else "BoatOrange", s + 2.0, side, 6.0, 1.55, r.randf_range(0.7, 1.3) if side > 0.0 else r.randf_range(-2.4, -1.8))
			if near:
				by(track, "Barrels", s + 6.0, side, 2.2, 0.85, 0.3)
		"rock":
			by(track, "FishRock", s, side, 4.6, r.randf_range(1.1, 1.4), 0.5)
			by(track, "Palm", s + 3.5, side, 4.6, 1.15)
			by(track, "Palm", s - 2.6, side, 5.3, 0.8)
		"lookout":
			by(track, "Lookout", s, side, 3.2 if near else 5.0, 1.1, r.randf_range(-0.2, 0.2))
			by(track, "Crate", s - 1.6, side, 3.4 if near else 5.6, 0.95, 0.3)
			if near:
				by(track, "Flagline", s + 6.0, side, 2.0, 1.0, 0.0)
		"pier":
			var at := track.beside(s, side * (track.shore(s, side) - 1.7), 1.0, 0.0 if side > 0.0 else PI)
			at.origin.y += 0.1
			put("Pier", at)
			by(track, "Crate", s - 2.4, side, 4.6, 0.9, 0.5)
			put("BoatBlue" if side > 0.0 else "BoatOrange", afloat(track, s + 4.4, side, 5.5, 1.35, 0.35 if side > 0.0 else -2.8, 0.35))
		"grove":
			for k in 3:
				by(track, "Palm", s + k * 2.6, side, 3.6 + 1.1 * (k % 2) + (1.0 if not near else 0.0), r.randf_range(0.85, 1.35))
			if near:
				by(track, "Flagline", s + 4.0, side, 2.0, 1.0, 0.0)
		"octopus":
			var out := 2.0 if near else 4.6
			by(track, "Den", s, side, out, 1.0, 0.4)
			var den := track.beside(s, side * (track.half_at(s) + out), 1.0, -side * 0.4)
			var who := alive(track, "Octopus", den, s + 6.0)
			_peep(who, den.origin.y)


## Two palms from one place, leaning away from each other.
func _palms(track: SlideTrack, s: float, side: float, out: float) -> void:
	by(track, "Palm", s, side, out, track.random.randf_range(1.15, 1.35), track.random.randf_range(-0.4, 0.4))
	by(track, "Palm", s + 0.7, side, out + 0.5, track.random.randf_range(0.8, 0.95), track.random.randf_range(2.6, 3.4))


## Up out of the barrel, a look round, and down again.
static func _peep(who: MeshInstance3D, low: float) -> void:
	who.position.y = low + 0.05
	who.scale = Vector3.ONE * 0.6  # so that the arms fit into the barrel
	var turn := who.rotation.y
	var tween := who.create_tween().set_loops()
	tween.tween_property(who, "position:y", low + 1.45, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(who, "scale", Vector3.ONE, 0.3)
	tween.tween_property(who, "rotation:y", turn + 0.5, 0.35)
	tween.tween_property(who, "rotation:y", turn - 0.5, 0.5)
	tween.tween_property(who, "rotation:y", turn, 0.3)
	tween.tween_property(who, "position:y", low + 0.05, 0.3).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tween.parallel().tween_property(who, "scale", Vector3.ONE * 0.6, 0.3)
	tween.tween_interval(0.5)


# --- the sea ---

func _lagoon(track: SlideTrack, from: float, to: float) -> void:
	var r := track.random
	var s := from
	while s < to:
		var side := -1.0 if r.randf() < 0.5 else 1.0
		put("Iceberg", afloat(track, s, side, r.randf_range(12.0, 45.0), r.randf_range(0.7, 2.0), INF, 0.3))
		put("Isle", afloat(track, s + 9.0, -side, r.randf_range(8.0, 24.0), r.randf_range(0.9, 1.4), r.randf_range(-0.5, 0.7)))
		s += r.randf_range(26.0, 38.0)
	# a great ship every hundred metres, now on the left, now on the right; between them a whale jumps
	for place in every(track, from, to, 96.0, 38.0):
		var side := 1.0 if int(place / 96.0) % 2 else -1.0
		_sail(track, place, side)
	for place in every(track, from, to, 96.0, 84.0):
		var side := 1.0 if int(place / 96.0) % 2 else -1.0
		_whale(track, place, side)


func _sail(track: SlideTrack, s: float, side: float) -> void:
	var here := afloat(track, s, side, track.random.randf_range(6.5, 9.0), 1.0, track.random.randf_range(0.10, 0.35))
	var ship := alive(track, "Ship", here, s + 14.0)
	var turn := ship.rotation
	var tween := ship.create_tween().set_loops()  # it rocks on the waves
	for way: float in [1.0, -1.0]:
		tween.tween_property(ship, "rotation", turn + Vector3(0.012 * way, 0, 0.035 * way), 1.9).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


## The whale of the underwater world jumps over the waves along the shore.
func _whale(track: SlideTrack, s: float, side: float) -> void:
	var here := afloat(track, s, side, 7.5, 0.75, 0.0, 3.5)
	here.basis = Basis(Vector3.UP, -PI / 2.0 - track.heading(s)).scaled(Vector3.ONE * 0.75)  # its nose along the way
	var whale := alive(track, "Whale", here, s + 12.0)
	var low := whale.position
	var turn := whale.basis.orthonormalized()
	var ahead := Vector3(0, 0, -11.0)
	var jump := func(t: float) -> void:
		whale.position = low + ahead * (t - 0.5) + Vector3(0, 7.2 * 4.0 * t * (1.0 - t), 0)
		whale.basis = (turn * Basis(Vector3.BACK, -lerpf(0.85, -0.85, t))).scaled(Vector3.ONE * 0.75)
	jump.call(0.0)
	var tween := whale.create_tween().set_loops()
	tween.tween_method(jump, 0.0, 1.0, 1.7)
	tween.tween_interval(0.9)


# --- the sky ---

func around() -> Node3D:
	var all := Node3D.new()
	var low := Node3D.new()
	all.add_child(low)
	horizon(low, "FarIsle", [[-34.0, 215.0, 0.0, 1.0], [24.0, 225.0, 0.0, 1.25], [62.0, 200.0, 0.0, 1.0], [-70.0, 205.0, 0.0, 1.3]])
	horizon(low, "FarShip", [[-14.0, 205.0, 0.0, 0.8], [43.0, 195.0, 0.0, 1.0]])
	var high := Node3D.new()
	all.add_child(high)
	horizon(high, "Cloud", [[-48.0, 235.0, 62.0, 1.3], [-20.0, 240.0, 78.0, 0.9], [12.0, 240.0, 58.0, 1.1], [36.0, 235.0, 80.0, 1.35], [66.0, 235.0, 55.0, 1.0]])
	for i in 4:
		var gull := MeshInstance3D.new()
		gull.mesh = mesh("Gull")
		gull.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		all.add_child(gull)
	return all


func breathe(node: Node3D, part: float, time: float) -> void:
	super(node, part, time)
	for i in 4:  # gulls fly round in front of the penguin
		var gull := node.get_child(2 + i) as Node3D
		var a := time * (0.35 + 0.05 * i) + i * 1.7
		gull.position = Vector3(13.0 * cos(a) + (i - 1.5) * 8.0, 9.0 + i * 1.3 + sin(time * 1.3 + i) + 30.0 * (1.0 - part), -34.0 + 9.0 * sin(a))
		gull.rotation = Vector3(0, -a + PI, 0.35)
		gull.scale = Vector3(1.0, 1.0 + 0.9 * sin(time * 9.0 + i * 2.0), 1.0)
