extends "res://tests/test_base.gd"
## Running, sliding on the belly, kicks, sticking snow and the last hit in "the last one on the floe".


func run() -> void:
	_slides()
	_skittles()
	_heads()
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


## A foe of the player so far ahead, everybody else far away.
func _foe(round_: FloeMatch, far: float) -> FloeFighter:
	var found: FloeFighter
	for who in round_.fighters:
		_put(round_, who)
		who.want = Vector2.ZERO
		if who.team != round_.me.team and not found:
			found = who
			who.at.x += far
		elif who != round_.me:
			who.at = Vector3(30, round_.land.snow(Vector2(30, 0)), who.index)
	return found


func _skittles() -> void:
	var round_ := _match()
	var me := round_.me
	var foe := _foe(round_, 4.0)
	me.want = Vector2(1, 0)
	me.slip = 0.45
	for i in 40:
		round_._move(me, 1.0 / 60.0)
		round_._move(foe, 1.0 / 60.0)
	check(foe.tumble > 0.0 and foe.life < 100.0 and me.strikes == 1, "a slide knocks a foe over, once")
	foe.fire = true
	foe.want = Vector2(1, 0)
	var shots := round_.shots.size()
	round_._throwing(foe, 0.05)
	check(round_.shots.size() == shots, "who tumbles throws nothing")
	# a foe slides into the player: nothing happens
	foe = _foe(round_, 3.0)
	foe.tumble = 0.0
	foe.want = Vector2(-1, 0)
	foe.slip = 0.45
	me.life = 100.0
	var was := me.at
	for i in 50:
		round_._move(foe, 1.0 / 60.0)
	check(me.at == was and me.life == 100.0 and me.tumble == 0.0, "nobody knocks the player over")
	# a friend is no skittle
	foe = _foe(round_, 25.0)
	var friend: FloeFighter = round_.fighters.filter(func(who: FloeFighter) -> bool: return who != me and who.team == me.team)[0]
	_put(round_, friend)
	friend.at.x += 2.0
	friend.want = Vector2.ZERO
	me.want = Vector2(1, 0)
	me.slip = 0.45
	for i in 40:
		round_._move(me, 1.0 / 60.0)
	check(friend.tumble == 0.0 and friend.life == 100.0, "friends are left alone")
	# an ice cube
	foe = _foe(round_, 3.0)
	round_._lose(foe, me, 1000.0)
	foe.melt = 1.0
	var pin: FloeFighter = round_.fighters.filter(func(who: FloeFighter) -> bool: return who != foe and who.team == foe.team)[0]
	_put(round_, pin)
	pin.want = Vector2.ZERO
	pin.at.x += 7.0
	pin.tumble = 0.0
	was = foe.at
	me.want = Vector2(1, 0)
	me.slip = 0.45
	me.rest = 0.0
	for i in 70:
		for who: FloeFighter in [me, foe, pin]:
			round_._move(who, 1.0 / 60.0)
	check(foe.at.distance_to(was) > 4.0, "a kicked ice cube slides (%.1f m)" % foe.at.distance_to(was))
	check(pin.life < 80.0 and foe.strikes == 1, "and knocks over the next one")
	check(foe.state == "down", "it stays an ice cube")
	round_.close()


func _heads() -> void:
	var round_ := _match()
	var me := round_.me
	me.bag.assign([{"kind": "sling", "rarity": 0, "load": 9.0}])
	me.hand = 0
	var lost := []
	var dings := [0]
	round_.dinged.connect(func(_who: FloeFighter, _at: Vector3) -> void: dings[0] += 1)
	for higher: bool in [false, true]:
		var foe := _foe(round_, 6.0)
		me.yaw = PI / 2
		me.wait = 0.0
		me.fire = true
		me.aim = round_.lead(me, foe, foe.head + 0.18 - foe.core.y if higher else 0.0)
		round_._throwing(me, 0.01)
		me.fire = false
		for i in 60:
			round_._fly_shots(1.0 / 60.0)
		lost.append(100.0 - foe.life)
	check(dings[0] == 1, "only the one on the head says ding")
	check(lost[0] > 0.0 and lost[1] > lost[0] * 1.3, "and does more %s" % [lost])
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
	floe._on_downed(foe, me)
	floe._on_downed(foe, me)
	check(floe._row >= 3 and floe.hud._word.text == "FLOE_MANY", "a series")
	floe._on_dinged(foe, foe.at)
	floe._on_bowled(foe, me, 2, false)
	floe._on_cube_kicked(foe, me)
	await wait_frames(8)
	floe.go_back()
	await wait_frames(5)
	game.set_buzz(false)
	check(not Buzz.on, "no trembling when switched off")
	game.set_buzz(true)
