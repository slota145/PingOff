extends "res://tests/test_base.gd"
## The hug game: snowmen, every power, choices, the giant, chests, the save, whole rounds of the computer and the finger on the screen.

const STEP := 1.0 / 30.0


func run() -> void:
	_files()
	_walking()
	_hugging()
	_powers()
	_choices()
	_goods()
	_chests()
	_giant()
	_rounds()
	_saved()
	await _screen()


## Nobody comes by itself.
func _empty(who := "kaniek", land := "meadow") -> HugsRound:
	var play := HugsRound.new(who, land, HugsField.new(land, 3), 0, {}, "", 7)
	play._next_spawn = INF
	play._next_crowd = INF
	play._next_goods = INF
	play._next_chest = INF
	return play


func _go(play: HugsRound, seconds: float) -> void:
	for i in int(seconds / STEP):
		play.step(STEP)


func _files() -> void:
	var missing: Array[String] = []
	for kind in HugsBook.FOES:
		if not ResourceLoader.exists("res://assets/models/hugs/snowman_%s.glb" % kind):
			missing.append(kind)
	for land in HugsBook.LANDS:
		for file: String in ["res://assets/models/hugs/giant_%s.glb" % HugsBook.GIANTS[land], "res://assets/ui/hugs_land_%s.jpg" % land]:
			if not ResourceLoader.exists(file):
				missing.append(file)
	for id: String in HugsBook.POWERS.keys() + HugsBook.BOOSTS:
		if id != "own" and not ResourceLoader.exists("res://assets/ui/hugs_%s.png" % id):
			missing.append(id)
		if TranslationServer.get_translation_object("pl").get_message("HUGS_" + id.to_upper()) == "":
			missing.append("word " + id)
	for who: String in Catalog.RARITY:
		if not HugsBook.THROWN.has(Catalog.THROWS.get(who, "")) or not ResourceLoader.exists("res://assets/ui/attack_%s.png" % who):
			missing.append(who)
	check(missing.is_empty(), "everything of the hug game is there %s" % [missing])
	check(Catalog.game_open("hugs") and Catalog.HUGS_LANDS.keys() == HugsBook.LANDS, "it is in the list of games and its lands have prices")


func _walking() -> void:
	var play := _empty()
	play.stick = Vector2(1, 0)
	_go(play, 1.0)
	check(play.at.x > 2.5 and absf(play.at.y) < 1.0, "the penguin goes where the finger shows (%s)" % play.at)
	for land in HugsBook.LANDS:  # nobody gets stuck between the trees
		var field := HugsField.new(land, 11)
		var free := true
		for i in 24:
			var one := HugsRound.new("kaniek", land, field, 0, {}, "", 1)
			one._next_spawn = INF
			one._next_crowd = INF
			one._next_goods = INF
			one._next_chest = INF
			one.stick = Vector2.from_angle(TAU * i / 24.0)
			_go(one, 9.0)
			free = free and one.at.length() > 9.0
		check(free, "one can run away in every direction: %s" % land)


func _hugging() -> void:
	var play := _empty()
	play.powers.clear()
	var hearts := play.hearts
	play.call_in("plain", Vector2(2, 0))
	while play.hearts == hearts and play.time < 6.0:
		play.step(STEP)
	check(play.hearts == hearts - 1 and play.foes.is_empty(), "a hug takes a heart and the snowman goes home happy")
	for i in 30:
		play.call_in("baby", Vector2.from_angle(i) * 3.0)
	_go(play, 1.0)
	check(play.hearts == hearts - 1, "after a hug nobody else can come near for a moment")
	_go(play, 14.0)
	check(play.over and play.hearts == 0, "without hearts there is the great hug")


func _powers() -> void:
	for id in HugsBook.POWERS:
		for level: int in [1, 5, 6]:
			var play := _empty()
			play.powers.clear()
			play.powers[id] = level
			for i in 26:
				play.call_in("plain", Vector2.from_angle(TAU * i / 26.0) * (3.0 + i % 3)).pace = 0.12
			_go(play, 9.0)
			check(play.hugs >= [0, 1, 0, 0, 0, 6, 10][level], "%s with %d stars helps (%d of 26)" % [id, level, play.hugs])
	for style: String in ["kaniek", "rockhopper", "emperor", "chef", "ice", "blue", "hawaii"]:
		var play := _empty(style)
		for i in 12:
			play.call_in("plain", Vector2.from_angle(TAU * i / 12.0) * 5.0).pace = 0.3
		_go(play, 9.0)
		check(play.hugs >= 5, "%s throws in its own way (%d of 12)" % [style, play.hugs])


