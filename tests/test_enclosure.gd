extends "res://tests/test_base.gd"
## The enclosure: penguins live on their own for a few minutes without leaving their places, and every kind of care
## can be finished with a finger and pays coins. Needs --fixed-fps (tests/run_tests.sh).


func run() -> void:
	seed(11)
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(3)
	var bay := current_scene
	check(bay.residents.size() == 4, "four penguins")
	check(bay.map.land_at(bay.map.banks[0][0]) != bay.map.land_at(bay.map.banks[1][0]), "two pieces of land")
	check(bay.map.way(bay.map.banks[1][0], bay.map.climb[0]).size() > 1, "a way to the slide")

	var stances := {}
	var lost := ""
	var wishes := 0
	for i in 30 * 180:
		await process_frame
		for who in bay.residents:
			stances[who.stance] = true
			wishes += 1 if who.wish != "" else 0
			var ok: bool = absf(who.position.x) < 9.0 and absf(who.position.z) < 6.0 and who.position.y > -0.8 and who.position.y < 4.5
			if not ok and lost == "":
				lost = "%s %s" % [who.species, who.position]
	check(lost == "", "nobody got lost %s" % lost)
	for stance: String in ["stand", "belly", "swim", "float", "nap"]:
		check(stances.has(stance), "seen in three minutes: %s" % stance)
	check(wishes > 0, "penguins have wishes")
	for who in bay.residents:
		who.stop()
	await wait_frames(60)

	var expected := 0
	for i in 4:
		var who: Node3D = bay.residents[i]
		var tool: String = bay.WISHES[i]
		who.make_wish(tool)
		bay.start_care(who, tool)
		await wait_frames(40)
		await _care_for(bay, who, tool)
		expected += 10
		check(save.coins == expected and who.wish == "", "%s with the %s: 10 coins (%d)" % [who.species, tool, save.coins])
		await wait_frames(80)
		check(bay.care.tool == "hand" and bay.care._tufts.is_empty() and bay.care._dirt.is_empty() and bay.care._foam.is_empty() and not who.needs(tool),
			"%s stays clean and tidy" % who.species)
		bay.care.choose(tool)
		check(bay.care._tufts.is_empty(), "and is not ruffled again")
		await _care_for(bay, who, tool)
		expected += 3
		check(save.coins == expected, "again without a wish: 3 coins (%d)" % save.coins)
		bay.go_back()
		check(bay.care.who == null and not who.held, "%s is free again" % who.species)
		await wait_frames(30)

	# a fish pulled out of the button: to a hungry penguin in the bay, then close up
	var hungry: Node3D = bay.residents[1]
	for who in bay.residents:
		who.stop()
		who.make_wish("")
		who.steps.append({"wait": 60.0})
	hungry.make_wish("fish")
	await wait_frames(20)
	await _drag_fish(bay, hungry, Vector2(40, 30))
	expected += 10
	check(save.coins == expected and hungry.wish == "" and bay.care.who == null and hungry.watch == Vector2.INF, "a fish carried to a penguin in the bay (%d)" % save.coins)
	await wait_frames(60)
	await _drag_fish(bay, hungry, Vector2(40, 30))
	check(save.coins == expected, "a full one gets a fish for love, not for coins")
	bay.start_care(hungry, "hand")
	await wait_frames(40)
	for i in 3:
		await _drag_fish(bay, hungry, Vector2(170, 90))
	await wait_frames(4)
	expected += 3
	check(save.coins == expected, "three fish from the button close up, let go near the beak (%d)" % save.coins)
	await wait_frames(80)
	bay.go_back()
	await wait_frames(30)

	# leaving in the middle of a shower
	bay.start_care(bay.residents[0], "sponge")
	await wait_frames(40)
	bay.care._done()
	await wait_frames(5)
	bay.go_back()
	await wait_frames(120)
	check(save.coins == expected and not bay.residents[0].held, "leaving in the middle of the finale pays nothing and breaks nothing")
	bay.go_back()
	await wait_frames(4)
	check(current_scene.scene_file_path == game.MAIN_MENU, "the arrow leads to the menu")


## Presses the fish button, pulls the fish to a place near the beak and lets go.
func _drag_fish(bay: Node, who: Node3D, off: Vector2) -> void:
	var from: Vector2 = bay.hud.tool_place("fish")
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = from
	root.push_input(press, true)
	var to := from
	for i in 12:
		to = bay.camera.unproject_position(who.beak_position()) + off
		var move := InputEventMouseMotion.new()
		move.position = from.lerp(to, (i + 1) / 12.0)
		root.push_input(move, true)
		await process_frame
	press = press.duplicate()
	press.pressed = false
	press.position = to
	root.push_input(press, true)
	await wait_frames(8)


## Moves a finger over the penguin like a child does: big circles.
func _care_for(bay: Node, who: Node3D, tool: String) -> void:
	var before: int = save.coins
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	for i in 500:
		var at: Vector2 = bay.camera.unproject_position(who.global_position + Vector3(0, who.tall() * 0.55, 0))
		var tall: float = at.distance_to(bay.camera.unproject_position(who.global_position)) / 0.55
		at += Vector2(sin(i * 0.31) * maxf(0.24, 0.62 * who.get_script().get_base_script().SHAPES[who.species].body.x / who.tall()), cos(i * 0.113) * 0.42) * tall
		if tool == "fish":
			at = bay.camera.unproject_position(who.beak_position())
		press.position = at
		if i % 40 == 0 or tool == "fish":
			root.push_input(press, true)
		var move := InputEventMouseMotion.new()
		move.position = at
		root.push_input(move, true)
		await process_frame
		if save.coins != before:
			return
