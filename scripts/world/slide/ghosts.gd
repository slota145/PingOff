extends SlidePainted
## The merry castle with ghosts (docs/references/slide_worlds.jpg, fourth from the left): a violet night under a moon that smiles, pumpkins with faces of
## light, crooked trees with lanterns, old arches of stone, bats and dancing ghosts. In the way sit pumpkins: after a bump a little ghost flies out of
## one and laughs (Hatchling). Ghosts rise on both sides of the way and throw coins (slide.gd: _haunt()).

const SCENES: Array[String] = ["pumpkins", "tree", "big", "dance", "candles", "cauldron", "bats", "fence"]
const BOWS: Array[float] = [60.0, 210.0]
## A lamp every so many metres, now on the left, now on the right: they light the snow too.
const LAMPS := 18.0
const FIRST_LAMP := 12.0
const WARM := Color(1.0, 0.62, 0.22)

var _bag: Array[String] = []


func _init() -> void:
	pillar = "PumpkinBig"
	pillar_size = 1.2
	gun = "GunGhosts"
	ball = "BallGhosts"
	chasm = "Rift"
	chasm_color = Color("#62c98c")
	cloud = Color("#cfc4ff")
	pillow = Color("#ffffff")
	heap = "Ghost"
	heap_size = 1.7
	trim = Color("#f0913c")
	snow = Color("#c3b8f0")
	ground = Color("#7a689e")
	rim = Color("#6a5a90")
	bed = Color("#93a4ee")
	wall = Color("#7468cc")
	closer = 3.0
	dry = true
	arches = [Vector2(BOWS[0], BOWS[0] + 16.0), Vector2(BOWS[1], BOWS[1] + 16.0)]
	surprises = [112.0]
	surprise = "ghosts"
	visitor = "ghost"
	rough = 0.8
	fog_begin = 34.0
	fog_end = 165.0
	moods = [
		[Color(0.13, 0.09, 0.34), Color(0.42, 0.26, 0.62), Color(0.96, 0.92, 1.00), 0.70, Color(0.76, 0.66, 1.00)],
		[Color(0.07, 0.10, 0.34), Color(0.22, 0.30, 0.64), Color(0.92, 0.96, 1.00), 0.70, Color(0.64, 0.72, 1.00)],
	]
	sea = [Color(0.12, 0.10, 0.34), Color(0.24, 0.20, 0.50), Color(0.56, 0.48, 0.82)]
	crumbs = Color("#ffa03c")


func scenery(track: SlideTrack, from: float, to: float) -> void:
	audience(track, from, to)
	ground_floor(track, from, to, 2)
	var r := track.random
	for begin in BOWS:
		for place in every(track, from, to, 9999.0, begin):
			for k in 3:
				var at := place + k * 8.0
				put(["BowA", "BowB", "BowC"][k], Transform3D(Basis(Vector3.UP, -track.heading(at)) * Basis.from_scale(HIGHER), track.place(at, 0.0)))
	for place in every(track, from, to, LAMPS, FIRST_LAMP):
		var way := _lamp_side(track, place)
		put("Lamp", Transform3D(Basis(Vector3.UP, (PI if way > 0.0 else 0.0) - track.heading(place)), track.beside(place, way * (track.half_at(place) + 1.9)).origin))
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
			by(track, ["Pumpkins", "Candles", "Bush"][r.randi_range(0, 2)], s + 7.0, -side, r.randf_range(3.0, 4.2), r.randf_range(0.7, 1.0), 0.3)
		side = -side
		s += r.randf_range(12.0, 16.0)
	s = maxf(from, 2.0)
	while s < to:
		for way: float in [-1.0, 1.0]:
			by(track, ["Grass", "Grass", "Bush", "Rocks"][r.randi_range(0, 3)], s + r.randf_range(-1.0, 1.0), way, r.randf_range(4.6, 6.6), r.randf_range(0.8, 1.2))
			if r.randf() < 0.6 and calm(track, s, way, 6.0):
				by(track, "Grass", s + r.randf_range(-1.0, 1.0), way, r.randf_range(1.6, 3.0), r.randf_range(0.7, 1.0))
		s += 4.6
	_meadow(track, from, to)
	plant_all(track, to)


## Beside the lamp there must be no fence with an audience: the other side then.
static func _lamp_side(track: SlideTrack, s: float) -> float:
	return 1.0 if roundi((s - track.border(s) + SlideTrack.LEVEL - FIRST_LAMP) / LAMPS) % 2 else -1.0


