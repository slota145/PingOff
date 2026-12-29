extends "res://tests/test_base.gd"
## The snowball battle: rules, thumbs, leaving in the middle of everything, coins, levels, medals and the cup road.

var _finger := Vector2.ZERO


func run() -> void:
	_tables()
	_rules()
	_heaven()
	_gadgets()
	_saving()
	await _scene()
	await _all_stars()
	await _leaving()


func _tables() -> void:
	var styles: Dictionary = load("res://scripts/world/battle/battle_styles.gd").ALL
	var stars: Dictionary = load("res://scripts/world/battle/battle_styles.gd").STARS
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	var meshes: GDScript = load("res://scripts/world/battle/battle_meshes.gd")
	var ok := true
	var rules: GDScript = load("res://scripts/world/battle/battle_styles.gd")
	for species: String in catalog.RARITY:
		ok = ok and catalog.THROWS.has(species) and ResourceLoader.exists("res://assets/ui/attack_%s.png" % species) and ResourceLoader.exists("res://assets/ui/power_%s.png" % species)
		meshes.learn(species)
		for block: Dictionary in rules.throw_of(species).throw + rules.star_of(species).blocks:
			if block.has("shot"):
				ok = ok and meshes.of(block.shot.look) != null
	check(ok, "every penguin has a way of throwing, a star and pictures of both")
	check(styles.size() >= 14, "many ways of throwing (%d)" % styles.size())
	check(catalog.THROWS.olek == "drone" and catalog.THROWS.ola == "mop" and catalog.THROWS.values().count("drone") == 1 and catalog.THROWS.values().count("mop") == 1, "olek and ola throw like nobody else")
	var before := 0
	ok = true
	for i in 30:
		var step: Dictionary = catalog.battle_step(i)
		ok = ok and int(step.cups) > before
		before = step.cups
	check(ok, "the cup road goes on and on")


func _rules() -> void:
	var arenas: GDScript = load("res://scripts/world/battle/battle_arena.gd")
	var rounds: GDScript = load("res://scripts/world/battle/battle_round.gd")
	for number: int in arenas.numbers():
		var arena: Object = arenas.new(number)
		var battle: Object = rounds.new(arena, ["olek", "ola", "robot"], ["dragon", "king", "wizard"], 0.6, 0.6, false, 5)
		var fine := true
		while not battle.over and battle.time < 240.0:
			battle.step(1.0 / 30.0)
			for who: Object in battle.fighters:
				fine = fine and (who.leap > 0.0 or arena.keep(who.at, 0.3).distance_to(who.at) < 0.25) and is_finite(who.at.x)
		check(battle.over and battle.winner in [0, 1] and battle.time < 200.0, "arena %d: the round ends (%.0f s)" % [number, battle.time])
		check(fine, "arena %d: nobody walks through walls or water" % number)
		battle.close()
	var arena: Object = arenas.new(1)
	var battle: Object = rounds.new(arena, ["kaniek", "blue", "king"], ["emperor", "chef", "ice"], 0.0, 0.0, true, 1)
	battle.bots.clear()
	var me: Object = battle.fighters[0]
	var enemy: Object = battle.fighters[3]
	me.at = Vector2(-3, 1.8)
	enemy.at = Vector2(1.5, 2.6)
	var to: Vector2 = battle.easy_aim(me)
	check(battle.throw(me, to, to.length()) and me.ammo < 2.5, "a tap throws at the nearest enemy")
	for i in 30:
		battle.step(1.0 / 30.0)
	check(enemy.health < enemy.most and me.star > 0.0, "the snowball hits and charges the star")
	enemy.fish = 3
	enemy.health = 0.5
	battle._strike(enemy, 2.0, Vector2.RIGHT, 1.0, me, true)
	check(not enemy.playing() and enemy.fish == 1, "without hearts it is a snowman and drops half of its fish")
	for i in 100:
		battle.step(1.0 / 30.0)
	check(enemy.playing() and enemy.health == enemy.most, "the snowman shakes the snow off")
	me.fish = 10
	battle.step(1.0 / 30.0)
	check(battle.over and battle.winner == 0, "ten fish win")
	battle.close()


