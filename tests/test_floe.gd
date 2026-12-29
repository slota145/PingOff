extends "res://tests/test_base.gd"
## The last one on the floe: the island, the rules, whole rounds without a picture, a round on the screen with fingers, the saved game.


func run() -> void:
	_island()
	_guns()
	_aiming()
	_ways()
	_water()
	_friends()
	_threes()
	_fun()
	_sledges()
	_rounds()
	_saved()
	await _on_screen()


func _round(level := 0.1, seed_ := 1, pals := 2) -> FloeRound:
	var who: Array[String] = []
	who.assign(Catalog.RARITY.keys().slice(0, FloeRound.TEAMS[pals] * pals))
	return FloeRound.new(who, level, seed_, "last", "", pals)


## Everybody stands on the snow, nobody thinks.
func _landed(game: FloeRound) -> void:
	for who in game.fighters:
		who.human = true
		who.state = "play"
		who.at = Vector3(-60 + who.index * 3.0, 40, -60)
		who.at.y = -0.4


func _put(game: FloeRound, who: FloeFighter, at: Vector2) -> void:
	who.at = Vector3(at.x, game.land.snow(at), at.y)
	who.floor = true
	who.swims = false


func _island() -> void:
	var land := FloeLand.new()
	var things := FloeLayout.build(land)
	check(land.data.heights.size() == FloeLand.WIDE * FloeLand.LONG, "the island is baked")
	var dry := true
	for id in FloeLand.PLACES:
		dry = dry and (id == "pirate" or land.snow(FloeLand.PLACES[id][0]) > 0.5)
		check(land.place(FloeLand.PLACES[id][0]) == id, "the place %s is where it belongs" % id)
	check(dry, "the places are above the water")
	var stands := true
	for thing in things:
		if not thing.kind in ["ship", "pier", "bridge"] and land.snow(thing.at) < 0.3:
			stands = false
			print("     in the sea: ", thing)
	check(stands, "nothing stands in the sea")
	var game := _round()
	var free := true
	for chest in game.chests:
		var p := Vector2(chest.at.x, chest.at.z)
		for i in land.near(p):
			var solid := land.solids[i]
			if FloeLand._within(solid, p, -0.05) and float(solid.top) > float(chest.at.y) + 0.3 and float(solid.low) < float(chest.at.y) + 0.8:
				free = false
				print("     a chest inside of ", solid.kind, " ", p)
	check(free, "no chest is inside of a wall")
	var easy := game.chests.filter(func(chest: Dictionary) -> bool: return chest.easy)
	check(easy.size() >= game.chests.size() - 4, "nearly all chests can be reached on foot (%d of %d)" % [easy.size(), game.chests.size()])
	var joined := true
	for id in FloeLand.PLACES:
		var to: Vector2 = FloeLand.PLACES[id][0]
		if id == "pirate":
			to = Vector2(-22, 32)
		elif id == "volcano":
			to = Vector2(66, 47)
		var way := game.path(Vector2(-19, -31), to)
		if way.is_empty() or way[-1].distance_to(to) > 5.0:
			joined = false
			print("     no way to ", id)
	check(joined, "one can walk from the town to every place")
	game.close()


