class_name FootballBall
extends Node3D
## The ball, only the picture (models: tools/blender/football_ball.py): it rolls, has a shadow and, as a super shot, another body and a great trail.
## The rules call show_at() every frame. Everything that is drawn behind the ball (trail, sparks, flashes) is ONE mesh made anew every frame from the
## places where the ball has been; strong colours lie under light ones, so it is easy to see on pale ice, candy, wood and at night.

const R := FootballPitch.BALL
const LOOKS: Array[String] = ["comet", "ice", "rainbow", "snow", "fish", "lightning", "ghost", "triple", "sock", "banana", "kitten", "puff", "orb", "egg", "dumbbell", "tennis", "sneeze"]
## Super shots of one penguin only: what it throws in the snowball battle flies instead of the ball. model: assets/models/battle/, size: of the ball,
## turn: roll, whirl (flat, like a boomerang), tumble (like a wheel, seen from the side) or face; trail: stripes from the outside to the inside, wave of the trail; spark, tint, edge: what stays behind.
const THINGS: Dictionary[String, Dictionary] = {
	"sock": {"sound": "sock_splat", "model": "sock", "size": 2.3, "turn": "tumble", "trail": [Color("#1787c4"), Color("#8fe0fb"), Color("#ffffff")], "wave": 0.45, "spark": BUBBLE, "tint": Color("#d8f6ff"), "edge": Color("#2a8fd0")},
	"banana": {"sound": "banana_whirl", "model": "banana_b", "size": 2.1, "turn": "whirl", "trail": [Color("#a35a00"), Color("#ff9d00"), Color("#fffbe0")], "wave": 0.0, "spark": STAR, "tint": Color("#fff27a"), "edge": Color("#c97a00")},
	"kitten": {"sound": "kitten_mew", "model": "kitten_fish", "size": 2.2, "turn": "face", "trail": [Color("#e0701a"), Color("#ffb066"), Color("#ffffff")], "wave": 0.3, "spark": PAW, "tint": Color("#ff8a2a"), "edge": Color("#8a3a00")},
	"puff": {"sound": "kiss", "model": "powder_puff", "size": 1.9, "turn": "tumble", "trail": [Color("#c21f78"), Color("#ff6fb5"), Color("#ffd0e8")], "wave": 0.25, "spark": HEART, "tint": Color("#ff5fa8"), "edge": Color("#a3125f")},
	"orb": {"sound": "orb_zap", "model": "spell_orb", "size": 1.7, "turn": "roll", "trail": [Color("#3f0f96"), Color("#9a3dff"), Color("#f0c8ff")], "wave": 0.6, "spark": STAR, "tint": Color("#f3d6ff"), "edge": Color("#7a1fe0")},
	"egg": {"sound": "pan_bonk", "model": "fried_egg", "size": 2.2, "turn": "whirl", "trail": [Color("#c96a00"), Color("#ffc21a"), Color("#fffdf0")], "wave": 0.15, "spark": DISC, "tint": Color("#ffd23a"), "edge": Color("#c76a00")},
	"dumbbell": {"sound": "iron_clang", "model": "dumbbell", "size": 2.3, "turn": "roll", "trail": [Color("#1b2a52"), Color("#4d6cb0"), Color("#ffffff")], "wave": 0.1, "spark": DISC, "tint": Color("#ffffff"), "edge": Color("#3f8ade")},
	"tennis": {"sound": "tennis_bounce", "model": "tennis_ball", "size": 1.35, "turn": "roll", "trail": [Color("#3f7a00"), Color("#9be01a"), Color("#f4ffb0")], "wave": 0.0, "spark": PAW, "tint": Color("#8fd01a"), "edge": Color("#33660a")},
	"sneeze": {"sound": "pug_sneeze", "model": "sneeze_cloud", "size": 2.0, "turn": "face", "trail": [Color("#4a86c8"), Color("#bfe0fb"), Color("#ffffff")], "wave": 0.5, "spark": FLAKE, "tint": Color("#ffffff"), "edge": Color("#2f7fd0")},
}
## Looks with a body of their own; ice is a shell round the usual ball.
const BODIES: Array[String] = ["comet", "ice", "snow", "fish", "ghost"]
## These do not roll, they show their face.
const FACES: Array[String] = ["comet", "fish", "ghost"]
## The dark edge of the ball.
const EDGE: Dictionary[String, Color] = {"": Color("#123a7c"), "comet": Color("#a82a00"), "ice": Color("#1f7ec8"), "snow": Color("#3a7cc4"), "fish": Color("#8a3200"),
	"lightning": Color("#8a5200"), "ghost": Color("#128a9c"), "rainbow": Color("#6a2ac0"), "triple": Color("#123a7c")}
## From this speed there is a streak behind the usual ball.
const FAST := 9.0
## How long the places stay in the trail, its greatest length in metres, how many slices it is drawn with.
const STAYS := 0.55
const LONG := 8.5
const SLICES := 22
const SPARKS := 60
const POP := 0.34
const RAINBOW: Array[Color] = [Color("#ff2d3f"), Color("#ff8a14"), Color("#ffe11a"), Color("#30d84a"), Color("#1fb4ff"), Color("#3f5bff"), Color("#b13cff")]
const TRIPLE: Array[Color] = [Color("#ffae00"), Color("#1f7bff"), Color("#ff3b1f")]
enum {STAR, DISC, FLAKE, SHARD, BUBBLE, HEART, PAW}

## "" the usual ball, or one of LOOKS.
var look := "":
	set(value):
		if value != look:
			look = value if LOOKS.has(value) else ""
			if look != "":
				_trail_look = look
			_dress()
## Size: grows with a small bounce, up to 2.4. A big ball stands on the ground too.
var big := 1.0:
	set(value):
		big = clampf(value, 0.3, 2.4)

