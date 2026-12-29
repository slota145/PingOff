class_name FloeSparks
extends Node3D
## Makes shots easy to see on white snow: coloured snowballs with an outline and a tail, a flash at the launcher, stars and rings where they land.
## Everything of one kind is one draw call.

const SHOTS := 120
const MARKS := 48
## Our shots have the colour of the launcher, theirs are always red and orange.
const OURS: Dictionary[String, Color] = {"hand": Color("#1f7bff"), "sling": Color("#1f7bff"), "crank": Color("#7a3cff"), "trumpet": Color("#ffab00"),
	"straw": Color("#ff2f8e"), "fish": Color("#ff7a00"), "melon": Color("#16a83c"), "dryer": Color("#00b4e6"), "rod": Color("#00a88f"), "catfish": Color("#ff8a1f")}
const THEIRS := Color("#ff3b1f")
## Size of the ball and the longest tail in metres.
const LOOK: Dictionary[String, Vector2] = {"hand": Vector2(1.3, 6.0), "sling": Vector2(1.4, 9.0), "crank": Vector2(1.0, 6.0), "trumpet": Vector2(1.1, 4.0),
	"straw": Vector2(1.2, 45.0), "fish": Vector2(2.4, 8.0), "melon": Vector2(2.4, 7.0), "rod": Vector2(1.0, 20.0), "catfish": Vector2(1.9, 7.0)}
## A tail stays in the air this long after the ball is gone.
const FADE := 0.25

## What flies behind the player's own snowballs (docs/references/trail_trails.jpg): colour of the tail, the bits in it: shapes and colours, how they fall,
## how they turn.
const SMOKES: Dictionary[String, Dictionary] = {
	"smoke_bubbles": {"tail": "#7fd4ff", "shapes": ["bubble"], "tints": ["#c9f3ff", "#ffd9f6", "#d8ffe9"], "fall": 0.7, "size": 0.17},
	"smoke_stars": {"tail": "#ffb400", "shapes": ["star"], "tints": ["#ffe14d", "#ffc21f"], "fall": -1.0, "size": 0.20},
	"smoke_hearts": {"tail": "#ff4f93", "shapes": ["heart"], "tints": ["#ff6fa6", "#ff3f7f"], "fall": 0.5, "size": 0.20},
	"smoke_confetti": {"tail": "#9fd2ff", "shapes": ["paper"], "tints": ["#ff4d4d", "#ffd23c", "#3fa9ff", "#43c463", "#b45cff"], "fall": -3.0, "size": 0.16},
	"smoke_rainbow": {"tail": "#ff4d4d", "rainbow": true, "shapes": ["drop"], "tints": ["#ff4d4d", "#ff9a2a", "#ffe03c", "#4bd05f", "#3f9dff", "#9a5cff"], "fall": -4.0, "size": 0.14},
	"smoke_fish": {"tail": "#38b6e8", "shapes": ["fish", "drop"], "tints": ["#ff8a2a", "#bff0ff"], "fall": -5.0, "size": 0.26},
	"smoke_fire": {"tail": "#ff6a00", "shapes": ["drop"], "tints": ["#ffd23c", "#ff8a1f", "#ff5a1f"], "fall": 2.2, "size": 0.22},
	"smoke_comet": {"tail": "#7a34ff", "shapes": ["star", "moon"], "tints": ["#d9b8ff", "#ffe98a"], "fall": 0.0, "size": 0.19},
	"smoke_snow": {"tail": "#5fc8ff", "shapes": ["flake"], "tints": ["#ffffff", "#c9efff", "#9fdcff"], "fall": -1.2, "size": 0.22, "spins": true},
	"smoke_notes": {"tail": "#2fc4b0", "shapes": ["note"], "tints": ["#ff5fa8", "#ffd23c", "#4fb0ff", "#5fd06a"], "fall": 1.0, "size": 0.24},
	"smoke_flowers": {"tail": "#ff8fc4", "shapes": ["flower"], "tints": ["#ff8fc4", "#ffffff", "#ffd23c", "#b48fff"], "fall": -1.5, "size": 0.21, "spins": true},
	"smoke_candy": {"tail": "#ff5fa8", "shapes": ["candy"], "tints": ["#ff4d6a", "#4fd0a0", "#ffb03c", "#6fb4ff"], "fall": -3.5, "size": 0.25, "spins": true},
	"smoke_paws": {"tail": "#ff9a3c", "shapes": ["paw"], "tints": ["#ff9a3c", "#7a5040", "#ffd0a0"], "fall": 0.3, "size": 0.22},
	"smoke_leaves": {"tail": "#8fcf3a", "shapes": ["leaf"], "tints": ["#ff8a2a", "#e2503c", "#ffc83c", "#7fbf3a"], "fall": -1.4, "size": 0.23, "spins": true},
	"smoke_gold": {"tail": "#ffc21f", "shapes": ["coin"], "tints": ["#ffd84d", "#ffe98a"], "fall": -4.0, "size": 0.20, "spins": true},
}
const RAINBOW: Array[Color] = [Color("#ff4d4d"), Color("#ff9a2a"), Color("#ffe03c"), Color("#4bd05f"), Color("#3f9dff"), Color("#9a5cff")]
const BITS := 140

