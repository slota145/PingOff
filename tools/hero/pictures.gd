extends SceneTree
## Pictures of the heroes for buttons and cards (run under Vulkan): assets/ui/hero_face_<id>.png and hero_full_<id>.png, for f_<who> hero_<who>.png (a round badge). tools/hero/pictures.gd [-- <hero> ...]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	var heroes := OS.get_cmdline_user_args()
	if heroes.is_empty():
		heroes = PackedStringArray(((load("res://scripts/world/hero/hero_suit.gd") as GDScript).get_script_constant_map()["SUITS"] as Dictionary).keys())
	var room := SubViewport.new()
	room.size = Vector2i(900, 900)
	room.transparent_bg = true
	room.msaa_3d = Viewport.MSAA_4X
	room.own_world_3d = true
	room.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(room)
	var air := Environment.new()
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#cfe0fa")
	air.ambient_light_energy = 1.0
	var world := WorldEnvironment.new()
	world.environment = air
	room.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.7, 0.55, 0)
	sun.light_energy = 1.35
	room.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 24.0
	room.add_child(camera)
	for hero in heroes:
		if hero.begins_with("f"):
			await _badge(room, camera, hero)
			continue
		var who: Node3D = (load("res://scripts/world/slide.gd") as GDScript).call("_penguin", "kaniek")
		room.add_child(who)
		who.rotation.y = -0.3
		(load("res://scripts/world/hero/hero_suit.gd") as GDScript).call("wear", who, hero)
		who.set("wings", 0.7)
		for shot: Array in [["face", 1.26, 2.75, 160], ["full", 0.93 if hero != "bolt" else 1.04, 5.2 if hero != "bolt" else 5.75, 512]]:
			camera.position = Vector3(0, float(shot[1]) + 0.05, shot[2])
			camera.look_at(Vector3(0, shot[1], 0))
			for k in 6:
				await process_frame
			await RenderingServer.frame_post_draw
			var picture := room.get_texture().get_image()
			picture.resize(shot[3], shot[3], Image.INTERPOLATE_LANCZOS)
			if shot[0] == "face":  # a round one
				var half := float(shot[3]) / 2.0
				for y in int(shot[3]):
					for x in int(shot[3]):
						var c := picture.get_pixel(x, y)
						c.a *= clampf(half - Vector2(x + 0.5 - half, y + 0.5 - half).length(), 0.0, 1.0)
						picture.set_pixel(x, y, c)
			picture.save_png("res://assets/ui/hero_%s_%s.png" % [shot[0], hero])
		who.queue_free()
		await process_frame
	quit()


func _badge(room: SubViewport, camera: Camera3D, id: String) -> void:
	var kit := load("res://scripts/world/hero/city_kit.gd") as GDScript
	var who: Node3D = kit.call("make", id)
	room.add_child(who)
	who.rotation.y = -0.35
	var tall: float = {"f_granny": 1.35, "f_balloon": 0.72, "foe_mors": 2.05, "foe_baron": 2.65, "foe_queen": 2.45}.get(id, 0.9)
	camera.position = Vector3(0, tall + 0.1, {"f_granny": 3.3, "f_balloon": 5.0, "foe_mors": 4.7, "foe_baron": 5.0, "foe_queen": 4.8}.get(id, 3.0))
	camera.look_at(Vector3(0, tall, 0))
	for k in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture := room.get_texture().get_image()
	picture.resize(208, 208, Image.INTERPOLATE_LANCZOS)
	for y in 208:
		for x in 208:
			var c := picture.get_pixel(x, y)
			var r := Vector2(x - 103.5, y - 103.5).length()
			var back := Color("#8fd6f2").lerp(Color("#4a9bd8"), y / 208.0)
			var out := back.lerp(Color(c, 1.0), c.a) if r < 90.0 else Color("#fff6dc").lerp(back.lerp(Color(c, 1.0), c.a), clampf(91.0 - r, 0.0, 1.0))
			picture.set_pixel(x, y, Color(out, clampf(103.0 - r, 0.0, 1.0)))
	picture.save_png("res://assets/ui/hero_%s.png" % {"foe_baron": "foe_frost", "foe_queen": "foe_gull"}.get(id, id.trim_prefix("f_")))
	who.queue_free()
	await process_frame