var _turn: Node3D
var _bodies: Dictionary[String, Node3D] = {}
var _edge: MeshInstance3D
var _edge_look: StandardMaterial3D
var _shadow: MeshInstance3D
var _twins: Array[Node3D] = []
var _trail: MeshInstance3D
var _mesh := ArrayMesh.new()
var _trail_look := ""
var _size := 1.0
var _speed_of_size := 0.0
var _time := 0.0
var _fast := 0.0
var _split := 0.0
var _heading := Vector3.RIGHT
## Places of the three balls (the twins only fly in "triple") and when they were there.
var _past: Array[PackedVector3Array] = [PackedVector3Array(), PackedVector3Array(), PackedVector3Array()]
var _when: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
var _sparks: Array[Dictionary] = []
var _pops: Array[Dictionary] = []
var _owed := 0.0
# the mesh of this frame
var _v := PackedVector3Array()
var _c := PackedColorArray()
var _eye := Vector3.ZERO
var _right := Vector3.RIGHT
var _up := Vector3.UP
var _push := 0.0
var _alpha := 1.0
var _fade := 0.0
# the slices of the path that is being drawn: place, to the side, how far back 0..1
var _at := PackedVector3Array()
var _aside := PackedVector3Array()
var _long := 0.0

static var _blob: ArrayMesh
static var _film: StandardMaterial3D
static var _paint: StandardMaterial3D


## A soft dark spot on the ground, 1 m in radius (needs film()).
static func blob() -> ArrayMesh:
	if not _blob:
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var dark := Color(0.06, 0.16, 0.36)
		for i in 20:
			var a := Vector3(cos(i * TAU / 20), 0, sin(i * TAU / 20))
			var b := Vector3(cos((i + 1) * TAU / 20), 0, sin((i + 1) * TAU / 20))
			for one: Array in [[Vector3.ZERO, 0.52], [a * 0.55, 0.40], [b * 0.55, 0.40], [a * 0.55, 0.40], [a, 0.0], [b, 0.0], [a * 0.55, 0.40], [b, 0.0], [b * 0.55, 0.40]]:
				tool.set_color(Color(dark, one[1]))
				tool.add_vertex(one[0])
		_blob = tool.commit()
	return _blob


## Colours of the points as they are, no light.
static func film() -> StandardMaterial3D:
	if not _film:
		_film = StandardMaterial3D.new()
		_film.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_film.vertex_color_use_as_albedo = true
		_film.vertex_color_is_srgb = true
		_film.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_film.cull_mode = BaseMaterial3D.CULL_DISABLED
		_film.disable_receive_shadows = true
	return _film


func _init() -> void:
	_paint = StandardMaterial3D.new() if not _paint else _paint
	_paint.vertex_color_use_as_albedo = true
	_paint.roughness = 0.35
	_paint.emission_enabled = true  # never grey on its dark side
	_paint.emission = Color(0.10, 0.11, 0.13)
	_shadow = MeshInstance3D.new()
	_shadow.mesh = blob()
	_shadow.material_override = film()
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shadow.top_level = true
	add_child(_shadow)
	_turn = Node3D.new()
	add_child(_turn)
	_edge_look = StandardMaterial3D.new()
	_edge_look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_edge_look.cull_mode = BaseMaterial3D.CULL_FRONT
	_edge = _rim()
	add_child(_edge)
	_bodies[""] = _body("ball")
	_turn.add_child(_bodies[""])
	_trail = MeshInstance3D.new()
	_trail.mesh = _mesh
	_trail.top_level = true
	_trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_trail.custom_aabb = AABB(Vector3(-40, -5, -40), Vector3(80, 30, 80))
	var over: StandardMaterial3D = film().duplicate()
	over.render_priority = 1
	_trail.material_override = over
	_trail.hide()
	add_child(_trail)
	_dress()


func _rim() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = R * 1.11
	ball.height = R * 2.22
	ball.radial_segments = 20
	ball.rings = 10
	node.mesh = ball
	node.material_override = _edge_look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## The thing of one penguin, as big as THINGS says and with its middle in the middle of the ball.
func _thing(of: String) -> Node3D:
	var out := Node3D.new()
	var model: Node3D = (load("res://assets/models/battle/%s.glb" % THINGS[of].model) as PackedScene).instantiate()
	FootballStadium.painted(model)
	out.add_child(model)
	var box := AABB()
	var first := true
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var place := part.transform
		var above := part.get_parent() as Node3D
		while above and above != out:
			place = above.transform * place
			above = above.get_parent() as Node3D
		box = place * part.get_aabb() if first else box.merge(place * part.get_aabb())
		first = false
	var much := float(THINGS[of].size) * 2.0 * R / maxf(0.05, box.get_longest_axis_size())
	model.scale *= much
	model.position = (model.position - box.get_center()) * much
	return out


func _body(file: String) -> Node3D:
	if file.begins_with("ball_") and THINGS.has(file.substr(5)):
		return _thing(file.substr(5))
	var node: Node3D = (load("res://assets/models/football/%s.glb" % file) as PackedScene).instantiate()
	for part: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		part.material_override = _paint
		if part.name == &"Shell":
			var glass: StandardMaterial3D = _paint.duplicate()
			glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			glass.albedo_color = Color(1, 1, 1, 0.52)
			glass.roughness = 0.08
			glass.cull_mode = BaseMaterial3D.CULL_BACK
			part.material_override = glass
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## All bodies are made at once here (before the match), so the first super shot does not stop the phone; shots: those of the players.
func warm_up(shots: Array[String] = []) -> void:
	for one in BODIES + shots.filter(func(shot: String) -> bool: return THINGS.has(shot)):
		if not _bodies.has(one):
			_bodies[one] = _body("ball_" + one)
			_bodies[one].hide()
			_turn.add_child(_bodies[one])
	_make_twins()


func _make_twins() -> void:
	while _twins.size() < 2:
		var twin := Node3D.new()
		twin.top_level = true
		twin.add_child(_body("ball"))
		twin.add_child(_rim())
		twin.hide()
		add_child(twin)
		_twins.append(twin)


