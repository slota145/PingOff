extends "res://tests/test_base.gd"
## The last penguin on the snow: crates, stars that make stronger, the storm, who is out and when, the places, the prizes, whole rounds with pictures.

const STEP := 1.0 / 30.0

var _arena: GDScript
var _round: GDScript
var _catalog: GDScript


func run() -> void:
	_arena = load("res://scripts/world/battle/battle_arena.gd")
	_round = load("res://scripts/world/battle/battle_round.gd")
	_catalog = load("res://scripts/core/catalog.gd")
	_maps()
	_crates()
	_everybody()
	_stars()
	_storm()
	_out()
	_pairs()
	_whole()
	_saving()
	await _pictures()


func _battle(land: int, mode: String, all: Array, seed_ := 5, with_player := true) -> Object:
	var how: Dictionary = _catalog.BATTLE_MODES[mode]
	var battle: Object = _round.new(_arena.new(land), all.slice(0, how.together), all.slice(how.together, how.together * how.teams), 0.5, 0.5, with_player, seed_, [] as Array[int], how.together, how.goal)
	return battle


## Nobody plays by itself; the others stand far from the player.
func _quiet(mode: String, first := "kaniek") -> Object:
	var all: Array = [first] + _catalog.THROWS.keys().filter(func(id: String) -> bool: return id != first)
	var battle := _battle(_arena.FIRST_LAND, mode, all)
	battle.bots.clear()
	return battle


func _maps() -> void:
	for land: int in _arena.lands():
		var fine := true
		var few := 99
		for seed_ in 6:
			var battle := _battle(land, "last", _catalog.THROWS.keys(), seed_)
			few = mini(few, battle.royal.crates.size())
			for crate: Object in battle.royal.crates:
				fine = fine and range(8).any(func(i: int) -> bool: return battle.arena.roomy(crate.at + Vector2.from_angle(i * TAU / 8.0) * 1.05, 0.45)) and battle.royal.inside(crate.at)
			for who: Object in battle.fighters:
				fine = fine and battle.royal.inside(who.at)
			fine = fine and battle.arena.roomy(battle.royal.middle, 0.5)
			battle.close()
		check(fine and few >= 12, "%s: %d crates on free ground, everybody starts in the calm" % [_arena.id_of(land), few])


func _crates() -> void:
	var battle := _quiet("last")
	var walls: int = battle.arena.walls.size()
	var crate: Object = battle.royal.crates[0]
	var before: int = battle.fishes.size()
	battle.royal._crack(crate, 1)
	check(crate.alive and battle.arena.walls.size() == walls, "one hit: it only shakes")
	battle.royal._crack(crate, 1)
	battle.royal._crack(crate, 1)
	check(not crate.alive and battle.arena.walls.size() == walls - 1, "the second hit breaks it, the way is free")
	check(battle.royal.stars.filter(func(one: Object) -> bool: return one.alive).size() == 2, "two stars jump out of the first crate")
	check(battle.fishes.size() >= before, "the fish are still there")
	battle.close()


## Whatever a penguin throws, it opens crates.
func _everybody() -> void:
	var cannot := PackedStringArray()
	for species: String in _catalog.THROWS:
		var battle := _quiet("last", species)
		var me: Object = battle.fighters[0]
		var crate: Object = battle.royal.crates[0]
		for i in 24:
			var way := Vector2.from_angle(i * TAU / 24.0) * 1.1
			if battle.arena.roomy(crate.at + way, 0.45) and battle.arena.clear(crate.at + way, crate.at):
				me.at = crate.at + way
				break
		for turn in 6:
			me.ammo = 3.0
			me.pause = 0.0
			for i in 36:
				if me.can_throw():
					break
				battle.step(STEP)
			battle.throw(me, crate.at - me.at, crate.at.distance_to(me.at))
			for i in 34:
				battle.step(STEP)
			if not crate.alive:
				break
		if crate.alive:
			cannot.append(species)
		battle.close()
	check(cannot.is_empty(), "every penguin can open a crate, not: " + ", ".join(cannot))


