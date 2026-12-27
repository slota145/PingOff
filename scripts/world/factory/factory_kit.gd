class_name FactoryKit
extends RefCounted
## Models of the factory of inventions: assets/models/factory/<what>.glb, painted with the colours of their points.

const FILE := "res://assets/models/factory/%s.glb"

static var _meshes: Dictionary[String, Mesh] = {}


static func has(what: String) -> bool:
	return ResourceLoader.exists(FILE % what)


static func model(what: String, shadows := true) -> Node3D:
	if not has(what):
		push_warning("No factory model " + what)
		var spare := Node3D.new()
		var part := MeshInstance3D.new()
		part.mesh = BoxMesh.new()
		part.scale = Vector3.ONE * 0.5
		part.position.y = 0.25
		spare.add_child(part)
		return spare
	var node: Node3D = (load(FILE % what) as PackedScene).instantiate()
	KartWorld.painted(node)
	if not shadows:
		for part: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## Things made without a colour of their own (balloons, blocks of ice) get one.
static func tinted(node: Node3D, color: Color) -> Node3D:
	for part: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(i).duplicate() as BaseMaterial3D
			look.albedo_color = color
			part.set_surface_override_material(i, look)
	return node


## The mesh of one part of a model, for crowds of the same thing (MultiMesh). part "" = the first one.
static func mesh(what: String, part := "") -> Mesh:
	var key := what + "/" + part
	if not _meshes.has(key):
		var node := model(what)
		var found: MeshInstance3D = null
		for one: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
			if part == "" or one.name == part:
				found = one
				break
		_meshes[key] = found.mesh if found else BoxMesh.new()
		node.free()
	return _meshes[key]
