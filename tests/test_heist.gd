extends "res://tests/test_base.gd"
## Smash the safe: where the safes stand, every penguin can hit them, who wins, the time, coins, the arrows, whole rounds with pictures.

const STEP := 1.0 / 30.0

var _arena: GDScript
var _round: GDScript
var _catalog: GDScript


func run() -> void:
	_arena = load("res://scripts/world/battle/battle_arena.gd")
	_round = load("res://scripts/world/battle/battle_round.gd")
	_catalog = load("res://scripts/core/catalog.gd")
	_places()
	_everybody()
	_rules()
	_time()
	_whole()
	_saving()
	await _window()
	await _pictures()


func _battle(arena: int, all: Array, seed_ := 5, with_player := true) -> Object:
	return _round.new(_arena.new(arena), all.slice(0, 3), all.slice(3, 6), 0.5, 0.5, with_player, seed_, [] as Array[int], 0, int(_catalog.BATTLE_MODES.safe.goal))


func _quiet(first := "kaniek") -> Object:
	var battle := _battle(1, [first] + _catalog.THROWS.keys().filter(func(id: String) -> bool: return id != first))
	battle.bots.clear()
	return battle


func _places() -> void:
	for number: int in _arena.numbers():
		var free: Object = _arena.new(number)
		var battle := _battle(number, _catalog.THROWS.keys())
		var a: Object = battle.heist.safes[0]
		var b: Object = battle.heist.safes[1]
		check(a.at.x < -5.0 and is_equal_approx(a.at.x, -b.at.x) and is_equal_approx(a.at.y, b.at.y), "arena %d: one safe on each side" % number)
		check(free.roomy(a.at, 1.6) and free.roomy(b.at, 1.6), "with room around it")
		check(not battle.arena.roomy(a.at, 0.4), "nobody walks through it")
		var way: PackedVector2Array = battle.arena.way(battle.fighters[0].at, b.at + Vector2(-2.4, 0))
		check(way.size() > 1 and way[way.size() - 1].distance_to(b.at) < 3.4, "there is a way to it")
		check(battle.fighters[0].side() == 0 and battle.fighters[3].side() == 2, "friends blue, the others red")
		battle.close()


func _everybody() -> void:
	var cannot := PackedStringArray()
	for species: String in _catalog.THROWS:
		var battle := _quiet(species)
		var me: Object = battle.fighters[0]
		var safe: Object = battle.heist.safes[1]
		me.at = battle.arena.keep(safe.at + Vector2(-1.5, 0), 0.45)
		for who: Object in battle.fighters.slice(3):
			who.at = Vector2(who.index - 4, -5.0)
		for i in 60:
			var to: Vector2 = battle.easy_aim(me)
			battle.throw(me, to, to.length())
			battle.step(STEP)
			if me.cracks > 0:
				break
		if safe.health >= battle.heist.STRONG or battle.heist.safes[0].health < battle.heist.STRONG:
			cannot.append(species)
		battle.close()
	check(cannot.is_empty(), "a tap is enough to hit the safe, not: " + ", ".join(cannot))


func _rules() -> void:
	var battle := _quiet()
	var me: Object = battle.fighters[0]
	var heist: Object = battle.heist
	heist._hurt(heist.safes[1], 20.0, me)
	check(not battle.over and heist.safes[1].in_danger() and me.cracks == 1, "nearly broken")
	me.health = 1.0
	battle._jump_out(me.at, me.at, 0.1, 1.0)
	for i in 12:
		battle.step(STEP)
	check(me.fish == 0 and me.taken == 1 and me.health > 1.5, "a fish is a snack here")
	heist._hurt(heist.safes[1], 20.0, me)
	check(battle.over and battle.winner == 0, "whoever breaks the safe wins")
	battle.close()
	battle = _quiet()
	battle.heist._hurt(battle.heist.safes[0], 99.0, battle.fighters[3])
	check(battle.over and battle.winner == 1, "or loses it")
	battle.close()
	var easy: Object = _round.new(_arena.new(1), ["kaniek", "blue", "ola"], ["olek", "gentoo", "dino"], 0.05, 0.4, true, 3, [] as Array[int], 0, -1)
	check(easy.heist.kind < 0.7, "on easy levels the own safe lasts longer")
	easy.close()