func _dress() -> void:
	var own := BODIES.has(look) or THINGS.has(look)
	if own and not _bodies.has(look):
		_bodies[look] = _body("ball_" + look)
		_turn.add_child(_bodies[look])
	for one in _bodies:
		_bodies[one].visible = one == look or (one == "" and (look == "ice" or not own))
	_edge.visible = not look in ["snow", "fish", "ghost"] and not THINGS.has(look)
	_edge_look.albedo_color = EDGE.get(look, EDGE[""])
	if look == "triple":
		_make_twins()
		_split = 0.0
		for i: int in [1, 2]:
			_past[i].clear()
			_when[i].clear()
	for twin in _twins:
		twin.visible = look == "triple"


## Every frame: where the middle of the ball is (in the space of the pitch, y = R when it lies on the ground), how fast it goes in m/s.
func show_at(at: Vector3, move: Vector3, delta: float) -> void:
	_time += delta
	_grow(delta)
	var up := (_size - 1.0) * R if _size > 1.0 else 0.0
	position = at + Vector3(0, up, 0)
	var here := global_position if is_inside_tree() else position
	_fast = move.length()
	var flat := Vector3(move.x, 0, move.z)
	if flat.length() > 0.3:
		_heading = _heading.slerp(flat.normalized(), minf(1.0, delta * 18.0)) if _heading.dot(flat) > -0.95 * flat.length() else flat.normalized()
		_heading = _heading.normalized() if _heading.length() > 0.01 else flat.normalized()
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	if camera:
		_eye = camera.global_position
		_right = camera.global_basis.x.normalized()
		_up = camera.global_basis.y.normalized()
	var turn: String = THINGS[look].turn if THINGS.has(look) else ""
	if FACES.has(look) or turn == "face":
		_show_face(here)
	elif turn == "whirl":
		_turn.basis = Basis(_right, 0.75) * Basis(Vector3.UP, _time * 17.0)
	elif turn == "tumble":
		_turn.basis = Basis(_right, _up, _right.cross(_up)) * Basis(Vector3.BACK, _time * 9.0 * (1.0 if _heading.dot(_right) < 0.0 else -1.0))
	elif flat.length() > 0.02:
		var axis := Vector3.UP.cross(flat.normalized())
		_turn.basis = (Basis(axis, flat.length() * delta / (R * maxf(_size, 0.3))) * _turn.basis.orthonormalized()).orthonormalized()
	_turn.scale = Vector3.ONE * _size
	_edge.scale = Vector3.ONE * _size
	var shrink := 1.0 - 0.45 * clampf((here.y - R * _size) / 5.0, 0.0, 1.0)
	_shadow.global_transform = Transform3D(Basis.from_scale(Vector3.ONE * R * 1.55 * _size * shrink), Vector3(here.x, 0.02, here.z))
	_remember(0, here)
	if look == "triple":
		_fly_twins(here, delta)
	else:
		for i: int in [1, 2]:
			_forget(i)
	if camera:
		_draw(here, delta)


func pop(color: Color) -> void:
	_pops.append({"at": global_position if is_inside_tree() else position, "tint": color, "age": 0.0, "turn": randf() * TAU, "size": _size})
	if _pops.size() > 4:
		_pops.pop_front()


## Forgets the trail: the ball was put somewhere else (a new kick-off).
func clear() -> void:
	_fade = 0.0
	for i in 3:
		_past[i].clear()
		_when[i].clear()
	_sparks.clear()


func _grow(delta: float) -> void:
	var left := minf(delta, 0.1)
	while left > 0.0:  # a spring in small steps
		var d := minf(left, 0.012)
		_speed_of_size += ((big - _size) * 260.0 - _speed_of_size * 17.0) * d
		_size += _speed_of_size * d
		left -= d
	_size = maxf(_size, 0.15)


func _show_face(here: Vector3) -> void:
	var to := (_eye - here).normalized()
	var way := (_heading + to * (0.75 if look == "fish" else 1.7)).normalized()
	if way.cross(Vector3.UP).length() < 0.05:
		way = Vector3.BACK
	var side := Vector3.UP.cross(way).normalized()
	_turn.basis = Basis(side, way.cross(side), way) * Basis(Vector3.BACK, 0.16 * sin(_time * 11.0))
	if look == "fish":
		var tail: Node3D = _bodies["fish"].find_child("Tail", true, false)
		tail.rotation.y = 0.65 * sin(_time * 24.0)


func _fly_twins(here: Vector3, delta: float) -> void:
	_split = minf(1.0, _split + delta * 3.0)
	var side := _heading.cross(Vector3.UP).normalized()
	for i in 2:
		var sign_ := 1.0 if i == 0 else -1.0
		var off := side * sign_ * 1.35 * _size * ease(_split, 0.5) - _heading * 0.45 * _split + Vector3(0, 0.10 * absf(sin(_time * 13.0 + i)), 0)
		off = off.rotated(_heading, sign_ * 0.42)
		var at := here + off
		at.y = maxf(at.y, R * _size)
		_twins[i].global_transform = Transform3D(_turn.basis.rotated(Vector3.UP, 1.3 * sign_), at)
		_twins[i].scale = Vector3.ONE * _size * 0.92
		_remember(i + 1, at)


func _remember(i: int, at: Vector3) -> void:
	var count := _past[i].size()
	if count > 0 and _past[i][count - 1].distance_to(at) > 4.0:  # it was carried away
		_past[i].clear()
		_when[i].clear()
		count = 0
	if count == 0 or _past[i][count - 1].distance_to(at) > 0.10:
		_past[i].append(at)
		_when[i].append(_time)
	_forget(i)


func _forget(i: int) -> void:
	while _when[i].size() > 0 and (_time - _when[i][0] > STAYS or _when[i].size() > 60):
		_when[i].remove_at(0)
		_past[i].remove_at(0)


# --- the mesh behind the ball ---

