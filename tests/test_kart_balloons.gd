extends "res://tests/test_base.gd"
## The balloon battle: arenas, rules, the computer, saving and the whole scene.

const WHO: Array[String] = ["kaniek", "chick", "king", "ninja", "bee", "olek", "ola", "gentoo"]
const CARS: Array[String] = ["red", "fish", "egg", "bath", "dino", "donut", "fire", "royal"]


func run() -> void:
	_arenas()
	_powers()
	for id: String in Catalog.KART_ARENAS:
		_whole(id)
	_teams()
	_saved()
	await _scene()


func _new(arena := "snow", teams := false, level := 0.4, seed_ := 5) -> KartMelee:
	var game := KartMelee.new(KartArena.new(arena), WHO, CARS, level, teams, seed_)
	game.start()
	return game


func _arenas() -> void:
	check(KartArena.ids().size() == Catalog.KART_ARENAS.size(), "every arena is in the shop")
	for id: String in Catalog.KART_ARENAS:
		var arena := KartArena.new(id)
		check(arena.starts.size() == 8 and arena.boxes.size() >= 10 and arena.coins.size() >= 20, "%s: places, presents, coins" % id)
		var free := true
		for at in arena.boxes + arena.coins:
			free = free and arena.push_out(at, 0.6, arena.height(at)).distance_to(at) < 0.5
		for from in arena.starts:
			free = free and arena.push_out(Vector2(from.x, from.y), 1.0, arena.height(Vector2(from.x, from.y))).distance_to(Vector2(from.x, from.y)) < 0.1
		check(free, "%s: nothing lies inside a wall" % id)
		check(ResourceLoader.exists("res://assets/models/kart/arena_%s.glb" % id) and ResourceLoader.exists("res://assets/ui/kart_arena_%s.jpg" % id), "%s: model and picture" % id)


## Two karts nose to nose on free ground, all others far away.
func _duel(game: KartMelee) -> KartFighter:
	var other := game.fighters[1]
	for i in range(2, 8):
		game.fighters[i].safe = 99.0
	game.me.at = Vector2(0, 33)
	game.me.turn = PI / 2.0
	game.me.way = PI / 2.0
	other.at = Vector2(9, 32)
	other.turn = PI / 2.0
	for who: KartFighter in [game.me, other]:
		who.high = game.arena.height(who.at)
	return other


func _powers() -> void:
	var game := _new("space")
	var popped := []
	game.popped.connect(func(who: KartFighter, by: KartFighter, how: String) -> void: popped.append([who, by, how]))
	var fresh := []
	game.refilled.connect(func(who: KartFighter) -> void: fresh.append(who))
	var other := _duel(game)
	check(game.target(game.me) == other, "the one in front is aimed at")
	game.me.power = "snowball"
	game.me.balls = 3
	game.press(game.me)
	check(game.me.balls == 2 and game.me.power == "snowball" and game.shots.size() == 1, "one of three snowballs is thrown")
	for i in 30:
		game._fly(1.0 / 30.0)
	check(popped.size() == 1 and popped[0][0] == other and popped[0][1] == game.me and other.balloons == 2 and game.me.points == 1, "a snowball pops a balloon and that is a point")
	game._strike(other, game.me, "ram")
	check(other.balloons == 2, "nobody loses two at once")
	other.safe = 0.0
	other.bubble = 3.0
	game._strike(other, game.me, "ram")
	check(other.balloons == 2 and other.bubble == 0.0, "a bubble saves the balloon")
	for i in 2:
		other.safe = 0.0
		game._strike(other, game.me, "ram")
	check(other.balloons == 0 and other.fresh > 0.0 and game.me.points == 3, "the last balloon is gone")
	for i in 60:
		game._move(other, 1.0 / 30.0)
	check(other.balloons == 3 and fresh == [other], "three new balloons come by themselves")
	game.me.safe = 0.0
	game.me.speed = 15.0
	game._strike(game.me, other, "snowball")
	check(game.me.spun == 0.0 and game.me.speed == 15.0 and game.me.balloons == 2, "nothing stops the player")
	other.points = 9
	game.rank()
	check(other.place == 1 and game.me.place == 2, "most points win")
	other.points = game.me.points
	game.rank()
	check(game.me.place == 1, "a draw goes to the player")
	game.me.power = ""
	var horn := [0]
	game.honked.connect(func(_who: KartFighter) -> void: horn[0] += 1)
	game.press(game.me)
	check(horn[0] == 1, "without a power there is the horn")


## A whole battle played by the computer: nobody leaves the arena or stands still.
func _whole(id: String) -> void:
	var game := _new(id, false, 0.4, 11)
	game.me.skill = 0.5
	var inside := true
	var still := 0
	var before: Array[Vector2] = []
	var steps := 0
	while not game.over and steps < 4000:
		KartHunter.think(game, game.me, 1.0 / 30.0)
		game.step(1.0 / 30.0)
		steps += 1
		for who in game.fighters:
			inside = inside and is_finite(who.at.x) and who.at.length() < game.arena.radius + 1.0 and who.high >= game.arena.height(who.at) - 0.01
		if steps % 90 == 0:
			for who in game.fighters:
				if before.size() == 8 and before[who.index].distance_to(who.at) < 0.8:
					still += 1
			before.clear()
			for who in game.fighters:
				before.append(who.at)
	var all := 0
	for who in game.fighters:
		all += who.points
	check(game.over and inside, "%s: a battle ends and everybody stays inside" % id)
	check(still <= 6, "%s: hardly anybody gets stuck (%d)" % [id, still])
	check(all >= 12 and game.me.points > 0, "%s: balloons pop (%d, player %d)" % [id, all, game.me.points])


