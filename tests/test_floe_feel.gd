extends "res://tests/test_base.gd"
## Running, sliding on the belly, kicks, sticking snow and the last hit in "the last one on the floe".


func run() -> void:
	_slides()
	await _on_screen()


func _match() -> FloeMatch:
	var species: Array[String] = []
	species.assign(Catalog.RARITY.keys())
	return FloeMatch.new(species.slice(0, 8), 0.5, 3, "team", "castle")


func _put(round_: FloeMatch, who: FloeFighter) -> void:
	who.at = Vector3(-7, round_.land.snow(Vector2(-7, 7.5)), 7.5)
	who.move = Vector3.ZERO
	who.state = "play"
	who.floor = true
	who.swims = false
	who.safe = 0.0
	who.slide = 0.0
	who.rest = 0.0
	who.pace = 0.0
	who.want = Vector2(1, 0)


func _far(round_: FloeMatch, who: FloeFighter, seconds: float) -> float:
	var from := who.at.x
	for i in roundi(seconds * 60.0):
		round_._move(who, 1.0 / 60.0)
	return who.at.x - from


func _slides() -> void:
	var round_ := _match()
	var me := round_.me
	var slides := [0]
	round_.slid.connect(func(_who: FloeFighter) -> void: slides[0] += 1)
	_put(round_, me)
	var walked := _far(round_, me, 1.0)
	check(me.pace > 0.6, "a longer run gets faster")
	_put(round_, me)
	me.slip = 0.45
	var slid := _far(round_, me, 0.5)
	check(me.belly and me.slide > 0.0, "the penguin lies on its belly")
	slid += _far(round_, me, 0.5)
	check(slid > walked * 1.5, "a slide is much faster than a run (%.1f, %.1f)" % [slid, walked])
	check(slides[0] == 1, "one slide")
	check(not me.belly and me.rest > 0.0, "it stands up again and rests")
	me.slip = 0.3
	round_._move(me, 1.0 / 60.0)
	check(slides[0] == 1, "no slide during the rest")
	_put(round_, me)
	me.want = Vector2.ZERO
	me.yaw = PI / 2
	me.slip = 0.45
	check(_far(round_, me, 0.3) > 2.0, "without the stick it slides where it looks")
	_put(round_, me)
	me.floor = false
	me.at.y += 0.4
	me.slip = 0.45
	_far(round_, me, 0.4)
	check(me.slide > 0.0, "pressed in the air it counts at the landing")
	me.jump = true
	round_._move(me, 1.0 / 60.0)
	check(not me.belly and me.move.y > 5.0 and Vector2(me.move.x, me.move.z).length() > 9.0, "a jump out of the slide keeps the speed")
	_put(round_, me)
	me.slip = 0.45
	_far(round_, me, 0.2)
	round_._lose(me, round_.fighters[round_.fighters.size() - 1], 1000.0)
	check(me.state == "down" and me.slide <= 0.0 and not me.belly, "an ice cube does not slide")
	round_.close()


func _on_screen() -> void:
	save.floe.mode = "team"
	save.floe.hard = 0
	change_scene_to_file("res://scenes/floe.tscn")
	await wait_frames(3)
	var floe: Node = current_scene
	floe.map = "castle"
	floe.start(3)
	await wait_frames(5)
	var me: FloeFighter = floe.me
	var foe: FloeFighter
	for who: FloeFighter in floe.game.fighters:
		if who.team != me.team:
			foe = who
	_put(floe.game, me)
	_put(floe.game, foe)
	foe.at.x += 4.0
	foe.want = Vector2.ZERO
	floe.hud.pad.slide_pressed.emit()
	await wait_frames(2)
	check(me.slide > 0.0 and save.floe.slid, "the button starts a slide and the hand never shows it again")
	for kind: String in FloeGuns.KINDS:
		if kind != "dryer":
			check(load("res://scripts/world/floe/floe_feel.gd").KICKS.has(kind), "%s kicks" % kind)
			floe._on_shot(me, kind)
	check(floe.feel.back > 0.1 and floe.feel.wide > 1.0, "the view feels it")
	foe.state = "play"
	foe.safe = 0.0
	foe.life = 40.0
	foe.shield = 0.0
	floe.game._lose(foe, me, 5.0)
	var actor: Node3D = floe.actors[foe.index]
	actor.near = 5.0
	for i in 20:
		actor._snow_on(0.05)
	check(actor._coat > 0.5 and actor._snow != null, "snow sticks to it")
	floe.game._lose(foe, me, 1000.0)
	check(floe.feel._slow > 0.0, "time slows down")
	var worth: int = Catalog.FLOE_CUBE.team
	check(floe.feel._coins.size() == worth, "as many coins as it is worth")
	var came := 0
	for i in 200:
		came += floe.feel.fly_coins(1.0 / 30.0, me.at)
	check(came == worth and floe.feel._coins.is_empty(), "all of them arrive")
	floe._on_downed(foe, me)
	floe.go_back()
	await wait_frames(5)
	game.set_buzz(false)
	check(not Buzz.on, "no trembling when switched off")
	game.set_buzz(true)
