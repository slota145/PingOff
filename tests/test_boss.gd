extends "res://tests/test_base.gd"
## Together against the big yeti: every penguin can hit him, the pranks warn first and then hurt, walls help, he gets dizzy, angry, sleepy and falls asleep,
## the clock, his kids, the cocoa, coins, whole rounds with pictures.

const STEP := 1.0 / 30.0

var _arena: GDScript
var _round: GDScript
var _catalog: GDScript


func run() -> void:
	_arena = load("res://scripts/world/battle/battle_arena.gd")
	_round = load("res://scripts/world/battle/battle_round.gd")
	_catalog = load("res://scripts/core/catalog.gd")
	_valley()
	_everybody()
	_pranks()
	_moods()
	_kids()
	_whole()
	_saving()
	await _pictures()


func _battle(all: Array, seed_ := 5, skill := 0.5) -> Object:
	return _round.new(_arena.new(10), all.slice(0, 3), [], skill, 0.5, true, seed_, [] as Array[int], 0, int(_catalog.BATTLE_MODES.yeti.goal))


## Nobody moves but the player; the yeti stands in the middle and has nothing to do.
func _quiet(first := "kaniek") -> Object:
	var battle := _battle([first] + _catalog.THROWS.keys().filter(func(id: String) -> bool: return id != first))
	battle.bots.clear()
	battle.boss.at = Vector2(0, -1)
	battle.boss._do("walk", 999.0)
	battle.fighters[1].at = Vector2(-9.0, 0.0)
	battle.fighters[2].at = Vector2(9.0, 0.5)
	return battle


func _steps(battle: Object, seconds: float) -> void:
	for i in ceili(seconds / STEP):
		battle.step(STEP)


func _until_walk(battle: Object, most: float) -> void:
	for i in ceili(most / STEP):
		battle.step(STEP)
		if battle.boss.act == "walk":
			return


func _valley() -> void:
	check(not 10 in _arena.numbers() and _arena.numbers().size() >= 3, "the valley is not among the usual arenas")
	var battle := _battle(_catalog.THROWS.keys())
	check(battle.fighters.size() == 3 and battle.boss != null and battle.fighters.all(func(who: Object) -> bool: return who.team == 0 and who.side() == 0), "three friends and nobody else")
	for who: Object in battle.fighters:
		check(battle.arena.roomy(who.at, 0.5), "room to start")
		check(battle.arena.way(who.at, Vector2(-8, -2)).size() > 1 and battle.arena.way(who.at, Vector2(9, 1)).size() > 1, "and ways everywhere")
	_steps(battle, 2.4)
	check(battle.boss.act == "walk" and battle.boss.at.length() < 1.5, "he comes out of his cave")
	battle.close()


func _everybody() -> void:
	var cannot := PackedStringArray()
	var stars := PackedStringArray()
	for species: String in _catalog.THROWS:
		var battle := _quiet(species)
		var me: Object = battle.fighters[0]
		me.at = Vector2(0, 1.1)
		for i in 60:
			var to: Vector2 = battle.easy_aim(me)
			battle.throw(me, to, to.length())
			battle.step(STEP)
			if me.cracks > 0:
				break
		if me.cracks == 0 or me.star <= 0.0:
			cannot.append(species)
		_steps(battle, 1.2)
		var before: float = battle.boss.health
		me.star = 1.0
		me.at = Vector2(0, 1.1)
		me.pause = 0.0
		var to: Vector2 = battle.easy_aim(me, true)
		battle.use_star(me, to, to.length())
		_steps(battle, 1.0)
		if battle.boss.health > before - 3.9:
			stars.append(species)
		battle.close()
	check(cannot.is_empty(), "a tap is enough to hit him and fills the star, not: " + ", ".join(cannot))
	check(stars.is_empty(), "every star show is strong, not: " + ", ".join(stars))


