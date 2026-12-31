extends SlidePainted
## The bottom of the sea (docs/references/slide_worlds.jpg, in the middle): the penguin rides through a wall of water into a garden of corals. Light falls
## from above, kelp waves, fish, turtles and mantas swim by, great shells show their pearls and an old ship sleeps in the sand. In the way sit puffer
## fish: after a bump one whizzes away like a balloon that loses its air (Hatchling). A yellow submarine lets coins sink down in bubbles.

const SCENES: Array[String] = ["corals", "clam", "kelp", "chest", "turtle", "jellies", "wreck", "shoal"]
## Metres of the climate where three arches of coral begin.
const BOWS: Array[float] = [58.0, 206.0]
const BUBBLES := 44

var _bag: Array[String] = []


func _init() -> void:
	pillar = "CoralA"
	pillar_size = 1.6
	gun = "GunReef"
	ball = "BallReef"
	chasm = "Rift"
	chasm_color = Color("#3fa9e8")
	cloud = Color("#b8f2ff")
	pillow = Color("#ffc4dc")
	heap = "CoralA"
	trim = Color("#ff7f8f")
	snow = Color("#eaf8f4")
	ground = Color("#dcc48c")
	rim = Color("#c4a672")
	bed = Color("#8fe0ee")
	wall = Color("#58bcd8")
	closer = 3.0
	dry = true
	wet = true
	weight = 0.74
	arches = [Vector2(BOWS[0], BOWS[0] + 14.0), Vector2(BOWS[1], BOWS[1] + 14.0)]
	surprises = [120.0]
	surprise = "submarine"
	visitor = "puff"
	rough = 0.75
	fog_begin = 16.0
	fog_end = 150.0
	moods = [
		[Color(0.50, 0.95, 0.98), Color(0.16, 0.60, 0.78), Color(0.98, 1.00, 0.90), 0.86, Color(0.62, 0.88, 1.00)],
		[Color(0.42, 0.62, 1.00), Color(0.20, 0.36, 0.76), Color(1.00, 0.94, 0.98), 0.84, Color(0.70, 0.76, 1.00)],
	]
	sea = [Color(0.10, 0.44, 0.62), Color(0.22, 0.66, 0.78), Color(0.80, 0.97, 1.0)]
	quick = 0.8
	crumbs = Color("#d8f8ff")


func dress_up() -> void:
	super()
	for thing: String in ["Kelp", "KelpLow", "Weeds"]:
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/slide_sway.gdshader")
		look.set_shader_parameter("much", 0.16 if thing == "Weeds" else 0.10)
		_models[thing].surface_set_material(0, look)


func enter(track: SlideTrack, s: float, first: bool) -> void:
	super(track, s, first)
	if not first:
		_curtain(track, s)


func leave(track: SlideTrack, s: float) -> void:
	_curtain(track, s)


func _curtain(track: SlideTrack, s: float) -> void:
	var sheet := QuadMesh.new()
	sheet.size = Vector2(320, 32)
	sheet.center_offset = Vector3(0, 14, 0)
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/slide_curtain.gdshader")
	sheet.material = look
	var node := MeshInstance3D.new()
	node.mesh = sheet
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.transform = Transform3D(Basis(Vector3.UP, -track.heading(s)), track.place(s, 0.0) * Vector3(1, 0, 1) + Vector3(0, -1.0, 0))
	track.keep(node, s)


