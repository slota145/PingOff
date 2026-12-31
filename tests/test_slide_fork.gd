extends "res://tests/test_base.gd"
## The forks of the belly slide (scripts/world/slide/moments/fork.gd, slide_inside.gd): the pieces meet, the two ways keep apart, the camera stays in
## the hall, every climate has its place, and one gets through on both sides. -- <climate> ...: only these.

const POWERS: Array[String] = ["", "friends", "whale", "heli", "turbo", "magnet"]


func run() -> void:
	var args := OS.get_cmdline_user_args()
	var ids: Array = Array(args) if not args.is_empty() else SlideTheme.ORDER
	for id: String in ids:
		shape(id)
		var number := SlideTheme.ORDER.find(id)
		await ride_through(id, true, POWERS[number % POWERS.size()])
		await ride_through(id, false, POWERS[(number + 3) % POWERS.size()] if number % 2 else "")
	SlideTrack.only = ""


func shape(id: String) -> void:
	SlideTrack.only = "fork"
	var track := SlideTrack.new()
	root.add_child(track)
	track.themes.append(SlideTheme.make(id))
	track.build(3)
	var spot: Dictionary = track.spots[0]
	track.follow(spot.from - 30.0)
	check(track.moments.size() == 1, id + ": it is built")
	var fork: SlideMoment = track.moments[0]
	var parts := fork.parts()
	check(parts.size() == 4, "four pieces")
	check(fork.on(0.0, 1.0).origin.distance_to(track.place(spot.from, 1.0)) < 0.12, "begins on the track")
	var last := parts[3]
	check(last.on(last.long, 1.0).origin.distance_to(track.place(spot.to, 1.0)) < 0.12, "ends on the track")
	for side in 2:
		var way := parts[1 + side]
		for x: float in [-1.5, 0.0, 1.5]:
			var u: float = x + 4.4 * (side * 2 - 1)
			check(fork.on(fork.long, fork.aside_of(u)).origin.distance_to(way.on(0.0, way.aside_of(u)).origin) < 0.15, "the pieces meet where the ways part")
			check(last.on(0.0, last.aside_of(u)).origin.distance_to(way.on(way.long, way.aside_of(u)).origin) < 0.15, "and at the end")
	for part in parts:
		var before := part.place(0.0, 0.0)
		var q := 0.25
		while q < part.long:
			var here := part.place(q, 0.0)
			check(here.distance_to(before) < 0.45, "an even way")
			check(part.frame(q).basis.z.angle_to(part.frame(q - 0.25).basis.z) < 0.05, "no sharp bends")
			before = here
			q += 0.25
	var left := parts[1]
	var right := parts[2]
	var hall: Vector2 = right.hall
	check(hall.y - hall.x > 50.0, "%s: a long hall (%.0f m)" % [id, hall.y - hall.x])
	check(right.ramps.size() == 2 and right.ramps[1] + 19.0 < hall.y and right.ramps[0] > hall.x, "both ramps are in it")
	for end: float in [hall.x, hall.y]:
		var gate := right.frame(end)
		for x: float in [-11.8, 0.0, 11.8]:
			for z: float in [-2.0, 0.0, 2.0]:
				var corner := gate * Vector3(x, 0.0, z)
				var m := 0.0
				while m < left.long:
					check(left.place(m, 0.0).distance_to(corner) > 4.4, "the gates do not stand on the calm way")
					m += 1.0
	var q := hall.x
	while q < hall.y:
		var here := right.place(q, 0.0)
		var k := 0.0
		while k < left.long:
			check(left.place(k, 0.0).distance_to(here) > 11.8, "the calm way does not touch the hall")
			k += 2.0
		for u: float in [-3.3, 0.0, 3.3]:
			var eye: Vector3 = right.view(q, u, 0.0)[0]
			var near := right.frame(q - 5.0).affine_inverse() * eye
			check(absf(near.x) < 5.0 and near.y < 6.0 and near.y > 1.5, "the camera stays in the hall")
		q += 1.0
	for item in track.items:
		check(item.s < spot.from or item.s > spot.to, "nothing lies in the way")
	var coins := [0, 0]
	for side in 2:
		for prize in parts[1 + side].prizes:
			coins[side] += int(prize.worth)
	check(coins[1] > coins[0] * 2 and coins[0] >= 10, "more coins on the wild way (%s)" % [coins])
	var models := track.themes[0].inside_models()
	for thing: String in ["Hall", "HallB", "Gate"]:
		check(models.has(thing), "%s: model %s" % [id, thing])
	check(SlideInside.things(id, models).size() == (SlideInside._plan()[id] as Array).size() and not SlideInside.things(id, models).is_empty(), id + ": things in the hall")
	check(ResourceLoader.exists("res://assets/sounds/%s.ogg" % SlideInside.PLACES[id].loop), id + ": its noise")
	check(tr("SLIDE_IN_" + id.to_upper()) != "SLIDE_IN_" + id.to_upper(), id + ": its name")
	track.queue_free()


func ride_through(id: String, wild: bool, power: String) -> void:
	seed(11)
	save.powers.clear()
	SlideTrack.only = "fork"
	load("res://scripts/world/slide.gd").first_climate = SlideTheme.ORDER.find(id)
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
	var hearts: int = ride.hearts
	var had := -1
	var jump := 0.0
	var leap := 0.0
	var turned := 0.0
	var high := 0.0
	var dark := 0.0
	var before: Vector3 = ride.camera.position
	var rig: Vector3 = ride._rig.position
	var look: Vector3 = -ride.camera.basis.z
	var been := {}
	while ride.s < spot.to + 14.0 and ride.state == "run":
		ride._safe = 1.0
		await process_frame
		var now: SlideMoment = ride.moments.now
		if now:
			been[now.role] = true
			had = ride.coins if had < 0 else had
			ride.goal = (2.0 if wild else -2.0) if now.role == "split" else 2.4 * sin(ride.s * 0.1)
			jump = maxf(jump, ride.camera.position.distance_to(before))
			leap = maxf(leap, rig.distance_to(ride._rig.position))
			turned = maxf(turned, look.angle_to(-ride.camera.basis.z))
			high = maxf(high, ride.height)
			dark = maxf(dark, ride.climate._room_part)
		before = ride.camera.position
		rig = ride._rig.position
		look = -ride.camera.basis.z
	var name_ := "%s, %s %s" % [id, "wild" if wild else "calm", power]
	check(been.keys() == ["split", "right" if wild else "left", "join"], "%s: the way (%s)" % [name_, been.keys()])
	check(ride.state == "run" and ride.moments.now == null, name_ + ": out again")
	check(ride.coins >= had + (32 if wild else 18), "%s: coins (%d)" % [name_, ride.coins - had])
	check(jump < 1.6, "%s: the camera moves softly (%.2f)" % [name_, jump])
	check(leap < 1.9, "%s: the penguin too (%.2f)" % [name_, leap])
	check(turned < 0.10, "%s: the camera turns softly (%.3f)" % [name_, turned])
	check(high > 1.8 if wild else high < 1.5, "%s: how high it flies (%.1f)" % [name_, high])
	check((dark > 0.95) == wild and ride.climate._room_part == 0.0, name_ + ": the light of the hall comes and goes")
	check(not is_instance_valid(ride.moments._hum) , name_ + ": quiet again")
	check(ride.hearts >= hearts, name_ + ": no heart is lost")