## The winged hearts, the chilis and the shield.
func _heaven() -> void:
	var battle: Object = load("res://scripts/world/battle/battle_round.gd").new(load("res://scripts/world/battle/battle_arena.gd").new(1), ["angel", "devil", "knight"], ["kaniek", "chef", "ice"], 0.0, 0.0, true, 1)
	battle.bots.clear()
	var all: Array = battle.fighters
	for i in 6:
		all[i].at = Vector2(-6 + i * 0.9, -4)
	all[0].at = Vector2(-3.5, 3)
	all[2].at = Vector2(0.5, 3)
	all[2].health = 4.0
	battle.throw(all[0], Vector2(1, 0), 4.0)
	for i in 20:
		battle.step(1.0 / 30.0)
	check(all[2].health > 5.0 and all[2].health < all[2].most, "a winged heart mends a friend")
	all[0].at = Vector2(-6, -4)
	all[1].at = Vector2(-3.5, 3)
	all[3].at = Vector2(-1, 3)
	battle.throw(all[1], Vector2(1, 0))
	var hot := false
	for i in 15:
		battle.step(1.0 / 30.0)
		hot = hot or all[3].hot > 0.0 and all[3].velocity.length() > 1.0
	check(hot and all[3].health < all[3].most, "a chili makes a hot beak that runs in circles")
	for i in 60:
		battle.step(1.0 / 30.0)
	check(all[3].hot == 0.0, "and it cools down")
	all[1].at = Vector2(-6, -4)
	all[2].at = Vector2(-3.5, 3)
	all[3].at = Vector2(-0.5, 3)
	var before := [all[2].health, all[3].health]
	battle.throw(all[3], Vector2(-1, 0))
	battle.throw(all[2], Vector2(1, 0))
	for i in 8:
		battle.step(1.0 / 30.0)
	check(all[2].health >= before[0] and all[3].health < before[1], "the shield sends the snowball back")
	battle.close()


## The green button of every penguin, and the golden star.
func _gadgets() -> void:
	var rounds: GDScript = load("res://scripts/world/battle/battle_round.gd")
	var arena: Object = load("res://scripts/world/battle/battle_arena.gd").new(1)
	var all: Array = load("res://scripts/core/catalog.gd").THROWS.keys()
	var used: Array[String] = []
	var odd: Array[String] = []
	var clips: GDScript = load("res://scripts/core/sounds.gd")
	for species: String in all:
		var others: Array = all.filter(func(one: String) -> bool: return one != species)
		var ours: Array[String] = [species, others[0], others[1]]
		var theirs: Array[String] = [others[2], others[3], others[4]]
		var battle: Object = rounds.new(arena, ours, theirs, 0.5, 0.5, true, 3)
		var me: Object = battle.fighters[0]
		if not ResourceLoader.exists("res://assets/ui/gadget_%s.png" % species) or not ResourceLoader.exists(clips.FOLDER % me.gadget.own("SOUND", ["power"])[0]):
			odd.append(species)
		for i in 120:  # some fish, a way behind it
			me.want = Vector2.RIGHT
			battle.step(1.0 / 30.0)
		me.want = Vector2.ZERO
		me.at = arena.keep(Vector2(-3, 1.8), 0.3)
		battle.fighters[3].at = arena.keep(Vector2(0.5, 2.2), 0.3)
		battle.fighters[3].safe = 0.0
		battle.fishes[0].alive = true
		battle.fishes[0].at = me.at + Vector2(2.5, 1.0)
		battle.fishes[0].from = battle.fishes[0].at
		battle.fishes[0].age = 9.0
		me.health = me.most * 0.5
		me.ammo = 0.0
		me.star = 0.0
		me.snowman = 0.0
		me.frozen = 0.0
		if battle.use_gadget(me):
			used.append(species)
		if me.gadget.charge > 0.0 or battle.use_gadget(me):
			odd.append(species + " twice")
		for i in 420:
			battle.step(1.0 / 30.0)
			if not is_finite(me.at.x) or arena.keep(me.at, 0.3).distance_to(me.at) > 0.3 and me.leap <= 0.0:
				odd.append(species + " where?")
				break
		if not battle.over and me.gadget.charge < 0.5:
			odd.append(species + " slow")
		battle.close()
	check(used.size() == all.size(), "every penguin has a gadget that works (not: %s)" % ", ".join(all.filter(func(one: String) -> bool: return not one in used)))
	check(odd.is_empty(), "with a picture and a sound, once, and it fills up again " + ", ".join(odd))
	var battle: Object = rounds.new(arena, ["blue", "hero", "king"], ["kaniek", "chef", "ice"], 0.0, 0.0, true, 1)
	battle.bots.clear()
	var me: Object = battle.fighters[0]
	var other: Object = battle.fighters[3]
	me.at = Vector2(-3.5, 3)
	other.at = Vector2(-0.5, 3)
	me.safe = 0.0
	other.safe = 0.0
	battle.use_gadget(me)
	battle.throw(other, Vector2.LEFT, 3.0)
	for i in 20:
		battle.step(1.0 / 30.0)
	check(me.health == me.most and other.health < other.most, "the rubber ring sends the snowball back")
	me.mirror = 0.0
	me.safe = 0.0
	me.ward = 5.0
	battle._strike(me, 2.0, Vector2.LEFT, 1.0, other, true)
	check(me.health == me.most and me.ward == 0.0, "the belt stops one snowball")
	me.safe = 0.0
	battle._strike(me, 99.0, Vector2.LEFT, 1.0, other, true)
	check(not me.playing() and not battle.use_gadget(me), "a snowman has no gadget")
	var golds := ""
	for i in 6:
		other.star = 1.0
		other.show = -1.0
		other.dash = 0.0
		other.leap = 0.0
		check(battle.use_star(other, Vector2.LEFT, 3.0), "star %d" % (i + 1))
		golds += "g" if other.gold else "."
		for k in 60:
			battle.step(1.0 / 30.0)
			other.snowman = 0.0
	check(golds == "..g..g", "every third star is golden (%s)" % golds)
	battle.close()


