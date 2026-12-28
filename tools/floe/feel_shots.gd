extends SceneTree
## Pictures of how running, throwing and hitting look: tools/floe/feel_shots.gd -- <folder> [run slide kick:<launcher> coat last options]
## Needs --fixed-fps 30 (only the frames of the pictures are drawn in 3D).

var out_ := ""
var floe: Node


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	out_ = args[0]
	DirAccess.make_dir_recursive_absolute(out_)
	root.disable_3d = true
	var save := root.get_node("Save")
	save.path = "user://screenshot_feel.json"
	save.floe.mode = "team"
	save.floe.hard = 1
	seed(5)
	change_scene_to_file("res://scenes/floe.tscn")
	await _wait(2)
	floe = current_scene
	floe.map = "castle"
	floe.start(3)
	await _wait(75)
	for who in floe.game.fighters:
		who.brain = Still.new(floe.game, who) if who != floe.me else who.brain
		who.safe = 0.0
	for what in args.slice(1):
		await _do(what)
	quit()


class Still extends FloeBot:
	func think(_delta: float) -> void:
		who.want = Vector2.ZERO
		who.fire = false


## The player in the middle of the arena, one foe ahead of it; the others far away.
func _place(far: float) -> Object:
	var me: Object = floe.me
	var foe: Object
	for who in floe.game.fighters:
		who.state = "play"
		who.glides = false
		who.floor = true
		who.life = 100.0
		who.safe = 0.0
		who.want = Vector2.ZERO
		who.move = Vector3.ZERO
		if who.team != me.team and not foe:
			foe = who
		elif who != me:
			who.at = Vector3(30, floe.game.land.snow(Vector2(30, who.index)), who.index)
	me.at = Vector3(-7, floe.game.land.snow(Vector2(-7, 7.5)), 7.5)
	foe.at = Vector3(-7 + far, floe.game.land.snow(Vector2(-7 + far, 8.6)), 8.6)
	foe.yaw = -PI / 2
	me.yaw = PI / 2
	floe.look = PI / 2
	floe.lift = -0.10
	return foe


func _do(what: String) -> void:
	var part := what.split(":")
	var me: Object = floe.me
	var pad: Object = floe.hud.pad
	match part[0]:
		"run":
			_place(14.0)
			pad.stick = Vector2(0, -1)
			await _wait(40)
			await _snap("run_0")
			pad.stick = Vector2(0.9, -0.4)
			await _wait(4)
			await _snap("run_1")
			pad.stick = Vector2.ZERO
		"slide":
			_place(14.0)
			pad.stick = Vector2(0, -1)
			await _wait(8)
			pad.slide_pressed.emit()
			for i in 4:
				await _wait(2 if i == 0 else 7)
				await _snap("slide_%d" % i)
			floe._on_slide()
			pad.stick = Vector2.ZERO
			await _wait(20)
		"kick":
			_place(9.0)
			me.bag.assign([{"kind": part[1], "rarity": 2, "load": 5.0}])
			me.hand = 0
			await _wait(20)
			await _snap("kick_%s_0" % part[1])
			pad.firing = true
			await _wait(1)
			for i in 3:
				await _snap("kick_%s_%d" % [part[1], i + 1])
			pad.firing = false
			await _wait(40)
		"coat":
			var foe := _place(3.4)
			for i in 3:
				foe.life = [70.0, 42.0, 14.0][i]
				foe.since_hit = 0.0
				await _wait(8)
				await _snap("coat_%d" % i)
			foe.since_hit = 0.0
			floe.game._lose(foe, me, 2.0)
			await _wait(1)
			await _snap("coat_hit")
			me.life = 30.0
			me.since_hit = 0.0
			await _wait(8)
			await _snap("coat_me")
		"last":
			var foe := _place(4.5)
			foe.life = 5.0
			await _wait(6)
			floe.game._lose(foe, me, 30.0)
			for i in 9:
				await _wait([1, 3, 5, 4, 4, 6, 8, 8, 8][i])
				await _snap("last_%d" % i)
		"bowl":  # two at once
			var foe := _place(5.0)
			var other: Object = floe.game.fighters.filter(func(who: Object) -> bool: return who.team != me.team and who != foe)[0]
			foe.at.z = 7.7
			other.at = Vector3(1.2, floe.game.land.snow(Vector2(1.2, 7.3)), 7.3)
			other.yaw = -PI / 2
			pad.stick = Vector2(0, -1)
			pad.slide_pressed.emit()
			await _wait(8)
			for i in 6:
				await _wait(4)
				await _snap("bowl_%d" % i)
			pad.stick = Vector2.ZERO
			await _wait(30)
		"cube":
			var foe := _place(4.0)
			var other: Object = floe.game.fighters.filter(func(who: Object) -> bool: return who.team != me.team and who != foe)[0]
			foe.at.z = 7.6
			other.at = Vector3(2.0, floe.game.land.snow(Vector2(2.0, 7.4)), 7.4)
			other.yaw = -PI / 2
			foe.life = 1.0
			floe.game._lose(foe, me, 30.0)
			await _wait(40)
			pad.slide_pressed.emit()
			await _wait(8)
			for i in 7:
				await _wait(4)
				await _snap("cube_%d" % i)
			await _wait(30)
		"ding":
			var foe := _place(5.5)
			foe.at.z = 7.5
			await _wait(15)
			var to: Vector3 = foe.at + Vector3(0, 1.3, 0) - floe.camera.global_position
			floe.look = atan2(to.x, to.z)
			floe.lift += asin(to.normalized().y) - asin((-floe.camera.global_basis.z).y)
			me.bag.assign([{"kind": "sling", "rarity": 2, "load": 5.0}])
			me.hand = 0
			await _wait(15)
			await _snap("ding_0")
			pad.firing = true
			await _wait(4)
			pad.firing = false
			for i in 4:
				await _wait(3)
				await _snap("ding_%d" % (i + 1))
		"row":
			var foe := _place(6.0)
			for i in 3:
				foe.state = "play"
				foe.life = 1.0
				floe.game._lose(foe, me, 30.0)
				await _wait(12)
				await _snap("row_%d" % i)
				await _wait(25)
		"options":
			var window: Node = load("res://scenes/options.tscn").instantiate()
			floe.hud.add_child(window)
			await _wait(20)
			await _snap("options")
			window.queue_free()


func _wait(frames: int) -> void:
	for i in frames:
		await process_frame


func _snap(name: String) -> void:
	root.disable_3d = false
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_ + "/" + name + ".png")
	root.disable_3d = true
