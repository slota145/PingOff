extends "res://tests/test_base.gd"
## The great start (3, 2, 1, rocket) and the top speed from the workshop of the belly slide.


func run() -> void:
	save.powers = {"magnet": 1, "heli": 1, "hole": 1, "whale": 1} as Dictionary[String, int]
	_plan()
	await _button()
	await _rocket_ride(5, "")
	await _rocket_ride(3, "tunnel")
	await _rocket_ride(4, "cannon")
	SlideTrack.only = ""
	await _edge()
	await _fast()


func _open(parts: Dictionary) -> Node:
	save.slide = {"gear": "belly", "own": [], "parts": parts}
	change_scene_to_file("res://scenes/slide.tscn")
	await wait_frames(5)
	return current_scene


## Faster: calm at the beginning, and snowmen with more room between them.
func _plan() -> void:
	var many: Array[int] = []
	for quick: float in [0.0, 23.0]:
		var track := SlideTrack.new()
		track.quick = quick
		root.add_child(track)
		track.build(7)
		var seen := 0
		var near := INF
		var last := -99.0
		for k in 90:
			for item in track.items:
				if item.kind == "snowman" and float(item.s) > last + 0.5 and float(item.s) > k * 27.0 and float(item.s) > 1200.0:
					near = minf(near, (float(item.s) - last) / track.pace(item.s))
					last = item.s
					seen += 1
			track.follow(k * 27.0)
		many.append(seen)
		if quick > 0.0:
			check(near > 0.6, "time to steer between snowmen (%.2f s)" % near)
			check(track.pace(40.0) < 19.0 and track.pace(3000.0) > 46.0, "calm first, fast later")
		root.remove_child(track)
		track.free()
	check(many[1] > 5 and many[1] < many[0], "fewer snowmen for who is faster (%d, %d)" % [many[1], many[0]])


func _button() -> void:
	var ride := await _open({})
	ride.count_down()
	check(ride.state == "choose", "no rocket before it is bought")
	ride._hud._rocket.pressed.emit()
	await wait_frames(2)
	check(is_instance_valid(ride._hud._window) and ride._hud._window.page == "parts", "the grey rocket shows where to buy it")
	save.coins = 500
	ride._hud._window._on_part("start")
	await wait_frames(2)
	check(ride._hud._rocket.text == "180 m", "bought: the button says how far")
	ride._hud._window.go_back()
	await wait_frames(3)
	ride.start()
	check(ride.state == "run" and not ride.dashing(), "the other button starts calmly")


func _rocket_ride(stars: int, moment: String) -> void:
	SlideTrack.only = moment
	var ride := await _open({"start": stars})
	var far: float = save.slide_part("start")
	ride._hud._rocket.pressed.emit()
	check(ride.state == "count", "three, two, one")
	var time := 0.0
	var fast := 0.0
	var hit := false
	var ghosts := 0
	var before := 0.0
	while time < 90.0 and (ride.state == "count" or ride._dash_to > 0.0):
		if ride.state == "run":
			for item: Dictionary in ride.track.items:  # right into every snowman
				if item.kind == "snowman" and not item.has("met"):
					if float(item.s) > ride.s:
						ride.goal = item.u
						break
					elif float(item.s) > before and absf(float(item.u) - ride.u) < 0.5 and ride.height < 1.0:
						ghosts += 1
			before = ride.s
		await process_frame
		time += 1.0 / 30.0
		fast = maxf(fast, ride.speed)
		if not hit and (ride.hearts < ride.most or ride.dashing() and (ride.kit.carry != "" or ride.deep != null)):
			print("HIT at %.0f of %.0f, hearts %d, carried by \"%s\", under water %s" % [ride.s, far, ride.hearts, ride.kit.carry, ride.deep != null])
		hit = hit or ride.hearts < ride.most or ride.dashing() and (ride.kit.carry != "" or ride.deep != null)
	check(ride.s > far and ride.s < far + 130.0, "%d m of rocket (%.0f m, %.0f s)" % [far, ride.s, time])
	check(fast > 40.0 and not hit, "very fast and nothing can hurt (%.0f m/s)" % fast)
	check(ghosts == 0, "every snowman in the way bursts (%d)" % ghosts)
	check(not ride._hud._dash.visible and not ride._jet.playing, "the rocket is over")
	var hearts: int = ride.hearts
	var calm := 0
	for i in 600:  # a great moment right after it keeps the speed
		calm = 0 if ride.moments.now else calm + 1
		ride._safe = maxf(ride._safe, 0.2) if i > 60 else ride._safe
		if calm > 60:
			break
		await process_frame
	check(ride.hearts == hearts and ride.speed < ride.track.pace(ride.s) + 12.0, "it slows down safely (%.0f m/s)" % ride.speed)


## A snowman exactly where the rocket goes out.
func _edge() -> void:
	SlideTrack.only = ""
	for k in 12:
		var ride := await _open({"start": 1})
		ride.count_down()
		ride._count_time = 1.7
		while ride.state == "count":
			await process_frame
		for i in 8:
			ride.track._add("snowman", ride._dash_to - 3.0 + i * 0.5 + k * 0.04, 0.0)
		ride.goal = 0.0
		while ride._dash_to > 0.0:
			await process_frame
		await wait_frames(20)
		if ride.hearts < ride.most:
			check(false, "a snowman at the very end of the rocket took a heart")
			return
	check(true, "the last metre of the rocket is safe too")


func _fast() -> void:
	var ride := await _open({"speed": 5})
	ride.start()
	while ride.s < 2000.0:
		ride._safe = 9.0
		await process_frame
		if ride.s < 1700.0 and ride.moments.now == null:
			ride.s += 1.0  # not so long
	check(ride._hud._dial.top > 115, "the dial shows it (%d km/h)" % ride._hud._dial.top)
	ride._finish()
	await wait_frames(150)
	check(ride.state == "card" and not ride._hud._dial.visible, "the card at the end")
