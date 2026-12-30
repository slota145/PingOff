extends SlidePainted
## The valley of the dinosaurs (docs/references/slide_worlds.jpg, on the left): a green jungle in a warm sea, long necks that look over the way,
## a triceratops that trots along, flying reptiles, the ribs of a giant over the ice and a volcano that bursts and throws coins
## (slide.gd: "the volcano"). In the way stand eggs with a baby in them: after a bump it hops away (Hatchling).

const SCENES: Array[String] = ["long", "trot", "nest", "ribs", "grove", "lava", "stego", "skull"]
## Metres of the climate where the ribs of the giant begin, and where the volcano bursts.
const RIBS: Array[float] = [70.0, 236.0]
const BURSTS: Array[float] = [128.0, 268.0]

## Seconds since the volcano burst, for all that draws it.
static var burst := 99.0

var _bag: Array[String] = []
var _blue := false
static var _lava: ArrayMesh


func _init() -> void:
	trim = Color("#ff8a2a")
	snow = Color("#f4fbf0")
	ground = Color("#8ccb55")
	bed = Color("#b9e4f5")
	wall = Color("#6cc0dc")
	closer = 2.0
	rough = 0.75
	moods = [
		[Color(0.22, 0.62, 0.90), Color(0.99, 0.91, 0.74), Color(1.00, 0.92, 0.76), 0.86, Color(0.70, 0.82, 0.92)],
		[Color(0.42, 0.36, 0.72), Color(1.00, 0.72, 0.52), Color(1.00, 0.80, 0.62), 0.84, Color(0.76, 0.72, 0.96)],
	]
	sea = [Color(0.10, 0.60, 0.62), Color(0.36, 0.84, 0.74), Color(0.96, 1.0, 0.92)]
	crumbs = Color("#fff0cf")


func dress_up() -> void:
	super()
	for thing in _models:
		var model := _models[thing]
		for i in model.get_surface_count():
			var look := model.surface_get_material(i) as StandardMaterial3D
			if look.resource_name == "paint_both":
				look.roughness = rough
			elif look.resource_name == "glow_both":
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				if thing in ["FarVolcano", "FarSweets", "Cloud"]:
					if _haze == null:
						_haze = look.duplicate()
						_haze.disable_fog = true
					model.surface_set_material(i, _haze)


func scenery(track: SlideTrack, from: float, to: float) -> void:
	audience(track, from, to)
	var r := track.random
	for begin in RIBS:
		for place in every(track, from, to, 9999.0, begin):
			_giant(track, place)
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
		by(track, "Palm" if r.randf() < 0.6 else "PalmLow", s + r.randf_range(3.0, 8.0), -side, r.randf_range(3.6, 5.6), r.randf_range(0.85, 1.3))
		side = -side
		s += r.randf_range(12.0, 17.0)
	# leaves everywhere: the jungle has no empty places
	s = maxf(from, 2.0)
	while s < to:
		for way: float in [-1.0, 1.0]:
			by(track, ["Fern", "Broad", "Fern", "Bush", "Rocks"][r.randi_range(0, 4)], s + r.randf_range(-1.0, 1.0), way, r.randf_range(4.6, 7.6), r.randf_range(0.7, 1.2))
			if r.randf() < 0.45 and calm(track, s, way, 6.0):
				by(track, "Fern", s + r.randf_range(-1.0, 1.0), way, r.randf_range(1.5, 2.6), r.randf_range(0.5, 0.75))
		s += 4.2
	_bay(track, from, to)
	plant_all(track, to)