func _scene(track: SlideTrack, what: String, s: float, side: float) -> void:
	var out := 2.8 if calm(track, s, side) else 4.4
	match what:
		"pumpkins":
			by(track, "Pumpkins", s, side, out + 0.2, 1.1, 0.4)
			by(track, "Grass", s + 2.6, side, out, 1.0)
			by(track, "Pumpkins", s + 4.6, side, out + 0.9, 0.8, 0.2)
		"tree":
			by(track, "TreeB" if side > 0.0 else "TreeA", s, side, 4.2, 1.15, 0.0)
			by(track, "Pumpkins", s + 2.4, side, out + 0.4, 0.75, 0.4)
		"big":
			by(track, "PumpkinBig", s, side, out + 0.7, 1.15, 0.45)
			by(track, "Candles", s + 2.8, side, out, 0.9)
		"dance":
			for k in 3:
				_ghost(track, "GhostPink" if k == 1 else "Ghost", track.beside(s + 0.5 + k * 2.2, side * (track.half_at(s) + out + 0.4 + 0.9 * (k % 2)), 1.05, -side * 0.5), k * 1.1, s + 10.0)
		"candles":
			by(track, "Candles", s, side, out, 1.2)
			by(track, "Candles", s + 2.0, side, out + 0.9, 0.9)
			by(track, "Rocks", s + 1.0, side, out + 2.0, 1.1)
		"cauldron":
			by(track, "Cauldron", s, side, out + 0.6, 1.0)
			var smoke := Node3D.new()
			track.keep(smoke, s + 6.0)
			SlidePaint.smoke(smoke, track.beside(s, side * (track.half_at(s) + out + 0.6)).origin + Vector3(0, 1.0, 0), Color("#b8f0a0"))
			by(track, "Candles", s + 2.6, side, out, 0.8)
		"bats":
			for k in 3:
				_bat(track, track.place(s + 4.0, side * (track.half_at(s) + 2.0), 3.6 + 0.8 * k), k * 2.1, s + 16.0)
			by(track, "TreeB" if side > 0.0 else "TreeA", s, side, 5.0, 0.95, 0.0)
		"fence":
			for k in 3:
				var at := track.beside(s + k * 3.1, side * (track.half_at(s) + out + 0.6), 1.0, 0.0)
				at.basis = Basis(Vector3.UP, PI * 0.5 - track.heading(s + k * 3.1)) * Basis(Vector3.RIGHT, 0.08 * (k - 1))
				put("Fence", at)
			by(track, "Pumpkins", s + 3.0, side, out + 2.2, 0.8, 0.3)


## Hovers and rocks to and fro, now and then it turns right round.
func _ghost(track: SlideTrack, which: String, at: Transform3D, own: float, to: float) -> void:
	var node := alive(track, which, at, to)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.create_tween().set_loops().tween_method(func(t: float) -> void:
		var spin := TAU * smoothstep(0.0, 1.0, clampf(t * 1.5 - own * 0.5 - 2.0, 0.0, 1.0))
		node.transform = Transform3D(at.basis * Basis(Vector3.UP, spin + 0.2 * sin(t * 2.0 + own)) * Basis(Vector3.BACK, 0.16 * sin(t * 2.0 + own)), at.origin + Vector3(0.3 * sin(t * 2.0 + own), 0.55 + 0.32 * sin(t * 4.0 + own), 0)), 0.0, TAU, 3.4)


func _bat(track: SlideTrack, at: Vector3, own: float, to: float) -> void:
	var node := alive(track, "Bat", Transform3D(Basis.IDENTITY, at), to)
	var wings := MeshInstance3D.new()
	wings.mesh = mesh("BatWings")
	node.add_child(wings)
	for one: MeshInstance3D in [node, wings]:
		one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.create_tween().set_loops().tween_method(func(t: float) -> void:
		var a := t + own
		node.position = at + Vector3(3.6 * sin(a), 0.7 * sin(a * 2.0) + 0.12 * sin(t * 14.0), 2.0 * cos(a))
		node.basis = Basis(Vector3.UP, 0.5 * cos(a)) * Basis(Vector3.BACK, -0.25 * cos(a)) * Basis.from_scale(Vector3.ONE * 1.5)
		wings.scale.y = 0.35 + 0.95 * sin(t * 14.0 + own) if absf(0.35 + 0.95 * sin(t * 14.0 + own)) > 0.03 else 0.03, 0.0, TAU, 4.6)