func _saving() -> void:
	save.penguins.assign(["kaniek", "emperor", "blue"])
	save.coins = 100
	var before: Dictionary = save.battle_day("2031-01-01").duplicate()
	check(before.who in save.penguins and int(before.left) == 3, "a penguin of the day")
	check(save.battle_day("2031-01-02").who != before.who, "another one tomorrow")
	save.battle.day = {"day": save.date(), "who": "blue", "left": 3}
	var got: Dictionary = save.battle_over("kaniek", true, 4)
	check(got.coins == 60 + 16 + 20 and got.first and got.medal == 1 and save.battle.cups == 1, "first round: coins, bonus, bronze, a cup")
	got = save.battle_over("kaniek", false, 30)
	check(got.coins == 30 + 40 and not got.first and save.battle.cups == 1, "a lost round pays too and takes nothing away")
	for i in 2:
		save.battle_over("kaniek", true, 0)
	check(save.battle_medal("kaniek") == 2 and save.battle_tried() == 1, "silver after three won rounds")
	got = save.battle_over("blue", true, 0)
	check(got.coins == 140 and got.double, "the penguin of the day brings twice as many")
	save.coins = 95
	check(save.buy_battle_level("kaniek") and save.coins == 65 and save.battle_of("kaniek")[2] == 2, "a level is bought")
	check(save.buy_battle_level("kaniek") and not save.buy_battle_level("kaniek") and save.coins == 5, "not without coins")
	check(not save.buy_battle_level("dragon"), "not for a penguin in an egg")
	save.battle.cups = 6
	save.coins = 0
	check(save.road_take().coins == 20 and save.coins == 20, "the road: coins")
	check(save.road_take().look == "melon" and save.battle.look == "melon" and save.battle_looks() == ["melon"], "the road: a funny snowball")
	save.eggs = 3
	check(save.egg_price() > 0 and save.road_take().egg == 1 and save.egg_price() == 0, "the road: a free egg")
	var coins: int = save.coins
	check(not save.buy_egg().is_empty() and save.coins == coins and save.egg_price() > 0, "the free egg opens once")
	check(save.road_take().is_empty(), "the next reward waits")
	check(save.battle_arenas() == [1], "one arena at the beginning")
	save.battle.cups = 21
	for i in 3:
		save.road_take()
	check(save.battle_arenas() == [1, 2, 3], "more arenas from the road")
	save.save_game()
	var copy: Dictionary = save.battle.duplicate(true)
	save.load_game()
	check(int(save.battle.cups) == 21 and save.battle.road == copy.road and save.battle_of("kaniek") == copy.penguins.kaniek and save.battle.look == copy.look, "everything is there after a restart")
	var broken: Dictionary = save._known_battle({"cups": -4, "road": 9, "level": "x", "look": "poo", "penguins": {"kaniek": [1], "blue": ["a", 2.0, 99], "zebra": [1, 1, 1]}, "day": {"day": 4}, "gifts": NAN})
	check(broken.cups == 0 and broken.road == 0 and broken.look == "" and broken.penguins == {"blue": [0, 2, 5]} and broken.day == {} and broken.gifts == 0, "a broken save is repaired")
	check(save._known_battle({"gold": 9, "pressed": 3}).gold == 2 and save._known_battle({"gold": "x"}).gold == 0 and not save._known_battle({"pressed": 3}).pressed, "stars until the golden one, too")
	check(save._known_battle("nothing").cups == 0 and save._known_battle({}).penguins == {}, "an old save starts at the beginning")


