class_name FlockCrowd
extends Node3D
## Draws a hundred penguins at once: one MultiMesh for every species, their feet and wings are moved by flock.gdshader.
## Every frame: begin(), put() for each penguin, finish().

const ROOM := 240
const DATA := 16

static var _look: ShaderMaterial
static var _shapes: Dictionary[String, Mesh] = {}
var _many: Dictionary[String, MultiMesh] = {}
var _points: Dictionary[String, PackedFloat32Array] = {}
var _counts: Dictionary[String, int] = {}
var _dots: MultiMesh
var _dot_points := PackedFloat32Array()
var _dot_count := 0


func _ready() -> void:
	_dots = MultiMesh.new()
	_dots.transform_format = MultiMesh.TRANSFORM_3D
	_dots.mesh = SlideTrack._shadow_mesh(0.40)
	_dots.instance_count = ROOM
	_dot_points.resize(ROOM * 12)
	_show(_dots)


func _show(many: MultiMesh) -> void:
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-60, -5, -4000), Vector3(120, 40, 4100))
	add_child(node)


static func shape(who: String) -> Mesh:
	if not _shapes.has(who):
		if _look == null:
			_look = ShaderMaterial.new()
			_look.shader = load("res://assets/shaders/flock.gdshader")
		var node := (load(FlockKit.FILE % ("penguin_" + who)) as PackedScene).instantiate()
		var mesh := (node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		mesh.surface_set_material(0, _look)
		_shapes[who] = mesh
		node.free()
	return _shapes[who]


## Gets a species ready before it is needed.
func know(who: String) -> void:
	if _many.has(who):
		return
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = shape(who)
	many.instance_count = ROOM
	many.visible_instance_count = 0
	_many[who] = many
	var points := PackedFloat32Array()
	points.resize(ROOM * DATA)
	_points[who] = points
	_counts[who] = 0
	_show(many)


func begin() -> void:
	for who in _counts:
		_counts[who] = 0
	_dot_count = 0


## at: the feet. shade: how dark the spot under it is drawn (0 = none; it lies at the height ground).
func put(who: String, at: Vector3, turned: Basis, step: float, run: float, joy: float, white := 0.0, shade := 1.0, ground := 0.0) -> void:
	know(who)
	var k := _counts[who]
	if k >= ROOM:
		return
	_counts[who] = k + 1
	k *= DATA
	var points := _points[who]
	points[k] = turned.x.x
	points[k + 1] = turned.y.x
	points[k + 2] = turned.z.x
	points[k + 3] = at.x
	points[k + 4] = turned.x.y
	points[k + 5] = turned.y.y
	points[k + 6] = turned.z.y
	points[k + 7] = at.y
	points[k + 8] = turned.x.z
	points[k + 9] = turned.y.z
	points[k + 10] = turned.z.z
	points[k + 11] = at.z
	points[k + 12] = step
	points[k + 13] = run
	points[k + 14] = joy
	points[k + 15] = white
	_points[who] = points
	if shade > 0.0:
		spot(at, shade, ground)


## The soft shadow under somebody.
func spot(at: Vector3, shade := 1.0, ground := 0.0) -> void:
	if _dot_count >= ROOM:
		return
	var j := _dot_count * 12
	_dot_count += 1
	var wide := shade / (1.0 + maxf(0.0, at.y - ground) * 0.8)
	_dot_points[j] = wide
	_dot_points[j + 3] = at.x
	_dot_points[j + 5] = 1.0
	_dot_points[j + 7] = ground + 0.03
	_dot_points[j + 10] = wide
	_dot_points[j + 11] = at.z


func finish() -> void:
	for who in _many:
		var many := _many[who]
		many.visible_instance_count = _counts[who]
		if _counts[who] > 0:
			many.buffer = _points[who]
	_dots.visible_instance_count = _dot_count
	if _dot_count > 0:
		_dots.buffer = _dot_points