## The player and the chosen smoke ("" = none).
var mine: FloeFighter
var smoke := "":
	set(value):
		smoke = value if SMOKES.has(value) else ""
		_make_bits()
## One MultiMesh for each shape of the smoke; the bits: {at, move, tint, shape, age, life, size, turn}.
var _bit_nodes: Array[MultiMeshInstance3D] = []
var _bits: Array[Dictionary] = []
## Where the last bit of a shot was left.
var _left_at: Dictionary[int, Vector3] = {}
var _balls: MultiMesh
var _rims: MultiMesh
var _tails: MultiMesh
var _rings: MultiMesh
var _stars: MultiMesh
var _paws: MultiMesh
## Paw prints in the air behind a snow kitten: at, tint, turn, age.
var _prints: Array[Dictionary] = []
var _next_print: Dictionary[int, float] = {}
var _steps := 0
var _time := 0.0
## Tails by the number of the shot: from, to, tint, wide, long, left.
var _paths: Dictionary[int, Dictionary] = {}
var _marks: Array[Dictionary] = []


static func color(kind: String, ours: bool) -> Color:
	return OURS.get(kind, OURS["hand"]) if ours else THEIRS


func _ready() -> void:
	var ball := SphereMesh.new()
	ball.radius = 0.17
	ball.height = 0.34
	ball.radial_segments = 10
	ball.rings = 5
	_tails = _many(_tail(), SHOTS, _film(true))
	var rim := _film(false)
	rim.cull_mode = BaseMaterial3D.CULL_FRONT
	_rims = _many(ball, SHOTS, rim)
	_balls = _many(ball, SHOTS, _film(false))
	_rings = _many(_ring(), MARKS, _film(true))
	_stars = _many(_star(), MARKS, _film(true))
	_paws = _many(_paw(), MARKS, _film(true))


static func _film(clear: bool) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	if clear:
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		look.cull_mode = BaseMaterial3D.CULL_DISABLED
	return look


func _make_bits() -> void:
	for node in _bit_nodes:
		node.queue_free()
	_bit_nodes.clear()
	_bits.clear()
	if smoke:
		for shape: String in SMOKES[smoke].shapes:
			_many(outlined(shape), BITS, _film(true))
			_bit_nodes.append(get_child(get_child_count() - 1))