func _pranks() -> void:
	for kind: String in ["ball", "stomp", "icicles", "slipper"]:
		var battle := _quiet()
		var me: Object = battle.fighters[0]
		me.at = Vector2(0, 2.6)
		battle.boss.start(kind)
		check(not battle.boss.marks.is_empty() and battle.boss.risky(me.at, 9.0), kind + ": the snow is red where one stands")
		_steps(battle, 0.8)
		check(me.health == me.most, kind + ": first it only warns")
		_steps(battle, 2.5)
		check(me.health < me.most and me.playing(), kind + ": then it hurts, but not everything")
		battle.close()
		battle = _quiet()
		me = battle.fighters[0]
		me.at = Vector2(0, 2.6)
		battle.boss.start(kind)
		me.at = battle.boss.refuge(me.at)
		check(not battle.boss.risky(me.at, 9.0), kind + ": there is a calm place near")
		_until_walk(battle, 5.0)
		check(me.health == me.most, kind + ": nothing happens there")
		check(battle.boss.act == "walk" and battle.boss.marks.is_empty() and battle.boss.wave == null and battle.boss.slipper == null, kind + ": it is over")
		battle.close()
	var battle := _quiet()
	var me: Object = battle.fighters[0]
	var log: Vector2 = battle.arena.walls[11].at  # behind a log the wave does not come
	battle.boss.facing = battle.boss.at.direction_to(log)
	me.at = battle.arena.keep(log + battle.boss.facing * 1.0, 0.45)
	battle.fighters[1].snowman = 99.0
	battle.fighters[2].snowman = 99.0
	battle.boss.start("stomp")
	_steps(battle, 3.5)
	check(me.health == me.most, "a wall stops the wave")
	battle.boss._count = 1
	battle.boss.start("stomp")
	_steps(battle, 3.4)
	check(battle.boss.dizzy(), "after two pranks he is dizzy")
	battle.close()


func _moods() -> void:
	var battle := _quiet()
	var boss: Object = battle.boss
	var me: Object = battle.fighters[0]
	var most: float = boss.health
	boss.hurt(1.0, me)
	check(is_equal_approx(boss.health, most - 1.0), "a hit counts")
	boss.hurt(1.0, battle.fighters[1])
	check(boss.health > most - 1.9, "a friend's hit counts less")
	boss._do("dizzy", 3.0)
	var before: float = boss.health
	boss.hurt(1.0, me)
	check(is_equal_approx(boss.health, before - 2.0), "a dizzy yeti: twice")
	boss.hurt(999.0, me)
	check(boss.stage == 1 and boss.act == "change" and is_equal_approx(boss.part(), boss.MOODS[0]), "he is angry; nobody skips a mood")
	boss.hurt(5.0, me)
	check(is_equal_approx(boss.part(), boss.MOODS[0]), "while he roars nothing counts")
	_steps(battle, 2.6)
	boss.hurt(999.0, me)
	check(boss.stage == 2, "he is sleepy")
	_steps(battle, 2.6)
	boss.hurt(999.0, me)
	check(battle.over and battle.winner == 0 and boss.beaten and boss.act == "asleep", "he sleeps")
	battle.close()
	battle = _quiet()
	battle.time = 119.9
	_steps(battle, 0.3)
	check(battle.over and battle.winner == 0 and not battle.boss.beaten, "the clock sends him to bed, too")
	battle.close()
	battle = _quiet()
	me = battle.fighters[0]
	me.health = 0.5
	me.at = Vector2(0, 2.6)
	battle.boss.start("ball")
	_steps(battle, 2.6)
	check(me.snowman > 0.0, "a snowman")
	_steps(battle, 6.0)
	check(me.playing() and not battle.over, "it comes back")
	battle.boss.cup.at = me.at
	battle.boss.cup.age = 1.0
	battle.boss.cup.alive = true
	me.health = 1.0
	me.star = 0.0
	battle.step(STEP)
	check(me.health == me.most and me.star >= 0.5 and not battle.boss.cup.alive, "cocoa warms")
	battle.close()


func _kids() -> void:
	var battle := _quiet()
	var me: Object = battle.fighters[0]
	me.at = Vector2(0, 2.0)
	battle.boss.start("kids")
	check(battle.boss.kids.size() >= 2, "his kids come")
	var slid := false
	var walked := false
	for i in 300:
		battle.step(STEP)
		walked = walked or i < 60 and battle.boss.act == "walk"
		slid = slid or battle.boss.kids.any(func(kid: Object) -> bool: return kid.does == "slide")
	check(slid and me.playing() or me.falls > 0, "they slide over the snow")
	check(walked, "he does not wait for them")
	var kid: Object = battle.boss.kids[0]
	kid.at = Vector2(1.0, 4.0)
	me.at = Vector2(0, 5.0)
	me.ammo = 3.0
	me.pause = 0.0
	me.snowman = 0.0
	me.health = me.most
	check(battle.easy_aim(me).distance_to(kid.at - me.at) < 0.1, "a tap aims at a kid that is near")
	battle.boss._tickle(kid, 5.0, me)
	check(kid.does == "home", "it laughs and runs home")
	_steps(battle, 6.0)
	check(not kid in battle.boss.kids, "and is gone")
	battle.close()


