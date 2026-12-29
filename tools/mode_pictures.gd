extends SceneTree
## Pictures of the ways to play the snowball battle for its window: assets/ui/battle_play_<mode>.jpg, and the surprise card.
## godot --path . --fixed-fps 30 -s res://tools/mode_pictures.gd   (under Vulkan)

const WHO := {"fish": [["kaniek", "blue"], ["olek", "blue"], ["ola", "blue"]], "solo": [["kaniek", "blue"]], "duo": [["kaniek", "blue"], ["olek", "blue"]], "trio": [["kaniek", "blue"], ["olek", "blue"], ["ola", "blue"]]}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	root.size = Vector2i(504, 700)
	for mode: String in WHO:
		var scene: Node = (load("res://scenes/battle.tscn") as PackedScene).instantiate()
		scene.set_script(null)
		scene.get_node("Hud").free()
		root.add_child(scene)
		var stage: Node3D = load("res://scripts/world/battle/battle_stage.gd").new()
		scene.add_child(stage)
		stage.build(1 if mode == "fish" else 11)
		for one: Node3D in stage._rolling:
			one.hide()
		stage.set_process(false)
		var model: GDScript = load("res://scripts/world/battle/battle_model.gd")
		var middle := {"fish": Vector3(0, 0, 3.4), "solo": Vector3(-3.1, 0, 1.4), "duo": Vector3(-15.5, 0, 3.4), "trio": Vector3(9.0, 0, 2.6)}[mode] as Vector3
		var team: Array = WHO[mode]
		for i in team.size() + 3:
			var mine := i < team.size()
			var who: Node3D = load("res://scripts/world/penguin.gd").new()
			who.species = team[i][0] if mine else ["viking", "catfish", "dino"][i - team.size()]
			who.playful = false
			var shape: Dictionary = who.SHAPES[who.species]
			who.scale = Vector3.ONE * 1.42 / (float(shape.head_z) + float(shape.head))
			who.position = middle + (Vector3([0.0, -1.0, 1.0][i] if team.size() == 3 else [-0.62, 0.62][i] if team.size() == 2 else 0.0, 0, 0.9 - 0.35 * float(i > 0)) if mine else Vector3([-1.3, 1.35, 0.05][i - team.size()], 0, -1.3 - 0.4 * float(i - team.size() == 2)))
			who.rotation.y = [0.0, 0.25, -0.25][i] if mine else [0.3, -0.3, 0.0][i - team.size()]
			scene.add_child(who)
			model.dress(who, "blue" if mine else "orange" if mode == "fish" else "red", not mine)
			who.trick("dance" if mine else "flap")
		var camera := scene.get_node("Camera") as Camera3D
		camera.fov = 34.0
		camera.position = middle + Vector3(0, 4.6, 6.6)
		camera.look_at(middle + Vector3(0, 0.80, -0.15))
		if mode == "fish":
			for one: Node3D in stage._bushes:
				one.visible = one.position.z < middle.z
		for i in 14:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		if mode == "fish":
			_stamp(picture, "res://assets/ui/battle_fish.png")
		else:
			_stamp(picture, "res://assets/ui/battle_crown.png")
		picture.save_jpg("res://assets/ui/battle_play_%s.jpg" % mode, 0.9)
		scene.queue_free()
		await process_frame
	quit()


## What it is about, big at the top.
func _stamp(picture: Image, file: String) -> void:
	var stamp := (load(file) as Texture2D).get_image()
	stamp.decompress()
	stamp.convert(Image.FORMAT_RGBA8)
	picture.convert(Image.FORMAT_RGBA8)
	var wide := 190
	stamp.resize(wide, wide * stamp.get_height() / stamp.get_width(), Image.INTERPOLATE_LANCZOS)
	picture.blend_rect(stamp, Rect2i(Vector2i.ZERO, stamp.get_size()), Vector2i((picture.get_width() - wide) / 2, 26))
	picture.convert(Image.FORMAT_RGB8)
