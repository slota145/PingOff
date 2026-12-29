extends SceneTree
## The big maps of the snowball battle as the player sees them.
## smash the safe: mode safe, map 1..3, words safe home burst card end
## the big yeti: mode yeti, map 10, words cave rise prank:<ball|stomp|icicles|slipper|kids>:<frames> dizzy angry tired cup bed clock card
## godot --path . --fixed-fps 30 -s res://tools/hunt_shots.gd -- <folder> <solo|duo|trio> <meadow|...> [choose modes lands play:<seconds> end podium crown pad hide] ...


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(1600, 720)
	seed(5)
	var save: Node = root.get_node("Save")
	save.path = "user://hunt_shots.json"
	save.penguins.assign(load("res://scripts/core/catalog.gd").RARITY.keys())
	save.battle.seen = true
	save.battle.pressed = true
	save.battle.mode = args[1]
	save.coins = 300
	change_scene_to_file(root.get_node("Game").BATTLE)
	await _wait(5)
	var scene := current_scene
	var arena: GDScript = load("res://scripts/world/battle/battle_arena.gd")
	var number: int = int(args[2]) if args[2].is_valid_int() else arena.FIRST_LAND + arena.LANDS.find(args[2])
	scene.choose("kaniek")
	await _wait(40)
	var begun := false
	for what in args.slice(3):
		if what in ["choose", "modes", "lands"]:
			if what != "choose":
				scene.hud._open("mode" if what == "modes" else "land")
			await _wait(25)
			_save(args[0], what)
			scene.hud.close_window()
			continue
		if not begun or scene.state != "play" and what != "card":
			scene.start(7, number, args[1])
			scene._age = 1.4
			await _wait(8)
			begun = true
		var battle: Object = scene.battle
		var me: Object = battle.fighters[0]
		if battle.boss and not what.begins_with("play") and what != "card":
			await _yeti(scene, what)
			_save(args[0], what.replace(":", "_"))
			continue
		if what.begins_with("play"):
			var bot: Object = load("res://scripts/world/battle/battle_bot.gd").new(battle, me, 0.6)
			battle.bots.append(bot)
			root.disable_3d = true
			var from: float = battle.time
			while scene.state == "play" and battle.time < from + float(what.get_slice(":", 1)):
				scene.hud.pad.stick = me.want
				await process_frame
			battle.bots.erase(bot)
			scene.hud.pad.stick = Vector2.ZERO
			await _wait(2)
			print("draws %d triangles %d" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		elif what == "weigh":  # who draws how much
			var parts := {"all": [], "actors": scene.actors, "stage": [scene._stage], "flying": [scene._flying], "shows": [scene._shows], "effects": [scene._effects]}
			for name_: String in parts:
				for node: Node3D in parts[name_]:
					node.visible = false
				scene.process_mode = Node.PROCESS_MODE_DISABLED
				await _wait(3)
				print("without %s: draws %d triangles %d" % [name_, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
				for node: Node3D in parts[name_]:
					node.visible = true
			for actor: Node3D in scene.actors:
				print("draws ", actor.fighter.species, " light ", actor.penguin.is_light(), " adaptive ", actor.penguin.adaptive)
			scene.process_mode = Node.PROCESS_MODE_INHERIT
		elif what == "crown":
			for i in 3:
				battle.scored.emit(me, battle.fighters[-1], 1)
			me.points = 6
			battle.crown = me
			battle.crowned.emit(me)
			await _wait(8)
		elif what == "hide":
			me.at = Vector2(battle.arena.bushes[4].x, battle.arena.bushes[4].y)
			me.leap = 0.0
			scene._look = me.at
			await _wait(12)
			print("draws hidden in ", me.bush, " at ", me.at, " wished ", battle.arena.bushes[4])
		elif what == "pad":
			me.at = battle.arena.pads[0].at
			scene._look = me.at
			await _wait(14)
		elif what in ["safe", "home", "burst"]:  # smash the safe: in front of theirs, at the own one, all the coins
			var safe: Object = battle.heist.safes[0 if what == "home" else 1]
			me.at = battle.arena.keep(safe.at + Vector2(3.2 if what == "home" else -3.2, 0.8), 0.5)
			scene._look = me.at
			if what != "home":
				safe.health = 11.0
				battle.heist._hurt(safe, 99.0 if what == "burst" else 3.5, me)
			await _wait(34 if what == "burst" else 9)
		elif what == "card":  # after burst
			await _wait(110)
		elif what == "crates":  # the last penguin game: beside a crate, one has just been broken
			var crate: Object = battle.royal.crate_near(me.at, 99.0)
			me.at = battle.arena.keep(crate.at + Vector2(1.6, 0.6), 0.5)
			me.power = 3
			scene._look = me.at
			var next: Object = battle.royal.crate_near(crate.at + Vector2(4, 0), 99.0)
			if next == crate:
				battle.royal._spill(crate.at + Vector2(-1.5, 1.5), 2)
			else:
				battle.royal._crack(next, 9)
			await _wait(16)
		elif what in ["storm", "edge"]:  # deep in it, or beside it
			battle.time = 70.0
			var far: float = battle.royal.radius() + (2.0 if what == "storm" else -2.5)
			for i in 40:
				var at: Vector2 = battle.royal.middle + Vector2.from_angle(i * TAU / 40.0) * far
				if battle.arena.roomy(at, 0.6):
					me.at = at
					break
			me.safe = 0.0
			me.power = 5
			scene._look = me.at
			await _wait(14)
		elif what == "lost":
			battle.royal._out(me)
			battle.royal._judge()
			await _wait(80)
		elif what in ["end", "podium"]:
			for i in battle.fighters.size():
				battle.fighters[i].points = [5, 1, 3, 4, 2, 6, 0, 3, 1, 2, 4, 1][i] if what == "podium" else maxi(1, 8 - i)
			battle.time = 121.0
			await _wait(130 if battle.heist else 80)
		_save(args[0], what.replace(":", "_"))
	quit()


func _yeti(scene: Node, what: String) -> void:
	var boss: Object = scene.battle.boss
	var me: Object = scene.battle.fighters[0]
	if what == "cave":
		return
	if what == "rise":
		await _wait(36)
		return
	if boss.act == "rise":
		boss.at = Vector2(0.5, -0.8)
		boss._do("walk", 1.0)
		me.at = Vector2(-1.0, 3.2)
		scene.battle.fighters[1].at = Vector2(-4.6, 1.0)
		scene.battle.fighters[2].at = Vector2(4.4, 1.4)
		scene.battle.bots.clear()
	me.health = me.most
	if what.begins_with("prank"):
		boss.marks.clear()
		boss.kids.clear()
		boss.wave = null
		boss.slipper = null
		boss.facing = boss.at.direction_to(me.at)
		boss.start(what.get_slice(":", 1))
		await _wait(int(what.get_slice(":", 2)))
	elif what == "dizzy":
		boss._do("dizzy", 4.0)
		boss.got_dizzy.emit()
		await _wait(18)
		boss.hurt(2.0, me)
		await _wait(3)
	elif what in ["angry", "tired"]:
		boss._do("walk", 1.0)
		boss.hurt(500.0, me)
		await _wait(22)
	elif what == "cup":
		boss.cup.at = me.at + Vector2(1.5, 0.5)
		boss.cup.age = 0.0
		boss.cup.alive = true
		await _wait(14)
	elif what == "bed":
		while not scene.battle.over:
			boss._do("walk", 1.0)
			boss.hurt(500.0, me)
		await _wait(62)
	elif what == "clock":
		scene.battle.time = 121.0
		await _wait(60)


func _wait(frames: int) -> void:
	root.disable_3d = true
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw


func _save(folder: String, what: String) -> void:
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, what])
