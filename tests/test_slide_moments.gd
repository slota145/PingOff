extends "res://tests/test_base.gd"
## The great moments of the belly slide (scripts/world/slide/slide_moments.gd): one in every climate, always another one, nothing in the way,
## the penguin goes in and comes out on the ice with more coins, also with every power and with friends behind it.
## -- <kind>: only that one.

const KINDS: Array[String] = ["loop", "steep", "spring", "tunnel", "funnel", "abyss", "cannon", "chase"]


func run() -> void:
	var args := OS.get_cmdline_user_args()
	plans()
	for kind: String in args if not args.is_empty() else KINDS:
		shape(kind)
		await ride_through(kind, "")
		if kind == "chase":
			for climate in SlideTheme.ORDER.size():
				if "chase" in SlideTheme.make(SlideTheme.ORDER[climate]).moments:
					await run_away(climate, climate % 2 == 0)
	for power: String in ["whale", "heli", "friends", "goldfish", "magnet", "turbo"]:
		await ride_through(KINDS[["whale", "heli", "friends", "goldfish", "magnet", "turbo"].find(power) % KINDS.size()] if args.is_empty() else args[0], power)
	SlideTrack.only = ""


func track_of(kind: String, number: int, climates: Array) -> SlideTrack:
	SlideTrack.only = kind
	var track := SlideTrack.new()
	root.add_child(track)
	for id: String in climates:
		track.themes.append(SlideTheme.make(id))
	track.build(number)
	return track


func plans() -> void:
	for number in 12:
		var track := track_of("", number, SlideTheme.ORDER)
		var seen := {}
		for n in 40:
			var spot: Dictionary = track.spots[n]
			seen[spot.kind] = seen.get(spot.kind, 0) + 1
			check(n == 0 or spot.kind != track.spots[n - 1].kind, "another moment in every climate")
			check(spot.kind in track.themes[n % 10].moments or spot.kind == "fork", "it fits the climate")
			check(spot.from > SlideTrack.START + n * SlideTrack.LEVEL + (170.0 if spot.kind == "fork" else 190.0) and spot.to < SlideTrack.gate(n + 1) - 12.0, "between the surprise and the gate")
			for s: float in [spot.from, (spot.from + spot.to) / 2.0, spot.to]:
				check(absf(track.heading(s)) < 0.03 and absf(track.lean(s)) < 0.05, "the way is straight there")
		for kind in KINDS:
			check(seen.get(kind, 0) >= 1, "%s comes often enough (%s)" % [kind, seen])
		check(seen.fork == 19, "the way forks in every other climate")
		var s := 60.0
		while s < 3000.0:  # no steps and no sharp bends anywhere
			check(track.place(s, 0.0).distance_to(track.place(s + 0.5, 0.0)) < 1.0, "the way has no holes at %d" % s)
			check(absf(track.heading(s + 3.0) - track.heading(s)) < 0.24, "no sharp bends at %d (%.2f)" % [s, track.heading(s + 3.0) - track.heading(s)])
			s += 1.5
		track.queue_free()


func shape(kind: String) -> void:
	for number in 3:
		var track := track_of(kind, number, ["mountain"])
		var spot: Dictionary = track.spots[0]
		track.follow(spot.from - 30.0)
		check(track.moments.size() == 1, kind + ": it is built")
		var one := track.moments[0]
		check(one.on(0.0, 1.0).origin.distance_to(track.place(one.from, 1.0)) < 0.12, kind + ": begins on the track")
		check(one.on(one.long, 1.0).origin.distance_to(track.place(one.to, 1.0)) < 0.12, kind + ": ends on the track")
		var before := one.place(0.0, 0.0)
		var up := one.frame(0.0).basis.y
		var q := 0.0
		var turned := 0.0
		while q < one.long:
			q += 0.25
			var here := one.place(q, 0.0)
			var frame := one.frame(q)
			check(here.distance_to(before) < 0.45 and here.distance_to(before) > 0.1, "%s: an even way at %.1f" % [kind, q])
			check(up.angle_to(frame.basis.y) < 0.12, "%s: it turns softly at %.1f" % [kind, q])
			check(one.s_at(q) >= one.s_at(q - 0.25), kind + ": always forwards")
			turned += up.angle_to(frame.basis.y)
			before = here
			up = frame.basis.y
			var view := one.view(q, 0.0, 0.0)
			check(view[0].distance_to(view[1]) > 2.0 and view[0].y > track.place(one.s_at(q), 0.0).y - 0.5 - (track._hill(one.s_at(q)) if kind == "steep" else 0.0), kind + ": the camera is above the snow")
		check(one.events.all(func(event: Array) -> bool: return event[0] > 0.0 and event[0] < one.long), kind + ": everything happens on the way")
		if kind == "funnel":
			check(turned > TAU * 1.2 and one.place(one._neck, 0.0).y > track.place(one.from, 0.0).y + 25.0, "round and round and a deep fall")
		if kind == "cannon":
			check(one.place((one._on + one._off) / 2.0, 0.0).y > track.place(one.from, 0.0).y + 28.0, "high in the sky")
		if kind == "abyss":
			check(SlideTrack.ABYSS.deep(57.0) > 20.0 and one.air(one._off + 20.0), "nothing under the penguin")
		if kind in ["loop", "spring"]:
			check(turned > TAU * (0.95 if kind == "loop" else 3.9), "%s: round and round (%.1f)" % [kind, turned / TAU])
		for item in track.items:
			check(item.s < spot.from or item.s > spot.to, "nothing lies in the way of it")
		check(one.prizes.size() >= 18, "%s: many coins (%d)" % [kind, one.prizes.size()])
		for prize in one.prizes:
			check(prize.q > 0.0 and prize.q < one.long and absf(prize.u) < 3.3, "a coin on the way")
		track.queue_free()