func _draw(here: Vector3, delta: float) -> void:
	_v.clear()
	_c.clear()
	var r := R * _size
	_push = r * 1.3
	var wide := r * 1.2
	var kind := look
	if look == "":
		kind = _trail_look  # the last one fades away
	var travels := _fast > 2.0
	if look != "" and travels:
		_throw_sparks(kind, here, r, delta)
	if look != "" or _sparks.size() > 0:
		_around(kind, here, wide)
	_fade = 1.0 if look != "" else maxf(0.0, _fade - delta * 3.5)
	_alpha = _fade
	if _fade <= 0.0 and _past[0].size() > 0 and _fast > FAST:
		_alpha = 1.0
		if _slices(0, here, 4.2):
			var much := clampf((_fast - FAST) / 6.0, 0.3, 1.0)
			_band(-1.0 * r, 1.0 * r, Color(0.10, 0.42, 0.95, 0.42 * much), 0.9)
			_band(-0.55 * r, 0.55 * r, Color(1, 1, 1, 0.85 * much), 0.8)
	elif _fade > 0.0 and _slices(0, here, LONG):
		match kind:
			"comet": _comet(wide)
			"ice": _ice(wide)
			"rainbow": _rainbow(wide)
			"snow": _snow(wide)
			"fish": _fish(wide)
			"lightning": _lightning(wide)
			"ghost": _ghost(wide)
			"triple":
				pass
			_:
				_thing_trail(wide, THINGS[kind])
		if kind == "triple":
			_streaks(r, TRIPLE[0])
			for i in 2:
				if _twins.size() > i and look == "triple" and _slices(i + 1, _twins[i].global_position, LONG):
					_streaks(r, TRIPLE[i + 1])
	_push = -r * 0.4  # sparks fly in front of the trail
	_draw_sparks(delta)
	_push = -r * 1.1 if _pops.size() > 0 else 0.0
	_draw_pops(delta)
	_mesh.clear_surfaces()
	_trail.visible = _v.size() > 2
	if _trail.visible:
		_trail.global_transform = Transform3D.IDENTITY
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = _v
		arrays[Mesh.ARRAY_COLOR] = _c
		_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)


## Cuts the past of a ball into even slices. False: it has not moved enough.
func _slices(which: int, here: Vector3, longest: float) -> bool:
	var past := _past[which]
	var count := past.size()
	if count < 2:
		return false
	var total := 0.0
	var last := here
	var ends := count - 1
	while ends >= 0:
		total += last.distance_to(past[ends])
		last = past[ends]
		ends -= 1
		if total > longest:
			break
	_long = minf(total, longest)
	if _long < 0.4:
		return false
	_at.resize(SLICES)
	_aside.resize(SLICES)
	var step := _long / (SLICES - 1)
	var i := count - 1
	var from := here
	var gone := 0.0
	for k in SLICES:
		var need := k * step
		while i >= 0 and gone + from.distance_to(past[i]) < need:
			gone += from.distance_to(past[i])
			from = past[i]
			i -= 1
		_at[k] = from if i < 0 else from.move_toward(past[i], need - gone)
	for k in SLICES:
		var way := _at[maxi(k - 1, 0)] - _at[mini(k + 1, SLICES - 1)]
		var side := way.cross(_eye - _at[k])
		_aside[k] = side.normalized() if side.length() > 0.0001 else (_aside[k - 1] if k > 0 else _up)
	return true


func _tri(a: Vector3, b: Vector3, c: Vector3, ca: Color, cb: Color, cc: Color) -> void:
	_lay(_behind(a), _behind(b), _behind(c), ca, cb, cc)


## A triangle of points that went through _behind() already.
func _lay(a: Vector3, b: Vector3, c: Vector3, ca: Color, cb: Color, cc: Color) -> void:
	_v.append(a)
	_v.append(b)
	_v.append(c)
	_c.append(ca)
	_c.append(cb)
	_c.append(cc)


## Behind the ball and its dark edge, but never under the ground: a point moves only along the line of sight, so on the screen it stays where it is.
func _behind(p: Vector3) -> Vector3:
	var see := p - _eye
	var far := p + see * (_push / maxf(see.length(), 0.1))
	if far.y < 0.045 and _eye.y > 0.2:
		return _eye + see * ((_eye.y - 0.045) / maxf(_eye.y - p.y, 0.05))
	return far


## A stripe along the path from low to high metres beside it, narrower to the end; ends at reach (0..1); wave shifts it to
## the sides, ragged gives it tongues; keep: 1 = the end is as wide as the start; neck: how narrow it is at the ball.
func _band(low: float, high: float, tint: Color, reach := 1.0, wave := 0.0, waves := 9.0, speed := 14.0, phase := 0.0, keep := 0.0, ragged := 0.0, neck := 1.0) -> void:
	var most := int(ceilf((SLICES - 1) * reach))
	var a0 := Vector3.ZERO
	var b0 := Vector3.ZERO
	var c0 := tint
	for k in most + 1:
		var u := float(k) / most
		var thin := lerpf(pow(1.0 - u, 0.75), 1.0, keep)
		var whole := u * reach
		thin *= lerpf(neck, 1.0, smoothstep(0.0, 0.22, whole))
		var shift := wave * sin(whole * waves - _time * speed + phase) * minf(1.0, whole * 3.5)
		var rough := ragged * minf(1.0, u * 4.0) * (1.0 - u)
		var a := _at[k] + _aside[k] * (low * thin + shift - rough * _saw(whole * 7.0 - _time * 5.0 + phase))
		var b := _at[k] + _aside[k] * (high * thin + shift + rough * _saw(whole * 6.3 - _time * 5.6 + phase + 0.4))
		var c := Color(tint, tint.a * _alpha * minf(1.0, (1.0 - u) * 2.6))
		a = _behind(a)
		b = _behind(b)
		if k > 0:
			_lay(a0, b0, b, c0, c0, c)
			_lay(a0, b, a, c0, c, c)
		a0 = a
		b0 = b
		c0 = c


## Tongues of a flame: rises slowly, falls at once.
static func _saw(x: float) -> float:
	var f := fposmod(x, 1.0)
	return f / 0.75 if f < 0.75 else (1.0 - f) / 0.25


