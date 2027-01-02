extends SceneTree
## Prints the kinds of materials of the hero scene (for ShaderWarm): godot --headless --path . --fixed-fps 30 -s res://tools/hero/keys.gd
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	var save := root.get_node("Save")
	save.path = "user://hero_keys.json"
	save.hero.gems = ["c_park", "c_street"]
	save.hero.found = (load("res://scripts/world/hero/hero_book.gd").get_script_constant_map()["FISH"] as Dictionary).keys().slice(0, 12)
	change_scene_to_file("res://scenes/hero.tscn")
	await process_frame
	await process_frame
	var seen := {}
	var plain := StandardMaterial3D.new()
	current_scene.start()
	for id: String in ["rope", "ice", "captain", "robot"]:
		if id == "robot":
			current_scene.view.actor.summon("gorilla", 0.1)
			current_scene.game.body.board("gorilla")
			current_scene.view.actor.boarded()
		else:
			current_scene.change_hero(id)
			current_scene.game.body.tap()
		current_scene.view.breath(Vector3(0, 1, 20))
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
