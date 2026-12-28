class_name FloeGlow
extends MultiMeshInstance3D
## Friends shine blue, foes red (an idea of the author): a sharp edge round the body (assets/shaders/floe_glow.gdshader) and a soft shine behind it.
## All shines together are one draw call. The player has none: the camera is right behind.

const FRIEND := Color("#1787ff")
const FOE := Color("#ff2222")
const MOST := 24
## Rings of the shine: how far from the middle, how strong.
const RINGS: Array[Vector2] = [Vector2(0.0, 0.85), Vector2(0.50, 0.80), Vector2(0.75, 0.36), Vector2(1.0, 0.0)]
const AROUND := 20

static var _edges: Dictionary[Color, ShaderMaterial] = {}


static func edge(color: Color) -> ShaderMaterial:
	if not _edges.has(color):
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/floe_glow.gdshader")
		look.set_shader_parameter("tint", color)
		_edges[color] = look
	return _edges[color]


func _init() -> void:
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = _disc()
	multimesh.instance_count = MOST
	multimesh.visible_instance_count = 0
	material_override = FloeSparks._film(true)
	material_override.render_priority = -1  # behind bubbles and tails
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-130, -10, -80), Vector3(260, 80, 160))


static func _disc() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in RINGS.size() - 1:
		for i in AROUND:
			for one: Vector2i in [Vector2i(i, k), Vector2i(i + 1, k + 1), Vector2i(i, k + 1), Vector2i(i, k), Vector2i(i + 1, k), Vector2i(i + 1, k + 1)]:
				var a := one.x * TAU / AROUND
				tool.set_color(Color(1, 1, 1, RINGS[one.y].y))
				tool.add_vertex(Vector3(cos(a), sin(a), 0) * RINGS[one.y].x)
	return tool.commit()


## Every frame, after the penguins have taken their places.
func show_all(actors: Array[FloeActor], eye: Vector3) -> void:
	var count := 0
	for actor in actors:
		if count >= MOST or actor.shine.a <= 0.0 or not actor.visible or actor.who.state == "down" and actor.shine == FOE:
			continue
		var from := eye - actor.middle()
		var far := from.length()
		if far < 1.0:
			continue
		var way := from / far
		var up := actor.axis()
		up -= way * up.dot(way)  # as the camera sees it
		var long := up.length()
		up = up / long if long > 0.05 else (Vector3.UP - way * way.y).normalized()
		var wide := actor.wide() + 0.38 + 0.012 * far
		multimesh.set_instance_transform(count, Transform3D(Basis(up.cross(way) * wide, up * (long + wide), way), actor.middle() - way * 0.45))
		multimesh.set_instance_color(count, Color(actor.shine, 0.75 * smoothstep(1.5, 4.0, far)))
		count += 1
	multimesh.visible_instance_count = count