## A flat little picture: a dark edge round a bright shape (white, takes the colour of the bit), as big as a circle of radius 1.
static func outlined(shape: String) -> ArrayMesh:
	var points := PackedVector2Array()
	match shape:
		"star":
			for i in 10:
				points.append(Vector2.from_angle(PI / 2 + i * TAU / 10) * (1.0 if i % 2 == 0 else 0.48))
		"heart":
			for i in 24:
				var t := i * TAU / 24
				points.append(Vector2(pow(sin(t), 3.0), (13.0 * cos(t) - 5.0 * cos(2 * t) - 2.0 * cos(3 * t) - cos(4 * t) + 2.0) / 16.0))
		"paper":
			points = PackedVector2Array([Vector2(-0.9, -0.5), Vector2(0.9, -0.5), Vector2(0.9, 0.5), Vector2(-0.9, 0.5)])
		"drop":
			for i in 14:
				var t := i * TAU / 14
				points.append(Vector2(0.72 * sin(t) * pow(sin(t / 2.0), 1.3), cos(t)))
		"fish":
			points = PackedVector2Array([Vector2(1, 0), Vector2(0.75, 0.33), Vector2(0.3, 0.5), Vector2(-0.15, 0.36), Vector2(-0.45, 0.12), Vector2(-1, 0.55), Vector2(-0.8, 0),
				Vector2(-1, -0.55), Vector2(-0.45, -0.12), Vector2(-0.15, -0.36), Vector2(0.3, -0.5), Vector2(0.75, -0.33)])
		"moon":
			for i in 11:
				points.append(Vector2.from_angle(PI * 0.32 + i * PI * 1.36 / 10))
			for i in 9:
				points.append(Vector2(0.42, 0) + Vector2.from_angle(PI * 1.60 - i * PI * 1.20 / 8) * 0.72)
		"flake":
			for i in 6:
				for one: Array in [[-0.52, 0.24], [-0.17, 0.46], [-0.40, 0.70], [-0.24, 0.80], [-0.09, 0.66], [-0.09, 1.0], [0.09, 1.0], [0.09, 0.66], [0.24, 0.80], [0.40, 0.70], [0.17, 0.46]]:
					points.append(Vector2.from_angle(PI / 2 + i * TAU / 6 + float(one[0])) * float(one[1]))
		"flower":
			for i in 30:
				points.append(Vector2.from_angle(PI / 2 + i * TAU / 30) * (0.62 + 0.38 * absf(cos(i * PI * 5 / 30))))
		"leaf":
			points = PackedVector2Array([Vector2(0, 1), Vector2(0.45, 0.45), Vector2(0.58, -0.05), Vector2(0.4, -0.45), Vector2(0.09, -0.62), Vector2(0.07, -1),
				Vector2(-0.07, -1), Vector2(-0.09, -0.62), Vector2(-0.4, -0.45), Vector2(-0.58, -0.05), Vector2(-0.45, 0.45)])
		"candy":
			points = PackedVector2Array([Vector2(-0.5, 0.12), Vector2(-1, 0.5), Vector2(-0.9, 0), Vector2(-1, -0.5), Vector2(-0.5, -0.12)])
			for i in 7:
				points.append(Vector2.from_angle(-PI * 0.86 + i * PI * 0.72 / 6) * 0.55)
			points.append_array([Vector2(0.5, -0.12), Vector2(1, -0.5), Vector2(0.9, 0), Vector2(1, 0.5), Vector2(0.5, 0.12)])
			for i in 7:
				points.append(Vector2.from_angle(PI * 0.14 + i * PI * 0.72 / 6) * 0.55)
		"note":
			for i in 11:
				points.append(Vector2(-0.3, -0.62) + Vector2.from_angle(0.2 - i * 1.75 * PI / 10) * Vector2(0.44, 0.34))
			points.append_array([Vector2(-0.08, -0.2), Vector2(-0.08, 1.0), Vector2(0.75, 0.62), Vector2(0.75, 0.15), Vector2(0.12, 0.5), Vector2(0.12, -0.55)])
		"paw":
			return _paw_print()
		_:
			for i in 16:
				points.append(Vector2.from_angle(i * TAU / 16))
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var corners := Geometry2D.triangulate_polygon(points)
	var inside := Vector2(0, 0)
	for layer in 2:
		tool.set_color(Color(0.42, 0.30, 0.42) if layer == 0 else Color.WHITE)
		for i in corners:
			tool.add_vertex(Vector3(points[i].x, points[i].y, 0) if layer == 0 else Vector3((points[i].x - inside.x) * 0.78, (points[i].y - inside.y) * 0.78, 0.01))
	if shape in ["flower", "coin"]:  # the middle
		for i in 10:
			for k in 3:
				var p := Vector2.ZERO if k == 0 else Vector2.from_angle((i + k - 1) * TAU / 10) * (0.26 if shape == "flower" else 0.52)
				tool.set_color(Color(1.0, 0.86, 0.35) if shape == "flower" else Color(0.86, 0.72, 0.62))
				tool.add_vertex(Vector3(p.x, p.y, 0.02))
	if shape in ["bubble", "fish"]:  # a shine, an eye
		tool.set_color(Color.WHITE * 1.0 if shape == "bubble" else Color(0.1, 0.1, 0.2))
		for i in 8:
			for one: Vector2 in [Vector2.ZERO, Vector2.from_angle(i * TAU / 8), Vector2.from_angle((i + 1) * TAU / 8)]:
				var p := one * (0.2 if shape == "bubble" else 0.09) + (Vector2(-0.35, 0.4) if shape == "bubble" else Vector2(0.55, 0.12))
				tool.add_vertex(Vector3(p.x, p.y, 0.02))
	return tool.commit()


