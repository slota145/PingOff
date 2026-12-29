extends SceneTree
## Pictures of the ways to play the snowball battle for its window: assets/ui/battle_play_<mode>.jpg, and the surprise card.
## godot --path . --fixed-fps 30 -s res://tools/mode_pictures.gd   (under Vulkan; only some: -- last pair)

const WHO := {"fish": [["kaniek", "blue"], ["olek", "blue"], ["ola", "blue"]], "solo": [["kaniek", "blue"]], "duo": [["kaniek", "blue"], ["olek", "blue"]], "trio": [["kaniek", "blue"], ["olek", "blue"], ["ola", "blue"]], "last": [["kaniek", "blue"]], "pair": [["kaniek", "blue"], ["olek", "blue"]], "safe": [["kaniek", "blue"], ["olek", "blue"], ["ola", "blue"]], "yeti": [["kaniek", "blue"], ["olek", "blue"], ["ola", "blue"]]}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	root.size = Vector2i(540, 400)
	var some := OS.get_cmdline_user_args()
	for mode: String in WHO:
		if not some.is_empty() and mode not in some:
			continue
		var scene: Node = (load("res://scenes/battle.tscn") as PackedScene).instantiate()
		scene.set_script(null)
		scene.get_node("Hud").free()
		root.add_child(scene)
		var stage: Node3D = load("res://scripts/world/battle/battle_stage.gd").new()
		scene.add_child(stage)
		stage.build(10 if mode == "yeti" else 1 if mode in ["fish", "safe"] else 11)
		for one: Node3D in stage._rolling:
			one.hide()
		stage.set_process(false)
		var model: GDScript = load("res://scripts/world/battle/battle_model.gd")
		var middle := {"fish": Vector3(0, 0, 3.4), "solo": Vector3(-3.1, 0, 1.4), "duo": Vector3(-15.5, 0, 3.4), "trio": Vector3(9.0, 0, 2.6), "last": Vector3(-3.1, 0, 1.4), "pair": Vector3(9.0, 0, 2.6), "safe": Vector3(0, 0, 3.4), "yeti": Vector3(0.4, 0, 0.6)}[mode] as Vector3
		var team: Array = WHO[mode]
		if mode in ["last", "pair"]:
			_royal(scene, middle)
		if mode == "safe":
			var safe: Node3D = model.make("safe_red")
			safe.position = middle + Vector3(0, 0, -1.5)
			safe.find_child("Door").rotation.y = -0.5
			safe.scale = Vector3.ONE * 1.15
			scene.add_child(safe)
		if mode == "yeti":
			var yeti: Node3D = load("res://scripts/world/battle/battle_yeti.gd").new()
			yeti.position = middle + Vector3(0, 0, -2.4)
			scene.add_child(yeti)
			yeti.pose("lift")
			yeti.look("shout")
			var ball: Node3D = model.make("yeti_ball")
			ball.position = yeti.position + Vector3(0, 4.55, 0.3)
			scene.add_child(ball)
		for i in team.size() + (0 if mode == "yeti" else 3):
			var mine := i < team.size()
			var who: Node3D = load("res://scripts/world/penguin.gd").new()
			who.species = team[i][0] if mine else ["viking", "catfish", "dino"][i - team.size()]
			who.playful = false
			var shape: Dictionary = who.SHAPES[who.species]
			who.scale = Vector3.ONE * 1.42 / (float(shape.head_z) + float(shape.head))
			who.position = middle + (Vector3([0.0, -1.0, 1.0][i] if team.size() == 3 else [-0.62, 0.62][i] if team.size() == 2 else 0.0, 0, 0.9 - 0.35 * float(i > 0)) if mine else Vector3([-1.3, 1.35, 0.05][i - team.size()] * (1.55 if mode == "safe" else 1.0) + (2.95 if mode == "safe" and i - team.size() == 2 else 0.0), 0, -1.3 - 0.4 * float(i - team.size() == 2)))
			if mode == "yeti":
				who.position += Vector3(0, 0, 0.3)
			who.rotation.y = [0.0, 0.25, -0.25][i] if mine else [0.3, -0.3, 0.0][i - team.size()]
			scene.add_child(who)
			model.dress(who, "blue" if mine else "orange" if mode == "fish" else "red", not mine)
			who.trick("dance" if mine else "flap")
		var camera := scene.get_node("Camera") as Camera3D
		camera.fov = 34.0
		camera.position = middle + Vector3(0, 3.6, 6.4)
		camera.look_at(middle + Vector3(0, 0.72, -0.1))
		if mode == "yeti":
			camera.position = middle + Vector3(0, 3.6, 9.8)
			camera.look_at(middle + Vector3(0, 2.0, -0.6))
		if mode in ["fish", "safe"]:
			for one: Node3D in stage._bushes:
				one.visible = one.position.z < middle.z
		for i in 14:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.save_jpg("res://assets/ui/battle_play_%s.jpg" % mode, 0.9)
		scene.queue_free()
		await process_frame
	if some.is_empty() or "icons" in some:
		await _icons()
	quit()


