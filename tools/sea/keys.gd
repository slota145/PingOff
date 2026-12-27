extends SceneTree
## Prints the kinds of materials of the open sea (for ShaderWarm): godot --headless --path . --fixed-fps 30 -s res://tools/sea/keys.gd
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	var save := root.get_node("Save")
	save.path = "user://sea_keys.json"
	save.sea.ships = ["galleon"]; save.sea.ship = "galleon"; save.penguins.assign(["kaniek", "pirate", "wizard", "robot", "angel"])
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var seen := {}
	var plain := StandardMaterial3D.new()
	for id: String in ["sea"]:
		current_scene.start(); current_scene.voyage.fire(); current_scene._leave_wheel(); current_scene._rod(); current_scene._stop_fishing(); current_scene.state = "deck"; current_scene.voyage.shots.clear(); current_scene.voyage.foe = null; current_scene._go_below(); current_scene._below._confetti(Vector3.ZERO); current_scene._below._food(0); current_scene.state = "sail"; current_scene.voyage.help = {"island": "harbor", "kind": "teddy"}; current_scene.voyage.buried.assign([{"island": "harbor", "spot": 0}]); current_scene._go_ashore()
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
