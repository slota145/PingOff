extends SceneTree
## Pictures of the shop with gliders and of flying: tools/floe/glider_shots.gd -- <folder> <last|team|solo> <castle|port|candy|-> <glider> ...
## Needs --fixed-fps 30.

var out_ := ""


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	out_ = args[0]
	DirAccess.make_dir_recursive_absolute(out_)
	var save := root.get_node("Save")
	save.path = "user://screenshot_gliders.json"
	save.coins = 170
	save.floe.mode = args[1]
	save.floe.gliders.assign(args.slice(3))
	save.floe.glider = args[3]
	seed(5)
	change_scene_to_file("res://scenes/floe.tscn")
	await process_frame
	await process_frame
	var floe: Node = current_scene
	await _shot("0_choose", 12)
	floe.hud.open_closet()
	await _shot("1_shop", 12)
	floe.hud.close_window()
	for id: String in args.slice(3):
		save.floe.glider = id
		floe._on_look("glider", id)
		for k in 2:
			await _shot("2_show_%s_%d" % [id, k], 26)
	floe.map = "" if args[2] == "-" else args[2]
	floe.start(3)
	if args[2] == "-":
		root.disable_3d = true
		floe.robot = true
		var left := 3000
		while not floe.me.glides and left > 0:
			left -= 1
			await process_frame
		root.disable_3d = false
	for k in 3:
		await _shot("3_fly_%d" % k, 14)
	quit()


func _shot(name_: String, frames: int) -> void:
	for i in frames:  # only the last frames are drawn in 3D: much faster
		root.disable_3d = i < frames - 4
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [out_, name_])