## Over the arrows one gets away from the giant ball, through the drifts one is caught, and nothing is lost.
func run_away(climate: int, well: bool) -> void:
	seed(20 + climate)
	SlideTrack.only = "chase"
	load("res://scripts/world/slide.gd").first_climate = climate
	change_scene_to_file(game.SLIDE)
	await wait_frames(4)
	var ride := current_scene
	ride.start()
	await wait_frames(20)
	var spot: Dictionary = ride.track.spots[0]
	ride.s = spot.from - 40.0
	var name_: String = "the ball in %s" % SlideTheme.ORDER[climate]
	var hearts: int = ride.hearts
	var was := {}
	var before := Vector3.INF
	var jump := 0.0
	var back := 0.0
	var last := -1.0
	var caught := false
	var burst := 0
	while ride.s < spot.to + 30.0 and ride.state == "run":
		ride._safe = 1.0 if ride.s < spot.from else 0.0
		await process_frame
		var chase: Node3D = ride.moments.chase
		if not ride.moments.now:
			continue
		check(is_instance_valid(chase), name_ + ": it is there")
		was[chase.state] = true
		caught = chase.caught
		burst += 1 if chase.state == "over" and not chase.ball.visible else 0
		if before != Vector3.INF:
			jump = maxf(jump, before.distance_to(ride._rig.position))
		before = ride._rig.position
		back = maxf(back, last - ride.moments.q)
		last = ride.moments.q
		ride.goal = 0.0
		for spot_: Vector2 in ride.moments.now.arrows if well else ride.moments.now.drifts:
			if spot_.x > ride.moments.q - 1.0:
				ride.goal = spot_.y
				break
	check(caught != well, "%s: caught %s" % [name_, caught])
	check(was.has("fall") and was.has("roll") and was.has("over") and was.has("with") != well, "%s: %s" % [name_, was.keys()])
	check(burst > 5, name_ + ": it bursts")
	check(ride.hearts == hearts, name_ + ": no heart is lost")
	check(jump < 2.4, "%s: the penguin never jumps from here to there (%.2f)" % [name_, jump])
	check(back < 1.3, "%s: hardly back (%.2f)" % [name_, back])
	check(not is_instance_valid(ride.moments.chase), name_ + ": gone afterwards")
	check(ride.moments.now == null and ride.state == "run", name_ + ": on it goes")


func ride_through(kind: String, power: String) -> void:
	seed(11)
	save.powers.clear()
	SlideTrack.only = kind
	load("res://scripts/world/slide.gd").first_climate = 0
	change_scene_to_file(game.SLIDE)
	await wait_frames(4)
	var ride := current_scene
	ride.start()
	await wait_frames(20)
	var spot: Dictionary = ride.track.spots[0]
	ride.s = spot.from - 40.0
	await process_frame
	if power != "":
		ride._power({"kind": power, "node": Node3D.new()})
		ride.powers[power] = 6.0
	var had := -1
	var left := 0.0
	var jump := 0.0
	var before: Vector3 = ride.camera.position
	var look: Vector3 = -ride.camera.basis.z
	var turned := 0.0
	var frames := 0
	while ride.s < spot.to + 12.0 and ride.state == "run":
		ride._safe = 1.0
		await process_frame
		if ride.moments.now:
			frames += 1
			if had < 0:
				had = ride.coins
				left = ride.powers.get(power, 0.0)
			ride.goal = 2.0 * sin(ride.s * 0.1)
			jump = maxf(jump, ride.camera.position.distance_to(before))
			turned = maxf(turned, look.angle_to(-ride.camera.basis.z))
			check(ride._rig.position.is_finite() and (ride.runner.visible or ride.moments.now.hidden(ride.moments.q)), "the penguin is there")
			if power != "":
				check(ride.powers[power] >= left - 0.001, power + ": its time stands still")
		before = ride.camera.position
		look = -ride.camera.basis.z
	var name_ := kind + " " + power
	check(frames > 60 and frames < 420, "%s: it takes a while (%d frames)" % [name_, frames])
	check(ride.state == "run" and ride.moments.now == null, name_ + ": out again")
	check(ride.coins >= had + 12, "%s: coins (%d)" % [name_, ride.coins - had])
	check(jump < 2.6, "%s: the camera moves softly (%.2f)" % [name_, jump])
	check(turned < 0.16, "%s: the camera turns softly (%.3f)" % [name_, turned])
	check(ride._rig.position.distance_to(ride.track.place(ride.s, ride.u, ride.height + 0.45)) < 0.2, name_ + ": back on the ice")
	if power == "friends":
		for friend: Node3D in ride.kit.train:
			check(friend.position.distance_to(ride._rig.position) < 14.0, "the friends come along")
