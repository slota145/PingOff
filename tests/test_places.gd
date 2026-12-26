extends "res://tests/test_base.gd"
## The places of the big island: ways over the bridges, and penguins playing in every place without getting lost or stuck.
## Only some places: godot --headless --fixed-fps 30 --path . -s res://tests/test_places.gd -- lighthouse rink
## Places without a script yet are left out.

var Catalog: GDScript = load("res://scripts/core/catalog.gd")


func run() -> void:
	seed(8)
	var ids: Array = Catalog.PLACES.keys()
	var ready: Array = ids.filter(func(id: String) -> bool: return ResourceLoader.exists("res://scripts/world/places/%s.gd" % id))
	var wanted: Array = OS.get_cmdline_user_args()
	var part := 0
	if wanted.is_empty():
		wanted = ready
	elif wanted[0] == "part":  # a third of them: tests/run_tests.sh runs all three at the same time
		part = int(wanted[1])
		wanted = range(ready.size()).filter(func(i: int) -> bool: return i % 3 == part - 1).map(func(i: int) -> String: return ready[i])
	check(not wanted.is_empty(), "%d places" % wanted.size())
	save.penguins.assign(["kaniek", "emperor", "rockhopper", "chick", "blue", "king", "chubby", "beanie", "hawaii", "dragon", "astronaut", "ola", "olek", "chef"])
	save.bay = 2
	save.out.assign(save.penguins)
	for id: String in wanted:
		await _one(id)


## The bay with only this place (as if it was the last one bought).
func _one(id: String) -> void:
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(3)
	var bay := current_scene
	var place: Node = bay.island.add(id)
	bay.island.refresh_ways()
	bay._show_shore()
	bay.show_place(id)
	for side: String in place.gates():
		if not place.map.way(place.care_spot, place.gate(side)).size() > 0 or place.map.free_near(place.gate(side)).distance_to(place.gate(side)) > 0.5:
			check(false, "%s: no way to the gate %s" % [id, side])
	# everybody lives here now
	for who: Node3D in bay.residents:
		who.stop()
		who.position = place.map.random_place(0)
	await wait_frames(30)
	var worst := {"lost": ""}
	for round_ in 3:
		for who: Node in bay.residents:
			who.stop()
		await wait_frames(2)
		place.play()
		await wait_frames(2)
		var came: int = place.users().size()
		check(came > 0 or place.guests == 0, "%s: a tap calls somebody (%d)" % [id, came])
		var time := 0
		var high := 0.0
		while not place.users().is_empty() and time < 1200:
			for who: Node3D in place.users():
				high = maxf(high, who.position.y)
				_watch(who, place, worst)
			place._waiting = 99.0  # nobody new comes
			await process_frame
			time += 1
		check(time < 1200, "%s: everybody is done after %.1f s (up to %.1f m)" % [id, time / 30.0, high])
	# called away in the middle: at different moments
	for moment: int in [20, 75, 140, 230]:
		for who: Node in bay.residents:
			who.stop()
		await wait_frames(2)
		place.play()
		await wait_frames(moment)
		if place.users().is_empty():
			continue
		var who: Node3D = place.users()[0]
		bay.start_care(who, "hand")
		await wait_frames(30)
		check(who.toy == "" and who.position.distance_to(place.care_spot) < 0.6 and who.visible and who.scale.is_equal_approx(Vector3.ONE)
			and absf(who.rotation.x) + absf(who.rotation.z) < 0.01, "%s: stops for the player after %.1f s" % [id, moment / 30.0])
		bay.go_back()
		await wait_frames(30)
	# a minute and a half on their own
	place._waiting = 0.0
	var played := 0
	for i in 30 * 90:
		await process_frame
		for who: Node3D in bay.residents:
			if who.toy == id:
				played = maxi(played, place.users().size())
			if bay.island.at(who.position) == place:
				_watch(who, place, worst)
	check(played > 0, "%s: they play without the player too (%d at once)" % [id, played])
	check(played <= place.seats, "%s: never more than there are seats" % id)
	check(worst.lost == "", "%s: nobody got lost %s" % [id, worst.lost])


func _watch(who: Node3D, place: Node, worst: Dictionary) -> void:
	var at: Vector3 = who.position - place.position
	if worst.lost == "" and (not who.position.is_finite() or at.y < -1.6 or at.y > 12.0 or (who.away and who.toy == place.id and (absf(at.x) > 7.5 or absf(at.z) > 6.8))
			or (who.steps.is_empty() == false and not who.away and who.toy == "" and not who.held and who.position.y > 4.0)):
		worst.lost = "%s %s %s" % [who.species, at, who.steps.slice(0, 1)]
