extends SceneTree
## Pictures of the career: tools/kart/career_shots.gd -- <folder> choose map stop:<stop> tools garage meet:<stop> run:<stop> won:<stop> lost:<stop> back:<stop>
## (a stop from 17 on: the second map)
## season=<number> before them: that season (its golden cups are already won). prize: the prizes on the map, look:<stop>: the track of the stop from four places, pops:<stop>: a balloon battle of the career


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
	var season := 1
	for what in args.slice(1):
		if what.begins_with("season="):
			season = int(what.trim_prefix("season="))
			continue
		var stop := int(what.get_slice(":", 1)) if ":" in what else 6
		var kind := what.get_slice(":", 0)
		save.kart = save._known_kart(null)
		save.kart.career.screws = 14
		save.kart.career.parts = {"engine": 2, "start": 1, "tyres": 5, "turbo": 0}
		save.kart.career.season = season
		save.kart.career.season2 = season
		save.kart.career.map = KartCareer.map_of(stop)
		save.kart.career.gold = season - 1
		save.kart.career.told = season - 1
		save.kart = save._known_kart(save.kart)
		load("res://scripts/world/kart/kart_look.gd").number = maxi(1, season - 1)
		if season > 1:
			save.kart.cars.assign(KartCareer.CARS.values())
			save.kart.career.cups.assign(KartCareer.LANDS)
		if kind == "full":
			save.kart.career.parts = {"engine": 5, "start": 5, "tyres": 5, "turbo": 5}
		for i in range(KartCareer.FIRST[KartCareer.map_of(stop)], stop):
			save.kart.career.stars[i] = 1 + i * 7 % 3
			if KartCareer.is_champion(i) and season == 1:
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
			"map", "stop", "tools", "full", "prize":
				game.hud.open_map("kaniek", {})
				await _wait(3)
				if kind == "stop":
					game.hud._window.open_stop(stop)
				elif kind == "tools":
					game.hud._window.open_tools()
				elif kind == "full":
					game.hud._window.open_tools()
				elif kind == "prize":
					game.hud._window._prizes.assign(KartCareer.won(maxi(1, season - 1)).slice(-2))
					for i in 2:
						game.hud._window._show_prize()
						await _wait(30)
						await _save(folder, "prize_%d_%d" % [season, i])
						if i == 0:
							game.hud._window.go_back()
							await _wait(20)
					continue
				await _wait(12)
			"garage":
				game.hud.open_garage()
				await _wait(8)
			"back":
				for i in 7:
					await _wait(12)
					await _save(folder, "%s_%d_%d" % [kind, stop, i])
				continue
			"pops":
				game.start_stop(stop)
				await _wait(8)
				game = current_scene
				game.robot = true
				while game.state != "run":
					await process_frame
				await _wait(40)
				await _save(folder, "pops_%d_run" % stop)
				game.game.left = 0.2
				while game.state != "card":
					await process_frame
				await _wait(60)
				await _save(folder, "pops_%d_card" % stop)
				continue
			"look":
				game.start_stop(stop)
				while game.state != "run":
					await process_frame
				game.robot = true
				var spots: Array[float] = [6.0]
				for down: float in game.track.downs:
					spots.append(down - 27.0)
					spots.append(down - 6.0)
				if game.track.downs.is_empty():
					spots.append_array([120.0, 300.0])
				for i in spots.size():
					game.me.s = spots[i]
					game.me.u = 0.0
					game.me.cut = 0
					game.me.speed = 20.0
					game._view = load("res://scripts/world/kart/kart_actor.gd").direction(game.track, spots[i], 0.0)
					await _wait(7)
					await _save(folder, "look_%d_%d_%d" % [season, stop, i])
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