func _whole() -> void:
	var all: Array = _catalog.THROWS.keys()
	var beaten := 0
	for turn in 9:
		var team: Array = []
		for i in 3:
			team.append(all[(turn * 3 + i) % all.size()])
		var battle := _battle(team, 20 + turn, [0.05, 0.4, 0.8][turn % 3])
		battle.bots.append(load("res://scripts/world/battle/battle_bot.gd").new(battle, battle.fighters[0], 0.5))
		var fine := true
		while not battle.over and battle.time < 130.0:
			battle.step(STEP)
			for who: Object in battle.fighters:
				fine = fine and is_finite(who.at.x) and (who.leap > 0.0 or battle.arena.outside(who.at) == false)
			fine = fine and battle.boss.at.length() < 7.0
		beaten += int(battle.boss.beaten)
		check(battle.over and fine, "round %d ends, everybody stays in the valley" % turn)
		battle.close()
	check(beaten >= 6, "three good friends put him to bed (%d of 9)" % beaten)


func _saving() -> void:
	save.battle.day = {"day": save.date(), "who": "kaniek", "left": 0}
	save.battle.yeti = 2.0
	save.battle.naps = 0
	save.battle.penguins["kaniek"] = [3, 0, 1]
	var before: int = save.coins
	var got: Dictionary = save.yeti_over("kaniek", true, 2, 50, 2)
	check(got.coins == 80 + 8 + 20 + int(got.gives.get("coins", 0)) and save.coins == before + got.coins and got.cup, "coins for the bed, fish and hits")
	check(save.battle.yeti > 2.0 and save.battle.naps == 1, "next time he is stronger")
	got = save.yeti_over("kaniek", false, 0, 0, 1)
	check(got.coins == 32 and not got.cup and save.battle.naps == 1, "coins even so")
	var known: Dictionary = save._known_battle(JSON.parse_string(JSON.stringify(save.battle)))
	check(is_equal_approx(known.yeti, save.battle.yeti) and known.naps == 1, "it is remembered")
	check(save._known_battle({}).yeti == _catalog.BATTLE_HUNT, "an old save is fine")


func _pictures() -> void:
	save.battle.seen = true
	save.battle.mode = "yeti"
	save.path = "user://test_boss.json"
	change_scene_to_file(game.BATTLE)
	await wait_frames(5)
	var scene := current_scene
	scene.hud._open("mode")
	await wait_frames(3)
	var card := scene.find_child("ModeYeti", true, false) as Button
	check(card != null, "he is in the window")
	scene.hud.close_window()
	for seed_: int in [3, 4]:
		scene.start(seed_)
		scene._age = 1.4
		await wait_frames(6)
		check(scene.battle.boss != null and scene.arena_number == 10 and scene.actors.size() == 3, "the valley with three penguins")
		var boss: Object = scene.battle.boss
		var me: Object = scene.battle.fighters[0]
		boss._do("walk", 0.0)
		for stage in 3:
			for kind: String in ["ball", "stomp", "icicles", "slipper", "kids"]:
				boss.start(kind)
				me.health = me.most
				await wait_frames(70 if seed_ == 3 else 25)
			boss.marks.clear()
			boss._do("dizzy", 1.0)
			boss.got_dizzy.emit()
			boss.hurt(0.5, me)
			await wait_frames(6)
			if stage == 1 and seed_ == 4:
				scene.battle.time = 121.0
				await wait_frames(4)
				break
			boss.hurt(999.0, me)
			await wait_frames(80 if stage < 2 else 4)
		check(scene.state == "over" and boss.beaten == (seed_ == 3), "the round is over")
		await wait_frames(110)
		check(scene.state == "card" and scene.find_child("Card", true, false) != null, "the card comes")
		await wait_frames(40)
	scene.open_lobby()
	await wait_frames(5)
	check(scene.state == "choose", "back to the choice")
