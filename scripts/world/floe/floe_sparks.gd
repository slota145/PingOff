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


## One frame of all balls and of the wind; us = the number of the player's team.
func show_shots(game: FloeRound, us: int, eye: Vector3, delta: float) -> void:
	var balls := 0
	var tails := 0
	_time += delta
	_show_paws(game, us, eye, delta)
	for who in game.fighters:
		if tails < SHOTS - 40 and game.blows(who):
			var side := Vector3.UP.cross(who.aim).normalized()
			var up := who.aim.cross(side)
			for i in 20:
				var t := fposmod(_time * 1.9 + i / 20.0, 1.0)
				var turn := i * 2.4 + t * 4.0
				var way := (who.aim + (side * cos(turn) + up * sin(turn)) * 0.26).normalized()
				var at := game.muzzle(who) + beside(who) * (1.0 - t) + way * (0.6 + t * 7.2)
				_put_tail(tails, at - way * (0.7 + 1.0 * t), at, 0.7 + 1.0 * t, Color(color("dryer", who.team == us), minf(1.0, 2.0 * (1.0 - t))), eye)
				tails += 1
	for id: int in _paths:
		_paths[id].left -= delta
	for one in game.shots:
		var kind: String = one.kind
		var id: int = one.id
		var at := seen_at(one)
		var tint := color(kind, (one.by as FloeFighter).team == us)
		var look: Vector2 = LOOK.get(kind, LOOK["hand"])
		if not _paths.has(id):
			_paths[id] = {"from": (one.from as Vector3) + beside(one.by), "tint": tint, "wide": 0.5 if kind == "straw" else look.x}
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