## A paw with a dark edge.
static func _paw_print() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for layer in 2:
		tool.set_color(Color(0.42, 0.30, 0.42) if layer == 0 else Color.WHITE)
		var more := 0.12 if layer == 0 else 0.0
		for pad: Array in [[0.0, -0.32, 0.50, 0.38], [-0.68, 0.18, 0.18, 0.25], [-0.25, 0.55, 0.19, 0.28], [0.25, 0.55, 0.19, 0.28], [0.68, 0.18, 0.18, 0.25]]:
			for i in 10:
				for one: float in [-1.0, float(i), float(i + 1)]:
					var far := Vector2.ZERO if one < 0.0 else Vector2(cos(one * TAU / 10) * (float(pad[2]) + more), sin(one * TAU / 10) * (float(pad[3]) + more))
					tool.add_vertex(Vector3(float(pad[0]) + far.x, float(pad[1]) + far.y, 0.01 * layer))
	return tool.commit()


## One bit of the smoke at a place; away = how fast it flies off.
func _leave(at: Vector3, away: Vector3, life: float, big := 1.0) -> void:
	if not smoke or _bits.size() >= BITS:
		return
	var look := SMOKES[smoke]
	var shape := randi() % (look.shapes as Array).size()
	var tints: Array = look.tints
	var tint := Color(tints[randi() % tints.size()] as String)
	if smoke == "smoke_fish":  # orange fish in blue drops
		tint = Color(tints[shape] as String)
	_bits.append({"at": at, "move": away, "tint": tint, "shape": shape, "age": 0.0, "life": life, "size": float(look.size) * big * randf_range(0.75, 1.25), "turn": randf_range(-0.6, 0.6),
		"spin": randf_range(-4.0, 4.0) if look.has("spins") or smoke in ["smoke_confetti", "smoke_stars", "smoke_comet"] else 0.0})


## Where one of the player's snowballs lands.
func splash(at: Vector3, big := 1.0) -> void:
	for i in 14:
		_leave(at, Vector3(randf_range(-1, 1), randf_range(0.1, 1.2), randf_range(-1, 1)).normalized() * randf_range(2.0, 4.2) * big, randf_range(0.5, 0.9), 1.25 * big)


## Before the round: three snowballs fly past with the new smoke (time = seconds since it was chosen).
func show_off(time: float, at: Vector3, eye: Vector3, delta: float) -> void:
	var tails := 0
	var balls := 0
	_show_bits(eye, delta)
	for i in 3:
		var t := (time - 0.1 - i * 0.55) / 0.85
		if smoke == "" or t < 0.0 or t > 1.25:
			continue
		var place := func(k: float) -> Vector3: return at + Vector3(-4.2 + 8.4 * k, -0.6 + 2.6 * k - 1.5 * k * k + 0.35 * i, 0)
		var now: Vector3 = place.call(minf(t, 1.0))
		var back: Vector3 = place.call(maxf(0.0, t - 0.42))
		var fade := clampf((1.25 - t) * 4.0, 0.0, 1.0)
		if t < 1.0:
			_smoke_behind(-1 - i, now, "hand")
			_rims.set_instance_transform(balls, Transform3D(Basis.from_scale(Vector3.ONE * 1.35), now))
			_rims.set_instance_color(balls, Color(SMOKES[smoke].tail as String))
			_balls.set_instance_transform(balls, Transform3D(Basis(), now))
			_balls.set_instance_color(balls, Color.WHITE)
			balls += 1
		elif time - delta < 0.1 + i * 0.55 + 0.85:
			splash(now)
			_left_at.erase(-1 - i)
		var many: Array = RAINBOW if SMOKES[smoke].has("rainbow") else [Color(SMOKES[smoke].tail as String)]
		for k in many.size():
			var off := Vector3(0, 0.075 * (2.5 - k), 0) if many.size() > 1 else Vector3.ZERO
			_put_tail(tails, back + off, now + off, 0.45 if many.size() > 1 else 1.1, Color(many[k], 0.9 * fade), eye)
			tails += 1
	_tails.visible_instance_count = tails
	_rims.visible_instance_count = balls
	_balls.visible_instance_count = balls