func _comet(r: float) -> void:
	for one: Array in [[1.62, Color("#b01e00"), 1.0, 1.1], [1.40, Color("#ff4a08"), 0.95, 1.0], [1.02, Color("#ff9410"), 0.82, 0.8], [0.68, Color("#ffd92e"), 0.64, 0.55],
			[0.36, Color("#fffbd8"), 0.42, 0.25]]:
		_band(-one[0] * r, one[0] * r, one[1], one[2], 0.10 * r, 8.0, 16.0, 0.0, 0.0, float(one[3]) * r)


func _ice(r: float) -> void:
	# a frozen road in plates, lying behind the ball
	_band(-1.42 * r, 1.42 * r, Color("#1268b8"), 1.0, 0.0, 0.0, 0.0, 0.0, 0.55, 0.0)
	_band(-1.24 * r, 1.24 * r, Color("#7fd2fb"), 0.99, 0.0, 0.0, 0.0, 0.0, 0.55, 0.0)
	_band(-1.24 * r, -0.62 * r, Color("#c4f0ff"), 0.98, 0.0, 0.0, 0.0, 0.0, 0.55, 0.0)
	_band(0.1 * r, 0.62 * r, Color("#e6fbff"), 0.97, 0.0, 0.0, 0.0, 0.0, 0.55, 0.0)
	var line := Color("#1f86d4")
	for k in range(1, SLICES - 2, 2):  # cracks across, from side to side
		var wide := lerpf(pow(1.0 - float(k) / SLICES, 0.75), 1.0, 0.55) * 1.24 * r
		var j := k % 5
		var mid := _at[k] + _aside[k] * wide * (0.35 if j % 2 == 0 else -0.35)
		_stroke(_at[k] - _aside[k] * wide, mid, 0.05 * r, line)
		_stroke(mid, _at[k + 1] + _aside[k + 1] * wide, 0.05 * r, line)
		_stroke(mid, _at[k + 2] + _aside[k + 2] * wide * (-0.35 if j % 2 == 0 else 0.35), 0.05 * r, line)
	_band(-0.62 * r, 0.62 * r, Color("#ffffff"), 0.30, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5 * r)


func _rainbow(r: float) -> void:
	_band(-2.0 * r, 2.0 * r, Color("#7a2ad0", 0.55), 1.0, 0.0, 0.0, 0.0, 0.0, 0.45, 0.0, 0.62)
	_band(-1.82 * r, 1.82 * r, Color("#ffffff"), 1.0, 0.0, 0.0, 0.0, 0.0, 0.45, 0.0, 0.62)
	for i in 7:
		var top := 1.66 - 3.32 * i / 7.0
		_band((top - 3.32 / 7.0) * r, top * r, RAINBOW[i], 1.0, 0.0, 0.0, 0.0, 0.0, 0.45, 0.0, 0.62)


func _snow(r: float) -> void:
	_band(-1.50 * r, 1.50 * r, Color("#2f7fd6"), 1.0, 0.34 * r, 7.0, 10.0, 0.0, 0.25, 0.5 * r)
	_band(-1.30 * r, 1.30 * r, Color("#a9d4fa"), 0.98, 0.34 * r, 7.0, 10.0, 0.0, 0.25, 0.5 * r)
	_band(-0.55 * r, 1.22 * r, Color("#ffffff"), 0.96, 0.34 * r, 7.0, 10.0, 0.0, 0.25, 0.4 * r)
	_band(-1.05 * r, -0.80 * r, Color("#ffffff"), 0.85, 0.34 * r, 7.0, 10.0, 0.0, 0.25)
	_band(0.10 * r, 0.30 * r, Color("#9cc8f4"), 0.80, 0.30 * r, 8.0, 10.0, 0.6, 0.25)


func _fish(r: float) -> void:
	_band(-1.70 * r, 1.70 * r, Color("#0a5f8c"), 1.0, 0.42 * r, 8.0, 12.0, 0.0, 0.35, 0.7 * r)
	_band(-1.50 * r, 1.50 * r, Color("#12a3c8"), 0.98, 0.42 * r, 8.0, 12.0, 0.0, 0.35, 0.7 * r)
	_band(-0.85 * r, 0.95 * r, Color("#3fd2de"), 0.94, 0.42 * r, 8.0, 12.0, 0.3, 0.35, 0.3 * r)
	_band(1.05 * r, 1.45 * r, Color("#f4ffff"), 0.95, 0.42 * r, 8.0, 12.0, 0.0, 0.35, 0.35 * r, 0.6)
	_band(-0.35 * r, -0.12 * r, Color("#d6fbff"), 0.85, 0.50 * r, 8.0, 12.0, 0.7, 0.35)
	_band(-1.30 * r, -1.10 * r, Color("#8cecf2"), 0.90, 0.42 * r, 8.0, 12.0, 0.2, 0.35)
	_band(0.42 * r, 0.56 * r, Color("#a8f4f8"), 0.75, 0.46 * r, 9.0, 12.0, 0.4, 0.35)


static func _dice(a: int, b: int) -> float:
	return fposmod(sin(a * 127.1 + b * 311.7) * 43758.5453, 1.0) * 2.0 - 1.0


func _lightning(r: float) -> void:
	_band(-1.75 * r, 1.75 * r, Color("#ffa31a", 0.88), 1.0, 0.0, 0.0, 0.0, 0.0, 0.35)
	_band(-1.05 * r, 1.05 * r, Color("#ffe424", 0.95), 0.9, 0.0, 0.0, 0.0, 0.0, 0.30)
	var tick := int(_time * 20.0)
	var paths: Array[PackedVector3Array] = []
	for bolt in 3:
		var path := PackedVector3Array()
		for k in range(0, SLICES, 2):
			var u := float(k) / SLICES
			path.append(_at[k] + _aside[k] * r * (_dice(tick + bolt * 7, k) * (0.6 + 1.3 * u) * minf(1.0, u * 6.0) + (bolt - 1) * 0.75 * minf(1.0, u * 3.0)))
			if k % 6 == 4:  # a branch
				var j := path.size() - 1
				var side := signf(_dice(tick, k + bolt)) * r
				var back := (_at[mini(k + 1, SLICES - 1)] - _at[k]).normalized() * r
				paths.append(PackedVector3Array([path[j], path[j] + _aside[k] * side * 0.85 + back * 0.4, path[j] + _aside[k] * side * 0.75 + back * 1.3, path[j] + _aside[k] * side * 1.8 + back * 2.0]))
		paths.append(path)
	_bolts(paths, r)