func _choices() -> void:
	var play := _empty()
	for i in 200:
		play.drop(play.at, 25)
	_go(play, 1.5)
	check(play.waiting == 1 and play.level == 2, "enough snowflakes bring a choice")
	var time := play.time
	_go(play, 0.5)
	check(play.time == time, "the world waits for the choice")
	var fine := true
	var golden := false
	for i in 400:
		if play.waiting == 0:
			play.drop(play.at, 2000)
			_go(play, 0.6)
		var cards := play.cards()
		var ids := {}
		for card in cards:
			ids[card.id] = true
			golden = golden or card.get("super", false)
			if card.get("super", false):
				fine = fine and play.powers[card.id] == HugsBook.MOST and play.boosts.has(card.with)
			elif card.id != "dinner":
				fine = fine and int(card.level) <= HugsBook.MOST
		fine = fine and ids.size() == cards.size() and not cards.is_empty()
		if play.waiting > 0:
			play.take(cards[i % cards.size()])
	check(fine and play.powers.size() <= HugsBook.ROOM and play.boosts.size() <= HugsBook.ROOM, "three different cards every time, never too many powers (%s %s)" % [play.powers, play.boosts])
	check(golden and play.powers.values().any(func(l: int) -> bool: return l > HugsBook.MOST), "powers with five stars become super powers")


func _goods() -> void:
	for kind: String in ["heart", "dinner", "magnet", "hourglass", "coin", "gift", "chest", "chest_gold", "pot", "barrel", "carrot", "lamp"]:
		var play := _empty()
		play.hearts = 1
		play.drop(Vector2(9, 0), 1)
		play.goods.append({"kind": kind, "at": Vector2(0.5, 0), "life": 1.0 if kind in ["gift", "chest", "chest_gold"] or kind in HugsRound.BREAK else 0.0, "time": 1.0})
		if kind == "gift":
			play.goods[0].at = Vector2(0.3, 0)
		_go(play, 0.4)
		var fine := true
		match kind:
			"heart": fine = play.hearts == 2
			"dinner": fine = play.hearts == play.most_hearts
			"magnet": fine = play.lying.is_empty() or play.lying[0].pull > 0.0
			"hourglass": fine = play.frozen > 3.0
			"coin": fine = play.coins == 1
			"gift": fine = play.coins == 15
			"chest": fine = play.coins == 8 and play.prize.cards.size() >= 2
			"chest_gold": fine = play.coins >= 25 and play.prize.cards.size() == 3
			_: fine = not play.goods.is_empty() or play.coins > 0 or play.hearts > 1 or play.frozen > 0.0 or play.lying.is_empty() or play.lying[0].pull > 0.0
		check(fine, "%s works" % kind)


func _chests() -> void:
	var seen := {}
	var fine := true
	var poor := 0
	var worst := 0
	for round_ in 30:
		var play := _empty("kaniek", "meadow")
		play.random.seed = round_ + 1
		for k in 9:
			var before := play.powers.duplicate()
			before.merge(play.boosts)
			play._draw_prize(false, 8)
			var got: Array = play.prize.cards
			seen[got.size()] = seen.get(got.size(), 0) + 1
			poor = poor + 1 if got.size() == 1 else 0
			worst = maxi(worst, poor)
			fine = fine and (k > 0 or got.size() >= 2)
			var ids := {}
			for card: Dictionary in got:
				ids[card.id] = true
				if card.id != "dinner":
					fine = fine and (play.boosts if card.get("boost", false) else play.powers)[card.id] == int(card.level) and int(card.level) == int(before.get(card.id, 0)) + 1
			fine = fine and ids.size() == got.size()
			var time := play.time
			play.step(0.03)
			fine = fine and play.time == time
			play.prize_over()
			play.step(0.03)
			fine = fine and play.time > time
		fine = fine and play.powers.size() <= HugsBook.ROOM and play.boosts.size() <= HugsBook.ROOM
	check(fine, "powers from a chest are the penguin's at once, the world waits for the show")
	check(seen.size() == 3 and seen[1] > seen[3] and worst <= 2, "one, two or three of them, never poor three times in a row (%s)" % seen)
	var play := _empty()
	var count := [0]
	play.landed.connect(func(what: String, _at: Vector2, _size: float) -> void:
		if what == "mighty":
			count[0] += 1)
	for i in 14:
		play.call_in("pot", Vector2.from_angle(i) * 5.0).pace = 0.1
	_go(play, 8.0)
	check(count[0] in [1, 2, 3], "every fifth throw is a mighty one (%d)" % count[0])