func _scene(track: SlideTrack, what: String, s: float, side: float) -> void:
	var near := calm(track, s, side)
	var r := track.random
	match what:
		"long":
			_blue = not _blue
			var at := track.beside(s + 3.0, side * (track.half_at(s + 3.0) + 6.4), 2.5, -side * 0.75)
			_long(track, at, s + 14.0, "Blue" if _blue else "")
		"trot":
			var path := PackedVector3Array()
			for k in 9:
				var away := s - 3.0 + k * 1.5
				var u := side * (track.half_at(away) + (3.4 if near else 5.4))
				var at := track.place(away, u)
				at.y = track.snow_level(away, u)
				path.append(at)
			_trot(alive(track, "Trike", Transform3D(Basis.IDENTITY, path[0]), s + 14.0), path)
			by(track, "Bush", s + 4.0, side, 6.6, 1.0)
		"nest":
			by(track, "Nest", s, side, 2.9 if near else 5.0, 1.0, 0.2)
			_hop(alive(track, "Hatchling", track.beside(s + 2.6, side * (track.half_at(s) + (2.4 if near else 4.8)), 1.05, -side * 0.6), s + 8.0))
			by(track, "Broad", s - 2.0, side, 4.6, 1.2)
		"ribs":
			by(track, "Ribs", s + 1.0, side, 3.4 if near else 5.2, 1.0, 0.15)
			by(track, "Bones", s + 5.0, side, 2.6 if near else 4.8, 1.0)
		"grove":
			for k in 3:
				by(track, "Palm" if k % 2 else "PalmLow", s + k * 2.6, side, 3.4 + 1.3 * (k % 2) + (0.0 if near else 1.0), r.randf_range(0.9, 1.3))
			by(track, "Mushrooms", s + 6.6, side, 2.6 if near else 5.0, 1.2)
		"lava":
			var out := 3.4 if near else 5.4
			var at := track.beside(s, side * (track.half_at(s) + out), 1.0, 0.0)
			put("Pool", at)
			_pool(track, at, s + 4.0)
			by(track, "Rocks", s + 3.6, side, 4.4, 1.2)
		"stego":
			_hop(alive(track, "Stego", track.beside(s, side * (track.half_at(s) + (3.6 if near else 5.4)), 1.7, -side * 0.9), s + 8.0), 0.12, 0.5)
			by(track, "Mushrooms", s + 3.4, side, 5.4, 1.0)
		"skull":
			by(track, "Skull", s, side, 2.8 if near else 5.0, 1.1, 0.7)
			by(track, "Bones", s + 3.0, side, 3.4 if near else 5.6, 0.9)
			by(track, "PalmLow", s + 4.0, side, 5.8, 1.1)


## The neck sways round its root and dips: the friendly head looks at who comes.
func _long(track: SlideTrack, at: Transform3D, to: float, color: String) -> void:
	var body := alive(track, "Long" + color, at, to)
	var neck := MeshInstance3D.new()
	neck.mesh = mesh("LongNeck" + color)
	neck.position = Vector3(0, 1.08, 0.42)
	body.add_child(neck)
	var t0 := track.random.randf() * TAU
	var sway := neck.create_tween().set_loops()
	sway.tween_method(func(t: float) -> void:
		neck.rotation = Vector3(0.22 + 0.20 * sin(t + t0), 0.22 * sin(t * 2.0 + t0), 0.05 * sin(t)), 0.0, TAU, 5.0)


## Trots beside the ice with the penguin, turns round and comes back.
static func _trot(who: MeshInstance3D, path: PackedVector3Array) -> void:
	var size := 1.6
	var ahead := (path[8] - path[0]).normalized()
	var go := func(t: float, back: bool) -> void:
		var k := clampf((1.0 - t if back else t) * 8.0, 0.0, 7.999)
		var step := absf(sin(t * PI * 7.0))
		who.position = path[int(k)].lerp(path[int(k) + 1], k - int(k)) + Vector3(0, 0.22 * step, 0)
		var way := -ahead if back else ahead
		who.basis = Basis(Vector3.UP, atan2(way.x, way.z)) * Basis(Vector3.BACK, 0.05 * sin(t * PI * 14.0)) * Basis.from_scale(Vector3(size, size * (0.96 + 0.06 * step), size))
	var turn := func(t: float) -> void:
		who.basis = Basis(Vector3.UP, atan2(ahead.x, ahead.z) + t * PI).scaled(Vector3.ONE * size)
	go.call(0.0, false)
	var tween := who.create_tween().set_loops()
	tween.tween_method(go.bind(false), 0.0, 1.0, 2.2)
	tween.tween_method(turn, 0.0, 1.0, 0.4)
	tween.tween_method(go.bind(true), 0.0, 1.0, 2.2)
	tween.tween_method(turn, 1.0, 2.0, 0.4)