## The meadow beside the way: castles, trees, pumpkins, fences.
func _meadow(track: SlideTrack, from: float, to: float) -> void:
	var r := track.random
	for place in every(track, from, to, 74.0, 36.0):
		var k := roundi((place - track.border(place) + SlideTrack.LEVEL - 36.0) / 74.0)
		put("Castle", on_floor(track, place, 1.0 if k % 2 else -1.0, 9.0, 1.5, 0.45))
	var s := from
	while s < to:
		for side: float in [-1.0, 1.0]:
			put("TreeFar", on_floor(track, s + r.randf_range(-2.0, 2.0), side, r.randf_range(6.0, 30.0), r.randf_range(1.4, 2.4), r.randf_range(-0.3, 0.3)))
			put("PumpkinFar", on_floor(track, s + 5.0, side, r.randf_range(3.0, 14.0), r.randf_range(0.9, 1.7), r.randf_range(0.0, 0.7)))
			put("Bush", on_floor(track, s + 3.0, side, r.randf_range(4.0, 30.0), r.randf_range(1.4, 2.8)))
			put("Grass", on_floor(track, s + 7.0, side, r.randf_range(2.0, 9.0), r.randf_range(1.5, 2.2)))
		s += r.randf_range(11.0, 16.0)


## Warm light on the snow round every lamp; asked for on other threads.
func glow(track: SlideTrack, s: float, u: float) -> Color:
	var begin := track.border(s) - SlideTrack.LEVEL
	var k := roundi((s - begin - FIRST_LAMP) / LAMPS)
	var place := begin + FIRST_LAMP + k * LAMPS
	if k < 0 or place > begin + SlideTrack.LEVEL - 6.0:
		return Color.BLACK
	var side := 1.0 if k % 2 else -1.0
	var away := Vector2(s - place, u - side * (track.half_at(s) + 1.3)).length_squared()
	return WARM * (0.62 * exp(-away * 0.11))


# --- the sky ---

func around() -> Node3D:
	var all := Node3D.new()
	var low := Node3D.new()
	all.add_child(low)
	horizon(low, "FarHills", [[-40.0, 206.0, 0.0, 1.5], [8.0, 214.0, -4.0, 1.4], [58.0, 204.0, 0.0, 1.5]])
	horizon(low, "FarCastle", [[-13.0, 200.0, -3.0, 1.75]])
	horizon(low, "FarMoon", [[15.0, 232.0, 43.0, 17.0]])
	var high := Node3D.new()
	all.add_child(high)
	var halo := SlidePaint.far(SlidePaint.halo(100.0, PackedColorArray([Color(1.0, 0.88, 0.5, 0.42), Color(1.0, 0.80, 0.6, 0.14), Color(1, 0.7, 0.9, 0)]), PackedFloat32Array([0.0, 0.5, 1.0])))
	halo.position = Vector3(sin(deg_to_rad(15.0)) * 236.0, 38.5, -cos(deg_to_rad(15.0)) * 236.0)
	high.add_child(halo)
	var place := 0
	for color: Color in [Color(0.62, 0.34, 0.92), Color(0.36, 0.34, 0.95)]:
		var cloud := SlidePaint.halo(120.0, PackedColorArray([Color(color, 0.26), Color(color, 0.12), Color(color, 0.0)]), PackedFloat32Array([0.0, 0.5, 1.0]))
		for k in 3:
			var a := deg_to_rad([-52.0, 34.0, -8.0, 62.0, -28.0, 4.0][place])
			var node := SlidePaint.far(cloud)
			node.position = Vector3(sin(a) * 238.0, [44.0, 30.0, 82.0, 66.0, 20.0, 34.0][place], -cos(a) * 238.0)
			node.scale = Vector3(1.7, 0.42, 1.0)
			high.add_child(node)
			place += 1
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/slide_stars.gdshader")
	all.add_child(SlidePaint.far(load("res://scripts/world/slide/space.gd").stars(look)))
	for i in 3:
		all.add_child(SlidePaint.far(mesh("Ghost")))
	return all


func breathe(node: Node3D, part: float, time: float) -> void:
	super(node, part, time)
	(node.get_child(1) as Node3D).visible = part > 0.3
	(node.get_child(2) as Node3D).visible = part > 0.3
	for i in 3:  # ghosts who chase each other in front of the moon
		var ghost := node.get_child(3 + i) as Node3D
		var a := time * 0.32 + i * 0.55
		ghost.visible = part > 0.6
		ghost.position = Vector3(26.0 * sin(a), 11.5 + 3.5 * sin(a * 2.0 + 1.0) + 0.8 * sin(time * 2.0 + i), -64.0 + 14.0 * cos(a))
		ghost.basis = Basis(Vector3.UP, 0.9 * cos(a)) * Basis(Vector3.BACK, -0.35 * cos(a)) * Basis.from_scale(Vector3.ONE * (3.0 - 0.5 * i))