func _stars() -> void:
	var battle := _quiet("last")
	var me: Object = battle.fighters[0]
	var foe: Object = battle.fighters[1]
	me.health = me.most - 2.0
	battle.royal._spill(me.at, 1)
	for i in 60:
		battle.step(STEP)
	check(me.power == 1 and me.health > me.most - 2.0, "a star is collected and heals")
	foe.safe = 0.0
	foe.health = 9.0
	me.power = 0
	battle._strike(foe, 1.0, Vector2.RIGHT, 0.0, me, false)
	var plain: float = 9.0 - foe.health
	foe.health = 9.0
	foe.safe = 0.0
	me.power = 5
	battle._strike(foe, 1.0, Vector2.RIGHT, 0.0, me, false)
	var strong: float = 9.0 - foe.health
	check(plain > 0.0 and strong > plain * 1.4, "stars make the snow harder")
	foe.health = 9.0
	foe.safe = 0.0
	foe.power = 5
	battle._strike(foe, 1.0, Vector2.RIGHT, 0.0, me, false)
	check(9.0 - foe.health < strong * 0.9, "and hits hurt less")
	battle.close()


func _storm() -> void:
	var battle := _quiet("last")
	var royal: Object = battle.royal
	var wide: float = royal.radius()
	var said := [0]
	royal.storm_began.connect(func() -> void: said[0] += 1)
	battle.time = 60.0
	check(royal.radius() < wide * 0.75, "the storm comes nearer")
	var me: Object = battle.fighters[0]
	for i in 40:
		var at: Vector2 = royal.middle + Vector2.from_angle(i * TAU / 40.0) * (royal.radius() + 2.0)
		if battle.arena.roomy(at, 0.5):
			me.at = at
			break
	me.safe = 0.0
	var before: float = me.health
	for i in 30:
		battle.step(STEP)
	check(me.health < before and me.health > before - 1.2 and said[0] == 1, "it bites, but slowly")
	check(royal.inside(royal.calm(me.at)), "there is a way back")
	battle.time = 130.0
	check(royal.radius() == 0.0, "at last it is everywhere")
	battle.close()


func _out() -> void:
	var battle := _quiet("last")
	var foe: Object = battle.fighters[3]
	var me: Object = battle.fighters[0]
	foe.power = 4
	battle._cover(foe, me)
	check(not foe.out and foe.snowman < 5.0 and foe.power == 2, "everybody gets up once, half of the stars stay")
	for i in 120:
		battle.step(STEP)
	check(foe.playing(), "up again")
	battle._cover(foe, me)
	check(foe.out and battle.royal.left() == 9, "the second time it is out")
	for i in 200:
		battle.step(STEP)
	check(not foe.playing() and battle.ranking()[9] == 3, "and stays out: the last place")
	for who: Object in battle.fighters.slice(1):
		who.spare = false
		battle.time += 1.0
		if not who.out:
			battle._cover(who, me)
	check(not battle.over, "not over before the next step")
	battle.step(STEP)
	check(battle.over and battle.winner == 0 and battle.ranking()[1] == 9, "the last one wins, whoever went last is second")
	battle.close()
	battle = _quiet("last")
	battle.fighters[0].spare = false
	battle._cover(battle.fighters[0], battle.fighters[1])
	battle.step(STEP)
	check(battle.over and battle.ranking().find(0) == 9, "no waiting for the others when the player is out")
	battle.close()


