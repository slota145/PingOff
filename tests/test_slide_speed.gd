extends "res://tests/test_base.gd"
## The speed of the belly slide: nobody brakes in a great moment, wind, sparks and a comet, and the shot from the cannon.
## One part or moment: tests/test_slide_speed.gd -- tiers | loop | steep | spring | tunnel | funnel | abyss | cannon | chase | fork

const QUICK := 45.0


func run() -> void:
	var wanted := OS.get_cmdline_user_args()
	seed(11)
	for part: String in wanted if not wanted.is_empty() else PackedStringArray(["tiers", "loop", "funnel", "cannon", "chase", "turbo=loop", "turbo=cannon"]):
		if part == "tiers":
			await _tiers()
		elif part.begins_with("turbo="):  # a great moment for who comes fast, and for who comes slowly
			await _turbo(part.trim_prefix("turbo="))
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


## Once slowly, once with turbo: more coins, two loops, and still a soft ride that ends on the ice.
func _turbo(kind: String) -> void:
	var slow := await _pass(kind, 24.0)
	var fast := await _pass(kind, QUICK)
	print(kind, " slow ", slow, " fast ", fast)
	check(not slow.turbo, kind + ": who comes slowly has the usual way")
	check(fast.turbo == (kind != "chase"), kind + ": who comes fast has turbo")
	if kind == "chase":
		return
	check(int(fast.coins) >= int(slow.coins) + 25, "%s: more coins with turbo (%d, not %d)" % [kind, fast.coins, slow.coins])
	check(int(fast.rings) >= 6 or kind == "tunnel" or kind == "fork", "%s: %d rings" % [kind, fast.rings])
	if kind == "loop":
		check(int(slow.over) == 1 and int(fast.over) == 2, "one loop, with turbo two (%d, %d)" % [slow.over, fast.over])
	if kind in ["steep", "abyss", "cannon"]:
		check(float(fast.high) > float(slow.high) + 4.0, "%s: higher with turbo (%.1f, not %.1f)" % [kind, fast.high, slow.high])
	check(float(fast.jump) < 4.5, "%s: the penguin never leaps to another place (%.1f m)" % [kind, fast.jump])
	check(float(fast.turn) < 0.45, "%s: the camera turns softly (%.2f)" % [kind, fast.turn])
	check(float(fast.far) < 45.0, "%s: the penguin stays in sight (%.0f m)" % [kind, fast.far])
	check(float(fast.after) < 1.0, "%s: it ends on the ice (%.2f)" % [kind, fast.after])


func _pass(kind: String, speed: float) -> Dictionary:
	seed(7)
	var ride := await _ride(kind)
	var spot: Dictionary = ride.track.spots[0]
	while ride.s < 14.0:
		await process_frame
	ride.track.quick = (speed - ride.track.speed_at(spot.from)) / lerpf(0.35, 1.0, smoothstep(0.0, 1200.0, float(spot.from)))
	ride.s = float(spot.from) - 60.0
	ride.speed = speed
	var seen := {"turbo": false, "coins": 0, "over": 0, "high": -99.0, "jump": 0.0, "turn": 0.0, "far": 0.0, "after": 0.0, "rings": 0}
	var before := -1
	var upside := false
	var was: Transform3D
	var eye: Basis
	var on := false
	for frame in 1500:
		ride._safe = 1.0
		ride.hearts = 3
		if ride.moments.now == null and ride.s < float(spot.from):
			ride.speed = speed
			before = ride.coins
		ride.goal = 2.0 if kind == "fork" else 0.0
		if ride.moments.chase and ride.moments.now:
			ride.goal = _arrow(ride)
		await process_frame
		var rig: Node3D = ride._rig
		if on:
			seen.jump = maxf(seen.jump, rig.position.distance_to(was.origin) - ride.speed / 60.0 * 1.5)
			seen.turn = maxf(seen.turn, eye.z.angle_to(ride.camera.basis.z))
		was = rig.transform
		eye = ride.camera.basis
		if ride.moments.now == null:
			if ride.s > float(spot.from) + 5.0:
				seen.after = absf(rig.position.y - ride.track.place(ride.s, ride.u).y)
				break
			continue
		on = true
		var now: RefCounted = ride.moments.now
		seen.turbo = seen.turbo or now.turbo
		seen.rings = maxi(seen.rings, ride.moments._notes)
		seen.high = maxf(seen.high, rig.position.y - ride.track.place(ride.s, 0.0).y)
		seen.far = maxf(seen.far, rig.position.distance_to(ride.camera.position))
		var down: bool = now.frame(ride.moments.q).basis.y.y < -0.6
		if down and not upside:
			seen.over += 1
		upside = down
	await wait_frames(30)  # the last coins arrive
	seen.coins = ride.coins - before
	return seen
