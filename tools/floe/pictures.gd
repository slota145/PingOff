extends SceneTree
## Pictures of the gliders for the shop (assets/ui/<glider>.png), of the festive launchers of the trail (assets/ui/gun_<look>.png) and of the sledge
## (assets/ui/floe_sledge.png). Run after changing the models:
## xvfb-run godot --path . --audio-driver Dummy -s res://tools/floe/pictures.gd [-- <folder or -> [name ...]]   (a folder: big pictures from the
## front and the back; "-": the pictures of the game, only of these names)

const GUNS: Array[String] = ["gun_candy", "gun_croc", "gun_melon", "gun_pirate", "gun_rainbow", "gun_volcano", "gun_night", "gun_gold",
	"gun_frost", "gun_orange", "gun_glacier", "gun_ghost", "gun_mint", "gun_ruby", "gun_aurora"]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var only := Array(args).slice(1)
	var big := args.size() > 0 and args[0] != "-"
	var view := SubViewport.new()
	view.size = Vector2i(720, 720)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.7
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.35, 0)
	sun.light_energy = 0.8
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 24
	view.add_child(camera)
	for id: String in load("res://scripts/core/catalog.gd").GLIDERS.keys() + GUNS + ["sledge"]:
		if not only.is_empty() and id not in only:
			continue
		var node := MeshInstance3D.new()
		node.mesh = load("res://scripts/world/floe/floe_scenery.gd").mesh(id)
		view.add_child(node)
		var treasure: bool = load("res://scripts/world/floe/floe_glider.gd").KINDS.get(id, {}).has("fit")
		if treasure:  # made of several parts
			var whole: Node3D = load("res://scripts/world/floe/floe_glider.gd").make(id)
			whole.position.y = 0.9
			node.add_child(whole)
			whole.position.y = 0.0
			if id == "glider_swing":
				(whole._turning[0][0] as Node3D).rotation.y = 0.75  # the fish of the penguin is seen
		var other := id == "sledge"
		if id == "sledge":
			var prop := MeshInstance3D.new()
			prop.mesh = load("res://scripts/world/floe/floe_scenery.gd").mesh("sledge_prop")
			prop.position = Vector3(0, 1.25, -1.72)
			node.add_child(prop)
		var middle := node.mesh.get_aabb().get_center()
		if treasure:
			node.mesh = null
			middle.y -= {"glider_swing": 0.25, "glider_saucer": -0.05, "glider_candysaucer": -0.05}.get(id, 0.0)
		for back in 2 if big else 1:
			camera.position = middle + Vector3(2.6, 2.3, 6.2 if (back == 0) != (id == "glider_pizza") else -6.2)  # the pizza lies towards the one who flies
			if other:
				camera.position = middle + Vector3(-7.5, 4.0, 7.5)
			elif treasure:
				camera.position = middle + Vector3(3.6, 1.6 if not id in ["glider_saucer", "glider_candysaucer"] else 3.4, 10.4 if back == 0 else -10.4)
			elif id in GUNS:
				camera.position = middle + (Vector3(-3.3, 0.75, 2.0) if back == 0 else Vector3(1.2, 1.5, -3.4))
			camera.look_at(middle)
			for i in 4:
				await process_frame
			await RenderingServer.frame_post_draw
			var picture := view.get_texture().get_image()
			picture = picture.get_region(picture.get_used_rect().grow(6).intersection(Rect2i(Vector2i.ZERO, picture.get_size())))
			if big:
				picture.save_png("%s/%s_%d.png" % [args[0], id, back])
				continue
			var most := maxi(picture.get_width(), picture.get_height())
			if id in GUNS:
				picture.resize(244 * picture.get_width() / most, 244 * picture.get_height() / most, Image.INTERPOLATE_LANCZOS)
				var card := Image.create(256, 256, false, picture.get_format())
				card.blit_rect(picture, Rect2i(Vector2i.ZERO, picture.get_size()), (Vector2i(256, 256) - picture.get_size()) / 2)
				card.save_png("res://assets/ui/%s.png" % id)
				continue
			picture.resize(224 * picture.get_width() / most, 224 * picture.get_height() / most, Image.INTERPOLATE_LANCZOS)
			picture.save_png("res://assets/ui/%s.png" % (("floe_" if other else "") + id))
		node.queue_free()
	quit()
