class_name SiteModel
extends RefCounted
## Loads the models of the building site (assets/models/site, tools/blender/site_*.py): painted points instead of pictures.

static var _files: Dictionary[String, PackedScene] = {}
static var _numbers: Dictionary[String, Dictionary] = {}
static var _paint: ShaderMaterial


static func has(id: String) -> bool:
	return ResourceLoader.exists("res://assets/models/site/%s.glb" % id)


static func make(id: String) -> Node3D:
	if not has(id):  # not modelled yet
		return Node3D.new()
	if not _files.has(id):
		_files[id] = load("res://assets/models/site/%s.glb" % id)
	var out: Node3D = _files[id].instantiate()
	var glass := id.begins_with("t_") or id.begins_with("c_") or id.begins_with("house_")
	for part: MeshInstance3D in out.find_children("*", "MeshInstance3D"):
		if _dress(part.mesh, glass):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out


## What houses are painted with: their windows are lit at night (SiteNight sets how dark it is).
static func paint() -> ShaderMaterial:
	if _paint == null:
		_paint = ShaderMaterial.new()
		_paint.shader = load("res://assets/shaders/site_paint.gdshader")
	return _paint


static func _dress(mesh: Mesh, glass: bool) -> bool:
	var glows := false
	for i in mesh.get_surface_count():
		var look := mesh.surface_get_material(i) as StandardMaterial3D
		if look == null:  # painted already
			continue
		look.vertex_color_use_as_albedo = true
		if glass and look.resource_name == "paint":
			mesh.surface_set_material(i, paint())
		if look.resource_name == "paint_glow":
			look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			glows = mesh.get_surface_count() == 1
	return glows


## The meshes of a model by the names of their nodes.
static func meshes(id: String) -> Dictionary[String, Mesh]:
	var out: Dictionary[String, Mesh] = {}
	var model := make(id)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
		out[str(part.name)] = part.mesh
	model.free()
	return out


static func mesh(id: String) -> Mesh:
	return meshes(id).values()[0]


static func numbers(file: String, id: String) -> Dictionary:
	if not _numbers.has(file):
		_numbers[file] = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/site/%s.json" % file))
	return _numbers[file].get(id, {})


static func many(mesh_: Mesh, count: int, colors := false) -> MultiMeshInstance3D:
	var out := MultiMeshInstance3D.new()
	out.multimesh = MultiMesh.new()
	out.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	out.multimesh.use_colors = colors
	out.multimesh.mesh = mesh_
	out.multimesh.instance_count = count
	out.multimesh.visible_instance_count = 0
	return out


## An old house as one thing, put together from its blocks (for the plan and for pictures).
static func ruin(id: String) -> Node3D:
	var out := Node3D.new()
	for one in SitePlans.blocks(id):
		var part := MeshInstance3D.new()
		part.mesh = mesh(one.piece)
		part.position = one.at
		part.rotation.y = one.turn * PI / 2.0
		out.add_child(part)
		part.owner = out
	return out


static func box_of(what: Node3D) -> AABB:
	return Furniture.box_of(what)