func _time() -> void:
	var battle := _quiet()
	battle.time = 101.0
	battle.step(STEP)
	check(battle.overtime and not battle.over, "both the same: the next hit decides")
	battle.heist._hurt(battle.heist.safes[1], 1.0, battle.fighters[0])
	battle.step(STEP)
	check(battle.over and battle.winner == 0, "it did")
	battle.close()


func _whole() -> void:
	var burst := 0
	for turn in 6:
		var all: Array = _catalog.THROWS.keys()
		var battle := _battle(1 + turn % 3, all.slice(turn * 8) + all.slice(0, turn * 8), turn, false)
		while not battle.over and battle.time < 160.0:
			battle.step(STEP)
		check(battle.over, "a round ends by itself: %d s, safes %d%% and %d%%" % [battle.time, 100.0 * battle.heist.safes[0].part(), 100.0 * battle.heist.safes[1].part()])
		burst += int(battle.heist.safes[battle.winner ^ 1].health <= 0.0)
		battle.close()
	check(burst >= 2, "safes do burst: %d of 6" % burst)


func _saving() -> void:
	save.battle.day = {"day": save.date(), "who": "kaniek", "left": 0}
	var few: Dictionary = save.battle_over("kaniek", true, 0, 0)
	save.battle.day = {"day": save.date(), "who": few.get("who", "kaniek"), "left": 0}
	var plain: Dictionary = save.battle_over("kaniek", true, 0, 0)
	var more: Dictionary = save.battle_over("kaniek", true, 0, 500)
	check(int(more.coins) - int(more.gives.get("coins", 0)) - int(plain.coins) + int(plain.gives.get("coins", 0)) == _catalog.BATTLE_CRACKS, "hits are paid, up to a limit")
	check(save._known_battle({"mode": "safe"}).mode == "safe", "the choice is kept")


func _window() -> void:
	save.battle.seen = true
	save.battle.pressed = true
	for wide: int in [1280, 1600]:  # also a short phone
		root.size = Vector2i(wide, 720)
		change_scene_to_file(game.BATTLE)
		await wait_frames(4)
		current_scene.hud._open("mode")
		await wait_frames(4)
		var fine := true
		var count := 0
		for card: Button in current_scene.hud._window.find_children("Mode*", "Button", true, false):
			count += 1
			fine = fine and root.get_visible_rect().encloses(card.get_global_rect())
		check(fine and count == _catalog.BATTLE_MODES.size(), "all %d ways to play fit on a screen %d wide" % [count, wide])
		current_scene.hud.close_window()


func _pictures() -> void:
	for turn in 3:
		save.battle.mode = "safe"
		change_scene_to_file(game.BATTLE)
		await wait_frames(4)
		var scene := current_scene
		scene.choose(_catalog.THROWS.keys()[turn * 9])
		scene.start(turn)
		scene._age = 9.0
		await wait_frames(4)
		var battle: Object = scene.battle
		check(scene._heist != null and scene.hud.score.heist and scene.hud.marks.battle == battle, "the safes are there")
		check(scene.hud.marks.size.x > 1000.0, "the arrows have the whole screen")
		var me: Object = battle.fighters[0]
		for i in 3:
			battle.heist._hurt(battle.heist.safes[1], 7.0, me)
			battle.heist._hurt(battle.heist.safes[0], 3.0, battle.fighters[3])
			await wait_frames(6)
		check(scene.hud.marks.alarm > 0.0, "the own safe calls for help")
		if turn == 2:
			scene.go_back()
			await wait_frames(6)
			check(current_scene != scene, "home in the middle")
			return
		battle.heist._hurt(battle.heist.safes[1 if turn == 0 else 0], 99.0, battle.fighters[0 if turn == 0 else 3])
		check(scene.state == "over" and scene._heist.burst != null, "burst")
		for i in 300:
			await process_frame
			if scene.state == "card" and scene.hud._card != null:
				break
		check(scene.state == "card" and scene.result.cup == (turn == 0) and scene.result.coins > 0, "the card at the end")
		await wait_frames(20)
		scene.start(9)
		await wait_frames(5)
		check(scene.state == "ready" and scene._heist.burst == null, "and again")