func scenery(track: SlideTrack, from: float, to: float) -> void:
	audience(track, from, to)
	ground_floor(track, from, to, 0)
	var r := track.random
	for begin in BOWS:
		for place in every(track, from, to, 9999.0, begin):
			for k in 3:
				var s := place + k * 7.0
				put(["BowA", "BowB", "BowC"][k], Transform3D(Basis(Vector3.UP, -track.heading(s)) * Basis.from_scale(HIGHER), track.place(s, 0.0)))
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
			by(track, ["CoralA", "CoralB", "CoralC"][r.randi_range(0, 2)], s + 7.0, -side, r.randf_range(2.6, 3.6), r.randf_range(0.7, 1.0), r.randf_range(-0.4, 0.8))
		side = -side
		s += r.randf_range(12.0, 16.0)
	# green everywhere
	s = maxf(from, 2.0)
	while s < to:
		for way: float in [-1.0, 1.0]:
			by(track, ["Weeds", "KelpLow", "Weeds", "Rocks", "Shells"][r.randi_range(0, 4)], s + r.randf_range(-1.0, 1.0), way, r.randf_range(4.8, 6.6), r.randf_range(0.7, 1.2))
			if r.randf() < 0.5 and calm(track, s, way, 6.0):
				by(track, "Weeds", s + r.randf_range(-1.0, 1.0), way, r.randf_range(1.5, 2.6), r.randf_range(0.5, 0.8))
		s += 4.4
	_bottom(track, from, to)
	plant_all(track, to)


func _scene(track: SlideTrack, what: String, s: float, side: float) -> void:
	var out := 2.6 if calm(track, s, side) else 4.4
	var r := track.random
	match what:
		"corals":
			by(track, "CoralA", s, side, out + 0.2, 1.1, 0.4)
			by(track, "CoralB", s + 3.2, side, out + 0.8, 1.0, 0.3)
			by(track, "CoralC", s + 6.0, side, out, 0.9, 0.5)
		"clam":
			_clam(track, track.beside(s + 1.0, side * (track.half_at(s) + out + 0.9), 1.0, -side * 0.45), s + 7.0)
			by(track, "Weeds", s + 3.6, side, out, 1.0)
		"kelp":
			for k in 4:
				by(track, "Kelp", s + k * 1.9, side, out + 0.9 + 1.1 * (k % 2), r.randf_range(0.8, 1.2))
		"chest":
			by(track, "Chest", s, side, out + 0.2, 1.1, 0.5)
			by(track, "Kelp", s - 2.4, side, out + 1.8, 0.9)
			by(track, "Shells", s + 2.6, side, out, 0.9)
		"turtle":
			_turtle(track, s, side)
			by(track, "CoralB", s + 4.0, side, out + 0.6, 1.0, 0.4)
		"jellies":
			for k in 3:
				_jelly(track, "Jelly" if k % 2 else "JellyBlue", track.place(s + k * 3.4, side * (track.half_at(s) + 2.6 + 1.5 * (k % 2)), 3.4 + 1.1 * ((k * 2) % 3)), r.randf_range(0.65, 0.95), s + 12.0)
			by(track, "Rocks", s + 2.0, side, out + 0.4, 1.0)
		"wreck":
			put("Wreck", on_floor(track, s + 6.0, side, 6.0, 1.45, 0.45))
			by(track, "CoralC", s, side, out, 0.9, 0.3)
		"shoal":
			_shoal(track, ["ShoalA", "ShoalB", "ShoalC"][r.randi_range(0, 2)], s, side)
			by(track, "CoralA", s + 2.0, side, out + 0.5, 1.0, 0.4)


## The lid opens and closes softly, and the pearl shines.
func _clam(track: SlideTrack, at: Transform3D, to: float) -> void:
	var shell := alive(track, "Clam", at, to)
	var lid := MeshInstance3D.new()
	lid.mesh = mesh("ClamLid")
	lid.position = Vector3(0, 0.744, -0.698)
	shell.add_child(lid)
	lid.create_tween().set_loops().tween_method(func(t: float) -> void:
		lid.rotation.x = 0.30 - 0.42 * smoothstep(-0.7, 0.4, sin(t)), 0.0, TAU, 3.6)