func _guns() -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 5
	var kinds := {}
	var best := 0
	for i in 400:
		var one := FloeGuns.roll(random)
		kinds[one.kind] = true
		best += int(one.rarity == 3)
	check(kinds.size() == 9 and best > 5 and best < 60, "all nine launchers turn up, golden ones seldom")
	for kind: String in FloeGuns.KINDS:
		var game := _round()
		_landed(game)
		var me := game.me
		var foe := game.fighters[2]
		_put(game, me, Vector2(-19, -30))
		var far := minf(float(FloeGuns.KINDS[kind].range) * 0.55, 9.0)
		_put(game, foe, Vector2(-19, -30) + Vector2(far, 1))
		if not game.land.sees(me.middle() + Vector3(0, 0.3, 0), foe.middle() + Vector3(0, 0.2, 0)):
			_put(game, foe, Vector2(-19, -30) + Vector2(-far, 1))
		if kind != "hand":
			game.take(me, {"what": "gun", "kind": kind, "rarity": 1})
		me.fire = true
		for i in 240:
			me.target = game.find_target(me, foe.at - me.at, 0.5)
			me.aim = game.lead(me, foe)
			game.step(1.0 / 30.0)
			if foe.state != "play":
				break
		check(foe.life < 100.0 or foe.state != "play", "%s hits somebody standing there (%.0f left)" % [kind, foe.life])
		check(game.friend(me).life == 100.0, "%s does not hurt the friend" % kind)
		game.close()
	var game := _round()
	_landed(game)
	var me := game.me
	for one: Array in [["sling", 0], ["crank", 1], ["fish", 2]]:
		game.take(me, {"what": "gun", "kind": one[0], "rarity": one[1]})
	check(me.bag.size() == 2 and me.launcher() == "fish" and me.bag.any(func(gun: Dictionary) -> bool: return gun.kind == "crank"), "two launchers in the bag, the better ones stay")
	check(not game.useful(me, {"what": "cocoa"}), "a healthy penguin leaves the cocoa")
	me.life = 40.0
	# changing one for another: only the player is asked, and gets it into the hand
	game.loot.clear()
	me.asks = true
	me.state = "play"
	me.at = Vector3(me.at.x, game.land.snow(me.ground_at()), me.at.z)
	game.drop_loot({"what": "gun", "kind": "rod", "rarity": 0}, me.ground_at() + Vector2(0.6, 0.0), me.at.y)
	game.time += 1.0
	game._collect(me)
	var there := game.offer(me)
	check(there > 0 and me.launcher() == "fish", "a common one is offered, not taken by itself")
	check(game.swap(me, there) and me.launcher() == "rod" and me.bag.size() == 2 and game.loot.size() == 1 and game.loot.values()[0].kind == "fish", "changed: the old one lies on the snow")
	check(game.swap(me, game.offer(me)) and me.launcher() == "fish", "and back again")
	check(not game.swap(me, 9999), "nothing there")
	me.at.x += 3.0
	check(game.offer(me) == 0, "too far away")
	me.at.x -= 3.0
	me.asks = false
	game.take(me, {"what": "cocoa"})
	game.take(me, {"what": "shield"})
	check(me.life == 90.0 and me.shield == 50.0, "cocoa warms, the bubble protects")
	game.close()


## The cross in the middle of the screen: a little help, none, and does the ball go where it shows?
func _aiming() -> void:
	for how: String in ["help", "hand"]:
		var hit := {}
		for off: float in [0.0, 1.0, 3.5]:
			var game := _round()
			_landed(game)
			game.wide = FloeAim.WIDE[how]
			var me := game.me
			var foe := game.fighters[2]
			_put(game, me, Vector2(-19, -30))
			_put(game, foe, Vector2(-9, -29))
			if not game.land.sees(me.middle() + Vector3(0, 0.3, 0), foe.middle() + Vector3(0, 0.2, 0)):
				_put(game, foe, Vector2(-29, -29))
			game.take(me, {"what": "gun", "kind": "sling", "rarity": 0})
			var to := foe.middle()
			var side := (to - me.at).cross(Vector3.UP).normalized()
			var eye := me.at + Vector3(0, 1.7, 0) - (to - me.at).normalized() * 4.0 + side * 1.0
			var way := (to + side * off - eye).normalized()
			me.fire = true
			for i in 40:
				me.target = FloeAim.under(game, me, eye, way, how)
				me.aim = game.lead(me, me.target) if how == "help" and me.target else FloeAim.towards(game, me, FloeAim.place(game, me, eye, way))
				game.step(1.0 / 30.0)
			hit[off] = foe.life < 100.0
			game.close()
		check(hit[0.0] and hit[1.0] == (how == "help") and not hit[3.5], "aiming with %s: straight at it, a little beside, far beside %s" % [how, hit])
	var before: String = game.floe_aim()
	game.set_floe_aim("nonsense")
	check(game.floe_aim() == "help", "a little help is the usual way")
	game.set_floe_aim("auto")
	check(game.floe_aim() == "auto", "and can be changed in the options")
	game.set_floe_aim(before)
	var coins := []
	for hard in 3:
		save.floe = save._known_floe({"hard": hard})
		coins.append(save.floe_over(1, 2).coins)
	check(coins == [100, 150, 200], "harder pays more %s" % [coins])
	check(save._known_floe({"rounds": 4}).hard == 1 and save._known_floe(null).hard == 0, "who has played before starts in the middle")