func _open() -> Node:
	change_scene_to_file(game.BATTLE)
	await wait_frames(3)
	return current_scene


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


func _scene() -> void:
	save.penguins.assign(["kaniek", "emperor", "blue", "ola", "olek"])
	save.battle = save._known_battle(null)
	save.coins = 200
	(load("res://scripts/world/battle.gd") as GDScript).set("favourite", "")
	var scene := await _open()
	check(scene.state == "choose" and scene.team[0] == "olek", "olek comes first")
	scene.choose("ola")
	check(scene.team[0] == "ola" and not "ola" in scene.team.slice(1), "then ola, never twice")
	await wait_frames(4)
	scene.lobby.demo()
	scene.lobby.demo()
	scene.hud._choose.find_child("Upgrade", true, false).pressed.emit()
	check(save.battle_of("ola")[2] == 2 and save.coins == 170, "the button buys a level")
	await wait_frames(50)
	scene.hud._open("all")
	await wait_frames(3)
	var card: Button = scene.hud._window.find_child("emperor", true, false)
	card.pressed.emit()
	await wait_frames(3)
	check(scene.team[0] == "emperor", "chosen from all penguins")
	save.battle.cups = 1
	scene.hud._open("road")
	await wait_frames(3)
	(scene.hud._window.find_child("Step0", true, false) as Button).pressed.emit()
	await wait_frames(3)
	check(save.battle.road == 1 and save.coins == 190, "a reward is taken from the road")
	check(scene.hud.close_window(), "back closes the window first")
	await wait_frames(3)
	scene.choose("kaniek")
	scene.go()
	scene.go()
	await wait_frames(30)
	check(scene.state in ["ready", "play"] and scene.battle != null and scene.actors.size() == 6, "the round begins")
	while scene.state == "ready":
		await process_frame
	var me: Object = scene.battle.fighters[0]
	scene.battle.bots.clear()
	var from: Vector2 = me.at
	var pad: Control = scene.hud.pad
	var place := pad.get_global_transform_with_canvas()
	_touch(0, place * Vector2(250, 400), true)
	await wait_frames(2)
	_drag(0, place * Vector2(340, 400))
	await wait_frames(20)
	check(pad.stick.x > 0.9 and me.at.x > from.x + 0.6, "the left thumb walks")
	_touch(1, place * pad.throw_at(), true)
	await wait_frames(1)
	_touch(1, place * pad.throw_at(), false)
	await wait_frames(2)
	check(me.ammo < 2.5, "the right thumb throws at once while the left one walks")
	check(save.battle.seen, "the hand has done its work")
	await wait_frames(20)
	_touch(1, place * pad.throw_at(), true)
	await wait_frames(1)
	_drag(1, place * (pad.throw_at() + Vector2(0, -90)))
	await wait_frames(2)
	check(pad.aiming and scene._aim.visible, "dragging aims")
	_touch(1, place * (pad.throw_at() + Vector2(0, -90)), false)
	await wait_frames(2)
	check(me.facing.y < -0.9, "and throws there")
	me.star = 1.0
	await wait_frames(20)
	_touch(1, place * pad.star_at(), true)
	await wait_frames(1)
	_touch(1, place * pad.star_at(), false)
	await wait_frames(3)
	check(me.stars == 1 and save.battle.gold == 1, "the star shines and works")
	await wait_frames(30)
	me.health = me.most * 0.5
	_touch(1, place * pad.gadget_at(), true)
	await wait_frames(1)
	_touch(1, place * pad.gadget_at(), false)
	await wait_frames(3)
	check(me.gadget.charge < 0.1 and save.battle.pressed and pad.gadget < 0.1, "the green button works while the left thumb walks")
	_touch(0, place * Vector2(340, 400), false)
	await wait_frames(2)
	check(pad.stick == Vector2.ZERO, "the thumb is gone")
	for who: Object in scene.battle.fighters.slice(1):
		scene.battle._strike(who, 99.0, Vector2.RIGHT, 1.0, me, false)
	await wait_frames(4)
	check(scene.actors[3]._snowman.visible, "snowmen stand there")
	var coins: int = save.coins
	me.taken = 5
	me.fish = 10
	await wait_frames(3)
	check(scene.state == "over" and save.coins >= coins + 80, "won: the coins are saved at once")
	await wait_frames(120)
	check(scene.state == "card" and scene.hud._card != null, "the card shows them")
	(scene.hud._card.find_child("Again", true, false) as Button).pressed.emit()
	await wait_frames(30)
	check(scene.state == "ready" and scene.battle.fighters[0].species == "kaniek", "again with one tap")
	while scene.state == "ready":
		await process_frame
	scene.battle.fighters[4].fish = 10
	for i in 400:
		await process_frame
		if scene.state == "card" and scene.hud._card != null:
			break
	await wait_frames(20)
	(scene.hud._card.find_child("Other", true, false) as Button).pressed.emit()
	await wait_frames(40)
	check(scene.state == "choose" and is_instance_valid(scene.lobby), "another penguin")


