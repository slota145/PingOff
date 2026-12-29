extends "res://tests/test_base.gd"
## The snowy trail: steps, prizes, tasks, the wardrobe, the walk on the screen, and what the player wears in a round.


func run() -> void:
	_prizes()
	_steps()
	_tasks()
	_saved()
	await _walk()
	await _wardrobe()
	await _in_round()


func _fresh() -> void:
	save.floe = save.get_script()._known_floe({})
	save.coins = 0


func _prizes() -> void:
	var things: Array = save.trail_things()
	var once := {}
	for id: String in things:
		once[id] = true
	check(things.size() == once.size() and things.size() >= 36, "every thing of the trail lies there once (%d)" % things.size())
	var shown := true
	var named := true
	for id: String in things:
		shown = shown and ResourceLoader.exists("res://assets/ui/%s.png" % id)
		var key: String = load("res://scripts/ui/trail_hud.gd").name_of(id)
		named = named and tr(key) != key
	check(shown and named, "each has a picture and a name")
	for land: Array in Catalog.TRAIL:
		check(land.size() == 20 and str(land[-1]).begins_with("glider_"), "a land has twenty stones and a glider at its end")
	for id: String in things:
		if id.begins_with("smoke_"):
			check(load("res://scripts/world/floe/floe_sparks.gd").SMOKES.has(id), "%s can be drawn" % id)


func _steps() -> void:
	_fresh()
	var got: Dictionary = save.floe_over(9, 0, "last", 0)
	check(got.steps == 1 and save.floe.steps == 1, "a lost round is a step too")
	check(save.coins == got.coins + 15, "the coins of the stone are there at once")
	got = save.floe_over(1, 2, "team", 9)
	check(got.steps == 3, "hits and a victory: more steps")
	check("smoke_bubbles" in save.floe.won, "the first smoke is won")
	save.trail_walk(16)
	check(save.has_glider("glider_owl") and save.floe.steps == 20, "the treasure of the forest is a glider")
	save.trail_walk(60)
	check(save.floe.won.size() == save.trail_things().size() - 20, "after the last stone everything of the first walk is won")
	var before: int = save.coins
	save.trail_walk(20)
	check(save.coins == before + 14 * Catalog.TRAIL_AGAIN + 5 * Catalog.TRAIL_GIFT and Catalog.TRAIL_MORE[0][0] in save.floe.won, "the second walk: coins, presents and a new thing in the chest")
	save.trail_walk(5 * 80 - 20)
	var all := true
	for id: String in save.trail_things():
		all = all and (id in save.floe.won) and (not id.begins_with("glider_") or save.has_glider(id))
	check(all, "after six laps everything is won")
	before = save.coins
	save.trail_walk(4000)
	check(save.coins == before + 50 * 4 * (14 * Catalog.TRAIL_AGAIN + 5 * Catalog.TRAIL_GIFT + Catalog.TRAIL_CHEST), "and the trail goes on for ever")
	# who had walked further when the chests had only coins
	var old: Dictionary = save.get_script()._known_floe({"steps": 125, "seen": 101, "won": ["smoke_bubbles"]})
	check(old.won.has("smoke_snow") and old.won.has("gun_frost") and old.gifts == ["smoke_snow"], "chests passed before give their things now")
	var again: Dictionary = save.get_script()._known_floe(JSON.parse_string(JSON.stringify(old)))
	check(again.gifts == ["smoke_snow"] and again.won == old.won, "once")
	old = save.get_script()._known_floe({"steps": 170, "won": ["glider_nightowl"]})
	check("glider_nightowl" in old.gliders, "a glider that is won can be flown")
	save.coins = 5000
	_fresh()
	save.coins = 5000
	check(not save.buy_glider("glider_owl") and save.coins == 5000, "a glider from the trail is not for sale")