func _show_bits(eye: Vector3, delta: float) -> void:
	if _bit_nodes.is_empty():
		return
	var fall: float = SMOKES[smoke].fall
	var counts := PackedInt32Array()
	counts.resize(_bit_nodes.size())
	var left: Array[Dictionary] = []
	for bit in _bits:
		bit.age += delta
		if bit.age >= bit.life:
			continue
		left.append(bit)
		bit.move = (bit.move as Vector3) * exp(-2.2 * delta) + Vector3(0, fall * delta, 0)
		bit.at = (bit.at as Vector3) + (bit.move as Vector3) * delta
		bit.turn += float(bit.spin) * delta
		var at: Vector3 = bit.at
		var way := eye - at
		if way.length() < 0.2:
			continue
		var t: float = bit.age / bit.life
		var k: int = bit.shape
		var turned := Basis.looking_at(-way.normalized()) * Basis(Vector3.BACK, bit.turn)
		var big := float(bit.size) * _grow(at, eye) * minf(1.0, 0.35 + t * 6.0) * (1.0 - 0.4 * t * t)
		_bit_nodes[k].multimesh.set_instance_transform(counts[k], Transform3D(turned.scaled_local(Vector3.ONE * big), at))
		_bit_nodes[k].multimesh.set_instance_color(counts[k], Color(bit.tint, minf(1.0, 3.0 * (1.0 - t)) * smoothstep(0.8, 2.2, way.length())))
		counts[k] += 1
	_bits = left
	for k in _bit_nodes.size():
		_bit_nodes[k].multimesh.visible_instance_count = counts[k]


func _many(mesh: Mesh, most: int, look: Material) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = mesh
	many.instance_count = most
	many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-130, -10, -80), Vector3(260, 80, 160))
	add_child(node)
	return many


## A ribbon from the ball (z = 0) back to a point (z = -1), fading.
static func _tail() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for one: Array in [[-1.0, 0.0, 1.0], [1.0, 0.0, 1.0], [0.0, -1.0, 0.1]]:
		tool.set_color(Color(1, 1, 1, one[2]))
		tool.add_vertex(Vector3(0.17 * float(one[0]), 0, one[1]))
	return tool.commit()


static func _ring() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 20:
		var a := Vector3(cos(i * TAU / 20), sin(i * TAU / 20), 0)
		var b := Vector3(cos((i + 1) * TAU / 20), sin((i + 1) * TAU / 20), 0)
		for one: Array in [[a, 0.0], [b, 0.0], [a, 1.0], [b, 0.0], [b, 1.0], [a, 1.0]]:
			tool.set_color(Color(1, 1, 1, 0.25 + 0.75 * float(one[1])))
			tool.add_vertex((one[0] as Vector3) * (0.66 + 0.34 * float(one[1])))
	return tool.commit()


static func _star() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 16:
		for one: float in [-1.0, float(i), float(i + 1)]:
			tool.set_color(Color.WHITE)
			var far := 0.0 if one < 0.0 else 1.0 if int(one) % 2 == 0 else 0.45
			tool.add_vertex(Vector3(cos(one * TAU / 16), sin(one * TAU / 16), 0) * far)
	return tool.commit()


## A cat's paw: one big pad and four toes.
static func _paw() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_color(Color.WHITE)
	for pad: Array in [[0.0, -0.32, 0.56, 0.44], [-0.68, 0.18, 0.21, 0.29], [-0.25, 0.55, 0.22, 0.32], [0.25, 0.55, 0.22, 0.32], [0.68, 0.18, 0.21, 0.29]]:
		for i in 10:
			for one: float in [-1.0, float(i), float(i + 1)]:
				var far := 0.0 if one < 0.0 else 1.0
				tool.add_vertex(Vector3(float(pad[0]) + cos(one * TAU / 10) * far * float(pad[2]), float(pad[1]) + sin(one * TAU / 10) * far * float(pad[3]), 0))
	return tool.commit()


