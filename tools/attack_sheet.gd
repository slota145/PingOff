extends SceneTree
## The throw and the star of one penguin on one picture, frame after frame (left to right, top to bottom), with three enemies that stand still.
## xvfb-run -a -s "-screen 0 640x480x24" godot --path . --fixed-fps 30 -s res://tools/attack_sheet.gd -- <folder> <species> [throw|star|both|gadget|gold] [frames between pictures]
## Output: <folder>/<species>_throw.png and _star.png. Prints what everybody lost, too.

const SMALL := Vector2i(480, 360)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var species := args[1]
	var gap := int(args[3]) if args.size() > 3 else 0
	root.size = Vector2i(960, 720)
	seed(3)
	var game: Node = root.get_node("Game")
	var save: Node = root.get_node("Save")
	save.path = "user://attack_sheet_%s.json" % species
	if not species in save.penguins:
		save.penguins.append(species)
	save.battle.seen = true
	for what: String in ["throw", "star", "gadget"]:
		if args.size() > 2 and not (args[2] == what or args[2] == "both" and what != "gadget"):
			continue
		change_scene_to_file(game.BATTLE)
		await process_frame
		await process_frame
		var scene := current_scene
		scene.choose(species)
		await process_frame
		scene.start(7, 1)
		scene._age = 9.0
		await process_frame
		var battle: Object = scene.battle
		battle.bots.clear()
		scene.hud.hide()
		var me: Object = battle.fighters[0]
		var middle: Vector2 = battle.arena.keep(Vector2(-3.2, 2.6), 0.5)
		var places: Array[Vector2] = [Vector2.ZERO, Vector2(-0.6, 1.7), Vector2(-9, -3), Vector2(3.6, 0.2), Vector2(2.4, -1.9), Vector2(5.6, 1.2)]
		for i in 6:
			battle.fighters[i].at = battle.arena.keep(middle + places[i], 0.5)
			battle.fighters[i].want = Vector2.ZERO
			battle.fighters[i].safe = 0.0
			battle.fighters[i].facing = Vector2.LEFT if i > 2 else Vector2.RIGHT
		scene._look = me.at + Vector2(1.6, 0)
		for i in 12:
			await process_frame
		var way: Vector2 = battle.fighters[3].at - me.at
		var shots: Array[Image] = []
		var step := gap if gap > 0 else 3 if what == "throw" else 6
		if what == "throw" and me.numbers.has("draw"):
			for i in 20:
				scene.hud.pad.aiming = true
				scene.hud.pad.aim = way.normalized()
				await process_frame
			shots.append(await _picture())
			battle.throw(me, way, way.length())
			scene.hud.pad.let_go()
		elif what == "throw":
			battle.throw(me, way, way.length())
		elif what == "gadget":
			me.health = me.most * 0.5
			me.facing = way.normalized()
			me.ammo = 0.5
			battle.step(1.0 / 30.0)
			print("used: %s" % battle.use_gadget(me))
		else:
			me.star = 1.0
			battle.use_star(me, way, way.length())
		while shots.size() < 12:
			for i in step - 1:
				await process_frame
			shots.append(await _picture())
		var sheet := Image.create_empty(SMALL.x * 4, SMALL.y * 3, false, Image.FORMAT_RGB8)
		for i in 12:
			sheet.blit_rect(shots[i], Rect2i(Vector2i.ZERO, SMALL), Vector2i(i % 4, i / 4) * SMALL)
		DirAccess.make_dir_recursive_absolute(args[0])
		sheet.save_png("%s/%s_%s.png" % [args[0], species, what])
		var lost: Array = battle.fighters.map(func(who: Object) -> String: return "%.1f/%.1f%s" % [who.health, who.most, " snowman" if who.snowman > 0.0 else ""])
		print("saved %s_%s  health: %s" % [species, what, ", ".join(lost)])
	quit()


func _picture() -> Image:
	root.disable_3d = false
	await process_frame
	await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	picture = picture.get_region(Rect2i(230, 130, 640, 480))
	picture.resize(SMALL.x, SMALL.y, Image.INTERPOLATE_BILINEAR)
	picture.convert(Image.FORMAT_RGB8)
	root.disable_3d = true  # nothing is drawn between the pictures: three times as fast
	return picture
