extends "res://tests/test_base.gd"
## Penguin football: the rules, whole matches, the save and the thumbs on the screen.


func run() -> void:
	_catalog()
	_pitch()
	_ball_and_goals()
	_owning()
	_gifts()
	_supers()
	_matches()
	_saved()
	await _on_screen()


func _round(level := 0.0, where := "snow", seed_ := 7) -> FootballRound:
	var game := FootballRound.new()
	game.set_up(["kaniek", "chick", "rainbow"], ["pirate", "ninja", "husky"], where, level, seed_)
	return game


func _play_on(game: FootballRound, seconds: float) -> void:
	for i in int(seconds * 30.0):
		game.step(1.0 / 30.0)


## Everybody far away in the corners, the ball free in the middle.
func _alone(where := "snow") -> FootballRound:
	var game := _round(0.0, where)
	_play_on(game, FootballRound.KICKOFF + 0.1)
	for who in game.players:
		who.at = Vector2(-7.5 + who.index * 0.9, 5.4)
		who.brain = _Still.new(game, who)
		who.want = Vector2.ZERO
		who.move = Vector2.ZERO
	game.owner = null
	game.ball = Vector2.ZERO
	game.roll = Vector2.ZERO
	return game


class _Still:
	extends FootballBrain

	func think(_delta: float) -> void:
		who.want = Vector2.ZERO


func _catalog() -> void:
	var ok := true
	for species: String in Catalog.RARITY:
		ok = ok and FootballShots.OF.has(species) and FootballShots.KINDS.has(FootballShots.of(species))
	check(ok, "every penguin has its super shot")
	check(Catalog.FOOTBALL_FIELDS.keys().all(func(id: String) -> bool: return FootballRound.THINGS.has(id)), "every stadium has its things")
	for what: String in ["shot", "pass", "slide", "super", "boot", "fish", "big", "freeze", "cup"]:
		ok = ok and ResourceLoader.exists("res://assets/ui/football_%s.png" % what)
	for what: String in ["gift", "bumper", "strip", "cup", "ball"]:
		ok = ok and ResourceLoader.exists("res://assets/models/football/%s.glb" % what)
	for id: String in Catalog.FOOTBALL_FIELDS:
		ok = ok and ResourceLoader.exists("res://assets/models/football/stadium_%s.glb" % id) and FileAccess.file_exists("res://assets/models/football/stadium_%s.json" % id)
	check(ok, "all pictures and models are there")


func _pitch() -> void:
	var ok := true
	for i in 400:
		var at := Vector2(randf_range(-16, 16), randf_range(-10, 10))
		var kept: Vector2 = FootballPitch.keep(at, 0.33)[0]
		ok = ok and absf(kept.x) <= FootballPitch.LONG - 0.32 and absf(kept.y) <= FootballPitch.WIDE - 0.32 and kept.distance_to(FootballPitch.keep(kept, 0.33)[0]) < 0.001
		kept = FootballPitch.keep(at, 0.33, true)[0]
		ok = ok and absf(kept.x) <= FootballPitch.LONG + FootballPitch.DEEP
	check(ok, "nothing leaves the pitch")


func _ball_and_goals() -> void:
	var game := _alone()
	var got := []
	game.scored.connect(func(team: int, _by: FootballPlayer, _s: String) -> void: got.append(team))
	game.keeper_frozen[1] = 99.0
	game.ball = Vector2(8.0, 0.5)
	game.roll = Vector2(14.0, 0.0)
	_play_on(game, 0.5)
	check(got == [0] and game.goals == [1, 0] and game.phase == "goal", "a ball over the line is a goal")
	_play_on(game, FootballRound.CELEBRATE + 0.1)
	check(game.phase == "kickoff" and game.ball == Vector2.ZERO, "a new kick-off after the celebration")
	game = _alone()
	game.ball = Vector2(8.0, 3.5)
	game.roll = Vector2(14.0, 0.0)
	_play_on(game, 1.0)
	check(game.goals == [0, 0] and game.roll.x < 0.0, "beside the goal it comes back from the wall")
	game = _alone("candy")
	var bumps := [0]
	game.bumped.connect(func(_n: int) -> void: bumps[0] += 1)
	game.ball = Vector2(-3.0, -3.3)
	game.roll = Vector2(8.0, 0.0)
	_play_on(game, 0.6)
	check(bumps[0] > 0 and game.roll.x < 0.0, "a bumper sends it back")


