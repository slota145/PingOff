class_name HeroStill
extends RefCounted
## A machine or a dummy that stands still, baked into one mesh: a hundred moving parts become a handful of things to draw.


static func bake(what: Node3D) -> MeshInstance3D:
	var back := what.global_transform.affine_inverse()
	var tools: Dictionary[String, SurfaceTool] = {}
	var looks: Dictionary[String, Material] = {}
	for part: MeshInstance3D in what.find_children("*", "MeshInstance3D", true, false):
		if part.mesh == null or not _seen(part, what):
			continue
		var place := back * part.global_transform
		if absf(place.basis.determinant()) < 1e-7:
			continue
		for i in part.mesh.get_surface_count():
			var look := part.get_active_material(i)
			var kinds := (part.mesh as ArrayMesh).surface_get_format(i) & (Mesh.ARRAY_FORMAT_COLOR | Mesh.ARRAY_FORMAT_TEX_UV | Mesh.ARRAY_FORMAT_TANGENT) if part.mesh is ArrayMesh else 1
			var key := "%d %d" % [look.get_instance_id() if look else 0, kinds]
			if not tools.has(key):
				tools[key] = SurfaceTool.new()
				looks[key] = look
			tools[key].append_from(part.mesh, i, place)
	var mesh := ArrayMesh.new()
	for key in tools:
		tools[key].commit(mesh)
		mesh.surface_set_material(mesh.get_surface_count() - 1, looks[key])
	var out := MeshInstance3D.new()
	out.mesh = mesh
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out


static func _seen(part: Node3D, top: Node3D) -> bool:
	var node: Node = part
	while node != top and node is Node3D:
		if not (node as Node3D).visible:
			return false
		node = node.get_parent()
	return true