## Walking: up slopes, not through walls, onto small steps, down on the belly, high on the jellyfish.
func _ways() -> void:
	var game := _round()
	_landed(game)
	var me := game.me
	_put(game, me, Vector2(-31, -34.8))
	me.at.x = -35.0
	me.at.z = -39.0
	me.at.y = game.land.snow(me.ground_at())
	me.want = Vector2.RIGHT
	for i in 90:
		game.step(1.0 / 30.0)
	var inside := game.land.near(me.ground_at())
	check(not Array(inside).any(func(i: int) -> bool: return game.land.solids[i].kind == "house" and FloeLand._within(game.land.solids[i], me.ground_at(), 0.0)), "one does not walk through a house")
	_put(game, me, Vector2(-31, -33.5))
	me.at.y += 3.0
	me.move = Vector3.ZERO
	me.floor = false
	me.want = Vector2.ZERO
	var top := 0.0
	for i in 60:
		game.step(1.0 / 30.0)
		top = maxf(top, me.at.y)
	check(me.bounced > 0 and top > game.land.snow(me.ground_at()) + 4.0, "the jellyfish throws one up")
	_put(game, me, Vector2(-1, -7))
	var high := me.at.y
	var slid := false
	me.want = Vector2(-0.7, 0.7)
	for i in 60:
		game.step(1.0 / 30.0)
		slid = slid or me.belly
	check(slid and me.at.y < high - 1.5, "down the mountain on the belly")
	game.close()


## Out of the cold water by oneself.
func _water() -> void:
	var ok := 0
	for i in 12:
		var game := _round(0.1, 5)
		_landed(game)
		var me := game.me
		var way := Vector2.from_angle(i * TAU / 12.0)
		var at := Vector2(0, -5) + way * 130.0
		while game.land.snow(at) < -1.0:
			at -= way
		at += way * 4.0
		me.at = Vector3(at.x, -0.4, at.y).clamp(Vector3(-121, -1, -69), Vector3(121, 0, 69))
		me.want = -way
		for k in 200:
			game.step(1.0 / 30.0)
			if me.floor and me.at.y > 0.3:
				ok += 1
				break
		game.close()
	check(ok == 12, "from every side one gets out of the sea (%d of 12)" % ok)


func _friends() -> void:
	var game := _round()
	_landed(game)
	var me := game.me
	var friend := game.friend(me)
	_put(game, me, Vector2(-19, -31))
	_put(game, friend, Vector2(-17.6, -31))
	game._lose(friend, game.fighters[4], 500.0)
	check(friend.state == "down", "a penguin full of snow becomes an ice cube")
	for i in 60:
		game.step(1.0 / 30.0)
	check(friend.state == "play" and friend.life > 50.0, "the friend beside it thaws it")
	game._lose(friend, game.fighters[4], 500.0)
	me.at.x += 30.0
	me.swims = false
	for i in 520:
		game.step(1.0 / 30.0)
	check(friend.state == "out", "without help it flies away")
	game._lose(me, game.fighters[4], 500.0)
	game.step(0.03)
	check(me.state == "out" and me.place == game.teams, "the last one of a pair is out at once")
	game.close()


## Teams of three: everybody helps, nobody is lost while one still stands.
func _threes() -> void:
	var game := _round(0.1, 1, 3)
	_landed(game)
	var me := game.me
	check(game.fighters.size() == 21 and game.mates(me).size() == 2 and game.teams_left() == 7, "seven teams of three")
	var a := game.mates(me)[0]
	var b := game.mates(me)[1]
	check(game.friend(a) == me and game.friend(b) == me, "both follow the first one")
	_put(game, me, Vector2(-19, -31))
	_put(game, a, Vector2(20, 20))
	_put(game, b, Vector2(-17.6, -31))
	game._lose(b, game.fighters[4], 500.0)
	game._lose(a, game.fighters[4], 500.0)
	check(a.state == "down" and b.state == "down" and game.fallen(me) == b, "two ice cubes, the nearest first")
	for i in 60:
		game.step(1.0 / 30.0)
	check(b.state == "play" and a.state == "down", "thawed")
	game._lose(b, game.fighters[4], 500.0)
	game._lose(me, game.fighters[4], 500.0)
	game.step(0.03)
	check(me.state == "out" and a.state == "out" and b.state == "out" and me.place == 7, "nobody left: all three fly away")
	game.close()


func _find(game: FloeRound, kind: String) -> Dictionary:
	return game.things.filter(func(thing: Dictionary) -> bool: return thing.kind == kind)[0]