func _giant() -> void:
	for land in HugsBook.LANDS:
		var play := _empty("kaniek", land)
		play.powers = {"own": 5, "orbit": 5, "ball": 5, "rocket": 5}
		play.time = HugsBook.GIANT_AT
		play.most_hearts = 60
		play.hearts = 60
		var acts := {}
		play.giant_acts.connect(func(_foe: HugsFoe, what: String) -> void: acts[what] = true)
		play.call_in("plain", Vector2(8, 0))
		_go(play, 1.0)
		var id := play.giant.giant if play.giant else ""
		if play.giant:
			play.giant.life = 1e8
		_go(play, 20.0)
		if play.giant:
			play.hurt(play.giant, 1e9, play.at)
		check(id == HugsBook.GIANTS[land] and play.calm and play.giants == 1, "the giant of %s comes and goes home happy" % land)
		check(play.goods.any(func(g: Dictionary) -> bool: return g.kind == "chest_gold"), "it leaves a golden chest")
		play.waiting = 0
		play.prize_over()
		var coins := play.coins
		play.lying.clear()
		_go(play, 7.0)
		check(play.foes.is_empty() and play.coins >= coins + 20, "nobody else stays, and the chest comes to the penguin (%d)" % (play.coins - coins))
		check(acts.size() == 3, "it knows three pranks %s" % [acts.keys()])
		play.go_on()
		play.waiting = 0
		play.prize_over()
		play.time = play.next_giant
		_go(play, 0.2)
		check(play.giant and play.giant.giant != id, "the next giant is another one")


func _rounds() -> void:
	for i in 3:
		var play := HugsRound.new(["kaniek", "chef", "unicorn"][i], HugsBook.LANDS[i * 2], HugsField.new(HugsBook.LANDS[i * 2], i), 0, {}, "king", i + 1)
		var brain := HugsBrain.new(0.9, i)
		var most := 0
		while not play.over and play.time < 200.0:
			brain.lead(play, STEP)
			play.step(STEP)
			most = maxi(most, play.foes.size())
			if play.calm and play.next_giant - play.time < HugsBook.NEXT_GIANT - 3.0:
				play.go_on()
		check(play.hugs > 60 and most <= HugsRound.CROWD + 10 and play.lying.size() <= HugsRound.FLAKES + 1, "a whole round: %d s, %d hugs, level %d, %d coins, %d at once" % [play.time, play.hugs, play.level, play.coins, most])


func _saved() -> void:
	var save := root.get_node("Save")
	var before: Dictionary = save.get("hugs").duplicate(true)
	var coins: int = save.get("coins")
	save.set("coins", 1000)
	check(save.call("buy_hugs_land", "fair") and save.get("coins") == 850 and save.get("hugs").land == "fair", "a land can be bought")
	check(not save.call("buy_hugs_land", "moon"), "but not without coins")
	check(save.call("buy_hugs_part", "strong") and save.get("hugs").parts.strong == 1, "strength can be bought")
	save.get("hugs").wins["fair"] = 2
	save.get("hugs").fails["fair"] = 5
	check(save.call("hugs_level", "fair") == -3, "lost rounds make it easier again")
	save.call("save_game")
	save.set("hugs", {})
	save.call("load_game")
	check(save.get("hugs").land == "fair" and int(save.get("hugs").parts.strong) == 1 and int(save.get("hugs").wins.fair) == 2, "all of it is remembered")
	var odd: Dictionary = save.call("_known_hugs", {"land": "nowhere", "lands": 3, "parts": {"strong": 99}, "buddy": "nobody", "best": "x"})
	check(odd.land == "meadow" and odd.lands == ["meadow"] and odd.parts.strong == 5 and odd.buddy == "", "a strange save does no harm")
	save.set("hugs", before)
	save.set("coins", coins)