## Swims along beside the way, its flippers beat.
func _turtle(track: SlideTrack, s: float, side: float) -> void:
	var body := alive(track, "Turtle", Transform3D(Basis.IDENTITY, track.place(s, side * 7.0, 3.0)), s + 20.0)
	var flips: Array[MeshInstance3D] = []
	for name_: String in ["FlipR", "FlipL"]:
		var one := MeshInstance3D.new()
		one.mesh = mesh(name_)
		one.position = Vector3(0.5 if name_ == "FlipR" else -0.5, 0.02, 0.42)
		one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		body.add_child(one)
		flips.append(one)
	var from := body.position
	var to := track.place(s + 17.0, side * (track.half_at(s) + 2.2), 2.4)
	var way := (to - from).normalized()
	body.create_tween().set_loops().tween_method(func(t: float) -> void:
		var there := 0.5 - 0.5 * cos(t)
		body.position = from.lerp(to, there) + Vector3(0, 0.5 * sin(t * 3.0), 0)
		var go := way * (1.0 if sin(t) > 0.0 else -1.0)
		var turn := atan2(go.x, go.z)
		body.basis = Basis(Vector3.UP, lerp_angle(body.rotation.y, turn, 0.06)) * Basis(Vector3.BACK, 0.14 * sin(t * 2.0)) * Basis.from_scale(Vector3.ONE * 1.35)
		var flap := 0.5 * sin(t * 9.0)
		flips[0].rotation.z = flap
		flips[1].rotation.z = -flap, 0.0, TAU, 9.0)


## Pulses and climbs a little with each beat.
func _jelly(track: SlideTrack, which: String, at: Vector3, size: float, to: float) -> void:
	var node := alive(track, which, Transform3D(Basis.IDENTITY, at), to)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var own := track.random.randf() * TAU
	node.create_tween().set_loops().tween_method(func(t: float) -> void:
		var beat := sin(t * 2.0 + own)
		node.position = at + Vector3(0.4 * sin(t + own), 0.55 * sin(t * 2.0 + own - 0.9), 0)
		node.scale = Vector3(1.0 - 0.13 * beat, 1.0 + 0.12 * beat, 1.0 - 0.13 * beat) * size, 0.0, TAU, 4.4)


## Fish that swim over the way from one side to the other.
func _shoal(track: SlideTrack, which: String, s: float, side: float) -> void:
	var from := track.place(s + 10.0, side * 13.0, 3.6)
	var to := track.place(s + 4.0, -side * 13.0, 4.6)
	var way := (to - from).normalized()
	var node := alive(track, which, Transform3D(Basis.looking_at(way, Vector3.UP, true).scaled(Vector3.ONE * 1.2), from), s + 14.0)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var own := track.random.randf()
	node.create_tween().set_loops().tween_method(func(t: float) -> void:
		var part := fposmod(t + own, 1.0)
		node.position = from.lerp(to, part) + Vector3(0, 0.5 * sin(part * 12.0), 0)
		node.basis = Basis.looking_at(way, Vector3.UP, true) * Basis(Vector3.UP, 0.16 * sin(part * 26.0)) * Basis.from_scale(Vector3.ONE * 1.2 * minf(1.0, minf(part, 1.0 - part) * 8.0 + 0.02)), 0.0, 1.0, 7.0)


## The sand beside the way.
func _bottom(track: SlideTrack, from: float, to: float) -> void:
	var r := track.random
	var s := from
	while s < to:
		for side: float in [-1.0, 1.0]:
			put(["CoralA", "CoralB", "CoralC", "Rocks"][r.randi_range(0, 3)], on_floor(track, s, side, r.randf_range(3.0, 9.0), r.randf_range(1.4, 2.4), r.randf_range(-0.6, 0.6)))
			put("Kelp", on_floor(track, s + 3.0, side, r.randf_range(4.0, 16.0), r.randf_range(1.2, 2.2)))
			if r.randf() < 0.6:
				put("Kelp", on_floor(track, s + 5.0, side, r.randf_range(14.0, 34.0), r.randf_range(1.8, 3.2)))
			put("Rocks", on_floor(track, s + 6.0, side, r.randf_range(12.0, 40.0), r.randf_range(2.0, 4.5)))
		s += r.randf_range(9.0, 13.0)


# --- round the camera ---