func _tasks() -> void:
	_fresh()
	var ok := true
	for i in 60:
		var tasks: Array = save.floe_tasks()
		var ids := {}
		var anywhere := 0
		for one: Dictionary in tasks:
			ids[one.id] = true
			anywhere += int(not Catalog.FLOE_TASKS[one.id].island)
			ok = ok and ResourceLoader.exists("res://assets/ui/%s.png" % ("floe_cube" if one.id == "cube" else "task_" + one.id))
		ok = ok and tasks.size() == 3 and ids.size() == 3 and anywhere == 2
		var first: Dictionary = tasks[i % 3]
		var what: String = first.id
		var moved: Dictionary = save.floe_did(what, 1000)
		ok = ok and moved.have == moved.goal and save.floe_did(what).is_empty()
		var got: Dictionary = save.floe_over(5, 0, "team", 0)
		ok = ok and got.steps == 2 and got.tasks == [what] and save.floe.tasks.all(func(one: Dictionary) -> bool: return one.id != what)
	check(ok, "three different tasks, a finished one is worth a step and another takes its place")
	var some: Dictionary = save.floe_tasks()[0]
	some.have = 0
	save.floe_did(some.id)
	save.floe_over(5, 0, "team", 0)
	check(save.floe.tasks.any(func(one: Dictionary) -> bool: return one.id == some.id and one.have == 1) or some.goal == 1, "a started task waits for the next round")


func _saved() -> void:
	_fresh()
	save.trail_walk(9)
	save.floe.seen = 4
	save.wear_look("gun", "gun_candy")
	save.wear_look("gun", "gun_gold")
	check(save.floe.gun == "gun_candy", "only what is won can be worn")
	var tasks: Array = save.floe_tasks().duplicate(true)
	save.save_game()
	_fresh()
	save.load_game()
	check(save.floe.steps == 9 and save.floe.seen == 4 and save.floe.gun == "gun_candy" and save.floe.won.size() == 4, "the trail is saved")
	check(str(save.floe.tasks) == str(tasks), "and the tasks")
	var odd: Dictionary = save.get_script()._known_floe({"steps": "x", "seen": 77, "won": [3, "gun_x"], "gun": 5, "tasks": [{"id": "nothing"}, 7]})
	check(odd.steps == 0 and odd.seen == 0 and odd.won.is_empty() and odd.gun == "" and odd.tasks.is_empty(), "a strange file does no harm")


func _open(file: String) -> Node:
	game.go(file)
	await wait_frames(3)
	while not current_scene or current_scene.scene_file_path != file:
		await wait_frames(1)
	await wait_frames(4)
	return current_scene


func _walk() -> void:
	_fresh()
	save.trail_walk(21)
	save.floe.seen = 17
	var had: int = save.coins
	var trail: Node = await _open("res://scenes/trail.tscn")
	var shown := 0
	for i in 1500:
		await wait_frames(1)
		if trail.hud.get_node_or_null("Prize") and not trail.hud.get_node("Prize").is_queued_for_deletion():
			shown += 1
			(trail.hud.get_node("Prize/Wear") as Button).pressed.emit()
		if trail.state == "wait":
			break
	check(save.floe.seen == 21 and trail.state == "wait", "the penguin walks all its steps, through the gate as well")
	check(shown == 2 and save.floe.glider == "glider_owl", "the bubble and the glider from the chest are shown and put on")
	check(trail.penguin.position.distance_to(trail.stone_at(20) + Vector3(0, 0.25, 0)) < 0.05, "it stands on its stone")
	await wait_frames(150)
	check(trail.hud._coins.amount == had and trail.hud._coins._coming == 0, "the plate shows the right coins at the end")
	for x: float in [70.0, 120.0, 158.0, 3.0]:  # look ahead: all lands come and go
		trail._free = true
		trail._look = x
		await wait_frames(6)
	check(trail._built.size() <= 4, "lands far away are not kept")
	trail._tap(trail.camera.unproject_position(trail.penguin.position))
	await wait_frames(4)
	# the last gate, and all over again
	save.floe.steps = 81
	save.floe.seen = 79
	trail = await _open("res://scenes/trail.tscn")
	for i in 1500:
		await wait_frames(1)
		trail.hud.close_prize()
		if trail.state == "wait":
			break
	check(save.floe.seen == 81 and trail.penguin.position.x < 3.0, "behind the last gate the trail begins again")
	check(trail.lap_number() == 2 and trail.hud._lap.visible, "and the medal says 2")
	for lap in range(2, 8):  # every time of the day, a present, a chest with something new
		_fresh()
		save.trail_walk(lap * 80 - 1 - 60 + 1)
		save.floe.seen = save.floe.steps - 3
		trail = await _open("res://scenes/trail.tscn")
		var prizes := 0
		for i in 1500:
			await wait_frames(1)
			prizes += int(is_instance_valid(trail.hud._prize))
			trail.hud.close_prize()
			if trail.state == "wait":
				break
		check(save.floe.seen == save.floe.steps and trail.lap_number() == lap and (prizes > 0) == (lap < 7), "lap %d can be walked" % lap)
	save.floe.gifts = ["smoke_snow", "gun_frost"]
	trail = await _open("res://scenes/trail.tscn")
	var handed := 0
	for i in 600:
		await wait_frames(1)
		handed += int(is_instance_valid(trail.hud._prize))
		trail.hud.close_prize()
		if trail.state == "wait":
			break
	check(handed == 2 and save.floe.gifts.is_empty() and trail.state == "wait", "what waited is handed over")