## A crate, stars, and the storm close around.
func _royal(scene: Node, middle: Vector3) -> void:
	var model: GDScript = load("res://scripts/world/battle/battle_model.gd")
	for one: Array in [["royal_crate", Vector3(-1.05, 0, 1.75), 0.35, 0.72], ["star", Vector3(0.95, 0.5, 1.7), 0.3, 1.1], ["star", Vector3(-0.35, 0.42, 1.95), -0.3, 0.9]]:
		var thing: Node3D = model.make(one[0])
		thing.position = middle + (one[1] as Vector3)
		thing.rotation = Vector3(-0.45 if one[0] == "star" else 0.0, one[2], 0)
		thing.scale = Vector3.ONE * float(one[3])
		scene.add_child(thing)
	for high: float in [0.16, 2.3]:
		var sheet := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(60, 60)
		sheet.mesh = plane
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/battle_storm.gdshader")
		look.set_shader_parameter("middle", Vector2(middle.x, middle.z + 0.7))
		look.set_shader_parameter("radius", 1.75)
		look.set_shader_parameter("strong", 0.75 if high < 1.0 else 0.4)
		sheet.material_override = look
		sheet.position = Vector3(middle.x, high, middle.z)
		scene.add_child(sheet)


## Small pictures of both safes for the counter: assets/ui/battle_safe_<colour>.png, and the head of the yeti: battle_yeti.png, asleep: battle_yeti_sleep.png
func _icons() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(400, 400)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.85, 0.90, 1)
	world.environment.ambient_light_energy = 0.8
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.8, 0.5, 0)
	sun.light_energy = 0.9
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 22
	view.add_child(camera)
	camera.position = Vector3(1.1, 2.3, 6.4)
	camera.look_at(Vector3(0, 0.90, 0))
	for color: String in ["blue", "red", "yeti", "sleep"]:
		var safe: Node3D
		if color in ["yeti", "sleep"]:
			safe = load("res://scripts/world/battle/battle_yeti.gd").new()
			safe.pose("stand" if color == "yeti" else "sleep")
			safe.look("angry" if color == "yeti" else "asleep")
			camera.position = Vector3(0.3, 3.1, 8.6)
			camera.look_at(Vector3(0, 2.75, 0) if color == "yeti" else Vector3(0, 1.45, 0))
			camera.fov = 14.0 if color == "yeti" else 24.0
		else:
			safe = load("res://scripts/world/battle/battle_model.gd").make("safe_" + color)
		view.add_child(safe)
		for i in 40 if color in ["yeti", "sleep"] else 5:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := view.get_texture().get_image()
		var spot := picture.get_used_rect()
		var side := maxi(spot.size.x, spot.size.y) + 8
		var square := Image.create(side, side, false, picture.get_format())
		square.blit_rect(picture, spot, (Vector2i(side, side) - spot.size) / 2)
		square.resize(176, 176, Image.INTERPOLATE_LANCZOS)
		if color == "yeti":  # his scarf ends in a soft curve
			for y in range(104, 176):
				for x in 176:
					var far := Vector2((x - 88.0) / 84.0, (y - 104.0) / 68.0).length()
					if far > 0.98:
						square.set_pixel(x, y, Color(square.get_pixel(x, y), square.get_pixel(x, y).a * clampf((1.02 - far) * 25.0, 0.0, 1.0)))
		square.save_png("res://assets/ui/%s.png" % {"yeti": "battle_yeti", "sleep": "battle_yeti_sleep"}.get(color, "battle_safe_" + color))
		safe.free()