## Jumps for joy on the spot.
static func _hop(who: MeshInstance3D, high := 0.55, beat := 0.26) -> void:
	var low := who.position.y
	var size := who.scale.x
	var turn := who.basis.orthonormalized()
	var tween := who.create_tween().set_loops()
	tween.tween_method(func(t: float) -> void:
		var up := absf(sin(t * TAU))
		who.position.y = low + high * up
		who.basis = turn * Basis(Vector3.UP, 0.35 * sin(t * TAU)) * Basis.from_scale(Vector3(size * (1.06 - 0.10 * up), size * (0.92 + 0.14 * up), size * (1.06 - 0.10 * up))), 0.0, 1.0, beat * 4.0)


## Glowing lava between the stones, bubbles rise from it.
func _pool(track: SlideTrack, at: Transform3D, to: float) -> void:
	if _lava == null:
		var points := PackedVector3Array([Vector3.ZERO])
		var uv := PackedVector2Array([Vector2.ZERO])
		var corners := PackedInt32Array()
		for k in 14:
			var a := TAU * k / 14.0
			points.append(Vector3(cos(a) * 1.75, 0, sin(a) * 1.5))
			uv.append(Vector2(cos(a), sin(a) * 1.5))
			corners.append_array([0, 1 + k, 1 + (k + 1) % 14])
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = points
		arrays[Mesh.ARRAY_TEX_UV] = uv
		arrays[Mesh.ARRAY_INDEX] = corners
		_lava = ArrayMesh.new()
		_lava.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/lava.gdshader")
		_lava.surface_set_material(0, look)
	var node := MeshInstance3D.new()
	node.mesh = _lava
	node.transform = at.translated_local(Vector3(0, 0.34, 0))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	track.keep(node, to)
	for i in 3:
		var drop := MeshInstance3D.new()
		drop.mesh = Puff.ball(Color("#ffb23c"), 0.13)
		drop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		drop.visibility_range_end = 45.0
		node.add_child(drop)
		var from := Vector3(0.9 * sin(i * 2.1), 0, 0.7 * cos(i * 2.1))
		var jump := drop.create_tween().set_loops()
		jump.tween_method(func(t: float) -> void:
			var part := fposmod(t + i / 3.0, 1.0)
			drop.position = from * (1.0 + 0.5 * part) + Vector3(0, 3.6 * part * (1.0 - part) - 0.1, 0), 0.0, 1.0, 1.5)


## The ribs of a giant over the ice, its head looks at who comes from beside the way.
func _giant(track: SlideTrack, begin: float) -> void:
	for k in 7:
		var s := begin + k * 2.6
		var size := 0.92 + 0.10 * sin(PI * (k + 0.5) / 7.0)
		put("Rib", Transform3D(Basis(Vector3.UP, -track.heading(s)).scaled(Vector3(1.0, size, 1.0)), track.place(s, 0.0)))


# --- the sea ---