## Geyser, volcano, warm spring, carousel, slide tower, stairs, rocket.
func _fun() -> void:
	var game := _round()
	_landed(game)
	var me := game.me
	for kind: String in ["geyser", "crater"]:
		var thing := _find(game, kind)
		_put(game, me, thing.at)
		me.at.y = game.land.ground(thing.at, float(thing.base) + 1.0)
		me.state = "play"
		me.move = Vector3.ZERO
		var top := 0.0
		for i in 400:
			if me.state == "play" and top > 20.0:
				break
			me.want = Vector2.LEFT
			game.step(1.0 / 30.0)
			top = maxf(top, me.at.y)
		check(top > 25.0 and me.state == "play" and me.life == 100.0, "%s throws one up (%.0f m) and one glides down unhurt" % [kind, top])
	me.want = Vector2.ZERO
	me.state = "play"
	var spring := _find(game, "spring")
	_put(game, me, spring.at)
	me.at.y = game.land.ground(spring.at, 5.0)
	me.move = Vector3.ZERO
	me.life = 30.0
	for i in 60:
		game.step(1.0 / 30.0)
	check(me.life > 55.0, "warm water heals")
	var ring := _find(game, "carousel")
	_put(game, me, ring.at + Vector2(2.6, 0))
	me.at.y = game.land.ground(me.ground_at(), float(ring.base) + 1.0)
	me.move = Vector3.ZERO
	for i in 45:
		game.step(1.0 / 30.0)
	var away: Vector2 = me.ground_at() - ring.at
	check(absf(away.angle()) > 0.7 and absf(away.length() - 2.6) < 0.8, "the carousel takes one round (%s)" % away)
	var door := game.land.lifts[0]
	var tower := _find(game, "slide_tower")
	_put(game, me, door.at)
	me.move = Vector3.ZERO
	game.step(1.0 / 30.0)
	check(me.at.y > float(tower.base) + 5.0, "through the door and up the tower")
	var turned := 0.0
	var before := (me.ground_at() - (tower.at as Vector2)).angle()
	for i in 150:
		game.step(1.0 / 30.0)
		var now := (me.ground_at() - (tower.at as Vector2)).angle()
		if me.belly:
			turned += angle_difference(before, now)
		before = now
	check(turned > 7.5 and me.at.y < float(tower.base) + 1.0, "down the chute, one turn and a half (%.1f)" % turned)
	var stairs := _find(game, "service_tower")
	_put(game, me, stairs.at + Vector2(-3.4, 1.0))
	me.move = Vector3.ZERO
	me.want = Vector2.RIGHT
	var up := 0.0
	for i in 60:
		game.step(1.0 / 30.0)
		up = maxf(up, me.at.y)
	check(up > float(stairs.base) + 2.4, "up the stairs of the tower")
	me.want = Vector2.ZERO
	check(game.rocket < 0.0, "the rocket waits")
	game.close()


func _sledges() -> void:
	var game := _round()
	_landed(game)
	var me := game.me
	var friend := game.friend(me)
	friend.human = false
	var one := game.sledges[1]
	var at := Vector2(one.at.x, one.at.z)
	_put(game, me, at + Vector2(1.2, 0))
	_put(game, friend, at + Vector2(3, 2))
	_put(game, game.fighters[2], at + Vector2(-1.5, 0))
	check(game.ride(me, game.near_sledge(me)) and me.seat == 0 and friend.sledge == me.sledge and friend.seat == 1, "one hops on, the friend too")
	check(game.near_sledge(game.fighters[2]) < 0, "a stranger does not")
	var from := me.at
	me.want = Vector2.LEFT
	var fast := 0.0
	for i in 60:
		game.step(1.0 / 30.0)
		fast = maxf(fast, Vector2(me.move.x, me.move.z).length())
	check(fast > FloeRound.RUN * 1.5 and me.at.distance_to(from) > 8.0 and friend.at.distance_to(me.at) < 2.0, "faster than on foot, together (%.1f)" % fast)
	game._lose(friend, game.fighters[4], 500.0)
	check(friend.state == "down" and friend.sledge < 0 and me.sledge >= 0, "an ice cube falls off")
	me.at = Vector3(-50, 0.05, -50)
	me.move = Vector3.ZERO
	me.want = Vector2.LEFT
	for i in 30:
		game.step(1.0 / 30.0)
	check(me.sledge >= 0 and me.at.y > -0.2 and me.at.x < -53.0, "it drives over the water")
	game.leave_sledge(me)
	check(me.sledge < 0 and (game.sledges[1].riders as Array).is_empty(), "and off")
	game.close()


