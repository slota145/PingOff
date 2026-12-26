extends "res://tests/test_base.gd"
## Every day: three tasks with rewards and a treasure to dig out of the snow with a finger.

const Catalog := preload("res://scripts/core/catalog.gd")


func run() -> void:
	seed(11)
	_days()
	_tasks()
	_places()
	await _digging()
	await _window()


func _days() -> void:
	save.daily = {}
	check(save.new_day("2030-01-01") and save.daily.tasks.size() == 3, "a new day: three tasks")
	var kinds: Array = save.daily.tasks.map(func(task: Dictionary) -> String: return task.kind)
	check(kinds[0] != kinds[1] and kinds[2] in ["metres", "coins"], "different ones, the last on the slide")
	check(not save.new_day("2030-01-01"), "nothing changes on the same day")
	save.daily.tasks[0].done = 1
	save.save_game()
	save.daily = {}
	save.load_game()
	check(save.daily.day == "2030-01-01" and save.daily.tasks[0].done == 1 and save.daily.tasks.size() == 3, "the day is in the saved game")
	check(save.new_day("2030-01-02") and save.daily.tasks.all(func(task: Dictionary) -> bool: return task.done == 0), "tomorrow starts from nothing")
	for bad: Variant in [3, {}, {"day": "x", "tasks": [{"kind": "fly"}]}, {"day": 5, "tasks": []}]:
		check(save._known_day(bad).is_empty(), "a broken day is thrown away")


func _tasks() -> void:
	save.coins = 0
	save.daily = {"day": save.date(), "bonus": false, "treasure": true, "tasks": [
		{"kind": "brush", "goal": 2, "done": 0, "taken": false}, {"kind": "metres", "goal": 200, "done": 0, "taken": false}, {"kind": "coins", "goal": 40, "done": 0, "taken": false}]}
	var heard: Array = []
	var listen := func(kind: String) -> void: heard.append(kind)
	save.task_done.connect(listen)
	save.progress("brush")
	save.progress("fish")
	check(save.take_reward(0) == 0 and save.rewards() == 0, "one brushing of two is not enough")
	save.progress("brush")
	save.progress("brush")
	check(heard == ["brush"] and save.rewards() == 1 and save.daily.tasks[0].done == 2, "the second one is")
	check(save.take_reward(0) == 15 and save.take_reward(0) == 0 and save.coins == 15, "the reward comes once")
	save.progress("metres", 150)
	save.progress("metres", 120)
	check(save.daily.tasks[1].done == 150, "metres count in one ride")
	save.progress("metres", 512)
	save.progress("coins", 25)
	save.progress("coins", 25)
	check(save.rewards() == 2 and save.take_reward(-1) == 0, "coins add up; no present before all rewards are taken")
	save.take_reward(1)
	save.take_reward(2)
	check(save.take_reward(-1) == Catalog.DAY_BONUS and save.take_reward(-1) == 0 and save.coins == 15 + 25 + 25 + 40, "and a present for all three")
	save.task_done.disconnect(listen)


## A good place on every day and in every bay.
func _places() -> void:
	var bay: Node = load("res://scenes/enclosure.tscn").instantiate()
	root.add_child(bay)
	var good := 0
	var places: Dictionary = {}
	for size in 3:
		bay.map = load("res://scripts/world/bay_map.gd").new(size)
		for day in 40:
			save.daily.day = "2031-%d" % day
			var at: Vector3 = bay.treasure._place()
			good += int(bay.map.is_free(at) and bay.treasure._is_good(at, 0.5) and bay.map.can_block(at, 0.62) and at.y > bay.map.water)
			places[Vector3(at.x, size * 100, at.z).round()] = true
	check(good == 120, "a good place for the treasure every day (%d of 120)" % good)
	var counts := [0, 1, 2].map(func(size: int) -> int: return places.keys().filter(func(at: Vector3) -> bool: return is_equal_approx(at.y, size * 100.0)).size())
	check(counts.all(func(count: int) -> bool: return count >= 3), "in different places %s" % [counts])
	root.remove_child(bay)
	bay.free()


