extends "res://tests/test_base.gd"
## The workshop of the belly slide and what the penguin slides on (scripts/world/slide/slide_gear.gd, scripts/ui/slide_workshop.gd).


func run() -> void:
	seed(4)
	_saved()
	await _workshop()
	await _parts()
	for id: String in ["ring", "tray", "tub", "surf", "melon", "carpet", "bob", "cloud", "sledge"]:
		await _ride(id)
	await _ring()
	await _melon()
	await _sledge()
	await _surf()


func _begin(gear: String, parts := {}) -> Node:
	save.slide = {"gear": gear, "own": [gear], "parts": parts}
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	return current_scene


func _saved() -> void:
	var known: Dictionary = save._known_slide({"gear": "tub", "own": ["tub", "tub", "nothing", 5], "parts": {"speed": 99, "heart": "x", "other": 3}})
	check(known.gear == "tub" and known.own == ["tub"], "only known gear is kept")
	check(known.parts == {"speed": 5}, "levels stay in their limits")
	check(save._known_slide({"gear": "bob", "own": []}).gear == "belly", "nobody slides on what is not bought")
	check(save._known_slide("junk") == {"gear": "belly", "own": [], "parts": {}}, "junk in the save does no harm")


func _workshop() -> void:
	save.powers.clear()
	save.coins = 300
	var ride: Node = await _begin("belly")
	save.slide.own = []
	ride._hud.open_workshop()
	await wait_frames(4)
	var work: Node = ride._hud._window
	work._body.get_node("ring").pressed.emit()
	await wait_frames(4)
	check(work.tried == "ring" and save.slide.gear == "belly" and save.coins == 300, "a tap only tries the ring on")
	check(work._buy.visible and work._runner.stance == "sit", "the penguin sits in it and it can be bought")
	work._buy.pressed.emit()
	await wait_frames(3)
	check(save.slide.gear == "ring" and save.coins == 150 and not work._buy.visible, "bought and taken at once")
	check(ride.gear.id == "ring", "the slide outside has it too")
	work._body.get_node("sledge").pressed.emit()
	work._buy.pressed.emit()
	await wait_frames(3)
	check(save.coins == 150 and save.slide.gear == "ring", "no money, no golden sledge")
	work._body.get_node("belly").pressed.emit()
	await wait_frames(3)
	check(save.slide.gear == "belly" and absf(ride.runner.position.x) + absf(ride.runner.position.z) < 0.01, "back on the belly")
	work.page = "parts"
	work._fill()
	work._body.get_node("speed").pressed.emit()
	await wait_frames(2)
	check(save.slide.parts.speed == 1 and save.coins == 70, "faster belly bought")
	work._body.get_node("heart").pressed.emit()
	await wait_frames(2)
	check(not save.slide.parts.has("heart") and save.coins == 70, "too little for a heart")
	work.page = "gear"
	work.go_back()
	await wait_frames(4)
	check(current_scene.state == "choose", "the slide waits")


func _parts() -> void:
	var plain: Node = await _begin("belly")
	plain.start()
	check(plain.hearts == 3 and not plain.dashing() and plain.track.quick == 0.0, "nothing extra without the workshop")
	var ride: Node = await _begin("belly", {"heart": 2, "start": 3, "coin": 5, "luck": 3, "speed": 5})
	ride.count_down()
	for i in 200:
		if ride.state == "run":
			break
		await process_frame
	await wait_frames(3)
	check(ride.hearts == 5 and ride._hud._hearts[4].visible, "five hearts")
	check(ride.dashing() and ride.track.quick > 10.0, "the great start and the higher top speed")
	check(ride.track.luck == 3 and ride.track.rich == 16.0, "the track knows about the parts")
	var seen := {1: 0, 5: 0}
	for item: Dictionary in ride.track.items:
		if item.kind == "coin":
			seen[int(item.worth)] = seen.get(int(item.worth), 0) + 1
	check(seen[5] > 0 and seen[1] > seen[5], "some coins are great ones (%d of %d)" % [seen[5], seen[1] + seen[5]])


func _ride(id: String) -> void:
	var ride: Node = await _begin(id)
	ride.start()
	var far := 0.0
	for i in 260:
		ride._safe = 1.0
		await process_frame
		far = maxf(far, (ride.runner.global_position - ride.gear.global_position).length())
	check(ride.gear.visible and ride.runner.stance == ride.gear.stance(), id + " carries the penguin")
	check(far < 1.7, "%s: the penguin stays on it (%.2f)" % [id, far])
	ride._switch_on("heli")
	ride.kit.begin("heli", ride.powers.heli)
	await wait_frames(3)
	check(not ride.gear.visible, id + " is away while the helicopter flies")
	ride.powers.heli = 0.02
	for i in 120:
		ride._safe = 1.0
		await process_frame
	check(ride.gear.visible, id + " is back")
	ride._finish()
	await wait_frames(90)
	check(ride.gear.position.x > 1.0 and ride.runner.position.length() < 1.0, id + " stands beside the penguin at the end")


func _dot(ride: Node) -> Node3D:
	var node := Node3D.new()
	ride.add_child(node)
	return node


func _hit(ride: Node) -> void:
	ride._safe = 0.0
	ride._crash({"kind": "snowman", "node": _dot(ride), "s": ride.s + 0.4, "u": ride.u})
	await wait_frames(2)


func _ring() -> void:
	var ride: Node = await _begin("ring")
	ride.start()
	await wait_frames(20)
	await _hit(ride)
	check(ride.hearts == 3 and ride._flying, "the ring bounces off the first snowman")
	await wait_frames(60)
	await _hit(ride)
	check(ride.hearts == 2, "the second one takes a heart")


func _melon() -> void:
	var ride: Node = await _begin("melon")
	ride.start()
	var item := {}
	for i in 900:
		ride._safe = 1.0
		await process_frame
		for one: Dictionary in ride.track.items:  # steer at the next snowman
			if one.kind == "snowman" and float(one.s) > ride.s + 5.0:
				ride.goal = float(one.u)
				break
		for one: Dictionary in ride.track.items:
			if one.has("aimed"):
				item = one
		if not item.is_empty():
			break
	for i in 40:  # it flies as long as the way is
		if item.has("met"):
			break
		await process_frame
	check(item.has("met"), "a seed knocks a snowman over")


func _sledge() -> void:
	var ride: Node = await _begin("sledge")
	ride.start()
	var before: int = ride.coins
	for i in 6:
		ride._collect({"kind": "coin", "worth": 1, "node": _dot(ride), "s": ride.s, "u": 0.0})
	check(ride.coins - before == 8, "six coins are worth eight (%d)" % (ride.coins - before))


func _surf() -> void:
	var tops: Array[float] = []
	for id: String in ["belly", "surf"]:
		var ride: Node = await _begin(id)
		ride.start()
		await wait_frames(40)
		ride.track._ramp(ride.s + 12.0, 0.0, false)
		var top := 0.0
		for i in 150:
			ride._safe = 1.0
			ride.goal = 0.0
			await process_frame
			top = maxf(top, ride.height)
		tops.append(top)
	check(tops[1] > tops[0] + 0.3, "the board jumps higher (%.1f, %.1f)" % [tops[0], tops[1]])
