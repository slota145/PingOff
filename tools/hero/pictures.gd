extends SceneTree
## Pictures of the heroes for buttons and cards (run under Vulkan): assets/ui/hero_face_<id>.png and hero_full_<id>.png. tools/hero/pictures.gd [-- <hero> ...]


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
		var who: Node3D = (load("res://scripts/world/slide.gd") as GDScript).call("_penguin", "kaniek")
		room.add_child(who)
		who.rotation.y = -0.3
		(load("res://scripts/world/hero/hero_suit.gd") as GDScript).call("wear", who, hero)
		who.set("wings", 0.7)
		for shot: Array in [["face", 1.26, 2.75, 160], ["full", 0.93, 5.2, 512]]:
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
