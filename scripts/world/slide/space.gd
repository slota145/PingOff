extends SlidePainted
## Space (docs/references/slide_worlds.jpg, second from the left): the ice is a glowing ribbon among the stars, there is no sea under it. Planets with
## faces, stones, rockets and satellites float by; everything falls slowly, so a jump is long. In the way stand green visitors: after a bump one
## flies home on its saucer (Hatchling). A rocket overtakes the penguin and pours coins on the way (slide.gd: "surprises").

const SCENES: Array[String] = ["gems", "rocket", "dish", "rover", "stones", "saucer", "flags"]
const CYAN := Color(0.16, 0.86, 1.0)
const PINK := Color(0.86, 0.34, 1.0)
## Metres of the climate where three glowing hoops stand over the way.
const HOOPS: Array[float] = [52.0, 214.0]

var _bag: Array[String] = []


func _init() -> void:
	pillar = "StoneA"
	pillar_size = 1.0
	gun = "GunSpace"
	ball = "BallSpace"
	chasm = "BlackHole"
	cloud = Color("#cbb6ff")
	pillow = Color("#c9b8ff")
	heap = "StoneA"
	trim = Color("#3fe0ff")
	snow = Color("#c3bef8")
	ground = Color("#7568d8")
	bed = Color("#7cc2f5")
	wall = Color("#6a7cf2")
	closer = 30.0
	floats = true
	dry = true
	weight = 0.58
	arches = [Vector2(HOOPS[0], HOOPS[0] + 13.0), Vector2(HOOPS[1], HOOPS[1] + 13.0)]
	surprises = [118.0]
	visitor = "fly"
	rough = 0.6
	fog_begin = 60.0
	moods = [
		[Color(0.035, 0.03, 0.14), Color(0.17, 0.11, 0.36), Color(1.00, 0.95, 0.94), 0.78, Color(0.72, 0.70, 1.00)],
		[Color(0.03, 0.05, 0.16), Color(0.09, 0.15, 0.38), Color(0.98, 0.98, 1.00), 0.78, Color(0.64, 0.76, 1.00)],
	]
	sea = [Color(0.05, 0.04, 0.17), Color(0.10, 0.08, 0.26), Color(0.20, 0.16, 0.42)]
	crumbs = Color("#a8f070")


func scenery(track: SlideTrack, from: float, to: float) -> void:
	audience(track, from, to)
	var r := track.random
	for begin in HOOPS:
		for place in every(track, from, to, 9999.0, begin):
			for k in 3:
				_hoop(track, ["HoopA", "HoopB", "HoopC"][k], place + k * 6.5, k)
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
			by(track, "GemsA" if r.randf() < 0.5 else "GemsB", s + 7.0, -side, r.randf_range(2.6, 4.0), r.randf_range(0.6, 1.0))
		side = -side
		s += r.randf_range(13.0, 18.0)
	_drift(track, from, to)
	plant_all(track, to)


func _scene(track: SlideTrack, what: String, s: float, side: float) -> void:
	var out := 2.6 if calm(track, s, side) else 4.1
	match what:
		"gems":
			by(track, "GemsA", s, side, out, 1.2)
			by(track, "GemsB", s + 2.6, side, out + 0.5, 0.9)
			by(track, "Rocks", s + 5.0, side, out, 0.8)
		"rocket":
			by(track, "Rocket", s, side, 3.9, 1.1, 0.3)
			by(track, "Rocks", s + 3.4, side, out + 0.4, 0.7)
		"dish":
			by(track, "Dish", s, side, 3.7, 1.15, 0.6)
			by(track, "GemsB", s + 3.2, side, out, 0.8)
		"rover":
			var node := alive(track, "Rover", track.beside(s, side * (track.half_at(s) + 3.4), 1.05, -side * 0.5), s + 8.0)
			var low := node.position
			var bob_ := node.create_tween().set_loops()
			bob_.tween_method(func(t: float) -> void:
				node.position = low + Vector3(0, 0.12 * absf(sin(t * 3.0)), 0)
				node.rotation.z = 0.06 * sin(t * 3.0), 0.0, TAU, 2.6)
			by(track, "Flag", s + 3.0, side, 3.9, 1.0, 0.4)
		"stones":
			by(track, "Rocks", s, side, out + 0.3, 1.1)
			by(track, "GemsA", s + 2.8, side, out + 0.8, 0.8)
		"saucer":
			_saucer(track, s, side)
			by(track, "Rocks", s + 1.0, side, out, 0.7)
		"flags":
			for k in 3:
				by(track, "Flag", s + k * 2.6, side, 3.4, 0.9, 0.5)


