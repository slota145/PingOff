class_name HouseBits
extends RefCounted
## Small things the furniture of the ice house plays with: flat golden fish, notes, a book, a marshmallow. Meshes are made once.

const FISH: Array[Vector2] = [Vector2(0.50, 0.02), Vector2(0.38, 0.17), Vector2(0.14, 0.26), Vector2(-0.10, 0.19), Vector2(-0.24, 0.07), Vector2(-0.50, 0.24), Vector2(-0.42, 0.0),
	Vector2(-0.50, -0.22), Vector2(-0.24, -0.05), Vector2(-0.10, -0.17), Vector2(0.14, -0.24), Vector2(0.38, -0.14)]
const NOTE: Array[Vector2] = [Vector2(0.10, -0.34), Vector2(0.10, 0.50), Vector2(0.38, 0.30), Vector2(0.36, 0.06), Vector2(0.30, 0.16), Vector2(0.17, 0.24), Vector2(0.17, -0.36),
	Vector2(0.08, -0.52), Vector2(-0.14, -0.56), Vector2(-0.28, -0.44), Vector2(-0.22, -0.28), Vector2(-0.02, -0.24)]

static var _made: Dictionary[String, Mesh] = {}


## A penguin that has arrived at this place; null = nobody, or still on the way.
static func here(piece: Furniture, slot: Node3D) -> Resident:
	var who := piece.user_of(slot)
	return who if who and not who.steps.is_empty() and who.steps[0].has("act") else null


## A flat picture seen from both sides, one metre big.
static func flat(what: String, outline: Array[Vector2], color: Color, billboard := false) -> Mesh:
	var key := what + color.to_html()
	if not _made.has(key):
		var points := PackedVector2Array(outline)
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in Geometry2D.triangulate_polygon(points):
			tool.add_vertex(Vector3(points[i].x, points[i].y, 0))
		var look := StandardMaterial3D.new()
		look.albedo_color = color
		look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		look.cull_mode = BaseMaterial3D.CULL_DISABLED
		if billboard:
			look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
			look.billboard_keep_scale = true
		tool.set_material(look)
		_made[key] = tool.commit()
	return _made[key]


static func show(mesh: Mesh, size: float, to: Node3D) -> MeshInstance3D:
	var out := MeshInstance3D.new()
	out.mesh = mesh
	out.scale = Vector3.ONE * size
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	to.add_child(out)
	return out


static func _box(size: Vector3, at: Vector3, color: Color, to: Node3D) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.roughness = 0.9
	mesh.material = look
	var out := show(mesh, 1.0, to)
	out.position = at
	return out


## An open book, its pages look up and towards -Z (to the reader behind it).
static func book(color: Color, to: Node3D) -> Node3D:
	var out := Node3D.new()
	to.add_child(out)
	for side: int in [-1, 1]:
		var half := Node3D.new()
		half.rotation.y = 0.30 * side
		out.add_child(half)
		_box(Vector3(0.30, 0.40, 0.025), Vector3(0.15 * side, 0, 0.02), color, half)
		_box(Vector3(0.27, 0.36, 0.03), Vector3(0.14 * side, 0, 0.0), Color("#fdf6e4"), half)
	_box(Vector3(0.05, 0.40, 0.03), Vector3(0, 0, 0.02), color.darkened(0.2), out)
	var fish := show(flat("fish", FISH, Color("#ffd57c")), 0.17, out)  # on the cover
	fish.position = Vector3(0.15, 0.0, 0.012)
	fish.rotation.y = 0.30
	fish.translate_object_local(Vector3(0, 0, 0.21))
	out.hide()
	return out


## A stick lying along +Z with a marshmallow at its end; get_child(1) is the marshmallow.
static func stick(to: Node3D) -> Node3D:
	var out := Node3D.new()
	to.add_child(out)
	_box(Vector3(0.028, 0.028, 0.62), Vector3(0, 0, 0.31), Color("#a9683a"), out)
	var sweet := CylinderMesh.new()
	sweet.top_radius = 0.075
	sweet.bottom_radius = 0.075
	sweet.height = 0.14
	sweet.radial_segments = 12
	sweet.rings = 1
	var look := StandardMaterial3D.new()
	look.roughness = 0.9
	sweet.material = look
	var soft := show(sweet, 1.0, out)
	soft.position = Vector3(0, 0, 0.62)
	soft.rotation.x = PI / 2
	out.hide()
	return out