func _screen() -> void:
	var save := root.get_node("Save")
	save.set("penguins", ["kaniek", "king"] as Array[String])
	save.get("hugs").friend = true
	save.get("hugs").buddy = "king"
	change_scene_to_file("res://scenes/hugs.tscn")
	for i in 6:
		await process_frame
	var scene := current_scene
	var hud: Node = scene.get_node("Hud")
	check(scene.get("state") == "choose", "first one chooses")
	for what: String in ["lands", "parts"]:
		hud.call("open_" + what)
		for i in 3:
			await process_frame
		check(hud.call("close_window"), "the window %s opens and closes" % what)
		await process_frame
	scene.call("_change", "king", "")
	await process_frame
	check(scene.get("play").species == "king" and scene.get("play").friend == "", "another penguin goes")
	scene.call("_on_buddy", "kaniek")
	for i in 2:
		await process_frame
	check(scene.get("play").friend == "kaniek" and scene.get("view").pal != null, "with a friend")
	scene.call("start")
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = Vector2(300, 500)
	scene.call("_unhandled_input", press)
	var drag := InputEventMouseMotion.new()
	drag.position = Vector2(380, 500)
	scene.call("_unhandled_input", drag)
	var play: RefCounted = scene.get("play")
	for i in 20:
		await process_frame
	check(play.get("at").x > 0.1, "a finger leads the penguin")
	play.set("waiting", 1)
	for i in 3:
		await process_frame
	check(hud.call("choosing") and hud.get("_cards").get_node_or_null("Card2") != null, "three cards come")
	var card := hud.get("_cards").get_node("Card0") as Button
	card.pressed.emit()
	card.pressed.emit()
	for i in 60:
		await process_frame
		if int(play.get("waiting")) == 0:
			break
	check(int(play.get("waiting")) == 0 and not hud.call("choosing"), "a tap takes one of them, once")
	# a chest: the show, a tap for every window, the button
	for gold: bool in [false, true]:
		play.set("safe", 1e6)
		play.call("_draw_prize", gold, 8)
		for i in 3:
			await process_frame
		check(hud.call("showing"), "the chest is on the screen")
		var show_: Control = hud.get("_prize")
		var tap := InputEventMouseButton.new()
		tap.button_index = MOUSE_BUTTON_LEFT
		tap.pressed = true
		tap.position = Vector2(500, 300)
		var stages := {}
		for i in 900:
			await process_frame
			if not hud.call("showing"):
				break
			stages[show_.get("stage")] = true
			if i % 12 == 0:
				show_.call("_gui_input", tap)
		check(stages.size() == 4 and not hud.call("showing") and (play.get("prize") as Dictionary).is_empty(), "it falls, shakes, whirls and is taken (%s)" % [stages.keys()])
	play.set("safe", 0.0)
	var bank: int = save.get("coins")
	play.set("coins", int(play.get("coins")) + 12)
	play.set("hearts", 1)
	play.set("safe", 0.0)
	play.call("_hug", play.get("foes")[0])
	check(scene.get("state") == "hug" and int(save.get("coins")) >= bank + 12, "at the great hug the coins are safe")
	scene.set("_after", 2.7)
	for i in 30:
		await process_frame
	check(scene.get("state") == "over" and hud.get("_area").get_node_or_null("End") != null, "and the card comes")
	# the whole way of a won round: the giant, the chest, the card, and on without an end
	change_scene_to_file("res://scenes/hugs.tscn")
	for i in 6:
		await process_frame
	scene = current_scene
	hud = scene.get_node("Hud")
	play = scene.get("play")
	scene.call("start")
	scene.set("robot", true)
	for again in 2:
		play.set("time", play.get("next_giant"))
		play.set("safe", 1e6)
		for i in 40:
			await process_frame
		var giant: RefCounted = play.get("giant")
		check(giant != null, "the giant is on the screen")
		if giant == null:
			return
		bank = save.get("coins")
		play.call("hurt", giant, 1e9, Vector2.ZERO)
		check(scene.get("state") == "won", "it goes home happy")
		scene.set("_after", 6.0)
		for i in 900:
			await process_frame
			if scene.get("state") == "card":
				break
		var on := hud.get("_area").find_child("On", true, false) as Button
		check(on != null and int(save.get("coins")) >= bank + 20, "the card comes with the coins of the chest (%d)" % (int(save.get("coins")) - bank))
		if on:
			on.pressed.emit()
		for i in 10:
			await process_frame
		check(scene.get("state") == "run" and play.get("giant") == null, "one can go on")
	scene.call("go_back")
	for i in 4:
		await process_frame
	check(current_scene != scene, "and home")
