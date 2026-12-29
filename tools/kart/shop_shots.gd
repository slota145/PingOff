extends SceneTree
## Pictures of the workshop and of dressed karts: tools/kart/shop_shots.gd -- <folder> page:<kind> try:<kind>:<id> wear:<car>:<kind=id,...> run:<car>:<kind=id,...> choose


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	var save := root.get_node("Save")
	save.path = "user://shop_shots.json"
	save.penguins.assign(["kaniek", "chick"])
	save.coins = 95
	for what in args.slice(1):
		var part := what.split(":")
		save.kart = save._known_kart(null)
		save.kart.cars.assign(root.get_node("Save").kart.cars)
		if part[0] in ["wear", "run"]:
			save.kart.car = part[1]
			save.kart.cars.append(part[1])
			save.kart.looks[part[1]] = {}
			for one in part[2].split(","):
				save.kart.trims.append(one.replace("=", "_"))
				save.kart.looks[part[1]][one.get_slice("=", 0)] = one.get_slice("=", 1)
		change_scene_to_file("res://scenes/kart_shop.tscn" if not part[0] in ["run", "choose"] else "res://scenes/kart.tscn")
		await _wait(8)
		var game: Node = current_scene
		var name_ := what.replace(":", "_").replace(",", "_").replace("=", "-").left(60)
		match part[0]:
			"page":
				game.hud.show_kind(part[1])
			"try":
				game.hud.show_kind(part[1])
				game.try_on(part[1], part[2])
				await _wait(24)
			"wear":
				for turn: float in [0.8, 2.6]:
					game._turn = turn
					game._run = 9.0
					await _wait(14)
					game._turn = turn
					await _wait(1)
					await _save(folder, "%s_%d" % [name_, turn * 10])
				continue
			"run":
				game.robot = true
				game.start()
				var left := 900
				while game.state != "run" or game.race.time < 5.0:
					await process_frame
					left -= 1
					if left < 0:
						break
		await _wait(6)
		await _save(folder, name_)
	quit()


func _wait(frames: int) -> void:
	for i in frames:
		await process_frame


func _save(folder: String, name_: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, name_])