func _owning() -> void:
	var game := _alone()
	var me := game.me()
	check(me.team == 0 and game.players.filter(func(one: FootballPlayer) -> bool: return one.human).size() == 1, "the thumbs hold exactly one of ours")
	me.at = Vector2(-0.5, 0)
	_play_on(game, 0.2)
	check(game.owner == me, "the ball is taken by walking to it")
	var mate := game.players[1] if me != game.players[1] else game.players[0]
	mate.at = me.at + Vector2(0, 4)
	me.want = Vector2(0, 1)
	me.give = true
	game.step(1.0 / 30.0)
	check(game.owner == null and game.aimed == mate and mate.human == false, "a pass goes where the stick points")
	_play_on(game, 1.2)
	check(game.owner == mate and mate.human, "the thumbs go along with the ball")
	# an opponent beside us picks the ball away, but never knocks us over
	var foe := game.players[3]
	mate.safe = 0.0
	foe.at = game.ball + Vector2(0.3, 0)
	foe.sliding = 0.4
	foe.yaw = -PI / 2.0
	game.step(1.0 / 30.0)
	check(game.owner == foe and mate.down <= 0.0, "a slide takes the ball, the player's penguin stays on its feet")
	me = game.me()
	me.at = foe.at + Vector2(-1.4, 0)
	foe.safe = 0.0
	me.kick = true
	_play_on(game, 0.4)
	check(game.owner and game.owner.team == 0 and foe.down > 0.0, "our slide brings it back")
	var shots := []
	game.kicked.connect(func(_w: FootballPlayer, what: String) -> void: shots.append(what))
	game.owner.kick = true
	game.step(1.0 / 30.0)
	check(shots == ["shot"] and game.roll.x > 8.0, "a shot flies at the other goal")


func _gifts() -> void:
	for what in FootballRound.GIFTS:
		var game := _alone()
		var me := game.me()
		game.gifts.append({"id": 1, "at": me.at, "what": what, "left": 9.0})
		game.step(1.0 / 30.0)
		var ok := false
		match what:
			"boot": ok = me.quick > 5.0
			"fish": ok = game.puddles.size() == 3 and game.puddles[0].team == 0
			"big": ok = game.big > 7.0
			"freeze": ok = game.players[4].frozen > 2.0 and game.keeper_frozen[1] > 2.0
		check(ok and game.gifts.is_empty(), "gift: " + what)
	var game := _alone()
	game.gifts.append({"id": 1, "at": game.players[4].at, "what": "freeze", "left": 9.0})
	game.players[4].at.y -= 0.01
	for who in game.players:
		if who.team == 0:
			who.at.x = -9.0 + who.index
			who.at.y = -3.0
	game.step(1.0 / 30.0)
	check(game.me().frozen <= 0.0, "nobody freezes the player")


func _supers() -> void:
	var ok := true
	for kind: String in FootballShots.KINDS:
		for species: String in FootballShots.OF:
			if FootballShots.OF[species] != kind:
				continue
			var game := _alone()
			var me := game.me()
			me.species = species
			me.at = Vector2(-4, 2)
			game.owner = me
			game.ball = me.at
			game.charge[0] = 1.0
			me.star = true
			game.step(1.0 / 30.0)
			ok = ok and game.phase == "windup" and game.charge[0] == 0.0
			_play_on(game, FootballRound.WINDUP + 0.1)
			var seen: bool = game.flight.get("kind", "") == kind
			_play_on(game, 2.6)
			ok = ok and seen and game.flight.is_empty() and game.ball.is_finite()
			break
	check(ok, "all super shots fly and arrive")


func _matches() -> void:
	var ok := true
	var longest := 0.0
	for i in 8:
		var game := _round(i / 7.0, ["snow", "aurora", "candy", "pirate"][i % 4], 40 + i)
		var time := 0.0
		while game.phase != "over" and time < 400.0:
			game.me().brain.think(1.0 / 30.0)
			game.step(1.0 / 30.0)
			time += 1.0 / 30.0
			ok = ok and game.ball.is_finite() and absf(game.ball.x) < 12.0 and absf(game.ball.y) < 6.1
			ok = ok and game.players.all(func(one: FootballPlayer) -> bool: return absf(one.at.x) < 10.0 and absf(one.at.y) < 6.0)
			ok = ok and game.me().down <= 0.0 and game.me().frozen <= 0.0
		longest = maxf(longest, time)
		ok = ok and game.goals[0] != game.goals[1]
	check(ok, "whole matches: everything stays on the pitch, one team wins")
	check(longest < 300.0, "a match ends in time (%.0f s)" % longest)


