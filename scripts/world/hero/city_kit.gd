class_name CityKit
extends RefCounted
## Loads the models of the city of the heroes (assets/models/city, tools/blender/city_*.py).

const DIR := "res://assets/models/city/%s.glb"

static var _files: Dictionary[String, PackedScene] = {}
static var _numbers: Dictionary = {}
static var _paint: ShaderMaterial


static func paint() -> ShaderMaterial:
	if _paint == null:
		_paint = ShaderMaterial.new()
		_paint.shader = load("res://assets/shaders/city_paint.gdshader")
	return _paint


static func make(id: String) -> Node3D:
	if not ResourceLoader.exists(DIR % id):
		return Node3D.new()
	if not _files.has(id):
		_files[id] = load(DIR % id)
	var out: Node3D = _files[id].instantiate()
	for part: MeshInstance3D in out.find_children("*", "MeshInstance3D"):
		_dress(part.mesh, id.begins_with("h_"))
	return out


static func _dress(mesh: Mesh, windows: bool) -> void:
	for i in mesh.get_surface_count():
		var look := mesh.surface_get_material(i) as StandardMaterial3D
		if look == null:  # painted already
			continue
		look.vertex_color_use_as_albedo = true
		if windows:
			mesh.surface_set_material(i, paint())
		elif look.resource_name == "paint_glow":
			look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED


## The first mesh of a model, or the one of a node.
static func mesh(id: String, part := "") -> Mesh:
	var model := make(id)
	var out: Mesh = null
	for one: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
		if out == null or str(one.name) == part:
			out = one.mesh
	model.free()
	return out


## Sizes and solid shapes: houses.json, things.json, folk.json, robots.json.
static func numbers(id: String) -> Dictionary:
	if _numbers.is_empty():
		for file: String in ["houses", "things", "folk", "robots"]:
			var path := "res://assets/models/city/%s.json" % file
			if FileAccess.file_exists(path):
				_numbers.merge(JSON.parse_string(FileAccess.get_file_as_string(path)))
	return _numbers.get(id, {"size": [1.0, 1.0, 1.0]})