func _rounds() -> void:
	var ok := true
	var longest := 0.0
	for i in 4:
		var game := _round(0.3, 20 + i, 2 + i % 2)
		game.me.human = false
		while not game.over and game.time < 300.0:
			game.step(1.0 / 30.0)
		longest = maxf(longest, game.time)
		var places := {}
		for who in game.fighters:
			ok = ok and who.place >= 1 and who.place <= game.teams and who.place == game.friend(who).place and who.at.is_finite()
			places[who.place] = true
		ok = ok and places.has(1)
		game.close()
	check(ok, "whole rounds: every pair gets its place, one wins")
	check(longest < 240.0, "a round ends in time (%.0f s)" % longest)


func _saved() -> void:
	var known: Dictionary = save._known_floe({"hard": 7, "rounds": "x", "best": 99, "friend": "nobody"})
	check(known.hard == 2 and known.rounds == 0 and known.best == 10 and known.friend == "" and known.pals == 2, "nonsense in the save is put right")
	var before: Dictionary = save.floe.duplicate()
	var coins: int = save.coins
	save.floe = save._known_floe(null)
	var got: Dictionary = save.floe_over(2, 3)
	check(got.coins == Catalog.FLOE_PRIZES.last[1] + 3 * Catalog.FLOE_CUBE.last and save.coins == coins + got.coins + int(Catalog.TRAIL[0][0]) and save.floe.best == 2, "coins for the place and the ice cubes")
	save.floe_over(1, 0)
	check(save.floe.wins == 1 and save.floe.best == 1, "wins are counted")
	save.floe = before


