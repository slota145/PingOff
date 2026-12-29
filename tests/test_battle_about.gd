extends "res://tests/test_base.gd"
## The battle tells what everybody can do: every penguin has three short texts, and every show really does something.

func run() -> void:
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	var ids: Array = (catalog.THROWS as Dictionary).keys()
	var words: Dictionary[String, PackedStringArray] = {}
	var file := FileAccess.open("res://translations/strings.csv", FileAccess.READ)
	while not file.eof_reached():
		var line := file.get_csv_line()
		if line.size() >= 3:
			words[line[0]] = line
	var missing := []
	for id: String in ids:
		for kind: String in ["ATTACK", "POWER", "GADGET"]:
			var key := "BATTLE_%s_%s" % [kind, id.to_upper()]
			if not words.has(key):
				missing.append(key)
				continue
			for i in [1, 2]:
				var parts := words[key][i].split("|")
				if parts.size() != 2 or parts[0].length() > 26 or parts[1].length() < 8 or parts[1].length() > 80:
					missing.append("%s: %s" % [key, words[key][i]])
	check(missing.is_empty(), "every penguin has three short texts in both languages: %s" % ", ".join(missing))
	_shows(ids)
	await _screen()


## Without pictures: the button is really pressed, and something comes of it, twice in a row.
func _shows(ids: Array) -> void:
	var round_of: GDScript = load("res://scripts/world/battle/battle_round.gd")
	var demo_of: GDScript = load("res://scripts/world/battle/battle_demo.gd")
	var lazy := []
	for id: String in ids:
		var others := ids.filter(func(other: String) -> bool: return other != id)
		var battle: RefCounted = round_of.new(load("res://scripts/world/battle/battle_arena.gd").new(1), [id, others[0], others[1]], [others[2], others[3], others[4]], 0.5, 0.5, true, 7)
		var happened := {}
		battle.hit.connect(func(who: RefCounted, _damage: float, by: RefCounted) -> void:
			if who.team == 1 and by.index == 0:
				happened.hit = true)
		battle.star_used.connect(func(who: RefCounted) -> void: happened.star = who.index == 0)
		battle.gadget_used.connect(func(who: RefCounted) -> void:
			if who.index == 0:
				happened.gadget = true)
		var demo: RefCounted = demo_of.new(battle, "throw")
		for kind: String in ["throw", "star", "gadget"]:
			demo.show(kind)
			for again in 2:
				happened.clear()
				var turn: int = demo.turn
				var healed := false
				while demo.turn == turn:
					demo.step(0.034)
					battle.step(0.034)
					healed = healed or demo.me.health > demo.me.most * 0.55 and kind != "throw"
				var fine: bool = happened.has("hit") if kind == "throw" else happened.has(kind) and (kind == "gadget" or happened.has("hit") or healed)
				if not fine:
					lazy.append("%s %s" % [id, kind])
		check_quietly(battle.time < 15.0 and not battle.over, id + " never ends")
		battle.close()
	check(lazy.is_empty(), "every show does something: %s" % ", ".join(lazy))


func check_quietly(fine: bool, what: String) -> void:
	if not fine:
		check(false, what)


## On the screen: a tap on a picture, other pictures, back; nothing is paid or saved.
func _screen() -> void:
	var save := root.get_node("Save")
	save.open_everything()
	var coins: int = save.coins
	scene_day(save)
	var rounds := JSON.stringify(save.battle)
	var scene: Node = (load("res://scenes/battle.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	await process_frame
	for id: String in ["kaniek", "krzychu", "angel", "ninja", "blue"]:
		scene.team[0] = id
		var button: Button = scene.hud.find_child("AboutStar", true, false)
		check(button != null and button.is_visible_in_tree(), "the picture can be tapped")
		button.pressed.emit()
		await _until(scene, "show")
		check(scene.hud.about.kind == "star", id + ": the tapped one is shown")
		for kind: String in ["Throw", "Gadget"]:
			(scene.hud.about.find_child(kind, true, false) as Button).pressed.emit()
			check(scene.demo.kind == kind.to_lower(), id + ": another picture, another show")
			await _frames(45)
		scene.go_back()
		await _until(scene, "choose")
		check(scene.demo == null and scene.hud._home.visible, id + ": back in the choice")
	check(save.coins == coins, "nothing is paid for a show")
	scene_day(save)
	check(JSON.stringify(save.battle) == rounds, "nothing is counted")
	scene.tell("throw")
	await _until(scene, "show")
	scene.queue_free()
	await _frames(3)


## The penguin of the day changes by itself.
func scene_day(save: Node) -> void:
	save.battle.day = {}


func _until(scene: Node, state: String) -> void:
	for i in 200:
		if scene.state == state:
			return
		await process_frame
	check(false, "the screen never came to " + state)


func _frames(count: int) -> void:
	for i in count:
		await process_frame
