extends SceneTree
## Prints the kinds of materials of the kart scene (for ShaderWarm): godot --headless --path . --fixed-fps 30 -s res://tools/kart/keys.gd
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	var save := root.get_node("Save")
	save.path = "user://kart_keys.json"
	save.kart.tracks = ["dino", "space", "village", "carpet", "falls", "moon", "mountain", "desk", "bones", "station", "milk", "choco", "cake", "reef", "wreck", "atlantis", "pumpkins", "hall", "towers"]
	change_scene_to_file("res://scenes/kart.tscn")
	await process_frame
	await process_frame
	var seen := {}
	var plain := StandardMaterial3D.new()
	for id: String in save.kart.tracks + ["town", "room"]:
		if not ResourceLoader.exists("res://assets/models/kart/world_%s.glb" % id): continue
		current_scene.choose_track(id)
		await process_frame
		for g: GeometryInstance3D in current_scene.find_children("*", "GeometryInstance3D", true, false):
			var mats: Array = [g.material_override, g.material_overlay]
			var mesh: Mesh = g.mesh if g is MeshInstance3D else g.multimesh.mesh if g is MultiMeshInstance3D else g.mesh if g is CPUParticles3D else null
			if mesh:
				for k in mesh.get_surface_count(): mats.append(mesh.surface_get_material(k))
				if g is MeshInstance3D:
					for k in mesh.get_surface_count(): mats.append(g.get_surface_override_material(k))
			for m in mats:
				if m is ShaderMaterial: seen[m.shader.resource_path] = str(id, g.name)
				elif m is BaseMaterial3D:
					var key := []
					for p in m.get_property_list():
						if p.type in [TYPE_INT, TYPE_BOOL] and p.usage & PROPERTY_USAGE_STORAGE and m.get(p.name) != plain.get(p.name) and p.name != "render_priority": key.append(p.name + "=" + str(m.get(p.name)))
						if p.name in ["albedo_texture", "emission_texture", "normal_texture"] and m.get(p.name): key.append(p.name)
					seen[str(key)] = str(id, " ", g.name)
	for k in seen: print(k, "   <- ", seen[k])
	quit()