func _touch(finger: int, at: Vector2, down: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = finger
	event.position = root.get_final_transform() * at
	event.pressed = down
	Input.parse_input_event(event)


func _drag(finger: int, at: Vector2, by: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.index = finger
	event.position = root.get_final_transform() * at
	event.relative = root.get_final_transform().basis_xform(by)
	Input.parse_input_event(event)


## Chooses what to play in the window with the four pictures.
func _play(hud: Node, mode: String) -> void:
	(hud.find_child("Mode", true, false) as Button).pressed.emit()
	await wait_frames(2)
	(hud._window.find_child("Mode" + mode, true, false) as Button).pressed.emit()
	await wait_frames(2)
	check(not is_instance_valid(hud._window), "the window with the four pictures closes")


## Taps the tile until it is that hard.
func _level(hud: Node, hard: int) -> void:
	for i in 3:
		if save.floe.hard != hard:
			(hud.find_child("Level", true, false) as Button).pressed.emit()


func _on_screen() -> void:
	for one: String in ["kaniek", "chick", "king"]:
		if not one in save.penguins:
			save.penguins.append(one)
	change_scene_to_file("res://scenes/floe.tscn")
	await wait_frames(3)
	var floe: Node = current_scene
	check(floe.state == "choose" and floe.species != floe.friend, "two different friends are chosen")
	await pick_penguin(floe.hud, floe.hud._picks[0], "king")
	check(floe.species == "king" and floe.actors[0].penguin.species == "king", "another penguin from the list")
	await pick_penguin(floe.hud, floe.hud._picks[1], "king")
	check(floe.friend == "king" and floe.species != "king", "the friends change places")
	floe.hud.open_list(1)
	await wait_frames(3)
	floe.go_back()
	await wait_frames(3)
	check(current_scene == floe and not is_instance_valid(floe.hud._window), "back only closes the list")
	(floe.hud.find_child("Pals3", true, false) as Button).pressed.emit()
	await wait_frames(3)
	check(save.floe.pals == 3 and floe.actors.size() == 3 and floe.game.teams == 7 and floe.hud._picks[2].visible, "three in a team: three stand there")
	await pick_penguin(floe.hud, floe.hud._picks[2], floe.species)
	check(floe.actors[2].penguin.species == floe.friend_2 and floe.friend_2 != floe.species, "the third one is chosen too")
	await _play(floe.hud, "Team")
	await wait_frames(3)
	check(floe.actors.size() == 2 and not floe.hud._pals[2].visible and not floe.hud._pals[3].visible, "small arenas: one friend")
	await _play(floe.hud, "Last")
	(floe.hud.find_child("Pals2", true, false) as Button).pressed.emit()
	await wait_frames(3)
	_level(floe.hud, 2)
	check(save.floe.hard == 2 and floe.game.level == 1.0, "the walrus: hard")
	_level(floe.hud, 0)
	floe.hud.go_pressed.emit()
	await wait_frames(20)
	check(floe.state == "run" and floe.me.state == "fly" and floe.actors.size() == 20, "in the whale")
	var right := true
	var glow: GDScript = load("res://scripts/world/floe/floe_glow.gd")  # (by its name it would load before Game is there)
	for i in floe.actors.size():
		var who: FloeFighter = floe.game.fighters[i]
		var want: Color = Color.TRANSPARENT if i == 0 else glow.FRIEND if who.team == floe.me.team else glow.FOE
		var edge: Variant = (floe.actors[i].penguin.part("Body") as MeshInstance3D).material_overlay
		right = right and floe.actors[i].shine == want and (edge == null) == (i == 0)
	check(right, "friends shine blue, foes red, the player not at all")
	for i in 40:
		await wait_frames(1)
	var pad: Control = floe.hud.pad
	_touch(0, pad.get_global_transform_with_canvas() * pad.jump_at(), true)
	await wait_frames(2)
	_touch(0, pad.get_global_transform_with_canvas() * pad.jump_at(), false)
	await wait_frames(3)
	check(floe.me.state == "fall", "the big button jumps out")
	floe.game.random.seed = 4
	while floe.me.state == "fall":
		await wait_frames(1)
	await wait_frames(5)
	# put the player in the town, alone, and walk with one thumb while the other one looks round
	floe.me.at = Vector3(-19, floe.game.land.snow(Vector2(-19, -30)), -30)
	floe.me.swims = false
	floe.me.floor = true
	var from: Vector3 = floe.me.at
	var look: float = floe.look
	var stick: Vector2 = pad.get_global_transform_with_canvas() * Vector2(170, pad.size.y - 160)
	_touch(1, stick, true)
	_drag(1, stick + Vector2(0, -80), Vector2(0, -80))
	_touch(2, pad.get_global_transform_with_canvas() * Vector2(pad.size.x * 0.6, pad.size.y * 0.5), true)
	_drag(2, Vector2(700, 300), Vector2(100, 0))
	await wait_frames(20)
	check(floe.me.at.distance_to(from) > 1.5, "the stick walks")
	check(absf(angle_difference(floe.look, look)) > 0.2, "the other thumb turns the view")
	_touch(1, stick, false)
	_touch(2, stick, false)
	# on and off a sledge with one button
	var one: Dictionary = floe.game.sledges[0]
	floe.me.at = (one.at as Vector3) + Vector3(1.4, 0, 0)
	floe.me.floor = true
	await wait_frames(3)
	check(pad.ride == 1, "a sledge stands here: the button shows it")
	for wanted: bool in [true, false]:
		_touch(4, pad.get_global_transform_with_canvas() * pad.ride_at(), true)
		await wait_frames(3)
		_touch(4, pad.get_global_transform_with_canvas() * pad.ride_at(), false)
		await wait_frames(3)
		check((floe.me.sledge == 0) == wanted, "hop on" if wanted else "hop off")
	_touch(3, pad.get_global_transform_with_canvas() * pad.throw_at(), true)
	var threw := [false]
	floe.game.shot.connect(func(who: FloeFighter, _kind: String) -> void: threw[0] = threw[0] or who == floe.me)
	floe.me.tumble = 0.0  # a foe may have bowled the player over just now
	floe.me.reload = 0.0
	floe.me.wait = 0.0
	floe.me.bag.clear()  # a launcher picked up by chance may be the hair dryer, which blows and does not throw
	floe.me.hand = -1
	await wait_frames(40)
	_touch(3, stick, false)
	check(threw[0], "the big button throws")
	floe.robot = true
	var count := 0
	while floe.state != "card" and count < 9000:
		await wait_frames(1)
		count += 1
	check(floe.state == "card" and floe.result.coins >= Catalog.FLOE_PRIZES.last[-1], "the round ends with a card and coins")
	await wait_frames(30)
	floe.hud.again_pressed.emit()
	await wait_frames(5)
	check(current_scene.scene_file_path == "res://scenes/floe.tscn" and current_scene != floe and current_scene.state == "choose", "once more from the start")
	current_scene.go_back()
	await wait_frames(5)