func _pairs() -> void:
	var battle := _quiet("pair")
	var me: Object = battle.fighters[0]
	var friend: Object = battle.fighters[1]
	me.spare = false
	friend.spare = false
	friend.at = battle.arena.keep(me.at + Vector2(9, 0), 0.5)
	battle._cover(me, battle.fighters[4])
	check(not me.out and me.snowman > 5.0 and not battle.over, "the friend plays: only wait")
	friend.at = me.at + Vector2(0.9, 0)
	for i in 75:
		battle.step(STEP)
	check(me.playing(), "a friend beside it digs it out quickly")
	battle._cover(me, battle.fighters[4])
	battle._cover(friend, battle.fighters[4])
	battle.step(STEP)
	check(me.out and friend.out and battle.over and battle.ranking().find(0) == 4, "both down: out")
	battle.close()


## Only the computer plays, on all maps.
func _whole() -> void:
	for turn in 5:
		var all: Array = _catalog.THROWS.keys()
		var from := turn * 10
		var battle := _battle(_arena.lands()[turn], "pair" if turn % 2 else "last", all.slice(from) + all.slice(0, from), turn, false)
		while not battle.over and battle.time < 200.0:
			battle.step(STEP)
		var broken: int = battle.royal.crates.filter(func(one: Object) -> bool: return not one.alive).size()
		check(battle.over and battle.time < 190.0, "a round ends by itself: %d s, %d crates" % [battle.time, broken])
		check(broken >= 3, "the computer opens crates")
		var rank: Array = battle.ranking()
		check(rank.size() == (5 if turn % 2 else 10) and rank[0] == battle.winner, "everybody has a place")
		battle.close()


func _saving() -> void:
	save.battle.day = {"day": save.date(), "who": "kaniek", "left": 0}
	for mode: String in ["last", "pair"]:
		var how: Dictionary = _catalog.BATTLE_MODES[mode]
		var least := 999
		for place in how.teams:
			var coins: int = save.coins
			var result: Dictionary = save.hunt_over("kaniek", mode, place, 0, 0)
			check(result.coins > 0 and save.coins > coins and result.place == place, "%s: coins for place %d" % [mode, place + 1])
			least = mini(least, result.coins)
		check(least >= 30, "%s: nobody goes home with nothing" % mode)
		check(FileAccess.file_exists("res://assets/ui/battle_play_%s.jpg.import" % mode), "a picture for the card")


func _pictures() -> void:
	save.battle.seen = true
	save.battle.pressed = true
	for turn in 5:
		var mode: String = ["last", "pair"][turn % 2]
		save.battle.mode = mode
		save.battle.land = _arena.LANDS[turn]
		change_scene_to_file(game.BATTLE)
		await wait_frames(4)
		var scene := current_scene
		scene.choose(_catalog.THROWS.keys()[turn * 7])
		scene.start(turn)
		scene._age = 9.0
		await wait_frames(3)
		var battle: Object = scene.battle
		var me: Object = battle.fighters[0]
		check(scene._royal != null and scene.hud.score.royal and battle.royal.crates.size() >= 12, "%s: crates and the counter" % mode)
		battle.royal._crack(battle.royal.crates[0], 1)
		battle.royal._crack(battle.royal.crates[0], 9)
		battle.royal._spill(me.at, 3)
		await wait_frames(40)
		check(me.power >= 1, "stars are collected")
		battle.time = 80.0
		me.at = battle.arena.keep(battle.royal.middle + Vector2(battle.royal.radius() + 3.0, 0), 0.5)
		me.safe = 0.0
		await wait_frames(12)
		check(scene.hud.marks.storm > 0.0 or battle.royal.inside(me.at) or not me.playing(), "one sees that it storms")
		if turn == 4:  # home in the middle of it
			scene.go_back()
			await wait_frames(6)
			check(current_scene != scene, "home from the storm")
			return
		for who: Object in battle.fighters:
			if who.team != 0 and turn < 2 or who.team == 0 and turn >= 2:
				battle.royal._out(who)
		for i in 300:
			await process_frame
			if scene.state == "card" and scene.hud._card != null:
				break
		check(scene.state == "card" and (scene.result.place == 0) == (turn < 2), "%s: the card at the end, place %d" % [mode, scene.result.place + 1])
		await wait_frames(20)
