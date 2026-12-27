extends SceneTree
## Pictures of a football stadium as the match shows it: tools/football/stadium_sheet.gd -- <id> <folder> [part ...]
## Writes <folder>/<id>_{left,middle,right,goal_left,goal_right,above,party}.png and prints triangles and draw calls. Parts: only pictures with these names; "noshadows" = as on a weak phone.
## xvfb-run -a -s "-screen 0 1200x540x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/football/stadium_sheet.gd -- snow /tmp/pictures


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var id := args[0]
	var folder := args[1]
	var only := Array(args.slice(2))
	DirAccess.make_dir_recursive_absolute(folder)
	root.size = Vector2i(1200, 540)
	root.msaa_3d = Viewport.MSAA_4X
	var stadium: Node3D = (load("res://scripts/world/football/football_stadium.gd") as GDScript).new()
	stadium.set("shadows", not only.has("noshadows"))
	only.erase("noshadows")
	root.add_child(stadium)
	stadium.call("build", id)
	var camera := Camera3D.new()
	camera.fov = 40
	root.add_child(camera)
	await _counted("the stadium alone", camera)
	var ball := MeshInstance3D.new()
	var round_ := SphereMesh.new()
	round_.radius = 0.33
	round_.height = 0.66
	ball.mesh = round_
	root.add_child(ball)
	var places: Dictionary[String, Vector4] = {"kaniek": Vector4(-3.5, 0, 1.5, 0.9), "rockhopper": Vector4(1.8, 0, -2.6, 0.3), "blue": Vector4(-6.6, 0, -2.4, 1.2),
			"king": Vector4(4.6, 0, 2.4, -1.0), "emperor": Vector4(8.6, 0, 0.4, -1.4), "gold": Vector4(-8.6, 0, 0.2, 1.4)}
	for species: String in places:
		var one: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
		one.set("species", species)
		one.set("playful", false)
		var at := places[species]
		one.position = Vector3(at.x, 0, at.z)
		one.rotation.y = at.w
		one.scale = Vector3.ONE * 1.5 / _tall(species)
		root.add_child(one)
	for shot: Array in [["left", -10.0], ["middle", 0.0], ["right", 10.0]]:
		if only.is_empty() or only.has(shot[0]):
			ball.position = Vector3(clampf(shot[1], -9.4, 9.4), 0.33, 0.8)
			camera.fov = 40
			camera.position = Vector3(shot[1] * 0.6, 11.5, 13.5)
			camera.look_at(Vector3(shot[1] * 0.6, 0, -0.5))
			await _picture("%s/%s_%s.png" % [folder, id, shot[0]])
	for side: int in [-1, 1]:
		var name := "goal_left" if side < 0 else "goal_right"
		if only.is_empty() or only.has(name):
			ball.position = Vector3(10.9 * side, 1.0, 0.7)
			camera.fov = 50
			camera.position = Vector3(2.0 * side, 2.5, 3.2)
			camera.look_at(Vector3(10.0 * side, 1.0, -0.6))
			await process_frame
			await process_frame
			stadium.call("bulge", side < 0, ball.position + Vector3(0.4 * side, 0, 0), 1.0)
			stadium.set("joy", 1.0)
			await _picture("%s/%s_%s.png" % [folder, id, name], 3)
	if only.is_empty() or only.has("above"):
		camera.fov = 40
		camera.position = Vector3(0, 40, 14)
		camera.look_at(Vector3(0, 0, -1))
		await _picture("%s/%s_above.png" % [folder, id])
	if only.is_empty() or only.has("party"):
		ball.position = Vector3(3, 0.33, 0)
		camera.fov = 40
		camera.position = Vector3(6, 11.5, 13.5)
		camera.look_at(Vector3(6, 0, -0.5))
		stadium.call("confetti", false)
		stadium.call("wave")
		for i in 24:
			stadium.set("joy", 1.0)
			await process_frame
		await _picture("%s/%s_party.png" % [folder, id])
	quit()


func _tall(species: String) -> float:
	var shapes: Dictionary = (load("res://scripts/world/penguin.gd") as GDScript).get("SHAPES")
	var shape: Dictionary = shapes.get(species, {})
	return maxf(0.6, float(shape.get("top", 1.2)))


func _counted(what: String, camera: Camera3D) -> void:
	camera.position = Vector3(0, 11.5, 13.5)
	camera.look_at(Vector3(0, 0, -0.5))
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var rid := root.get_viewport_rid()
	print("%s: %d triangles and %d draw calls in the picture, %d and %d for the shadows" % [what, _info(rid, 0, 1), _info(rid, 0, 2), _info(rid, 1, 1), _info(rid, 1, 2)])
	var total := 0
	for part: Node in root.find_children("*", "GeometryInstance3D", true, false):
		var mesh: Mesh
		var times := 1
		if part is MeshInstance3D:
			mesh = (part as MeshInstance3D).mesh
		elif part is MultiMeshInstance3D:
			mesh = (part as MultiMeshInstance3D).multimesh.mesh
			times = (part as MultiMeshInstance3D).multimesh.instance_count
		if mesh:
			var count := 0
			for s in mesh.get_surface_count():
				var arrays := mesh.surface_get_arrays(s)
				var index: Variant = arrays[Mesh.ARRAY_INDEX]
				count += ((index as PackedInt32Array).size() if index else (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()) / 3
			print("  %s: %d x %d, %d surfaces" % [part.name, times, count, mesh.get_surface_count()])
			total += count * times
	print("  together %d triangles" % total)


func _info(rid: RID, kind: int, what: int) -> int:
	return RenderingServer.viewport_get_render_info(rid, kind, what)


func _picture(file: String, wait := 5) -> void:
	for i in wait:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(file)
	print("saved %s" % file)