## Left, right, left, right: the kitten leaves prints that hang in the air for a moment.
func _show_paws(game: FloeRound, us: int, eye: Vector3, delta: float) -> void:
	var flying := {}
	for one in game.shots:
		if one.kind != "catfish":
			continue
		var id: int = one.id
		flying[id] = true
		_next_print[id] = float(_next_print.get(id, 0.03)) - delta
		if _next_print[id] <= 0.0 and _prints.size() < MARKS:
			_next_print[id] = 0.09
			_steps += 1
			var side := (one.move as Vector3).cross(Vector3.UP).normalized() * (0.32 if _steps % 2 == 0 else -0.32)
			_prints.append({"at": seen_at(one) + side, "tint": color("catfish", (one.by as FloeFighter).team == us), "turn": side.x + side.z, "age": 0.0})
	for id: int in _next_print.keys():
		if not flying.has(id):
			_next_print.erase(id)
	for print_ in _prints:
		print_.age += delta
	_prints = _prints.filter(func(one: Dictionary) -> bool: return one.age < 0.8)
	for i in _prints.size():
		var at: Vector3 = _prints[i].at
		var t: float = _prints[i].age / 0.8
		var way := eye - at
		if way.length() < 0.1:
			way = Vector3.BACK
		var turned := Basis.looking_at(-way.normalized()) * Basis(Vector3.BACK, float(_prints[i].turn) * 0.8)
		_paws.set_instance_transform(i, Transform3D(turned.scaled_local(Vector3.ONE * 0.17 * _grow(at, eye) * minf(1.0, 0.4 + t * 5.0)), at))
		_paws.set_instance_color(i, Color(_prints[i].tint, (1.0 - t) * smoothstep(1.2, 3.0, way.length())))
	_paws.visible_instance_count = _prints.size()


## The launcher is held in the right wing, although the rules throw from the middle of the body.
static func beside(who: FloeFighter) -> Vector3:
	return Vector3(-cos(who.yaw), 0, sin(who.yaw)) * 0.45


static func seen_at(shot: Dictionary) -> Vector3:
	var at: Vector3 = shot.at
	return at + beside(shot.by) * maxf(0.0, 1.0 - at.distance_to(shot.from) / 5.0)


## Far things are drawn a little bigger, so they do not vanish on a small screen.
static func _grow(at: Vector3, eye: Vector3) -> float:
	return 1.0 + minf(at.distance_to(eye), 50.0) / 22.0


func _put_tail(i: int, from: Vector3, to: Vector3, wide: float, tint: Color, eye: Vector3) -> void:
	var way := to - from
	var side := way.cross(eye - to)
	side = side.normalized() if side.length() > 0.001 else Vector3.RIGHT
	_tails.set_instance_transform(i, Transform3D(Basis(side * wide, way.cross(side).normalized(), way), to))
	_tails.set_instance_color(i, tint)


func _tint(kind: String, by: FloeFighter, us: int) -> Color:
	return Color(SMOKES[smoke].tail as String) if by == mine and smoke else color(kind, by.team == us)


## Bits along the way of the ball, evenly, however fast it is.
func _smoke_behind(id: int, at: Vector3, kind: String) -> void:
	if not _left_at.has(id):
		_left_at[id] = at
		return
	var gap := 0.5 if kind in ["hand", "sling"] else 0.9 if kind != "straw" else 1.8
	var way := at - _left_at[id]
	for i in mini(8, int(way.length() / gap)):
		_left_at[id] += way.normalized() * gap
		_leave(_left_at[id] + Vector3(randf_range(-0.12, 0.12), randf_range(-0.12, 0.12), randf_range(-0.12, 0.12)), way.normalized() * 0.6, randf_range(0.45, 0.75))