func _teams() -> void:
	var game := _new("snow", true)
	var other := _duel(game)
	check(not game.friends(game.me, other) and game.friends(game.me, game.fighters[2]), "two teams of four")
	other.at = Vector2(200, 200)
	game.fighters[2].at = Vector2(9, 32)
	game.fighters[2].safe = 0.0
	check(game.target(game.me) != game.fighters[2], "friends are not aimed at")
	game.fighters[2].points = 4
	other.points = 3
	game.rank()
	check(game.points_of(0) == 4 and game.me.place == 1 and other.place == 2, "points of a team count together")


func _saved() -> void:
	save.kart = save._known_kart(null)
	save.coins = 85
	check(save.arena_open("snow") and not save.arena_open("room"), "the snowman's arena is free")
	check(save.buy_arena("room") and save.arena_open("room") and save.coins == 5 and not save.buy_arena("dino"), "arenas cost coins")
	var result: Dictionary = save.balloons_over("snow", 1, false, 9, 6)
	check(result.best and result.coins == Catalog.KART_COINS[0] + 6 and save.kart.balloons.best.snow == 1 and save.kart.balloons.popped == 9, "a win is saved")
	result = save.balloons_over("room", 2, true, 3, 0)
	check(result.coins == Catalog.BALLOON_TEAM_COINS[1] and not save.kart.balloons.best.has("room"), "a team has no place")
	var again: Dictionary = save._known_kart(JSON.parse_string(JSON.stringify(save.kart)))
	check(JSON.stringify(again.balloons, "", true) == JSON.stringify(save.kart.balloons, "", true), "the battle survives saving")
	check(save._known_kart({"balloons": {"arenas": ["x", 4], "best": {"snow": 99}, "level": "a"}}).balloons.arenas.is_empty(), "odd saves do no harm")


func _scene() -> void:
	save.coins = 500
	save.kart.balloons.teams = false
	change_scene_to_file("res://scenes/kart_balloons.tscn")
	await wait_frames(6)
	var scene: Node = current_scene
	check(scene.state == "choose" and scene.actors.size() == 8, "eight karts wait")
	var button := scene.hud.find_child("Teams", true, false) as Button
	button.pressed.emit()
	check(save.kart.balloons.teams and scene.game.teams and scene.actors[2].color == scene.actors[0].color and scene.actors[1].color != scene.actors[0].color, "teams: friends blue, the others red")
	button.pressed.emit()
	check(not scene.game.teams, "and back")
	scene.hud.open_tracks()
	await wait_frames(3)
	var cards: Node = scene.hud._window.find_child("Grid", true, false)
	check(cards.get_child_count() == Catalog.KART_ARENAS.size(), "all arenas are in one window")
	(cards.get_node("dino") as Button).pressed.emit()
	await wait_frames(2)
	check(scene.where == "dino", "a tap takes the arena")
	await wait_frames(3)
	scene.start()
	check(scene.state == "choose" and save.arena_open("dino") and save.coins < 500, "a new arena is bought first")
	scene.robot = true
	scene.start()
	for i in 600:
		await process_frame
		if scene.state == "run":
			break
	check(scene.state == "run", "the lamps let them go")
	await wait_frames(40)
	var foe: Object = scene.game.fighters[3]
	foe.safe = 0.0
	foe.bubble = 0.0
	var had: int = foe.balloons
	scene.game._strike(foe, scene.me, "ram")
	await wait_frames(2)
	check(foe.balloons == had - 1 and scene.actors[3]._seen == foe.balloons and not scene.actors[3]._balloons[foe.balloons].visible, "a popped balloon is gone from the kart")
	for what: String in ["snowball", "fish", "chili", "giant", "rainbow", "bubble"]:
		scene.me.power = what
		scene.me.balls = 1
		scene.press()
		await wait_frames(4)
	check(scene.me.power == "", "all powers work in the picture")
	scene.game.left = 0.05
	for i in 600:
		await process_frame
		if scene.state != "run":
			break
	check(scene.state == "finish" and scene._banked and save.kart.races > 0, "the end is saved at once")
	for i in 900:
		await process_frame
		if scene.state == "card" and scene.hud.find_child("Again", true, false):
			break
	check(scene.hud.find_child("Again", true, false) != null, "the podium offers another battle")
	scene.go_back()
	await wait_frames(8)
	check(current_scene.scene_file_path.ends_with("kart.tscn"), "home leads to the karts")
	var party := current_scene.hud.find_child("Balloons", true, false) as Button
	check(party != null, "there is a card for the battle")
	party.pressed.emit()
	await wait_frames(8)
	check(current_scene.scene_file_path.ends_with("kart_balloons.tscn"), "the card leads to the battle")
