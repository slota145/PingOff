extends SceneTree
## Pictures of the fight with the snowman king, played by the computer: tools/floe/boss_shots.gd -- <folder> [what ...] with --fixed-fps 30.
## what: tour (the arena and the king himself), acts (every prank once), ends (armour bursts, tiny, hug, card), sleep, choose.

const WHEN: Dictionary[String, Array] = {"ball": [0.5], "wave": [0.7, 1.95, 2.4], "carrot": [1.1, 1.75], "imps": [1.35], "dizzy": [1.2]}

var out_ := ""
var floe: Node


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	out_ = args[0]
	DirAccess.make_dir_recursive_absolute(out_)
	var save := root.get_node("Save")
	save.path = "user://screenshot_boss.json"
	for one: String in ["kaniek", "chick", "ninja", "viking"]:
		if not one in save.penguins:
			save.penguins.append(one)
	save.floe.mode = "boss"
	save.floe.hard = 1
	seed(5)
	change_scene_to_file("res://scenes/floe.tscn")
	await process_frame
	await process_frame
	floe = current_scene
	if "choose" in args:
		await _shot("0_choose", 12)
	root.disable_3d = true
	floe.start(3)
	floe.robot = true
	if "tour" in args:
		await _tour()
	if "acts" in args:
		await _shot("1_wake", 45)
		var seen := {}
		for i in 5000:
			await process_frame
			var game: Variant = floe.boss
			var kind: String = game.act
			if game.over or game.phase > 0:
				break
			for k in WHEN.get(kind, []).size():
				var name := "2_%s_%d" % [kind, k]
				if not seen.has(name) and game.acting >= WHEN[kind][k]:
					seen[name] = true
					_look()
					await _shot(name, 1)
			for one: Dictionary in game.dangers:
				if one.kind == "ball" and one.t > one.long - 0.45 and not seen.has("2_ball_9"):
					seen["2_ball_9"] = true
					var to: Vector2 = one.at - floe.me.ground_at()
					floe.look = atan2(to.x, to.y) if to.length() > 2.0 else floe.look
					floe._camera(1.0)
					await _shot("2_ball_9", 1)
			if seen.size() == 9:
				break
	if "ends" in args:
		while floe.boss.act == "wake":
			await process_frame
		var game: Variant = floe.boss
		game._hit_king(game.me, 9999.0, game.king.at, true, true)
		_look()
		await _shot("3_armour", 6)
		await _shot("3_stage2", 40)
		while game.act == "change":
			await process_frame
		_look()
		await _shot("3_stage2b", 30)
		game._hit_king(game.me, 99999.0, game.king.at, true, true)
		_look()
		await _shot("4_tiny", 24)
		while game.act != "hug":
			await process_frame
		await _shot("4_hug", 40)
		await _shot("5_card", 130)
	if "sleep" in args:
		floe.boss.time = 199.0
		await _shot("6_sleep", 90)
	quit()


## Turns the view to the king.
func _look() -> void:
	var to: Vector3 = floe.boss.king.at - floe.me.at
	floe.look = atan2(to.x, to.z)
	floe.lift = 0.02
	floe._camera(1.0)


func _tour() -> void:
	floe.set_process(false)
	floe.hud.hide()
	var camera: Camera3D = floe.camera
	floe._king.pose(0.03)
	var from: Array[Vector3] = [Vector3(0, 62, 68), Vector3(0, 6, 17), Vector3(9, 5, 11), Vector3(-26, 5, 9), Vector3(12, 4.0, 22)]
	var to: Array[Vector3] = [Vector3(0, 0, 1), Vector3(0, 4.4, 0), Vector3(0, 4.2, 0), Vector3(-8, 3, 0), Vector3(0, 3.5, 0)]
	for i in from.size():
		camera.fov = 38 if i == 0 else 55
		camera.global_position = from[i]
		camera.look_at(to[i])
		await _shot("tour_%d" % i, 4)
	floe.set_process(true)
	floe.hud.show()


func _shot(name: String, frames: int) -> void:
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_ + "/" + name + ".png")
	print(name, " ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " triangles, ",
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " draws")
	root.disable_3d = true
