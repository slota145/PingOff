extends SceneTree
## Kinds of materials (for ShaderWarm), triangles, and how long a frame takes without drawing:
## godot --headless --path . -s res://tools/site/keys.gd (triangles and draw calls only with a picture)


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var save := root.get_node("Save")
	save.path = "user://site_keys.json"
	save.penguins.assign(["kaniek", "pirate", "king", "robot", "angel"])
	save.site = save._known_site({"machines": ["roller", "crane", "mixer", "drill", "jaws", "tank"], "seen": true})
	change_scene_to_file("res://scenes/site.tscn")
	for i in 4:
		await process_frame
	var site := current_scene
	var seen := {}
	var plain := StandardMaterial3D.new()
	var look := func(why: String) -> void:
		for g: GeometryInstance3D in site.find_children("*", "GeometryInstance3D", true, false):
			var mats: Array = [g.material_override, g.material_overlay]
			var mesh: Mesh = g.mesh if g is MeshInstance3D else g.multimesh.mesh if g is MultiMeshInstance3D else g.mesh if g is CPUParticles3D else null
			if mesh:
				for k in mesh.get_surface_count():
					mats.append(mesh.surface_get_material(k))
			for m: Material in mats:
				if m is ShaderMaterial:
					seen[m.shader.resource_path] = why + g.name
				elif m is BaseMaterial3D:
					var key := []
					for p in m.get_property_list():
						if p.type in [TYPE_INT, TYPE_BOOL] and p.usage & PROPERTY_USAGE_STORAGE and m.get(p.name) != plain.get(p.name) and p.name != "render_priority":
							key.append(p.name + "=" + str(m.get(p.name)))
						if p.name in ["albedo_texture", "emission_texture", "normal_texture"] and m.get(p.name):
							key.append(p.name)
					seen[str(key)] = why + g.name
	var worst := 0.0
	for kind: String in ["excavator", "dozer", "truck", "roller", "crane", "mixer", "drill", "jaws", "tank", "magnet", "firetruck", "robot", "vacuum", "snowball", "monster"]:
		site.change_machine(kind)
		var m: Object = site.game.machine
		m.at = site.game.lots[2].at + Vector2(0, 9)
		m.yaw = PI
		m.press()
		var from := Time.get_ticks_usec()
		for i in 24:
			site.hud.pad.held = true
			await process_frame
		worst = maxf(worst, (Time.get_ticks_usec() - from) / 24000.0)
		look.call(kind + " ")
		if DisplayServer.get_name() != "headless":
			print(kind, " triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
			if kind == "crane":
				break
	if DisplayServer.get_name() == "headless":
		for i in 3:  # everything falls at once
			for k in 6:
				site.game.blocks.blast(Vector3(site.game.lots[i].at.x, 1.5, site.game.lots[i].at.y), 3.5, 4, 9.0)
		var most := 0
		var sum := 0
		for i in 60:
			var from := Time.get_ticks_usec()
			site.game.step(1.0 / 60)
			site._process(0.0)
			var took := Time.get_ticks_usec() - from
			sum += took
			most = maxi(most, took)
		print("a frame with everything falling: %.1f ms, the worst %.1f ms; with machines at most %.1f ms (also waiting)" % [sum / 60000.0, most / 1000.0, worst])
	for k: String in seen:
		print(k, "   <- ", seen[k])
	quit()