func _digging() -> void:
	save.finds.clear()
	save.daily = {}
	save.new_day()
	save.coins = 0
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(10)
	var bay := current_scene
	var chest: Node = bay.treasure
	check(chest.is_here() and not bay.map.is_free(chest.position), "a chest sticks out of the snow, penguins walk round it")
	var there: Vector3 = chest.position
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(10)
	bay = current_scene
	chest = bay.treasure
	check(chest.position.is_equal_approx(there), "in the same place all day")
	chest.show_place()
	await wait_frames(60)
	var residents: Array = bay.residents.duplicate()
	bay.residents.clear()  # nobody in the way of the finger
	bay.tap(bay.camera.unproject_position(chest.global_position + Vector3(0, 0.35, 0)))
	bay.residents.assign(residents)
	check(chest.digging and bay.building, "a tap: we dig")
	bay.open_egg()
	bay.go_back()
	await wait_frames(40)
	check(bay.hud._cursor.visible, "a hand shows how")
	var lumps: int = chest._lumps.size()
	var middle: Vector2 = bay.camera.unproject_position(chest.global_position + Vector3(0, 0.3, 0))
	var time := 0
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = middle
	root.push_input(press, true)
	var last := middle
	while chest.prize.is_empty() and time < 400:
		var move := InputEventMouseMotion.new()
		move.button_mask = MOUSE_BUTTON_MASK_LEFT
		move.position = middle + Vector2(sin(time * 0.31) * 190.0, cos(time * 0.13) * 130.0)
		move.relative = move.position - last
		last = move.position
		root.push_input(move, true)
		await process_frame
		time += 1
	check(lumps >= 14 and time > 20 and time < 300, "%d lumps of snow rubbed away in %.1f s" % [lumps, time / 30.0])
	check(save.daily.treasure and save.finds.size() == 1 and save.coins == chest.prize.coins, "saved at once: %s and %d coins" % [save.finds, save.coins])
	time = 0
	while not is_instance_valid(bay.hud._card) and time < 300:
		await process_frame
		time += 1
	check(time < 200 and chest._find != null, "the chest opens")
	await wait_frames(30)
	chest.finish()
	await wait_frames(10)
	check(not bay.building and not chest.is_here() and bay.map.is_free(there) and bay.hud._egg.visible, "back in the bay, the place is free again")
	chest.dig()
	check(not chest.digging, "one treasure a day")
	for i in 11:
		save.dig_treasure()
	check(save.finds.size() == 12, "twelve days, twelve different things")
	var again: Dictionary = save.dig_treasure()
	check(not again.new and again.coins >= 60 and save.finds.size() == 12, "then more coins instead")


func _window() -> void:
	var bay := current_scene
	save.daily = {}
	save.new_day()
	save.daily.tasks[0] = {"kind": "fish", "goal": 1, "done": 0, "taken": false}
	bay._eat(bay.residents[0])
	await wait_frames(12)
	check(save.rewards() == 1 and bay.hud._badge.visible, "feeding does the task, the button calls")
	bay.hud._open_daily()
	await wait_frames(3)
	var window: Node = bay.hud._window
	check(window._cards.get_child_count() == 4, "three tasks and the treasure")
	var coins: int = save.coins
	window._cards.get_node("fish").pressed.emit()
	check(save.coins == coins + 15 and save.daily.tasks[0].taken, "tapping takes the reward")
	window._cards.get_node("treasure").pressed.emit()
	await wait_frames(3)
	check(not is_instance_valid(window), "where is the treasure? the window closes and we look")
	bay.hud._open_album()
	await wait_frames(3)
	bay.hud._window.page = "finds"
	bay.hud._window._fill()
	check(bay.hud._window._grid.get_child_count() == 12 and bay.hud._window._count.text == "12 / 12", "the album has a page of treasures")
	bay.hud.close_window()