## Glows in turn with its neighbours, and grows a little as if it breathed.
func _hoop(track: SlideTrack, thing: String, s: float, k: int) -> void:
	var node := alive(track, thing, Transform3D(Basis(Vector3.UP, -track.heading(s)), track.place(s, 0.0)), s + 4.0)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var beat := node.create_tween().set_loops()
	beat.tween_method(func(t: float) -> void:
		node.scale = Vector3.ONE * (1.0 + 0.045 * sin(t - k * 1.4)), 0.0, TAU, 1.5)


## Dances over the edge of the way.
func _saucer(track: SlideTrack, s: float, side: float) -> void:
	var at := track.place(s + 3.0, side * (track.half_at(s) + 5.0), 3.6)
	var node := alive(track, "Saucer", Transform3D(Basis.IDENTITY, at), s + 12.0)
	var fly := node.create_tween().set_loops()
	fly.tween_method(func(t: float) -> void:
		node.position = at + Vector3(sin(t) * 1.3, 0.5 * sin(t * 2.0), cos(t) * 1.0)
		node.basis = Basis(Vector3.BACK, -0.22 * cos(t)) * Basis(Vector3.UP, t * 3.0) * Basis.from_scale(Vector3.ONE * 1.35), 0.0, TAU, 3.4)


## What floats beside and below the way.
func _drift(track: SlideTrack, from: float, to: float) -> void:
	var r := track.random
	var s := from
	while s < to:
		for side: float in [-1.0, 1.0]:
			var size := r.randf_range(0.8, 3.0)
			put(["StoneA", "StoneB", "StoneC"][r.randi_range(0, 2)], _float(track, s + r.randf_range(-3.0, 3.0), side, r.randf_range(7.0, 34.0) + size, r.randf_range(-11.0, 6.0), size))
			if r.randf() < 0.5:
				put("Star", _float(track, s + 4.0, side, r.randf_range(9.0, 24.0), r.randf_range(-6.0, 7.0), r.randf_range(0.5, 1.0), 0.2))
		s += r.randf_range(6.5, 10.0)
	for place in every(track, from, to, 62.0, 34.0):
		var k := roundi((place - 34.0) / 62.0)
		var side := 1.0 if k % 2 else -1.0
		var which: String = ["Planet", "Moon", "PlanetBlue", "PlanetTeal"][posmod(k, 4)]
		var size := 7.0 if which.begins_with("PlanetB") or which == "Moon" else 6.0
		var at := _float(track, place + 24.0, side, r.randf_range(19.0, 24.0), r.randf_range(-1.0, 4.0), size, 0.45)
		_sway(alive(track, which, at, place + 34.0), 0.10, 7.0)
		var other := alive(track, "Satellite", _float(track, place + 50.0, -side, 13.0, 4.5, 1.6, 0.5), place + 56.0)
		_sway(other, 0.5, 6.0)


## A place in the air: out = metres from the edge of the ice, h above it.
func _float(track: SlideTrack, s: float, side: float, out: float, h: float, size: float, turn := INF) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, track.random.randf() * TAU if turn == INF else -side * turn - track.heading(s)).scaled(Vector3.ONE * size), track.place(s, side * (track.half_at(s) + out), h))


static func _sway(node: MeshInstance3D, much: float, long: float) -> void:
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var from := node.transform
	node.create_tween().set_loops().tween_method(func(t: float) -> void:
		node.transform = Transform3D(from.basis * Basis(Vector3.UP, much * sin(t)) * Basis(Vector3.BACK, much * 0.6 * cos(t)), from.origin + Vector3(0, 0.5 * sin(t), 0)), 0.0, TAU, long)


## The edges of the ice shine; asked for on other threads.
func glow(track: SlideTrack, s: float, u: float) -> Color:
	var end := track.border(s)
	var begin := end - SlideTrack.LEVEL if SlideTrack.level(s) > 0 else -99.0
	var here := smoothstep(0.0, 12.0, end - s) * smoothstep(0.0, 12.0, s - begin)
	var out := absf(u) - track.half_at(s)
	var color := CYAN.lerp(PINK, 0.5 + 0.5 * sin(s * 0.055))
	return color * here * (0.75 * exp(-out * out * 1.6) + (0.55 if out > 3.8 else 0.0) + 0.05)