func around() -> Node3D:
	var all := Node3D.new()
	var low := Node3D.new()
	all.add_child(low)
	horizon(low, "FarReef", [[-44.0, 214.0, 0.0, 1.5], [6.0, 226.0, 0.0, 1.3], [52.0, 212.0, 0.0, 1.5]])
	horizon(low, "FarKelp", [[-21.0, 208.0, 0.0, 1.3], [27.0, 206.0, 0.0, 1.5], [-76.0, 200.0, 0.0, 1.4], [80.0, 200.0, 0.0, 1.4]])
	var high := Node3D.new()
	all.add_child(high)
	high.add_child(SlidePaint.far(_shafts()))
	for i in 2:
		all.add_child(SlidePaint.far(mesh("Ray")))
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = bubble()
	many.instance_count = BUBBLES
	many.custom_aabb = AABB(Vector3(-40, -30, -60), Vector3(80, 60, 80))
	var bubbles := MultiMeshInstance3D.new()
	bubbles.multimesh = many
	bubbles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	all.add_child(bubbles)
	return all


## Light that falls down from the top of the sea.
static func _shafts() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dice := RandomNumberGenerator.new()
	dice.seed = 3
	for i in 11:
		var x := -92.0 + 18.5 * i + dice.randf_range(-5.0, 5.0)
		var z := -dice.randf_range(70.0, 130.0)
		var wide := dice.randf_range(3.0, 8.0)
		var strong := dice.randf_range(0.10, 0.24)
		var top := x * 0.72
		for part: Array in [[-1.0, 0.0, 0.0, 1.0], [0.0, 1.0, 1.0, 0.0]]:
			var a := Vector3(top + part[0] * wide, 78.0, z)
			var b := Vector3(top + part[1] * wide, 78.0, z)
			var c := Vector3(x + part[0] * wide * 1.9, -4.0, z)
			var d := Vector3(x + part[1] * wide * 1.9, -4.0, z)
			for corner: Array in [[a, part[2]], [b, part[3]], [c, -1.0], [b, part[3]], [d, -1.0], [c, -1.0]]:
				tool.set_color(Color(0.80, 1.0, 0.98, strong * maxf(0.0, corner[1])))
				tool.add_vertex(corner[0])
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	look.vertex_color_use_as_albedo = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.disable_fog = true
	tool.set_material(look)
	return tool.commit()


func breathe(node: Node3D, part: float, time: float) -> void:
	super(node, part, time)
	var high := node.get_child(1) as Node3D
	high.visible = part > 0.3
	high.rotation.z = 0.03 * sin(time * 0.35)
	for i in 2:  # mantas glide over the way
		var ray := node.get_child(2 + i) as Node3D
		var a := time * (0.21 + 0.05 * i) + i * 3.0
		ray.visible = part > 0.6
		ray.position = Vector3(20.0 * cos(a), 8.5 + i * 3.0 + 1.2 * sin(time * 0.7 + i), -38.0 + 14.0 * sin(a))
		ray.basis = Basis(Vector3.UP, -a) * Basis(Vector3.BACK, 0.30 + 0.12 * sin(time * 1.7 + i))
		ray.scale = Vector3.ONE * (2.2 - 0.5 * i)
	var bubbles := (node.get_child(4) as MultiMeshInstance3D)
	bubbles.visible = part > 0.4
	var here := node.global_position
	for k in BUBBLES:  # they stay where they are while the penguin rides by, and come again in front of it
		var x := fposmod(sin(k * 12.9) * 437.0, 1.0) * 26.0 - 13.0
		var z := -fposmod(sin(k * 78.2) * 127.0 * 50.0 + here.z, 50.0)
		var up := fposmod(k * 1.37 + time * (0.9 + 0.5 * fposmod(k * 0.37, 1.0)), 13.0)
		var size := (0.12 + 0.34 * pow(fposmod(k * 0.618, 1.0), 2.0)) * smoothstep(0.0, 1.0, up) * smoothstep(-1.0, -5.0, z)
		bubbles.multimesh.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3.ONE * maxf(size, 0.001)), Vector3(x + 0.3 * sin(time * 2.0 + k), up - 1.0 - here.y, z)))
