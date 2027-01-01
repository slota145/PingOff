extends SceneTree
## What the city costs: triangles drawn with each group of things hidden. tools/hero/weigh.gd (Vulkan)


func _initialize() -> void:
	_go.call_deferred()


func _count() -> int:
	for k in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	return int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))


func _go() -> void:
	root.get_node("Save").set("path", "user://hero_weigh.json")
	var scene: Node = (load("res://scenes/hero.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	for k in 8:
		await process_frame
	scene.call("start")
	for k in 30:
		await process_frame
	var all := await _count()
	print("all ", all)
	var town: Node = scene.get("town")
	var view: Node = scene.get("view")
	town.sun.shadow_enabled = false
	print("shadows ", all - await _count())
	town.sun.shadow_enabled = true
	var groups := {"actor": [view.actor], "cars": view.get("_cars")}
	for node: Node in town.get_children() + view.get_children():
		if node is GeometryInstance3D:
			var kind := "blocks" if node is MeshInstance3D and node.get_parent() == town and (node as GeometryInstance3D).visibility_range_end == 0.0 else "small" if node is MeshInstance3D and node.get_parent() == town else str(node.name)
			if not groups.has(kind):
				groups[kind] = []
			groups[kind].append(node)
	for kind: String in groups:
		var was := []
		for node: Node3D in groups[kind]:
			was.append(node.transparency if node is GeometryInstance3D else 0.0)
			node.process_mode = Node.PROCESS_MODE_DISABLED
			if node is GeometryInstance3D:
				(node as GeometryInstance3D).layers = 0
			else:
				for part: VisualInstance3D in node.find_children("*", "VisualInstance3D", true, false):
					part.layers = 0
		var less := all - await _count()
		if absi(less) > 1500:
			print(kind, " ", less, "  (", groups[kind].size(), ")")
		for node: Node3D in groups[kind]:
			if node is GeometryInstance3D:
				(node as GeometryInstance3D).layers = 1
			else:
				for part: VisualInstance3D in node.find_children("*", "VisualInstance3D", true, false):
					part.layers = 1
	quit()