func _bolts(paths: Array[PackedVector3Array], r: float) -> void:
	for layer: Array in [[0.50, Color("#8a3c00")], [0.32, Color("#ffd000")], [0.15, Color("#ffffe8")]]:
		for path in paths:
			for j in path.size() - 1:
				var thin := 1.0 - 0.6 * float(j) / path.size()
				_stroke(path[j], path[j + 1], float(layer[0]) * r * thin, layer[1])


func _ghost(r: float) -> void:
	for one: Array in [[1.0, 0.0, 1.0], [0.5, 2.1, 0.92], [0.5, 4.2, 0.86]]:
		var w: float = one[0]
		_band(-1.45 * w * r, 1.45 * w * r, Color("#0c8296", 0.95), one[2], 0.65 * r, 7.0, 8.0, one[1], 0.05, 0.35 * r)
		_band(-1.22 * w * r, 1.22 * w * r, Color("#5fe0e2", 0.95), float(one[2]) * 0.97, 0.65 * r, 7.0, 8.0, one[1], 0.05, 0.35 * r)
		_band(-0.70 * w * r, 0.85 * w * r, Color("#d4fffb", 0.95), float(one[2]) * 0.90, 0.65 * r, 7.0, 8.0, one[1], 0.05, 0.15 * r)


func _streaks(r: float, tint: Color) -> void:
	_band(-1.12 * r, 1.12 * r, tint.darkened(0.42), 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2 * r)
	_band(-0.94 * r, 0.94 * r, tint, 0.98, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2 * r)
	_band(-0.55 * r, -0.28 * r, tint.lightened(0.6), 0.85)
	_band(0.10 * r, 0.52 * r, tint.lightened(0.75), 0.70)


func _thing_trail(r: float, of: Dictionary) -> void:
	var stripes: Array = of.trail
	var wave: float = of.wave * r
	_band(-1.62 * r, 1.62 * r, stripes[0], 1.0, wave, 8.0, 12.0, 0.0, 0.3, 0.35 * r)
	_band(-1.40 * r, 1.40 * r, stripes[1], 0.98, wave, 8.0, 12.0, 0.0, 0.3, 0.35 * r)
	_band(-0.55 * r, 0.85 * r, stripes[2], 0.90, wave, 8.0, 12.0, 0.0, 0.3, 0.2 * r)
	_band(-1.10 * r, -0.88 * r, stripes[2], 0.82, wave, 8.0, 12.0, 0.2, 0.3)


## What glows round the ball itself.
func _around(kind: String, here: Vector3, r: float) -> void:
	if look == "":
		return
	if THINGS.has(kind):
		var stripes: Array = THINGS[kind].trail
		for i in 3:
			_flower(here, r * [1.75, 1.52, 1.30][i], stripes[i], 0.06, 7, _time * 4.0)
		return
	match kind:  # as wide as the stripes behind the ball: together they are one drop
		"comet":
			for one: Array in [[1.66, Color("#b01e00")], [1.44, Color("#ff4a08")], [1.14, Color("#ff9410")], [0.98, Color("#ffd92e")]]:
				_flower(here, r * float(one[0]), one[1], 0.13, 11, _time * 3.0)
		"ice":
			_flower(here, r * 1.42, Color("#1268b8"), 0.06, 6, 0.4)
			_flower(here, r * 1.24, Color("#7fd2fb"), 0.06, 6, 0.4)
		"rainbow":
			_flower(here, r * 1.34, Color("#7a2ad0", 0.55), 0.0, 24, 0.0)
			_flower(here, r * 1.20, Color("#ffffff"), 0.0, 24, 0.0)
			_flower(here, r * 1.08, Color("#ffe94a"), 0.0, 24, 0.0)
		"ghost":
			_flower(here, r * 1.48, Color("#0c8296", 0.95), 0.05, 5, _time * 2.0)
			_flower(here, r * 1.25, Color("#5fe0e2"), 0.05, 5, _time * 2.0)
		"snow":
			_flower(here, r * 1.55, Color("#2f7fd6"), 0.05, 7, _time * 5.0)
			_flower(here, r * 1.34, Color("#a9d4fa"), 0.05, 7, _time * 5.0)
			_flower(here, r * 1.12, Color("#ffffff"), 0.05, 7, _time * 5.0)
		"fish":
			_flower(here, r * 1.72, Color("#0a5f8c"), 0.07, 8, _time * 4.0)
			_flower(here, r * 1.50, Color("#12a3c8"), 0.07, 8, _time * 4.0)
			_flower(here, r * 1.15, Color("#3fd2de"), 0.07, 8, _time * 4.0)
		"lightning":
			_flower(here, r * 1.75, Color("#ffa31a", 0.88), 0.0, 24, 0.0)
			_flower(here, r * 1.40, Color("#ffe100", 0.9), 0.0, 24, 0.0)
			var tick := int(_time * 20.0)
			var paths: Array[PackedVector3Array] = []
			var front := here + (_eye - here).normalized() * r * 1.1
			for i in 6:
				var a := TAU * i / 6.0 + _dice(tick, i) * 0.5
				var way := _right * cos(a) + _up * sin(a)
				var turned := _right * -sin(a) + _up * cos(a)
				paths.append(PackedVector3Array([front + way * r * 0.7, front + way * r * 1.25 + turned * r * 0.32 * _dice(tick, i + 9), front + way * r * 1.55 - turned * r * 0.3 * _dice(tick, i + 9),
						front + way * r * (2.1 + 0.4 * _dice(tick, i + 20))]))
			_push = -r * 1.1
			_bolts(paths, r * 0.9)
			_push = r * 1.1