## One frame of all balls and of the wind; us = the number of the player's team.
func show_shots(game: FloeRound, us: int, eye: Vector3, delta: float) -> void:
	var balls := 0
	var tails := 0
	_time += delta
	_show_paws(game, us, eye, delta)
	_show_bits(eye, delta)
	for who in game.fighters:
		if tails < SHOTS - 40 and game.blows(who):
			var side := Vector3.UP.cross(who.aim).normalized()
			var up := who.aim.cross(side)
			for i in 20:
				var t := fposmod(_time * 1.9 + i / 20.0, 1.0)
				var turn := i * 2.4 + t * 4.0
				var way := (who.aim + (side * cos(turn) + up * sin(turn)) * 0.26).normalized()
				var at := game.muzzle(who) + beside(who) * (1.0 - t) + way * (0.6 + t * 7.2)
				_put_tail(tails, at - way * (0.7 + 1.0 * t), at, 0.7 + 1.0 * t, Color(_tint("dryer", who, us), minf(1.0, 2.0 * (1.0 - t))), eye)
				tails += 1
				if who == mine and smoke and i == 0 and randf() < delta * 22.0:
					_leave(at, way * 3.0, 0.6)
	for id: int in _paths:
		_paths[id].left -= delta
	for one in game.shots:
		var kind: String = one.kind
		var id: int = one.id
		var at := seen_at(one)
		var tint := _tint(kind, one.by, us)
		if one.by == mine and smoke:
			_smoke_behind(id, at, kind)
		var look: Vector2 = LOOK.get(kind, LOOK["hand"])
		if not _paths.has(id):
			_paths[id] = {"from": (one.from as Vector3) + beside(one.by), "tint": tint, "wide": 0.5 if kind == "straw" else look.x, "rainbow": one.by == mine and SMOKES.has(smoke) and SMOKES[smoke].has("rainbow")}
		var path := _paths[id]
		path.to = at
		path.left = FADE
		var back: Vector3 = path.from - at
		path.from = at + back.limit_length(look.y)
		if not kind in ["fish", "melon", "rod", "catfish"] and balls < SHOTS:
			var big := look.x * _grow(at, eye)
			_rims.set_instance_transform(balls, Transform3D(Basis.from_scale(Vector3.ONE * big * 1.35), at))
			_rims.set_instance_color(balls, tint)
			_balls.set_instance_transform(balls, Transform3D(Basis.from_scale(Vector3.ONE * big), at))
			_balls.set_instance_color(balls, tint.lerp(Color.WHITE, 0.72))
			balls += 1
	for id: int in _paths.keys():
		var path := _paths[id]
		if path.left <= 0.0:
			_paths.erase(id)
			_left_at.erase(id)
		elif path.rainbow and tails < SHOTS - 6:
			var way: Vector3 = path.to - path.from
			var across := way.cross(eye - (path.to as Vector3)).normalized() * 0.075 * float(path.wide) * _grow(path.to, eye)
			for k in 6:
				_put_tail(tails, path.from + across * (2.5 - k), path.to + across * (2.5 - k), float(path.wide) * 0.42 * _grow(path.to, eye), Color(RAINBOW[k], 0.95 * float(path.left) / FADE), eye)
				tails += 1
		elif tails < SHOTS and (path.to as Vector3).distance_to(path.from) > 0.05:
			_put_tail(tails, path.from, path.to, float(path.wide) * _grow(path.to, eye), Color(path.tint, 0.85 * float(path.left) / FADE), eye)
			tails += 1
	_tails.visible_instance_count = tails
	_rims.visible_instance_count = balls
	_balls.visible_instance_count = balls


## A star and a ring that grow and fade: big in metres.
func flash(at: Vector3, tint: Color, big: float, time := 0.28) -> void:
	if _marks.size() >= MARKS:
		_marks.pop_front()
	_marks.append({"at": at, "tint": tint, "big": big, "age": 0.0, "time": time, "turn": randf() * TAU})


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	var left: Array[Dictionary] = []
	for one in _marks:
		one.age += delta
		if one.age < one.time and camera:
			var i := left.size()
			var t: float = one.age / one.time
			var face := camera.global_basis.orthonormalized()
			var at: Vector3 = one.at + face.z * 0.3
			var tint: Color = one.tint
			var big := float(one.big) * _grow(at, camera.global_position)
			_rings.set_instance_transform(i, Transform3D(face.scaled_local(Vector3.ONE * big * (0.3 + 0.9 * sqrt(t))), at))
			_rings.set_instance_color(i, Color(tint, 1.0 - t))
			_stars.set_instance_transform(i, Transform3D(face.rotated(face.z, one.turn).scaled_local(Vector3.ONE * big * (0.75 - 0.6 * t)), at + face.z * 0.05))
			_stars.set_instance_color(i, Color(tint.lerp(Color("#fff3a0"), 0.55), 1.0 - t * t))
			left.append(one)
	_marks = left
	_rings.visible_instance_count = left.size()
	_stars.visible_instance_count = left.size()