func _wardrobe() -> void:
	_fresh()
	save.trail_walk(8)
	var closet: GDScript = load("res://scripts/ui/floe_closet.gd")
	closet.page = "gun"
	var floe: Node = await _open("res://scenes/floe.tscn")
	check(floe.hud._choose.find_child("Tasks", true, false).get_child_count() == 3, "three tasks before the round")
	floe.hud.open_closet()
	await wait_frames(3)
	var shop: Control = floe.hud._window
	check(shop.find_child("Grid", true, false).get_child_count() == 16, "fifteen looks and the plain one")
	(shop.find_child("gun_candy", true, false) as Button).pressed.emit()
	await wait_frames(4)
	check(save.floe.gun == "gun_candy" and floe.actors[0].outfit == "gun_candy" and floe.actors[0]._gun.visible, "the penguin holds the candy launcher")
	for slot: String in ["smoke", "dance", "shout", "glider"]:
		closet.page = slot
		floe.hud.open_closet()
		await wait_frames(3)
		var id: String = {"smoke": "smoke_bubbles", "dance": "dance_top", "shout": "shout_laugh", "glider": "umbrella"}[slot]
		(floe.hud._window.find_child(id, true, false) as Button).pressed.emit()
		await wait_frames(30)
		check(save.floe[slot] == id, "%s chosen" % id)
	closet.page = "gun"
	floe.hud.open_closet()
	await wait_frames(3)
	(floe.hud._window.find_child("gun_gold", true, false) as Button).pressed.emit()
	await wait_frames(6)
	check(current_scene.scene_file_path == "res://scenes/trail.tscn", "what is not won yet shows where it waits")


func _in_round() -> void:
	save.floe.mode = "team"
	save.floe.tasks = [{"id": "hit", "goal": 2, "have": 0}, {"id": "cube", "goal": 2, "have": 0}, {"id": "glide", "goal": 20, "have": 0}]
	var floe: Node = await _open("res://scenes/floe.tscn")
	floe.map = "castle"
	floe.start(4)
	await wait_frames(60)
	floe._on_hurt(floe.game.fighters[2], floe.me, 5.0)
	floe._on_hurt(floe.game.fighters[3], floe.me, 5.0)
	check(save.floe.tasks[0].have == 1, "the snowballs of one throw count once")
	floe.me.state = "play"
	floe._shouted = -9.0
	floe.shout()
	await wait_frames(5)
	check(is_instance_valid(floe.actors[0]._shout), "a bubble over the head")
	for id: String in ["smoke_rainbow", "smoke_fish", "smoke_comet"]:
		floe._sparks.smoke = id
		floe._sparks.splash(floe.me.at)
		await wait_frames(20)
	var steps: int = save.floe.steps
	floe.game.points[floe.me.team] = 99
	for i in 900:
		await wait_frames(1)
		if floe.state == "card" or floe.hud.find_child("Result", true, false):
			break
	check(save.floe.steps > steps and floe._podium != null, "the end: a podium and steps on the trail")
	var way: Button = floe.hud.find_child("Ways", true, false).get_node("Trail")
	way.pressed.emit()
	await wait_frames(6)
	check(current_scene.scene_file_path == "res://scenes/trail.tscn", "and on to the trail")