## Every star show with its pictures, on every arena.
func _all_stars() -> void:
	var scene := current_scene
	var all: Array = load("res://scripts/core/catalog.gd").THROWS.keys()
	while all.size() % 6 != 0:  # full teams
		all.append(all[all.size() % 6])
	var arenas: Array = load("res://scripts/world/battle/battle_arena.gd").numbers()
	var used := 0
	while all.size() % 6 != 0:  # the last teams are filled up
		all.append(all[all.size() % 6])
	for i in all.size() / 6:
		scene.team.assign(all.slice(i * 6, i * 6 + 3))
		scene.start(i, arenas[i % arenas.size()])
		scene._age = 9.0
		await wait_frames(2)
		var orange: Array = all.slice(i * 6 + 3, i * 6 + 6)
		for turn in 2:
			if turn == 1:  # the other three change places with them
				scene.team.assign(orange)
				scene.start(i, arenas[(i + 1) % arenas.size()])
				scene._age = 9.0
				await wait_frames(2)
			for who: Object in scene.battle.fighters.slice(0, 3):
				who.star = 1.0
				var to: Vector2 = scene.battle.easy_aim(who, true)
				used += int(scene.battle.use_star(who, to, to.length()))
				scene.battle.throw(who, to, to.length())
				who.golden = 2 * (turn % 2)  # both halves see golden ones, too
			await wait_frames(20)
			for who: Object in scene.battle.fighters:
				who.gadget.charge = 1.0
				scene.battle.use_gadget(who)
			await wait_frames(75)
	check(used == all.size(), "all %d stars have been shown" % used)


## Going home at the worst moments.
func _leaving() -> void:
	for moment: String in ["choose", "curtain", "ready", "star", "over", "card"]:
		var scene := await _open()
		if moment != "choose":
			scene.go()
			await wait_frames(4)
		if moment not in ["choose", "curtain"]:
			await wait_frames(20)
		if moment in ["star", "over", "card"]:
			scene._age = 9.0
			await wait_frames(3)
			for who: Object in scene.battle.fighters:
				who.star = 1.0
				scene.battle.use_star(who, Vector2.RIGHT, 4.0)
				scene.battle.use_gadget(who)
			scene.battle.fighters[0].taken = 3
			await wait_frames(8)
		if moment in ["over", "card"]:
			scene.battle.fighters[0].fish = 10
			await wait_frames(6 if moment == "over" else 80)
		var coins: int = save.coins
		scene.go_back()
		await wait_frames(4)
		check(current_scene != scene and current_scene.name != "Battle", "home from: " + moment)
		if moment == "star":
			check(save.coins == coins + 12 and save.ride == 0, "the fish caught so far are paid")