func _saved() -> void:
	var known: Dictionary = save._known_football({"level": 5, "cup": 77, "fields": ["moon", "candy"], "mates": "x", "wins": -3})
	check(known.level == 1.0 and known.cup == Catalog.FOOTBALL_CUP - 1 and known.fields == ["candy"] and known.mates == [] and known.wins == 0, "nonsense in the save is put right")
	var before: Dictionary = save.football.duplicate(true)
	var coins: int = save.coins
	save.football = save._known_football(null)
	var got: Dictionary = save.football_over(true, 2)
	check(got.coins == Catalog.FOOTBALL_COINS[0] + 2 * Catalog.FOOTBALL_GOAL and save.coins == coins + got.coins and save.football.cup == 1 and not got.cup, "coins for the win and the goals")
	save.football_over(false, 0)
	check(save.football.cup == 1, "a lost match takes nothing away")
	save.football_over(true, 0)
	got = save.football_over(true, 0)
	check(got.cup and save.football.cups == 1 and save.football.cup == 0 and save.game_score("football") == 1, "three wins make a cup")
	save.coins = 100
	check(not save.buy_football_field("candy") and not save.football_open("candy"), "too few coins for a stadium")
	save.coins = 500
	check(save.buy_football_field("candy") and save.football_open("candy") and save.coins == 500 - Catalog.FOOTBALL_FIELDS["candy"], "a stadium is bought")
	save.football = before
	save.coins = coins


func _touch(finger: int, at: Vector2, down: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = finger
	event.position = root.get_final_transform() * at
	event.pressed = down
	Input.parse_input_event(event)


func _drag(finger: int, at: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.index = finger
	event.position = root.get_final_transform() * at
	Input.parse_input_event(event)


func _on_screen() -> void:
	for one: String in ["kaniek", "chick", "king", "rainbow"]:
		if not one in save.penguins:
			save.penguins.append(one)
	change_scene_to_file("res://scenes/football.tscn")
	await wait_frames(4)
	var match_: Node = current_scene
	check(match_.state == "choose" and match_.team.size() == 3 and match_.actors.size() == 6, "three penguins stand ready")
	await pick_penguin(match_.hud, match_.hud._picks[0], "king")
	check(match_.team[0] == "king" and match_.actors[0].penguin.species == "king", "another penguin from the list")
	await pick_penguin(match_.hud, match_.hud._picks[1], "king")
	check(match_.team[1] == "king" and match_.team[0] != "king", "two of the team change places")
	for id: String in Catalog.FOOTBALL_FIELDS:
		match_.choose_field(id)
		await wait_frames(4)
		check(match_.field == id, "stadium " + id)
	save.coins = 0
	match_.hud.go_pressed.emit()
	check(match_.state == "choose", "no match in a stadium that is not bought")
	match_.choose_field("aurora")
	await wait_frames(2)
	match_.start(5)
	await wait_frames(60)
	check(match_.game.phase == "play", "the match has begun")
	var pad: Control = match_.hud.pad
	var there: Transform2D = pad.get_global_transform_with_canvas()
	var me: FootballPlayer = match_.game.me()
	var from := me.at
	_touch(1, there * Vector2(170, pad.size.y - 160), true)
	_drag(1, there * Vector2(170, pad.size.y - 250))
	await wait_frames(12)
	check(match_.game.me().at.y < from.y - 0.4 or match_.game.me() != me, "the stick walks")
	_touch(1, there * Vector2(170, pad.size.y - 250), false)
	me = match_.game.me()
	match_.game._take(me)
	await wait_frames(2)
	check(pad.big == "shot" and pad.small, "with the ball: shoot and pass")
	_touch(2, there * pad.small_at(), true)
	_touch(2, there * pad.small_at(), false)
	await wait_frames(3)
	check(match_.game.owner != me, "the small button passes")
	match_.game.charge[0] = 1.0
	me = match_.game.me()
	match_.game._take(me)
	await wait_frames(2)
	check(pad.big == "super", "the big button is golden")
	_touch(3, there * pad.big_at(), true)
	_touch(3, there * pad.big_at(), false)
	await wait_frames(3)
	check(match_.game.phase == "windup", "a super shot")
	match_.robot = true
	for i in 200:
		await wait_frames(1)
	match_.game.left = 0.01
	match_.game.goals[0] = 3
	match_.game.goals[1] = 1
	save.football.cup = Catalog.FOOTBALL_CUP - 1
	for i in 260:
		await wait_frames(1)
	check(match_.state == "card" and match_.result.cup and save.coins > 0, "the end: coins and the cup")
	match_.go_back()
	await wait_frames(6)
	check(current_scene != match_, "back to the island")