## A round spot facing the camera whose edge has petals (or tongues).
func _flower(at: Vector3, r: float, tint: Color, rough: float, petals: int, turn: float) -> void:
	var last := Vector3.ZERO
	var middle := _behind(at)
	for i in 34:
		var a := TAU * i / 33.0
		var far := r * (1.0 + rough * (sin(a * petals + turn) + 0.6 * sin(a * (petals - 3) - turn * 1.7)))
		var edge := _behind(at + (_right * cos(a) + _up * sin(a)) * far)
		if i > 0:
			_lay(middle, last, edge, tint, tint, tint)
		last = edge


func _stroke(a: Vector3, b: Vector3, wide: float, tint: Color) -> void:
	var side := (b - a).cross(_eye - a).normalized() * wide * 0.5
	var on := (b - a).normalized() * wide * 0.25
	var p := _behind(a - side - on)
	var q := _behind(b + side + on)
	_lay(p, _behind(a + side - on), q, tint, tint, tint)
	_lay(p, q, _behind(b - side + on), tint, tint, tint)


# --- sparks that stay behind ---

func _throw_sparks(kind: String, here: Vector3, r: float, delta: float) -> void:
	var small := R * 1.05 * sqrt(_size)  # sparks of a big ball are more, not giants that hide the trail
	_owed += delta * clampf(_fast / 14.0, 0.4, 1.3) * {"comet": 46.0, "ice": 44.0, "rainbow": 34.0, "snow": 50.0, "fish": 50.0, "lightning": 20.0, "ghost": 26.0, "triple": 26.0}.get(kind, 26.0)
	while _owed > 1.0:
		_owed -= 1.0
		if _sparks.size() >= SPARKS:
			_sparks.pop_front()
		var side := _heading.cross(Vector3.UP)
		var off := (side * randf_range(-1, 1) + Vector3.UP * randf_range(-0.7, 1.0)) * r
		var one := {"at": here + off * 1.2 - _heading * randf() * _fast * delta, "move": off * randf_range(1.0, 3.0), "fall": 0.0, "age": 0.0, "life": randf_range(0.35, 0.65),
			"size": small * randf_range(0.30, 0.62), "turn": randf() * TAU, "spin": randf_range(-5, 5), "kind": STAR, "tint": Color.WHITE, "edge": Color.BLACK, "swell": 0.0}
		var lucky := randf()
		if THINGS.has(kind):
			var of := THINGS[kind]
			one.merge({"kind": of.spark, "tint": of.tint, "edge": of.edge, "size": small * (randf_range(0.5, 0.95) if of.spark in [HEART, PAW, FLAKE] else randf_range(0.25, 0.7)), "life": 0.7, "turn": randf_range(-0.6, 0.6),
				"spin": randf_range(-1.5, 1.5)}, true)
			if of.spark == DISC:
				one.merge({"fall": -6.0}, true)
				one.move += Vector3.UP * randf_range(0.5, 3.0)
		match kind:
			"comet":
				if lucky < 0.45:  # smoke
					one.merge({"kind": DISC, "tint": Color("#cfc4c8", 0.85), "edge": Color("#8f7f88", 0.8), "size": small * randf_range(0.35, 0.6), "swell": 1.3, "life": 0.8, "fall": 1.5, "wait": 0.28}, true)
				else:
					one.merge({"tint": Color("#ffe23a"), "edge": Color("#d23a00")}, true)
			"ice":
				if lucky < 0.45:  # crystals grow out of the ground
					var ground := here + side * randf_range(-1, 1) * r * 1.6 - _heading * randf() * r
					one.merge({"kind": SHARD, "at": Vector3(ground.x, 0.03, ground.z), "move": Vector3.ZERO, "tint": Color("#62c4f6"), "edge": Color("#1268b8"),
						"size": small * randf_range(1.9, 3.6), "life": 0.95, "turn": randf_range(-0.55, 0.55), "spin": 0.0}, true)
				else:
					one.merge({"kind": FLAKE, "tint": Color("#ffffff"), "edge": Color("#1f7ed0"), "size": small * randf_range(0.5, 0.85), "life": 0.7}, true)
			"rainbow":
				one.merge({"tint": Color("#fff04a") if lucky < 0.7 else Color.WHITE, "edge": Color("#e06a00") if lucky < 0.7 else Color("#b13cff"), "size": small * randf_range(0.45, 1.05), "life": 0.7}, true)
			"snow":
				one.merge({"kind": DISC, "tint": Color("#ffffff"), "edge": Color("#3f8ade"), "size": small * (randf_range(0.6, 0.95) if lucky < 0.35 else randf_range(0.2, 0.5)), "fall": -5.0, "life": 0.65, "swell": 0.2, "lumps": 0.13}, true)
				one.move += Vector3.UP * randf_range(0.0, 2.6)
			"fish":
				one.merge({"kind": BUBBLE if lucky < 0.4 else DISC, "tint": Color("#a4f2fa"), "edge": Color("#0a6a98"), "size": small * randf_range(0.16, 0.42), "fall": 1.0 if lucky < 0.4 else -8.0, "life": 0.65}, true)
				one.move += Vector3.UP * randf_range(0.5, 3.0) if lucky >= 0.4 else Vector3.ZERO
			"lightning":
				one.merge({"tint": Color("#fffbc0"), "edge": Color("#e08a00"), "life": 0.3}, true)
			"ghost":
				one.merge({"tint": Color.WHITE, "edge": Color("#12a0b4"), "life": 0.75, "fall": 0.8}, true)
			"triple":
				var tint := TRIPLE[randi() % 3]
				one.merge({"tint": tint.lightened(0.55), "edge": tint.darkened(0.25), "at": one.at + side * randf_range(-1, 1) * 1.1 * _split}, true)
		_sparks.append(one)


