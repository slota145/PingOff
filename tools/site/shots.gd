extends SceneTree
## Pictures of the building site: ... -s res://tools/site/shots.gd [--resolution 1600x720] -- <folder> <what> ...
## what = car:<machine>[:frames[:x,z,yaw]] (works, button held), near:<lot>:<machine>[:frames], fall:<lot>:<frames>, dug, pool, build:<house>:x,z:<parts>[:frames], plan:<house>[:x,z], town:<number> (the other mode), flat:<so many houses stay>, modes, garage, list, card,
## toy:<kind>:x,z,yaw, put:<kind>, light:<nr>:<frames>, push:<nr>:x,z:<frames>, bag[:page], house:<id>:x,z, at:x,z, site:<number>, find:<nr>, up:<metres> (seen from above), wait:<frames>, speed. Every word makes one picture (or only sets something).

var site: Node
var _number := 0
var _folder := ""


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var words := OS.get_cmdline_user_args()
	_folder = words[0]
	DirAccess.make_dir_recursive_absolute(_folder)
	var save: Node = root.get_node("Save")
	save.set("path", "user://shots_site.json") if save.get("path") != null else null
	save.penguins.assign(["kaniek", "king", "macaroni", "gentoo"].filter(func(one: String) -> bool: return load("res://scripts/core/catalog.gd").RARITY.has(one)))
	save.coins = 640
	save.site.number = 0
	save.site.seen = true
	save.site.looked = true
	for word in words.slice(1):
		if word.begins_with("site:"):
			save.site.number = int(word.get_slice(":", 1))
		if word.begins_with("town:"):
			save.site.mode = "town"
			save.site.town = int(word.get_slice(":", 1))
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://site.dat"))
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://town.dat"))
	change_scene_to_file("res://scenes/site.tscn")
	await _wait(12)
	site = current_scene
	for word in words.slice(1):
		var bits := word.split(":")
		var m: Object = site.game.machine
		match bits[0]:
			"site", "town":
				continue
			"at":
				var some := bits[1].split(",")
				m.at = Vector2(float(some[0]), float(some[1]))
				if some.size() > 2:
					m.yaw = float(some[2])
				await _wait(50)
			"car":
				save.site.machines.append(bits[1])
				site.change_machine(bits[1])
				if bits.size() > 3:
					var some := bits[3].split(",")
					m.at = Vector2(float(some[0]), float(some[1]))
					m.yaw = float(some[2])
					await _wait(40)
				await _hold(int(bits[2]) if bits.size() > 2 else 12, Vector2.ZERO)
			"near":
				save.site.machines.append(bits[2])
				site.change_machine(bits[2])
				m.at = site.game.lots[int(bits[1])].at + Vector2(0, 9.0)
				m.yaw = PI
				await _wait(50)
				await _hold(int(bits[3]) if bits.size() > 3 else 30, Vector2.ZERO)
			"fall":
				var lot: Object = site.game.lots[int(bits[1])]
				m.at = lot.at + Vector2(5, 11.0)
				m.yaw = PI
				await _wait(50)
				for i in 5:
					site.game.blocks.blast(Vector3(lot.at.x - 2 + i, 1.0, lot.at.y + 1), 2.6, 4, 5.0)
				await _wait(int(bits[2]))
			"dug":
				for i in 9:
					site.game.ground.dig(m.at + Vector2(-5.5 + i % 3, -3.0 + i / 3), 1.6, 0.7)
				site.game.ground.heap(m.at + Vector2(5, -3), 11.0)
				await _wait(30)
			"pool":
				m.at = load("res://scripts/world/site/site_game.gd").POOL + Vector2(7, 5)
				for i in 30:
					site.game.ground.dig(load("res://scripts/world/site/site_game.gd").POOL + Vector2.from_angle(i) * 2.0, 1.5, 0.6)
				await _wait(170)
			"find":
				var one: Object = site.game.finds[int(bits[1])]
				m.at = one.at + Vector2(0, 5)
				await _wait(40)
				for i in 6:
					site.game.ground.dig(one.at, 1.4, 0.5)
				await _wait(45)
			"build":
				var some := bits[2].split(",")
				site.plan(bits[1])
				site.planner.move(Vector2(float(some[0]), float(some[1])))
				site._on_plan_yes()
				await _wait(70)
				for part in int(bits[3]):
					if site.crane:
						site.crane.drop()
						await _wait(60)
				await _wait(int(bits[4]) if bits.size() > 4 else 10)
			"plan":
				while site.state == "show":
					await _wait(5)
				site.plan(bits[1])
				if bits.size() > 2:
					var some := bits[2].split(",")
					site.planner.move(Vector2(float(some[0]), float(some[1])))
				await _wait(70)
			"flat":
				for lot: Object in site.game.lots:
					if not lot.stands() or site.game.lots.filter(func(one: Object) -> bool: return one.stands()).size() <= int(bits[1]):
						continue
					while lot.stands():
						site.game.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.5, lot.at.y + randf_range(-2, 2)), 2.0, 4, 8.0)
						await _wait(3)
				await _wait(30)
			"own":  # the copy of what stands here now
				site.game.save_site()
				save.site.mode = "own"
				change_scene_to_file("res://scenes/site.tscn")
				await _wait(30)
				site = current_scene
			"modes":
				site.game.save_site()
				site.hud._open(load("res://scripts/ui/site_modes.gd").new())
				await _wait(12)
			"new":  # new:<lot>:<house>:<frames after a blast; 0 = only a crack; 999 = until it is down>: a new house stands there and is hit
				var i := int(bits[1])
				var lot: Object = site.game.lots[i]
				for block: Object in site.game.blocks.all:
					if block.house == lot.house:
						block.state = 3
				site.game.blocks.houses.erase(lot.house)
				site.view.open_house(i)
				lot.id = bits[2]
				site.blocks_view.prepare(bits[2])
				site.game.built(i, 0)
				site.view.show_new(i)
				m.at = lot.at + Vector2(5, 11.0)
				m.yaw = PI
				await _wait(50)
				if int(bits[3]) == 0:
					site.game.blocks.hit(lot.house.standing.values()[0], 1, Vector3.ZERO)
					await _wait(20)
				elif int(bits[3]) == 999:
					while lot.state != "down":
						site.game.blocks.blast(Vector3(lot.at.x + randf_range(-3, 3), 1.5, lot.at.y + randf_range(-2, 2)), 2.0, 4, 8.0)
						await _wait(3)
					await _wait(12)
				else:
					for k in 3:
						site.game.blocks.blast(Vector3(lot.at.x + 1.0, 1.0 + k * 1.2, lot.at.y + 3.0), 1.2, 4, 5.0)
					await _wait(int(bits[3]))
			"turn":  # turn:<degrees of the camera>:<how high 0..1>[:<frames the button is held>]
				site._turn = deg_to_rad(float(bits[1]))
				site._rise = float(bits[2])
				m.look = PI + site._turn
				await _wait(45)
				if bits.size() > 3:
					await _hold(int(bits[3]), Vector2.ZERO)
			"act":  # act:<x>:<y>:<frames before>:<frames held>: drives, then the button is held while it drives on
				for i in int(bits[3]) + int(bits[4]):
					RenderingServer.render_loop_enabled = i >= int(bits[3]) + int(bits[4]) - 3
					site.hud.pad.stick = Vector2(float(bits[1]), float(bits[2]))
					site.hud.pad.held = i >= int(bits[3])
					if site.still:
						m.stick = site.hud.pad.stick
						m.held = site.hud.pad.held
					if i == int(bits[3]):
						m.press()
					await process_frame
				RenderingServer.render_loop_enabled = true
			"drive":  # drive:<x>:<y>:<frames>: the stick
				for i in int(bits[3]):
					RenderingServer.render_loop_enabled = i >= int(bits[3]) - 2
					site.hud.pad.stick = Vector2(float(bits[1]), float(bits[2]))
					if site.still:
						m.stick = site.hud.pad.stick
					await process_frame
			"hole":  # hole:<x>,<z>:<how wide>:<water m3>: a round hole with water
				var some := bits[1].split(",")
				var middle := Vector2(float(some[0]), float(some[1]))
				for i in 60:
					site.game.ground.dig(middle + Vector2.from_angle(i * 2.4) * float(bits[2]) * sqrt(i / 60.0), 1.5, 0.45)
				await _wait(30)
				site.game.water.pour(middle, float(bits[3]))
				await _wait(int(bits[4]) if bits.size() > 4 else 60)
			"grab":  # grab:<frames>: the button once
				m.press()
				await _wait(int(bits[1]))
			"face":  # face:<x>:<z>:<yaw degrees>
				m.at = Vector2(float(bits[1]), float(bits[2]))
				m.yaw = deg_to_rad(float(bits[3]))
				m.look = NAN
				m.cab = 0.0
				await _wait(50)
			"toy":  # toy:<kind>:x,z,yaw (stands there at once)
				var some := bits[2].split(",")
				site.game.toys.add(bits[1], Vector2(float(some[0]), float(some[1])), float(some[2]))
				continue
			"put":  # put:<kind>: the button puts it
				site.choose_toy(bits[1])
				await _wait(12)
			"light":  # light:<nr of the toy>:<frames>
				site.game.toys.light(site.game.toys.all[int(bits[1])], 0.1)
				await _wait(int(bits[2]))
			"push":  # push:<nr>:<x>,<z>:<frames>: the ball rolls, a domino falls
				var some := bits[2].split(",")
				var toy: Object = site.game.toys.all[int(bits[1])]
				if toy.kind == "ball":
					toy.move = Vector2(float(some[0]), float(some[1]))
				else:
					site.game.toys.topple(toy, Vector2(float(some[0]), float(some[1])))
				await _wait(int(bits[3]))
			"house":  # house:<id>:x,z (stands there at once)
				var some := bits[2].split(",")
				var i: int = site.game.add_lot(bits[1], Vector2(float(some[0]), float(some[1])))
				if not bits[1].begins_with("t_"):
					site.game.raise_old(i)
					continue
				site.blocks_view.prepare(bits[1])
				site.game.built(i, 0)
				site.view.show_new(i)
				continue
			"bag":  # bag[:toy|house|decor|old]
				site.hud.has_toys = true
				site.hud.has_decor = true
				site.hud.open_bag(bits[1] if bits.size() > 1 else "")
				await _wait(12)
			"garage":
				site.hud.open_garage()
				await _wait(12)
			"list":
				site.hud.open_list()
				await _wait(12)
			"card":
				if site.town:
					site._card()
				else:
					site.hud.show_card(372, 3)
				await _wait(12)
			"clean":  # no screen over it
				site.hud.visible = false
				continue
			"close":
				site.hud.close_window()
				await _wait(6)
			"up":
				site.still = true
				site.camera.position = Vector3(0, float(bits[1]), float(bits[1]) * 0.55)
				site.camera.look_at(Vector3(0, 0, 0))
				await _wait(4)
			"look":  # look:x,y,z,x,y,z = from, to
				var n := bits[1].split(",")
				site.still = true
				site.camera.position = Vector3(float(n[0]), float(n[1]), float(n[2]))
				site.camera.look_at(Vector3(float(n[3]), float(n[4]), float(n[5])))
				await _wait(4)
			"night":  # night:<0..1> = that dark at once
				site.night.on = float(bits[1]) > 0.5
				site.night.dark = float(bits[1])
				site.hud.show_night(site.night.on)
				await _wait(10)
			"wait":
				await _wait(int(bits[1]))
				continue
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%02d_%s.png" % [_folder, _number, word.replace(":", "_").replace(",", "_").left(40)])
		_number += 1
	print("triangles %d, calls %d" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	quit()


## Only the last frames are drawn: a computer without a graphics card is slow at that.
func _wait(frames: int) -> void:
	for i in frames:  # only the last ones are drawn (a picture without a graphics card takes long)
		RenderingServer.render_loop_enabled = i >= frames - 3
		await process_frame
	RenderingServer.render_loop_enabled = true


func _hold(frames: int, stick: Vector2) -> void:
	for i in frames:
		RenderingServer.render_loop_enabled = i >= frames - 2
		site.hud.pad.held = true
		site.hud.pad.stick = stick
		await process_frame
	site.hud.pad.held = false
	site.hud.pad.stick = Vector2.ZERO