func _bay(track: SlideTrack, from: float, to: float) -> void:
	var r := track.random
	var s := from
	while s < to:
		var side := -1.0 if r.randf() < 0.5 else 1.0
		put("Isle", afloat(track, s, side, r.randf_range(7.0, 26.0), r.randf_range(0.9, 1.7), INF, 0.1))
		put("Iceberg", afloat(track, s + 8.0, -side, r.randf_range(8.0, 36.0), r.randf_range(0.8, 1.9), INF, 0.4))
		s += r.randf_range(17.0, 25.0)
	for place in every(track, from, to, 150.0, 52.0):
		var side := 1.0 if int(place / 150.0) % 2 else -1.0
		var at := afloat(track, place, side, r.randf_range(17.0, 20.0), 1.0, 0.0, 0.3)
		put("Volcano", at)
		var smoke := alive(track, "Smoke", at.translated(Vector3(0, 17.2, 0)), place + 16.0)
		smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var size := smoke.scale
		var puff := smoke.create_tween().set_loops()
		puff.tween_property(smoke, "scale", size * 1.12, 1.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		puff.tween_property(smoke, "scale", size, 1.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


# --- the sky ---

func around() -> Node3D:
	burst = 99.0
	var all := Node3D.new()
	var low := Node3D.new()
	all.add_child(low)
	horizon(low, "FarSweets", [[-46.0, 214.0, 0.0, 1.2], [-6.0, 224.0, 0.0, 1.1], [34.0, 214.0, 0.0, 1.25], [76.0, 208.0, 0.0, 1.1], [-84.0, 208.0, 0.0, 1.1]])
	horizon(low, "FarVolcano", [[13.0, 228.0, 0.0, 1.25], [-58.0, 226.0, 0.0, 0.8]])
	var high := Node3D.new()
	all.add_child(high)
	horizon(high, "Cloud", [[-52.0, 235.0, 66.0, 1.4], [-24.0, 240.0, 84.0, 1.0], [38.0, 235.0, 80.0, 1.3], [64.0, 235.0, 60.0, 1.2]])
	for i in 3:
		var flyer := MeshInstance3D.new()
		flyer.mesh = mesh("Flyer")
		flyer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		all.add_child(flyer)
		for wing: String in ["WingR", "WingL"]:
			var one := MeshInstance3D.new()
			one.mesh = mesh(wing)
			one.position.x = 0.12 if wing == "WingR" else -0.12
			one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			flyer.add_child(one)
	# what the great volcano throws: drops of lava and a column of smoke
	var a := deg_to_rad(13.0)
	var top := Node3D.new()
	top.position = Vector3(sin(a) * 222.0, 42.0, -cos(a) * 222.0)
	all.add_child(top)
	for i in 22:
		var drop := MeshInstance3D.new()
		var hot := i < 14
		drop.mesh = _far_ball(Color("#ffb13a") if i % 2 else Color("#ff7a35")) if hot else _far_ball(Color("#e9d3cb") if i % 2 else Color("#d9bcb8"))
		drop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		top.add_child(drop)
	return all


static func _far_ball(color: Color) -> SphereMesh:
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 10
	ball.rings = 5
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.disable_fog = true
	look.albedo_color = color
	ball.material = look
	return ball


func breathe(node: Node3D, part: float, time: float) -> void:
	super(node, part, time)
	for i in 3:  # they circle in front of the penguin
		var flyer := node.get_child(2 + i) as Node3D
		var a := time * (0.32 + 0.04 * i) + i * 2.2
		flyer.position = Vector3(15.0 * cos(a) + (i - 1) * 7.0, 10.0 + i * 1.8 + sin(time * 1.1 + i) + 30.0 * (1.0 - part), -36.0 + 10.0 * sin(a))
		flyer.basis = Basis(Vector3.UP, -a) * Basis(Vector3.BACK, 0.35)
		flyer.scale = Vector3.ONE * 1.7
		var flap := 0.55 * sin(time * 5.0 + i * 2.0) + 0.1
		(flyer.get_child(0) as Node3D).rotation.z = flap
		(flyer.get_child(1) as Node3D).rotation.z = -flap
	var top := node.get_child(5) as Node3D
	top.visible = part > 0.5
	for i in top.get_child_count():
		var drop := top.get_child(i) as Node3D
		if i < 14:  # lava: always a little, in a burst high and wide
			var big := burst < 3.6
			var t := fposmod(burst * 0.55 + i / 14.0, 1.0) if big else fposmod(time * 0.5 + i / 14.0, 1.0)
			var strong := 1.0 if big else 0.28
			drop.position = Vector3(sin(i * 2.4) * 42.0 * t * strong, (110.0 * t * (1.0 - t) * (0.7 + 0.3 * sin(i * 1.7)) - 26.0 * t * t) * strong, 0)
			drop.scale = Vector3.ONE * (4.6 if big else 1.0) * (1.1 - 0.7 * t)
			drop.visible = drop.position.y > -14.0
		else:
			var t := fposmod(time * 0.10 + i / 8.0, 1.0)
			drop.position = Vector3(16.0 * t * t + 2.5 * sin(i * 3.0), 34.0 * t, 1.0)
			drop.scale = Vector3.ONE * (1.5 + 6.5 * t) * minf(1.0, (1.0 - t) * 4.0) * (1.4 if burst < 5.0 else 1.0)
