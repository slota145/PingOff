class_name HugsMany
extends Node3D
## Draws many of the same thing at once, one MultiMesh for each. Every frame: begin(), put() for each, finish(). Snowmen have four numbers more
## for hugs.gdshader: where in the step, how much it runs, arms forward, white (more than 0) or frozen (less).

const FILE := "res://assets/models/hugs/%s.glb"
const ROOM := 170
const MANY := {"flake_blue": 160, "rim_flake_blue": 160, "glow": 220, "bit": 560, "pow": 60, "spot": 220}

const RIMS := {"rim_flake_blue": Color("#0b2f86"), "rim_flake_green": Color("#075a2c"), "rim_flake_purple": Color("#3f0f86"), "rim_flake_gold": Color("#8a3b00")}
const PAINTED: Array[String] = ["bit", "glow", "pow"]

static var _shapes: Dictionary[String, Mesh] = {}
static var _soft: ShaderMaterial
var _all: Dictionary[String, MultiMesh] = {}
var _points: Dictionary[String, PackedFloat32Array] = {}
var _counts: Dictionary[String, int] = {}
var _wide: Dictionary[String, int] = {}


## A comic star with eight points, lying flat towards +z.
static func _star() -> Mesh:
	var points := PackedVector3Array()
	for i in 16:
		for k: int in [-1, i, i + 1]:
			points.append(Vector3.ZERO if k < 0 else Vector3(cos(k * TAU / 16.0), sin(k * TAU / 16.0), 0) * (1.0 if k % 4 == 0 else 0.72 if k % 2 == 0 else 0.36))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	var colors := PackedColorArray()
	colors.resize(points.size())
	colors.fill(Color.WHITE)
	arrays[Mesh.ARRAY_COLOR] = colors
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0, look)
	return mesh


static func shape(id: String) -> Mesh:
	if _shapes.has(id):
		return _shapes[id]
	var mesh: Mesh
	match id:
		"spot":
			mesh = SlideTrack._shadow_mesh(1.0)
		"bit":
			var ball := SphereMesh.new()
			ball.radius = 0.5
			ball.height = 1.0
			ball.radial_segments = 7
			ball.rings = 4
			var look := StandardMaterial3D.new()
			look.vertex_color_use_as_albedo = true
			look.vertex_color_is_srgb = true
			look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			ball.material = look
			mesh = ball
		"glow":  # a coloured light under a snowflake
			mesh = SlideTrack._shadow_mesh(1.0)
			var look := mesh.surface_get_material(0) as StandardMaterial3D
			var fade := Gradient.new()
			fade.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
			fade.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.62), Color(1, 1, 1, 0.0)])
			(look.albedo_texture as GradientTexture2D).gradient = fade
			look.vertex_color_use_as_albedo = true
			look.vertex_color_is_srgb = true
		"pow":  # the star of a hit
			mesh = _star()
		"bubble":
			var ball := SphereMesh.new()
			ball.radial_segments = 20
			ball.rings = 10
			ball.radius = 1.0
			ball.height = 2.0
			var look := StandardMaterial3D.new()
			look.albedo_color = Color(1.0, 0.72, 0.90, 0.34)
			look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			look.rim_enabled = true
			look.rim = 1.0
			look.roughness = 0.1
			ball.material = look
			mesh = ball
		_:
			if id.begins_with("rim_"):  # a dark line round a snowflake: it is clear on any ground
				mesh = shape(id.substr(4)).duplicate()
				var look := StandardMaterial3D.new()
				look.albedo_color = RIMS[id]
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				look.cull_mode = BaseMaterial3D.CULL_FRONT
				look.grow = true
				look.grow_amount = 0.034
				for i in mesh.get_surface_count():
					mesh.surface_set_material(i, look)
			elif id.begins_with("throw:"):
				mesh = BattleMeshes.of(id.substr(6))
			else:
				var node: Node3D = (load(FILE % id) as PackedScene).instantiate()
				if not id.begins_with("snowman_"):
					KartWorld.painted(node)
				mesh = (node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
				node.free()
				if id.begins_with("snowman_"):
					if _soft == null:
						_soft = ShaderMaterial.new()
						_soft.shader = load("res://assets/shaders/hugs.gdshader")
					mesh.surface_set_material(0, _soft)
	_shapes[id] = mesh
	return mesh


func know(id: String) -> void:
	if _all.has(id):
		return
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	var man := id.begins_with("snowman_")
	many.use_custom_data = man
	many.use_colors = man or id in PAINTED  # snowmen: all white, without colours they are black on phones with OpenGL
	many.mesh = shape(id)
	many.instance_count = MANY.get(id, ROOM if man else 90)
	many.visible_instance_count = 0
	_wide[id] = 20 if man else 16 if id in PAINTED else 12
	_all[id] = many
	var points := PackedFloat32Array()
	points.resize(many.instance_count * _wide[id])
	if man:
		points.fill(1.0)
	_points[id] = points
	_counts[id] = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-40, -5, -40), Vector3(80, 40, 80))
	if id in ["spot", "glow"]:
		node.sorting_offset = -5.0
	add_child(node)


func begin() -> void:
	for id in _counts:
		_counts[id] = 0


func put(id: String, at: Vector3, turned := Basis.IDENTITY, more := Color(0, 0, 0, 0)) -> void:
	if not _all.has(id):
		know(id)
	var n := _counts[id]
	if n >= _all[id].instance_count:
		return
	_counts[id] = n + 1
	var wide := _wide[id]
	var k := n * wide
	var points := _points[id]
	points[k] = turned.x.x
	points[k + 1] = turned.y.x
	points[k + 2] = turned.z.x
	points[k + 3] = at.x - global_position.x
	points[k + 4] = turned.x.y
	points[k + 5] = turned.y.y
	points[k + 6] = turned.z.y
	points[k + 7] = at.y
	points[k + 8] = turned.x.z
	points[k + 9] = turned.y.z
	points[k + 10] = turned.z.z
	points[k + 11] = at.z - global_position.z
	if wide > 12:
		k += wide - 4
		points[k] = more.r
		points[k + 1] = more.g
		points[k + 2] = more.b
		points[k + 3] = more.a


func finish() -> void:
	for id in _all:
		var many := _all[id]
		var n := _counts[id]
		if n > 0:
			many.buffer = _points[id]
		many.visible_instance_count = n


func count(id: String) -> int:
	return _counts.get(id, 0)
