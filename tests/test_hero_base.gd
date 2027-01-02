extends "res://tests/test_base.gd"
## The secret base of the heroes: who stands where, what a tap does, what is kept, and the way to the city.

const SCENE := "res://scenes/hero_base.tscn"


func _frames(n: int) -> void:
	for k in n:
		await process_frame


func _enter(found: int, helps: int, gems: int) -> Node:
	var save := root.get_node("Save")
	save.hero = {"found": HeroBook.FISH.keys().slice(0, found), "hero": "captain", "stars": {}, "helps": helps, "gems": HeroBook.CRYSTALS.keys().slice(0, gems), "calls": {"mech": 1}}
	change_scene_to_file(SCENE)
	await _frames(3)
	return current_scene


func _tap(base: Node, what: String, k: int) -> void:
	base.set("_way", 1.0)
	base.call("_look_on", 0.0)
	base.call("tap", (base.get("camera") as Camera3D).unproject_position((base.call("goals_at", what, k) as Vector3) * 1.25))


func run() -> void:
	var save := root.get_node("Save")
	save.path = "user://test_hero_base.json"
	save.penguins.assign(["kaniek", "king", "chef", "pirate", "diver", "knight", "gentoo"])
	# the crew
	check(HeroBook.crew("kaniek", [], ["kaniek"]) == (["king", "pirate", "diver", "chef"] as Array[String]), "with one penguin the city sends four friends")
	check(HeroBook.crew("king", ["king", "chef", "gold"], ["king", "chef", "kaniek"]) == (["chef", "kaniek", "pirate", "diver"] as Array[String]), "only those who are there, never oneself")
	var known: Dictionary = save._known_hero({"crew": ["king", "king", 5, "nobody", "chef", "pirate", "diver", "knight"]})
	check(known.crew == ["king", "chef", "pirate", "diver"], "a strange crew in the saved game is put right")
	check(save._known_hero(null).crew == [], "no crew at first")

	# little has been found
	var base := await _enter(5, 0, 7)
	check(base.robots.size() == 5 and base.bodies.size() == 5, "five robots in five boxes")
	var places: Array = base.bodies.map(func(body: HeroBody) -> float: return Vector2(body.at.x, body.at.z).length())
	check(places.max() - places.min() < 0.01 and absf(base.bodies[0].at.x + base.bodies[4].at.x) < 0.01, "they stand in a half circle")
	await _frames(100)
	check(base._hero_at == "stage" and base.team[0].position.distance_to(base.STAGE + base.SPOTS[0]) < 0.7, "the slide ends on the stage")
	_tap(base, "suit", 1)
	check(base.look == "suit" and base.index == 1 and save.hero.hero == "rope", "a tap on a suit that is there puts it on")
	check(base.hud._go.visible and base._hero_at == "case", "the player stands beside it")
	await _frames(30)
	base.hud.turned.emit(1)
	check(base.index == 2 and save.hero.hero == "rope" and not base.hud._go.visible, "what is still missing cannot be put on")
	await _frames(30)
	base.show_all()
	await _frames(100)
	check(base.look == "all" and base._hero_at == "stage", "back down the slide")
	_tap(base, "robot", 2)
	check(base.look == "robot" and not base.hud._go.visible and not base.hud._shift.visible, "the rhino still sleeps")
	base.shift(2)
	check(not base.bodies[2].machine, "and does not change")
	base.hud.turned.emit(-2)
	check(base.index == 0 and base.hud._shift.visible, "the spider is awake")
	base.hud.shift_pressed.emit()
	await _frames(45)
	check(base.bodies[0].machine and base.robots[0].shape > 0.95, "it becomes a jet")
	base.show_all()
	await _frames(70)
	check(not base.robots[0].visible and base._stills.has("0 true"), "nobody looks: one baked mesh")
	_tap(base, "mech", 0)
	check(base.look == "mech" and not base.hud._go.visible, "the mech waits for its crystals")
	base.show_all()
	await _frames(40)

	# everything has been found
	base = await _enter(20, 20, 25)
	await _frames(100)
	var before: Array[String] = base.crew.duplicate()
	check(before.size() == 4 and not "kaniek" in before, "four friends")
	base.choose(2, "gentoo")
	check(base.crew[1] == "gentoo" and save.hero.crew == base.crew and base.team[2].species == "gentoo", "another friend is kept")
	base.choose(1, "gentoo")
	check(base.crew[0] == "gentoo" and base.crew[1] == before[0], "two friends change places")
	base.choose(1, "kaniek")
	check(base._favourite() == "gentoo" and base.crew[0] == "kaniek", "the player and a friend change places")
	base.choose(0, "knight")
	check(base._favourite() == "knight" and base.crew.size() == 4 and not "knight" in base.crew, "the player chooses himself")
	base.choose(3, "gold")
	check(not "gold" in base.crew, "only own penguins")
	var suits: Array = range(5).map(func(n: int) -> String: return base._suit_of(n))
	check(suits[0] == save.hero.hero and range(5).all(func(n: int) -> bool: return suits.count(suits[n]) == 1), "five different suits: %s" % [suits])
	check(HeroBook.others("captain", 99, 99) == (["magic", "night", "robo", "puff"] as Array[String]) and HeroBook.others("ice", 10, 0).slice(0, 2) == (["rope", "captain"] as Array[String]), "the friends wear the newest suits")
	_tap(base, "team", 3)
	check(is_instance_valid(base.hud._window), "a tap on a friend opens the list")
	base.hud.close_window()
	await _frames(3)
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	for k in 160:  # a child taps everywhere
		var size: Vector2 = root.get_visible_rect().size
		match dice.randi_range(0, 7):
			0:
				base._on_back() if base.look != "all" else base.slide()
			1:
				base.hud.turned.emit(1)
			2:
				base.hud.shift_pressed.emit()
			3:
				base.hud.dragged.emit(dice.randf_range(-300, 300))
			4:
				base.choose(dice.randi_range(0, 4), save.penguins[dice.randi_range(0, 6)])
			_:
				base.set("_way", 1.0)
				base.tap(Vector2(dice.randf() * size.x, dice.randf() * size.y))
				base.hud.close_window()
		await _frames(dice.randi_range(1, 25))
	check(base.is_inside_tree() and base.team.size() == 5 and base.crew.size() == 4, "the base holds")

	# to the city with the mech: the chosen friends come along
	base.show_all()
	var friends: Array[String] = base.crew.duplicate()
	base._open("mech", 0)
	base.hud.go_pressed.emit()
	for k in 200:
		await process_frame
		if current_scene and current_scene.scene_file_path.ends_with("hero.tscn") and current_scene.state == "film":
			break
	check(current_scene.state == "film" and current_scene._film.id == "mech", "the film of the mech begins at once")
	if current_scene.state == "film":
		check(current_scene._film.crew.slice(1).map(func(one: Array) -> String: return one[1]) == (friends as Array), "with the friends of the base")
		current_scene._film.skip()
		await _frames(5)
		check(current_scene.game.body.robot == "mech", "and one sits in it")
	# and with a robot
	(load("res://scripts/world/hero.gd") as GDScript).set("arrive", "tiger")
	change_scene_to_file("res://scenes/hero.tscn")
	for k in 200:
		await process_frame
		if current_scene and current_scene.get("state") == "film":
			break
	check(current_scene.state == "film" and current_scene._film.id == "tiger", "the tiger comes with its film")
	current_scene.go_back()
	await _frames(3)
