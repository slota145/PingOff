class_name KartFighterActor
extends KartActor
## A kart of the balloon battle: like in the race, but it drives in any direction and three balloons hang on it.

const BLUE := Color("#2f9bff")
const RED := Color("#ff4a55")
## Where the balloons float, seen from where they are tied: together on the right, so that the road stays free.
const PLACES: Array[Vector3] = [Vector3(-1.15, 1.55, -0.35), Vector3(-1.95, 1.25, -0.15), Vector3(-1.7, 2.05, -0.4)]
const FAT := 0.46

static var _shapes: Dictionary[String, Mesh] = {}

var arena: KartArena
var color := RED
var _tie: Node3D
var _balloons: Array[Node3D] = []
var _lines: Array[MeshInstance3D] = []
var _seen := KartFighter.BALLOONS
var _drag := Vector3.ZERO
var _high := 0.0


func set_up_in(racer: KartFighter, where: KartArena, dust: Color, side: Color) -> void:
	arena = where
	color = side
	set_up(racer, null, dust)
	_tie = Node3D.new()
	_tie.position = KartLook.tail_place(racer.car) + Vector3(0, 0.15, -0.05)
	add_child(_tie)
	for i in KartFighter.BALLOONS:
		var line := MeshInstance3D.new()
		line.mesh = _shape("line")
		line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_tie.add_child(line)
		_lines.append(line)
		var balloon := MeshInstance3D.new()
		balloon.mesh = _shape("balloon" + color.to_html())
		_tie.add_child(balloon)
		_balloons.append(balloon)
	pose(0.0)


## An egg with a knot below, painted with points: a light spot above, darker below. The origin is the knot.
static func _shape(what: String) -> Mesh:
	if _shapes.has(what):
		return _shapes[what]
	if what == "line":
		var line := CylinderMesh.new()
		line.top_radius = 0.018
		line.bottom_radius = 0.018
		line.height = 1.0
		line.radial_segments = 4
		line.rings = 0
		var white := StandardMaterial3D.new()
		white.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		white.albedo_color = Color("#fdfdff")
		line.material = white
		_shapes[what] = line
		return line
	var color_ := Color(what.trim_prefix("balloon"))
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := 13
	var around := 18
	var light := Vector3(0.35, 0.75, -0.45).normalized()
	for i in rows + 1:
		var t := PI * i / rows  # from above
		var r := sin(t) * FAT * (1.0 - 0.16 * maxf(0.0, -cos(t)))
		var y := cos(t) * FAT * (1.10 if cos(t) > 0.0 else 1.28) + FAT * 1.42
		for k in around + 1:
			var a := TAU * k / around
			var way := Vector3(sin(a) * sin(t), cos(t), cos(a) * sin(t)).normalized()
			var shine := clampf((way.dot(light) - 0.90) / 0.06, 0.0, 1.0)
			tool.set_color(color_.darkened(0.22 * clampf(-way.y, 0.0, 1.0)).lerp(color_.lightened(0.35), 0.5 * maxf(0.0, way.y)).lerp(Color.WHITE, shine * 0.85))
			tool.set_normal(way)
			tool.add_vertex(Vector3(sin(a) * r, y, cos(a) * r))
	for i in rows:
		for k in around:
			var one := i * (around + 1) + k
			for index: int in [one, one + 1, one + around + 1, one + 1, one + around + 2, one + around + 1]:
				tool.add_index(index)
	var mesh := tool.commit()
	# the knot
	tool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 6:
		for p: Vector3 in [Vector3(0, 0.12, 0), Vector3(sin(TAU * k / 6.0) * 0.09, 0, cos(TAU * k / 6.0) * 0.09), Vector3(sin(TAU * (k + 1) / 6.0) * 0.09, 0, cos(TAU * (k + 1) / 6.0) * 0.09)]:
			tool.set_color(color_.darkened(0.3))
			tool.set_normal(Vector3(p.x, 0.02, p.z).normalized())
			tool.add_vertex(p)
	tool.commit(mesh)
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.roughness = 0.35
	for i in mesh.get_surface_count():
		mesh.surface_set_material(i, look)
	_shapes[what] = mesh
	return mesh


func _place(delta: float) -> void:
	var one := who as KartFighter
	position = Vector3(one.at.x, one.high, one.at.y)
	var yaw := one.turn - _slide
	var to := KartArena.way(yaw)
	var slope := clampf(one.climb * 0.045, -0.25, 0.32) if one.flying else atan(arena.slope(one.at, to))
	_pitch = lerpf(_pitch, slope, 1.0 - exp(-14.0 * delta)) if delta > 0.0 else slope
	basis = Basis(Vector3.UP, yaw - _spin) * Basis(Vector3.RIGHT, -_pitch)
	var ground := arena.height(one.at)
	_shadow.global_position = Vector3(one.at.x, ground + 0.05, one.at.y)
	_shadow.global_basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -atan(arena.slope(one.at, to)))
	_shadow.visible = visible
	if not _balloons.is_empty():
		_float(delta, one)


func _float(delta: float, one: KartFighter) -> void:
	if one.balloons < _seen:
		for i in range(one.balloons, _seen):
			_balloons[i].hide()
			_lines[i].hide()
	elif one.balloons > _seen:
		for i in range(_seen, one.balloons):
			var node := _balloons[i]
			node.show()
			_lines[i].show()
			node.scale = Vector3.ONE * 0.05
			node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(0.16 * i)
	_seen = one.balloons
	# they stay a little behind in a quick drive and swing out in a bend
	var pull := Vector3(one.wheel * 0.5 + one.drift * 0.35, -0.02 * one.speed, -0.045 * one.speed)
	_drag = _drag.lerp(pull, 1.0 - exp(-3.5 * delta))
	for i in _balloons.size():
		if not _balloons[i].visible:
			continue
		var beat := _time * (1.7 + 0.3 * i) + i * 2.1 + one.index
		var at := PLACES[i] + _drag * (0.8 + 0.15 * i) + Vector3(sin(beat) * 0.07, sin(beat * 1.3) * 0.06, cos(beat * 0.8) * 0.07)
		at.x = minf(at.x, -0.7)
		_balloons[i].position = at
		_balloons[i].basis = Basis(Quaternion(Vector3.UP, (at + Vector3(0, 1.6, 0)).normalized())).scaled(_balloons[i].scale)
		_lines[i].position = at / 2.0
		_lines[i].basis = Basis(Quaternion(Vector3.UP, at.normalized())) * Basis.from_scale(Vector3(1, at.length(), 1))


## Where the balloon that pops next is.
func balloon_at() -> Vector3:
	return _balloons[clampi((who as KartFighter).balloons, 0, 2)].global_position + Vector3(0, FAT * 1.3, 0) if not _balloons.is_empty() else global_position


func step_out(foot: Node3D, at: Transform3D) -> void:
	super(foot, at)
	_tie.hide()