# --- the sky ---

func around() -> Node3D:
	var all := Node3D.new()
	var low := Node3D.new()
	all.add_child(low)
	horizon(low, "FarPlanet", [[-27.0, 232.0, 66.0, 25.0]])
	horizon(low, "FarTeal", [[33.0, 236.0, 84.0, 13.0], [-78.0, 226.0, 40.0, 18.0]])
	horizon(low, "FarMoon", [[13.0, 238.0, 44.0, 9.0], [74.0, 228.0, 62.0, 20.0]])
	var high := Node3D.new()
	all.add_child(high)
	# clouds of light: violet, pink and blue
	var place := 0
	for color: Color in [Color(0.46, 0.20, 0.95), Color(0.95, 0.28, 0.72), Color(0.16, 0.42, 1.0)]:
		var cloud := SlidePaint.halo(150.0, PackedColorArray([Color(color, 0.34), Color(color, 0.15), Color(color, 0.0)]), PackedFloat32Array([0.0, 0.45, 1.0]))
		for k in 3:
			var a := deg_to_rad([-64.0, -20.0, 6.0, 40.0, 78.0, -40.0, 22.0, -4.0, 56.0][place])
			var node := SlidePaint.far(cloud)
			node.position = Vector3(sin(a) * 240.0, [30.0, 14.0, 62.0, 34.0, 10.0, 76.0, -30.0, -44.0, 80.0][place], -cos(a) * 240.0)
			node.scale = Vector3(1.6, 0.8 if place % 2 else 0.6, 1.0)
			high.add_child(node)
			place += 1
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/slide_stars.gdshader")
	var stars := SlidePaint.far(stars(look))
	all.add_child(stars)
	for i in 2:
		all.add_child(SlidePaint.far(mesh("Comet")))
	return all


## Stars all round, also under the way.
static func stars(look: Material) -> ArrayMesh:
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 420:
		var a := deg_to_rad(dice.randf_range(-105.0, 105.0))
		var e := deg_to_rad(dice.randf_range(-42.0, 44.0))
		var out := Vector3(cos(e) * sin(a), sin(e), -cos(e) * cos(a))
		var right := out.cross(Vector3.UP).normalized()
		var up := right.cross(out)
		var great := i % 8 == 0
		var size := dice.randf_range(2.0, 3.6) if great else dice.randf_range(0.35, 0.9)
		tool.set_color([Color(1.0, 0.92, 0.66), Color(0.85, 0.92, 1.0), Color(1.0, 0.80, 0.95), Color(0.75, 0.95, 1.0)][i % 4])
		tool.set_uv(Vector2(dice.randf(), 0))
		for turn in (2 if great else 1):
			var x := right * size * (0.13 if great and turn == 0 else 1.0)
			var y := up * size * (0.13 if great and turn == 1 else 1.0)
			for corner: Vector3 in [x, y, -x, x, -x, -y]:
				tool.add_vertex(out * 244.0 + corner)
	tool.set_material(look)
	return tool.commit()


func breathe(node: Node3D, part: float, time: float) -> void:
	super(node, part, time)
	(node.get_child(1) as Node3D).visible = part > 0.35
	var stars := node.get_child(2) as MeshInstance3D
	stars.visible = part > 0.02
	((stars.mesh as ArrayMesh).surface_get_material(0) as ShaderMaterial).set_shader_parameter("strength", part)
	for i in 2:  # comets fall across the sky, one after the other
		var comet := node.get_child(3 + i) as Node3D
		var t := fposmod(time / 7.0 + i * 0.5, 1.0) * 2.6
		comet.visible = t < 1.0 and part > 0.8
		if comet.visible:
			var side := -1.0 if i else 1.0
			comet.position = Vector3(side * lerpf(-150.0, 130.0, t), lerpf(120.0, 34.0, t), -205.0)
			comet.basis = Basis.looking_at(Vector3(side * 280.0, -86.0, 0.0), Vector3.UP, true).scaled(Vector3.ONE * 2.4 * minf(1.0, minf(t, 1.0 - t) * 6.0 + 0.02))
