extends "res://tests/test_base.gd"
## The speed of the belly slide: nobody brakes in a great moment, wind, sparks and a comet, and the shot from the cannon.
## One part or moment: tests/test_slide_speed.gd -- tiers | loop | steep | spring | tunnel | funnel | abyss | cannon | chase | fork

const QUICK := 45.0


func run() -> void:
	var wanted := OS.get_cmdline_user_args()
	seed(11)
	for part: String in wanted if not wanted.is_empty() else PackedStringArray(["tiers", "loop", "funnel", "cannon", "chase"]):
		if part == "tiers":
			await _tiers()
		else:
			await _through(part)
	load("res://scripts/world/slide_track.gd").only = ""


func _ride(only: String) -> Node:
	load("res://scripts/world/slide_track.gd").only = only
	load("res://scripts/world/slide.gd").first_climate = 0
	change_scene_to_file(game.SLIDE)
	await wait_frames(4)
	var ride := current_scene
	ride.start()
	return ride


func _tiers() -> void:
	var ride := await _ride("")
	var spot: Dictionary = ride.track.spots[0]
	while ride.s < 14.0:
		await process_frame
	ride.s = 60.0
	var seen := {}
	var highest := 0
	for quick: float in [0.0, 20.0, 33.0, 42.0]:
		ride.track.quick = quick / 0.36
		for i in 90:
			ride.s = 60.0 + fmod(ride.s - 60.0, float(spot.from) - 110.0)  # round and round before the first moment
			ride._safe = 1.0
			ride.hearts = 3
			await process_frame
			var tier: int = ride.rush.tier
			seen[tier] = true
			highest = maxi(highest, tier)
			var speed: float = ride.speed
			if ride.state == "run" and ride.deep == null and ride.kit.carry == "" and not ride._diving:
				check(tier == 0 if speed < 24.0 else tier >= 1 if speed > 28.5 else true, "wind at %.0f m/s (%d)" % [speed, tier])
				check(tier == 3 if speed > 51.0 else tier < 3 if speed < 46.0 else true, "a comet at %.0f m/s (%d)" % [speed, tier])
			if tier == 3:
				check(ride.camera.fov > 70.0, "wide open eyes")
	check(seen.size() == 4 and highest == 3, "wind, sparks, comet (%s)" % str(seen.keys()))
	check(ride.rush.booms >= 1, "a bang")
	check(ride._hud._dial.MOST > 200.0, "the dial goes far enough")


## Who comes with 160 km/h never gets slower on the way and leaves even faster. Only the barrel of the cannon holds one, for the bang.
func _through(kind: String) -> void:
	var ride := await _ride(kind)
	var spot: Dictionary = ride.track.spots[0]
	while ride.s < 14.0:
		await process_frame
	ride.track.quick = (QUICK - ride.track.speed_at(spot.from)) / lerpf(0.35, 1.0, smoothstep(0.0, 1200.0, float(spot.from)))
	ride.s = float(spot.from) - 60.0
	ride.speed = QUICK
	var slowest := 99.0
	var frames := 0
	var last := QUICK
	var head := false
	var waited := 0
	while frames < 900:
		frames += 1
		ride._safe = 1.0
		ride.hearts = 3
		if ride.moments.now == null and ride.s < float(spot.from):
			ride.speed = maxf(ride.speed, QUICK - 1.0)
		if ride.moments.chase and ride.moments.now:
			ride.goal = _arrow(ride)
		await process_frame
		var now: RefCounted = ride.moments.now
		if now == null:
			if ride.s > float(spot.from) + 5.0:
				break
			continue
		var q: float = ride.moments.q
		if now.stop > 0.0 and q == now.stop:
			waited += 1
			head = head or ride.runner.visible and ride.runner.stance == "stand"
			check(ride._rig.position.is_finite() and ride._rig.position.distance_to(ride.camera.position) < 40.0, "one sees who waits")
		if not now.holds(q) and not (kind == "cannon" and q > now._in) and kind != "chase" and kind != "funnel":
			slowest = minf(slowest, ride.speed)
		last = ride.speed
	check(ride.moments.now == null, kind + ": out again after %d frames" % frames)
	check(slowest > QUICK - 6.0, "%s: no braking (%.0f m/s)" % [kind, slowest])
	check(last > (QUICK - 4.0 if kind != "cannon" else 18.0), "%s: out at %.0f m/s" % [kind, last])
	if kind == "cannon":
		check(head and waited > 50 and waited < 90, "the head looks out of the barrel (%d frames)" % waited)


## The way over the arrows, to run from the ball.
func _arrow(ride: Node) -> float:
	var now: RefCounted = ride.moments.now
	for one: Vector2 in now.get("arrows") if now.get("arrows") is Array else []:
		if one.x > ride.moments.q:
			return one.y
	return 0.0
