class_name FloeSweets
extends Node3D
## What moves by itself in the candy factory: sweets that ride along the inner edge of both belts, and steam over the pot.

const COLORS: Array[Color] = [Color("#ff4f5e"), Color("#6fd64a"), Color("#ffcf2e"), Color("#3da9f5"), Color("#ff8fc4")]
const ROW := 9
const STEAM := 7
const WAY := 5.7  # half of the belt

var _time := 0.0
var _sweets := MultiMesh.new()
var _steam := MultiMesh.new()


func _ready() -> void:
	var ball := SphereMesh.new()
	ball.radius = 0.24
	ball.height = 0.40
	ball.radial_segments = 12
	ball.rings = 6
	var ring := TorusMesh.new()
	ring.inner_radius = 0.10
	ring.outer_radius = 0.30
	ring.rings = 14
	ring.ring_segments = 8
	var both := SurfaceTool.new()  # one mesh, so that it is one draw: a ring with a ball in it looks like a filled doughnut
	both.append_from(ball, 0, Transform3D(Basis.from_scale(Vector3(0.7, 0.8, 0.7)), Vector3(0, 0.05, 0)))
	both.append_from(ring, 0, Transform3D.IDENTITY)
	_make(_sweets, both.commit(), ROW * 2)
	var puff := SphereMesh.new()
	puff.radius = 0.5
	puff.height = 1.0
	puff.radial_segments = 10
	puff.rings = 5
	_make(_steam, puff, STEAM)
	for i in ROW * 2:
		_sweets.set_instance_color(i, COLORS[i % COLORS.size()].srgb_to_linear())
	for i in STEAM:
		_steam.set_instance_color(i, Color.WHITE)
	_process(0.0)


func _make(many: MultiMesh, mesh: Mesh, count: int) -> void:
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = mesh
	many.instance_count = count
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-7, 0, -19), Vector3(14, 12, 38))
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.roughness = 0.6
	node.material_override = look
	add_child(node)


func _process(delta: float) -> void:
	_time += delta
	var push: float = FloeArena.KINDS["belt"].push
	for i in ROW * 2:
		var side := 1.0 if i < ROW else -1.0
		var x := fposmod(_time * push + i * WAY * 2.0 / ROW, WAY * 2.0) - WAY
		var grown := clampf(minf(WAY - x, x + WAY) * 2.5, 0.01, 1.0)
		_sweets.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * grown), Vector3(x * side, FloeArena.COURT + 1.93, -17.45 * side)))
	for i in STEAM:
		var k := fposmod(_time * 0.22 + float(i) / STEAM, 1.0)
		var size := 1.7 * sin(k * PI) + 0.01
		_steam.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(size, size * 0.8, size)), Vector3(sin(i * 2.4 + k * 3.0) * 0.9, 5.2 + k * 4.5, cos(i * 1.9) * 0.8)))