func _draw_sparks(delta: float) -> void:
	var left: Array[Dictionary] = []
	for one in _sparks:
		one.age += delta
		if one.age < one.life:
			one.move.y += float(one.fall) * delta
			one.at += (one.move as Vector3) * delta
			if one.fall < 0.0 and one.at.y < 0.06:
				one.at.y = 0.06
				one.move = Vector3.ZERO
			one.turn += float(one.spin) * delta
			left.append(one)
	_sparks = left
	for layer in 2:  # all edges first: smoke and snow melt into one cloud
		for one in _sparks:
			var t: float = one.age / one.life
			if t < one.get("wait", 0.0):
				continue
			var grow := minf(1.0, t * 7.0) * (1.0 if one.kind == SHARD else 1.0 + float(one.swell) * t)
			var size := float(one.size) * grow * (minf(1.0, (1.0 - t) * 3.0) if one.swell < 0.5 else 1.0)
			var tint: Color = one.edge if layer == 0 else one.tint
			if one.swell >= 0.5:
				tint.a *= minf(1.0, (1.0 - t) * 2.0)
			_shape(one, size, layer == 0, tint)


func _shape(one: Dictionary, size: float, under: bool, tint: Color) -> void:
	var at: Vector3 = one.at
	var turn: float = one.turn
	var x := _right * cos(turn) + _up * sin(turn)
	var y := _up * cos(turn) - _right * sin(turn)
	match int(one.kind):
		STAR:  # four points
			var far := size * (1.42 if under else 1.0)
			var near := size * (0.42 if under else 0.24)
			var last := at + x * far
			for i in range(1, 9):
				var a := i * TAU / 8.0
				var edge := at + (x * cos(a) + y * sin(a)) * (far if i % 2 == 0 else near)
				_tri(at, last, edge, tint, tint, tint)
				last = edge
		DISC, BUBBLE:
			var r := size + (0.035 if under else 0.0)
			var lumps: float = one.get("lumps", 0.0)
			var last := at + x * r
			for i in range(1, 12):
				var a := i * TAU / 11.0
				var edge := at + (x * cos(a) + y * sin(a)) * r * (1.0 + lumps * (sin(a * 3.0) - 0.5 * sin(a * 5.0)))
				_tri(at, last, edge, tint, tint, tint)
				last = edge
			if one.kind == BUBBLE and not under:
				var shine := at + (_up - _right) * size * 0.35
				_tri(shine + _up * size * 0.3, shine - _right * size * 0.26 - _up * size * 0.16, shine + _right * size * 0.26 - _up * size * 0.16, Color.WHITE, Color.WHITE, Color.WHITE)
		HEART, PAW:  # round spots and, for the heart, a point
			var grow := 0.05 if under else 0.0
			var spots: Array = [[-0.30, 0.20, 0.40], [0.30, 0.20, 0.40]] if one.kind == HEART else [[0.0, -0.28, 0.46], [-0.58, 0.18, 0.22], [-0.22, 0.52, 0.24], [0.22, 0.52, 0.24], [0.58, 0.18, 0.22]]
			for spot: Array in spots:
				var mid := at + (x * float(spot[0]) + y * float(spot[1])) * size
				var r := float(spot[2]) * size + grow
				var last := mid + x * r
				for i in range(1, 9):
					var a := i * TAU / 8.0
					var edge := mid + (x * cos(a) + y * sin(a)) * r
					_tri(mid, last, edge, tint, tint, tint)
					last = edge
			if one.kind == HEART:
				_tri(at + (x * -0.66 + y * 0.06) * size - x * grow, at + (x * 0.66 + y * 0.06) * size + x * grow, at - y * (0.85 * size + grow * 1.4), tint, tint, tint)
		FLAKE:
			for i in 3:
				var a := i * TAU / 6.0
				var way := (x * cos(a) + y * sin(a)) * size
				_stroke(at - way, at + way, size * (0.52 if under else 0.20), tint)
		SHARD:  # stands on the ground, leans a little
			var up := (Vector3.UP * cos(turn) + _right * sin(turn)).normalized()
			var wide := size * 0.22
			if under:
				_tri(at - _right * (wide + 0.05), at + _right * (wide + 0.05), at + up * (size + 0.11), tint, tint, tint)
			else:
				_tri(at - _right * wide, at, at + up * size, tint, tint, Color.WHITE)
				_tri(at, at + _right * wide, at + up * size, tint.darkened(0.22), tint.darkened(0.22), Color.WHITE)


func _draw_pops(delta: float) -> void:
	var left: Array[Dictionary] = []
	for one in _pops:
		one.age += delta
		if one.age > POP:
			continue
		left.append(one)
		var t: float = one.age / POP
		var at: Vector3 = one.at
		var tint: Color = one.tint
		var size: float = one.size
		var fade := minf(1.0, (1.0 - t) * 2.0)
		var ring := (0.45 + 1.25 * sqrt(t)) * size
		for layer: Array in [[0.30, tint.darkened(0.3)], [0.18, tint.lightened(0.25)]]:
			var half := float(layer[0]) * 0.5 * (1.0 - t * 0.7) * size
			for i in 24:
				var a := _right * cos(i * TAU / 24) + _up * sin(i * TAU / 24)
				var b := _right * cos((i + 1) * TAU / 24) + _up * sin((i + 1) * TAU / 24)
				var c := Color(layer[1], fade)
				_tri(at + a * (ring - half), at + a * (ring + half), at + b * (ring + half), c, c, c)
				_tri(at + a * (ring - half), at + b * (ring + half), at + b * (ring - half), c, c, c)
		for layer: Array in [[1.0, tint.darkened(0.3)], [0.80, tint], [0.52, Color("#fffbe0")]]:
			var c := Color(layer[1], fade)
			var far := float(layer[0]) * (0.65 + 0.75 * t) * size * (1.0 - 0.5 * t * t)
			for i in 9:
				var a: float = one.turn + i * TAU / 9.0
				var way := _right * cos(a) + _up * sin(a)
				var side := (_up * cos(a) - _right * sin(a)) * far * 0.17
				var from := at + way * far * lerpf(0.0, 0.75, t)
				_tri(from - side, from + side, at + way * far * (1.25 if i % 2 == 0 else 0.9), c, c, c)
	_pops = left
