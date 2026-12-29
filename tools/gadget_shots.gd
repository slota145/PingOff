extends SceneTree
## The gadgets of some penguins in the battle, one row for each: 0.1, 0.4, 0.8, 1.5 and 2.6 seconds after the green button.
## godot --path . --fixed-fps 30 -s res://tools/gadget_shots.gd -- <output.png> <species> ...   ("golden": the golden star of kaniek)

const SMALL := Vector2i(400, 300)
const AT: Array[int] = [3, 12, 24, 45, 78]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var some := Array(args.slice(1))
	root.size = Vector2i(960, 720)
	seed(3)
	var game: Node = root.get_node("Game")
	var save: Node = root.get_node("Save")
	save.path = "user://gadget_shots_%s.json" % some[0]
	save.penguins.assign(some.filter(func(one: String) -> bool: return one != "golden") + ["kaniek"])
	save.battle.seen = true
	var sheet := Image.create_empty(SMALL.x * AT.size(), SMALL.y * some.size(), false, Image.FORMAT_RGB8)
	change_scene_to_file(game.BATTLE)
	await process_frame
	await process_frame
	var scene := current_scene
	for row in some.size():
		var gold: bool = some[row] == "golden"
		scene.team.assign(["kaniek" if gold else some[row], "blue" if some[row] != "blue" else "chef", "emperor" if some[row] != "emperor" else "chef"])
		scene.start(7, 1)
		scene._age = 9.0
		await process_frame
		var battle: Object = scene.battle
		battle.bots.clear()
		scene.hud.hide()
		var me: Object = battle.fighters[0]
		var middle: Vector2 = battle.arena.keep(Vector2(-3.2, 2.6), 0.5)
		var places: Array[Vector2] = [Vector2.ZERO, Vector2(-0.6, 1.5), Vector2(-9, -3), Vector2(2.7, 0.2), Vector2(1.6, -1.7), Vector2(4.6, 1.2)]
		for i in 6:
			battle.fighters[i].at = battle.arena.keep(middle + places[i], 0.5)
			battle.fighters[i].safe = 0.0
			battle.fighters[i].facing = Vector2.LEFT if i > 2 else Vector2.RIGHT
		scene._look = me.at + Vector2(1.4, 0)
		for i in 25:
			await process_frame
		me.health = me.most * 0.5
		me.ammo = 0.5
		if some[row] == "angel":
			battle._strike(battle.fighters[1], 99.0, Vector2.LEFT, 0.0, battle.fighters[3], false)
		if some[row] == "ninja":
			me.at.x += 2.0
		if some[row] in ["gold", "tofina"]:
			for i in 60:  # until a fish lies there
				await process_frame
		if gold:
			me.golden = 2
			me.star = 1.0
			battle.use_star(me, Vector2(3, 0), 3.0)
		elif not battle.use_gadget(me, Vector2(2.7, 0.2)):
			print("not used: " + some[row])
		if some[row] in ["blue", "kacha", "hero", "ola", "rainbow", "knight", "rich", "banana"]:
			battle.throw(battle.fighters[3], Vector2.LEFT, 3.0)
			battle.throw(battle.fighters[5], Vector2(-4.6, -1.2), 4.7)
		if some[row] in ["goofy", "viking"]:
			battle.throw(me, Vector2.RIGHT, 3.0)
		var frame := 0
		for k in AT.size():
			root.disable_3d = true
			while frame < AT[k] - 1:
				frame += 1
				await process_frame
			root.disable_3d = false
			frame += 1
			await process_frame
			await RenderingServer.frame_post_draw
			var picture := root.get_texture().get_image().get_region(Rect2i(230, 130, 640, 480))
			picture.resize(SMALL.x, SMALL.y, Image.INTERPOLATE_BILINEAR)
			picture.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(picture, Rect2i(Vector2i.ZERO, SMALL), Vector2i(k, row) * SMALL)
	sheet.save_png(args[0])
	print("saved " + args[0])
	quit()
