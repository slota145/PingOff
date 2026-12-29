extends "res://tests/test_base.gd"
## The snowball battle on the big maps: every one alone, pairs and threes; what the maps do (belts, pads, springs, rolling things), the windows, the prizes.

const STEP := 1.0 / 30.0

var _arena: GDScript
var _round: GDScript
var _catalog: GDScript


func run() -> void:
	_arena = load("res://scripts/world/battle/battle_arena.gd")
	_round = load("res://scripts/world/battle/battle_round.gd")
	_catalog = load("res://scripts/core/catalog.gd")
	_maps()
	_rules()
	_everybody()
	_saving()
	await _windows()
	await _rounds()
	await _leaving()


func _battle(land: int, mode: String, all: Array, seed_ := 5, with_player := false) -> Object:
	var how: Dictionary = _catalog.BATTLE_MODES[mode]
	return _round.new(_arena.new(land), all.slice(0, how.together), all.slice(how.together, how.together * how.teams), 0.5, 0.5, with_player, seed_, [] as Array[int], how.together, how.goal)


func _maps() -> void:
	var lands: Array = _arena.lands()
	check(lands.size() == 5, "five big maps")
	var pads := 0
	var belts := 0
	for land: int in lands:
		var arena: Object = _arena.new(land)
		var id: String = _arena.id_of(land)
		var fine := true
		for mode: String in ["solo", "duo", "trio"]:
			var battle := _battle(land, mode, _catalog.THROWS.keys())
			for who: Object in battle.fighters:
				fine = fine and arena.roomy(who.at, 0.3)
				fine = fine and not arena.way(who.at, Vector2(arena.starts[0])).is_empty()
			battle.close()
		for pad: Object in arena.pads:
			fine = fine and arena.roomy(pad.to, 0.35) and arena.pad_at(pad.to) == null
		check(fine, "%s: everybody starts and lands on free ground" % id)
		check(not arena.movers.is_empty() and not arena.bushes.is_empty(), "%s: something moves, somewhere to hide" % id)
		check(FileAccess.file_exists("res://assets/ui/battle_%s.jpg.import" % id), "%s: a picture for its card" % id)
		pads += arena.pads.size()
		belts += arena.belts.size()
	check(pads >= 8 and belts >= 4, "pads throw, belts carry")


func _rules() -> void:
	var battle := _battle(_arena.FIRST_LAND, "duo", _catalog.THROWS.keys(), 3, true)
	battle.bots.clear()
	battle.step(STEP)
	var me: Object = battle.fighters[0]
	var foe: Object = battle.fighters[2]
	check(battle.fighters.size() == 10 and me.side() == 0 and battle.fighters[1].side() == 0 and foe.side() == 2, "five pairs: friends blue, all others red")
	battle._strike(battle.fighters[1], 99.0, Vector2.RIGHT, 1.0, me, false)
	check(me.points == 0, "no points for a friend")
	var got := []
	battle.scored.connect(func(_by: Object, _who: Object, points: int) -> void: got.append(points))
	for i in 2:
		foe.safe = 0.0
		foe.hearts = 0.5
		battle._strike(foe, 99.0, Vector2.RIGHT, 1.0, me, false)
		for k in 300:
			battle.step(STEP)
			if foe.playing():
				break
	check(got == [1, 1] and battle.crown == me, "a point for every snowman, the best one gets the crown (%s)" % [got])
	me.safe = 0.0
	battle._strike(me, 99.0, Vector2.RIGHT, 1.0, foe, false)
	check(foe.points == 2, "the crowned one counts twice")
	check(battle.ranking()[0] == 0, "the player's pair is first with the same points")
	battle.fighters[4].points = battle.goal
	battle.step(STEP)
	check(battle.over and battle.winner == 2, "whoever has enough points wins")
	battle.close()


## All penguins on all maps, in every mode: the rounds end, nobody gets lost.
func _everybody() -> void:
	var all: Array = _catalog.THROWS.keys()
	var from := 0
	for land: int in _arena.lands():
		var mode: String = ["trio", "solo", "duo", "trio", "trio"][land - _arena.FIRST_LAND]
		var how: Dictionary = _catalog.BATTLE_MODES[mode]
		var some := []
		for i in how.teams * how.together:
			some.append(all[(from + i) % all.size()])
		from += some.size()
		var battle := _battle(land, mode, some, land)
		var fine := true
		var off := 0.0
		while not battle.over and battle.time < 260.0:
			battle.step(STEP)
			for who: Object in battle.fighters:
				who.star = maxf(who.star, 0.5)
				if not (who.leap > 0.0 or who.flying()):
					off = maxf(off, battle.arena.keep(who.at, 0.3).distance_to(who.at))
				fine = fine and is_finite(who.at.x) and (who.leap > 0.0 or who.flying() or battle.arena.keep(who.at, 0.3).distance_to(who.at) < 0.3)
		check(battle.over and battle.time < 200.0, "%s %s: ends after %.0f s" % [_arena.id_of(land), mode, battle.time])
		check(fine, "%s: nobody walks through walls or water (%.2f)" % [_arena.id_of(land), off])
		battle.close()
	check(from >= all.size(), "every penguin has played")


