extends SceneTree
## Prints the kinds of materials of the factory (for ShaderWarm): godot --headless --path . --fixed-fps 30 -s res://tools/factory/keys.gd
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	var save := root.get_node("Save")
	save.path = "user://factory_keys.json"
	save.penguins.assign(["kaniek", "pirate", "wizard", "robot", "angel"])
	save.factory = save._known_factory({"stars": 40, "hall": 1, "things": [["belt", 1, 5, 0, ""], ["arm", 2, 2, 0, ""], ["fork", 3, 7, 0, ""], ["snow", 5, 5, 0, ""], ["lab", 8, 5, 0, "blower"]], "made": {"blower": 1}})
	change_scene_to_file("res://scenes/factory.tscn")
	await process_frame
	await process_frame
	var seen := {}
	var plain := StandardMaterial3D.new()
	for id: String in ["factory"]:
		current_scene.view_puff(Vector3.ZERO); current_scene.open_range()
		for what: String in current_scene.field.SHOTS:
			current_scene.field.choose(what); current_scene.field._rest = 0.0; current_scene.field.shoot(Vector3(1, 1.4, -10))
			for i in 12: await process_frame
			current_scene.field._land(what, Vector3.ONE)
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
