extends SceneTree
## Pictures of the career: tools/kart/career_shots.gd -- <folder> choose map stop:<stop> tools garage meet:<stop> run:<stop> won:<stop> lost:<stop> back:<stop>


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	var save := root.get_node("Save")
	save.path = "user://career_shots.json"
	save.penguins.assign(["kaniek", "chick"])
	save.coins = 95
	for what in args.slice(1):
		var stop := int(what.get_slice(":", 1)) if ":" in what else 6
		var kind := what.get_slice(":", 0)
		save.kart = save._known_kart(null)
		save.kart.career.screws = 14
		save.kart.career.parts = {"engine": 2, "start": 1, "tyres": 5, "turbo": 0}
		for i in stop:
			save.kart.career.stars[i] = 1 + i * 7 % 3
			if i % 4 == 3:
				save.kart.career.cups.append(KartCareer.land_of(i))
				save.kart.cars.append(KartCareer.CARS[KartCareer.land_of(i)])
		var script: GDScript = load("res://scripts/world/kart.gd")
		script.set("stop", -1)
		script.set("first", "")
		if kind == "back":
			script.set("news", save.career_over(stop, 1, [2, 3, 4, 5] as Array[int], 0, 3).merged({"stop": stop}))
			script.set("first", "map")
		change_scene_to_file("res://scenes/kart.tscn")
		await _wait(6)
		var game: Node = current_scene
		match kind:
			"map", "stop", "tools":
				game.hud.open_map("kaniek", {})
				await _wait(3)
				if kind == "stop":
					game.hud._window.open_stop(stop)
				elif kind == "tools":
					game.hud._window.open_tools()
				await _wait(12)
			"garage":
				game.hud.open_garage()
				await _wait(8)
			"back":
				for i in 7:
					await _wait(12)
					await _save(folder, "%s_%d_%d" % [kind, stop, i])
				continue
			"meet":
				game.start_stop(stop)
				for i in 3:
					await _wait(24)
					await _save(folder, "%s_%d_%d" % [kind, stop, i])
				continue
			"run":
				game.start_stop(stop)
				game.robot = true
				while game.state != "run":
					await process_frame
				game.race.screws[0].s = 40.0
				game.race.screws[0].u = game.me.u + 1.0
				game._screws[0].position = game.track.at(40.0, game.me.u + 1.0) + Vector3.UP
				for i in 3:
					await _wait(22)
					await _save(folder, "%s_%d_%d" % [kind, stop, i])
				continue
			"won", "lost":
				game.start_stop(stop)
				game.robot = true
				while game.state != "run":
					await process_frame
				game.me.s = game.race.finish() - 12.0 + (0.0 if kind == "won" else -1.0)
				game.me.speed = 22.0
				if kind == "lost":
					for one: KartRacer in game.race.racers.slice(3):
						one.s = game.race.finish() - 3.0
						one.speed = 24.0
				while game.state != "card":
					await process_frame
				for i in 3:
					await _wait(26)
					await _save(folder, "%s_%d_%d" % [kind, stop, i])
				continue
		await _wait(8)
		await _save(folder, "%s_%d" % [kind, stop])
	quit()


## Only the last frames are drawn: that is many times quicker (it needs --fixed-fps).
func _wait(frames: int) -> void:
	for i in frames:
		RenderingServer.render_loop_enabled = i >= frames - 4
		await process_frame
	RenderingServer.render_loop_enabled = false


func _save(folder: String, name_: String) -> void:
	RenderingServer.render_loop_enabled = true
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, name_])
	RenderingServer.render_loop_enabled = false