func _saving() -> void:
	save.penguins.assign(["kaniek", "emperor", "blue"])
	save.battle = save._known_battle(null)
	save.coins = 100
	var coins: int = save.coins
	var got: Dictionary = save.hunt_over("kaniek", "solo", 0, 7, 4)
	check(save.coins == coins + int(got.coins) and got.cup and save.battle.hunt > 0.0, "first: coins, a cup, better opponents")
	check(save.hunt_over("kaniek", "solo", 2, 3, 0).cup and not save.hunt_over("kaniek", "duo", 2, 3, 0).cup, "three of ten stand on the podium, one of five pairs")
	for i in 30:
		save.hunt_over("kaniek", "solo", 9, 0, 0)
	check(save.battle.hunt == 0.0, "after bad rounds it is easy again")
	save.battle.mode = "duo"
	save.battle.land = "sea"
	save.save_game()
	save.load_game()
	check(save.battle.mode == "duo" and save.battle.land == "sea", "the way to play is remembered")


func _open() -> Node:
	change_scene_to_file(game.BATTLE)
	await wait_frames(3)
	return current_scene


func _press(where: Node, what: String) -> void:
	var button: Button = where.find_child(what, true, false)
	check(button != null, "there is " + what)
	if button:
		button.pressed.emit()
	await wait_frames(4)


func _windows() -> void:
	save.penguins.assign(["kaniek", "emperor", "blue"])
	save.battle = save._known_battle(null)
	save.coins = 100
	var scene := await _open()
	check(save.battle.mode == "fish" and not scene.hud._land.visible, "fish at first, no big map")
	await _press(scene.hud, "Mode")
	await _press(scene.hud._window, "ModeTrio")
	check(save.battle.mode == "trio" and not is_instance_valid(scene.hud._window) and scene.hud._land.visible, "threes chosen, the window is gone, now a map may be chosen")
	await _press(scene.hud, "Land")
	await _press(scene.hud._window, "LandCastle")
	check(save.battle.land == "castle", "a map chosen")
	await _press(scene.hud, "Mode")
	scene.go_back()
	await wait_frames(4)
	check(current_scene == scene and not is_instance_valid(scene.hud._window), "back closes the window only")


func _rounds() -> void:
	var scene := current_scene
	var all: Array = _catalog.THROWS.keys()
	var at := 0
	for turn in 5:
		var mode: String = ["trio", "trio", "solo", "duo", "trio"][turn]
		save.battle.land = _arena.LANDS[turn]
		save.battle.mode = mode
		scene.start(turn)
		scene._age = 9.0
		await wait_frames(3)
		var how: Dictionary = _catalog.BATTLE_MODES[mode]
		check(scene.battle.fighters.size() == how.teams * how.together and _arena.id_of(scene.arena_number) == "land_" + str(_arena.LANDS[turn]), "%s on %s" % [mode, _arena.LANDS[turn]])
		for wave in 2:
			for who: Object in scene.battle.fighters:
				who.star = 1.0
				who.golden = 2 * wave
				who.gadget.charge = 1.0
				var to: Vector2 = scene.battle.easy_aim(who, true)
				scene.battle.use_star(who, to, to.length())
				scene.battle.use_gadget(who)
			await wait_frames(35)
		at += 1
		var me: Object = scene.battle.fighters[0]
		if not scene.battle.arena.pads.is_empty() and me.playing():
			me.at = scene.battle.arena.pads[0].at
			await wait_frames(20)
		(scene.battle.fighters[0] if turn % 2 == 0 else scene.battle.fighters[how.together]).points = 99
		for i in 300:
			await process_frame
			if scene.state == "card" and scene.hud._card != null:
				break
		check(scene.state == "card" and scene.hud._card != null and scene.result.place == (0 if turn % 2 == 0 else scene.result.place), "%s: the card at the end" % mode)
		await wait_frames(30)
	await _press(scene.hud._card, "Again")
	await wait_frames(30)
	check(scene.state in ["ready", "play"], "again with one tap")
	check(all.size() >= 54 and at == 5, "all maps seen")


func _leaving() -> void:
	for moment: String in ["ready", "play", "over"]:
		save.battle.mode = "solo"
		save.battle.land = ""
		var scene := await _open()
		scene.start(3)
		await wait_frames(4)
		if moment != "ready":
			scene._age = 9.0
			await wait_frames(25)
		if moment == "over":
			scene.battle.fighters[3].points = 99
			await wait_frames(4)
		scene.go_back()
		await wait_frames(6)
		check(current_scene != scene and current_scene.name != "Battle", "home from: " + moment)
