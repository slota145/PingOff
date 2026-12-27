class_name FlockKit
extends RefCounted
## Models of the penguin crowd: assets/models/flock/<what>.glb, painted with the colours of their points.

const FILE := "res://assets/models/flock/%s.glb"

static var _meshes: Dictionary[String, Mesh] = {}


static func model(what: String, shadows := true) -> Node3D:
	if not ResourceLoader.exists(FILE % what):
		push_warning("No model of the crowd: " + what)
		return Node3D.new()
	var node: Node3D = (load(FILE % what) as PackedScene).instantiate()
	KartWorld.painted(node)
	if not shadows:
		for part: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## The first mesh of a model, for many of the same thing.
static func mesh(what: String) -> Mesh:
	if not _meshes.has(what):
		var node := model(what)
		var parts := node.find_children("*", "MeshInstance3D", true, false)
		_meshes[what] = (parts[0] as MeshInstance3D).mesh if not parts.is_empty() else BoxMesh.new()
		node.free()
	return _meshes[what]


## A picture that stands in the world and faces the player.
static func picture(file: String, wide: float, high: float) -> MeshInstance3D:
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_texture = load(file)
	var quad := QuadMesh.new()
	quad.size = Vector2(wide, high)
	quad.material = look
	var node := MeshInstance3D.new()
	node.mesh = quad
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


static func number(text: String, size: float, color: Color, edge: Color) -> Label3D:
	var label := Label3D.new()
	label.text = text
	label.font = load("res://ui/fonts/baloo2_800.ttf")
	label.font_size = 160
	label.pixel_size = size / 160.0
	label.outline_size = 44
	label.modulate = color
	label.outline_modulate = edge
	label.render_priority = 3
	label.outline_render_priority = 2
	return label
