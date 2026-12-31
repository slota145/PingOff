class_name SlideMoments
extends Node3D
## Takes the penguin through a great moment of the belly slide (SlideMoment): moves it, takes the coins, turns it and the camera. Whatever carries
## the penguin waits outside, and the time of the powers stands still, so nothing gets lost. Nothing can hurt it here.

const BONUS := 10
const BONUS_FAST := 30
## Who comes with at least so many metres a second gets the turbo run: about 130 km/h, when the ice begins to burn.
const TURBO := 36.0
## The rings play a scale: half tones up from the first one.
const SCALE: Array[int] = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 24]
const HEART := Slide.HEART
const NAMES: Dictionary[String, String] = {"loop": "SLIDE_LOOP", "steep": "SLIDE_STEEP", "spring": "SLIDE_SPRING", "tunnel": "SLIDE_TUNNEL",
		"funnel": "SLIDE_STEEP", "abyss": "SLIDE_ABYSS", "cannon": "SLIDE_CANNON", "chase": "SLIDE_BALL_WAITS"}
const LOUD: Dictionary[String, float] = {"loop": -5.0, "steep": -4.0, "spring": -6.0, "tunnel": -5.0}
## What one hears going in, when it is not called like the moment.
const FIRST: Dictionary[String, String] = {"steep": "slide_climb", "funnel": "slide_climb", "abyss": "slide_climb", "cannon": "", "chase": "boss_giggle", "fork": "slide_fork"}

var ride: Slide
## The one the penguin is in, or null.
var now: SlideMoment
var q := 0.0
var _last: SlideMoment
var _before: SlideMoment
var _down := false
## The speed the penguin came with (or usually has here): it never gets lost in a great moment.
var carry := 0.0
var _beat := 0
var _rung := 0
var _rings: Array[float] = []
var _notes := 0
var _time := 0.0
var _view := 0.0
## How many of its events are over.
var _passed := 0
## What one hears behind a gate of a fork.
var _hum: AudioStreamPlayer
## The giant ball: from the time one can see it.
var chase: SlideChase


## In a great moment, or just going into one?
func step(delta: float) -> bool:
	_time += delta
	_look_for_the_ball()
	if now == null:
		if _last and _last.turbo and _last.glow_look and ride.s < _last.to + 200.0:  # the light goes out behind the penguin
			_last.light_to(_last.long + maxf(0.0, ride.s - _last.to))
		if ride.deep or ride._diving or ride.state != "run":
			return false
		for one in ride.track.moments:
			if ride.s >= one.from and ride.s < one.from + 4.0:
				_begin(one)
				break
		if now == null:
			return false
	_go(delta)
	return true


func _look_for_the_ball() -> void:
	if is_instance_valid(chase):
		if ride.s > chase.one.to + 20.0:
			chase.queue_free()
			chase = null
		return
	for one in ride.track.moments:
		if one.kind == "chase" and ride.s > one.from - 120.0 and ride.s < one.from + 4.0:
			chase = SlideChase.make(ride, one)
			return


func _begin(one: SlideMoment) -> void:
	var fast := one.wild() and ride.speed >= TURBO
	if fast:
		ride.track.ready_fast(one)
		one = one.go_fast()
	now = one
	_last = one
	_before = null
	_rings.clear()
	if fast:
		_rings = one.rings()
	_rung = 0
	_notes = 0
	q = ride.s - one.from
	_down = false
	_passed = 0
	_beat = 0
	carry = clampf(maxf(ride.speed, ride.track.pace(ride.s)), 10.0, 58.0)
	ride._rush = 0.0
	ride._flying = false
	ride._climb = 0.0
	ride._ramped = false
	ride._boost = 0.0
	if ride.kit.carry != "":
		Puff.burst(ride, ride._rig.position + Vector3(0, 0.8, 0), 40, 80.0, 5.0, Color("#eefaff"), 0.12, 0.8)
	ride.kit.wait(true)
	ride.runner.show()
	ride.runner.eyes = "happy"
	ride.runner.quack()
	var sound: String = FIRST.get(one.kind, "slide_" + one.kind)
	if sound != "":
		Sounds.play(ride, sound, LOUD.get(one.kind, -5.0))
	if fast:
		_turbo()
	elif one.kind in NAMES:  # a word would cover the two signs of a fork
		ride._hud.shout(NAMES[one.kind], Color("#ffe14d"), true)


## Whoosh! In a fork the word waits: it would cover the two signs.
func _turbo() -> void:
	Sounds.play(ride, "slide_turbo", -2.0)
	if now.kind != "fork":
		ride._hud.shout("SLIDE_TURBO", Color("#ff6a2b"), true)
	var way := -now.frame(maxf(q, 0.0)).basis.z
	for k in 3:
		ride.rush.ring(Vector3.ZERO, way, [Color("#ffffff"), Color("#ffd23c"), Color("#ff7a35")][k], 5.4 - 1.3 * k, 0.6 - 0.1 * k, true)
	ride._quake = maxf(ride._quake, 0.4)
	Buzz.go(90)


## A ring of colour, and the next note of the scale.
func _ring() -> void:
	var at := now.on(q, ride.u, ride.height + HEART)
	var color := SlideRush.HUES[_notes % SlideRush.HUES.size()]
	if now.stands():
		ride.rush.ring(at.origin, -at.basis.z, color, 4.6, 0.7)
		Puff.burst(ride, at.origin, 12, 90.0, 7.0, color, 0.10, 0.6, at.basis.y, -3.0)
	else:  # the camera comes right behind: nothing may fly into it
		ride.rush.ring(Vector3.ZERO, -at.basis.z, color, 3.4, 0.45, true)
	Sounds.play(ride, "slide_ring", -5.0, pow(2.0, SCALE[mini(_notes, SCALE.size() - 1)] / 12.0) * 0.75)
	_notes += 1


func _go(delta: float) -> void:
	if now.stop > 0.0 and now.held < now.wait and q >= now.stop:
		_hold(delta)
	else:
		var grip := maxf(now.grip, ride.speed * 0.9)
		ride.speed = move_toward(ride.speed, _wanted(), grip * delta)
		q += ride.speed * delta
		if now.stop > 0.0 and now.held < now.wait:
			q = minf(q, now.stop)
	now.live(delta, q, ride)
	if _chased():
		q = chase.step(delta, q)
	ride.u = now.guide(q, ride.u)
	ride.goal = now.guide(q, ride.goal) if ride.goal * ride.u > 0.0 or absf(ride.goal) > 0.6 else ride.u
	if q >= now.long and now.next(ride.u):
		_go_on(now.next(ride.u))
	ride.s = maxf(ride.s, now.s_at(q)) if q < now.long else now.to + q - now.long
	ride.height = maxf(ride.height * exp(-9.0 * delta), now.lift(q))
	if now.kind == "steep" and not _down and ride.s > now.from + 42.0:
		_down = true
		if not now.turbo:  # then it leaps
			Sounds.play(ride, "slide_steep", -3.0)
			ride._hud.shout("SLIDE_DOWN", Color("#7fe9ff"), true)
			Sounds.play(ride, "cheer", -11.0)
			ride.runner.quack()
	while _passed < now.events.size() and q >= float(now.events[_passed][0]):
		_happens(now.events[_passed][1])
		_passed += 1
	while _rung < _rings.size() and q >= _rings[_rung]:
		_rung += 1
		_ring()
	now.light_to(q + 1.5)
	if _before and _before.turbo:
		_before.light_to(_before.long + q)
	var far := Slide.PULL * 0.6 if ride.powers.magnet > 0.0 or ride.dashing() else 0.0
	if now.turbo:  # everything flies past so fast: a magnet of its own
		far = maxf(far, Slide.PULL * 0.6)
	for prize in now.prizes:
		if prize.has("met"):
			continue
		var ahead := float(prize.q) - q
		if ahead > 45.0:
			break
		if not is_instance_valid(prize.node):
			continue
		(prize.node as Node3D).basis = (prize.base as Basis) * Basis(Vector3.UP, 0.75 * sin(_time * 3.2 - float(prize.q) * 0.35))
		if ahead < maxf(1.3, far) and ahead > -1.6 and (far > 0.0 or absf(float(prize.u) - ride.u) < 1.15 + SlideGear.REACH.get(ride.gear.id, 0.0)):
			prize["met"] = true
			if far > 0.0:
				if prize.kind == "heart":
					ride._heal(prize)
				else:
					ride._pull(prize)
			elif prize.kind == "heart":
				ride._heal(prize)
			else:
				ride._collect(prize)
	if now.kind == "fork":
		ride.climate.go_inside(SlideInside.mood(ride.track.theme_at(now.from).id), now.inside(q))
	if q >= now.long:
		_end()


## Who comes fast stays fast, and goes out even a little faster; who comes slowly gets at least the speed of the moment.
func _wanted() -> float:
	if _chased():
		return chase.pace(q)
	var pace := now.pace(q)
	if now.holds(q):
		return pace
	var quick := maxf(pace * clampf(carry / 21.0, 1.0, 1.45), carry * (1.0 + 0.08 * clampf(q / now.long, 0.0, 1.0)))
	return minf(quick * (1.15 if ride.dashing() else 1.0), minf(now.limit(q), now.glide(q)))


## Waiting for the bang. The great start does not like to wait.
func _hold(delta: float) -> void:
	now.held += delta * (1.8 if ride.dashing() else 1.0)
	q = now.stop
	ride.speed = 0.0
	while _beat < now.beats.size() and now.held >= float(now.beats[_beat][0]):
		_happens(now.beats[_beat][1])
		_beat += 1
	if now.held >= now.wait:
		q += 0.01
		ride.speed = now.pace(now.stop + 1.0)


## What the speedometer shows: while the cannon gets ready it goes up and up.
func shown() -> float:
	if now and now.stop > 0.0 and now.holds(q):
		return lerpf(carry, 60.0, smoothstep(0.55, 1.0, now.held / now.wait))
	return maxf(ride.speed, carry) if now and now.turbo else ride.speed


## From one piece of the way to the next, in the same place.
func _go_on(piece: SlideMoment) -> void:
	q -= now.long
	var x: float = now.x_at_end(ride.u)
	_before = now
	var goal_x: float = now.x_at_end(ride.goal)
	now = piece
	ride.u = clampf(now.aside_of(x), 0.4 - SlideTrack.ROAD, SlideTrack.ROAD - 0.4)
	ride.goal = clampf(now.aside_of(goal_x), 0.4 - SlideTrack.ROAD, SlideTrack.ROAD - 0.4)
	_passed = 0
	_rung = 0
	_rings.clear()
	if now.turbo:
		_rings = now.rings()
	_last = now
	if now.turbo and now.role == "left":
		ride._hud.shout("SLIDE_TURBO", Color("#ff6a2b"), true)
	match now.role:
		"right":
			ride.runner.quack()
			Sounds.play(ride, "slide_climb", -8.0, 1.2)
		"left":
			Sounds.play(ride, "slide_tunnel", -12.0, 1.2)


func _chased() -> bool:
	return now != null and now.kind == "chase" and is_instance_valid(chase)


## Something on the way: the shot, the hole, the soft landing...
func _happens(what: String) -> void:
	var here := ride._rig.position
	var theme := ride.track.theme_at(now.from)
	match what:
		"round":
			Sounds.play(ride, "slide_funnel", -5.0)
			ride._hud.shout("SLIDE_FUNNEL", Color("#ffe14d"), true)
		"fall":
			Sounds.play(ride, "slide_fall", -3.0)
			ride._hud.shout("SLIDE_DOWN", Color("#7fe9ff"), true)
			ride.runner.quack()
		"jump":
			Sounds.play(ride, "slide_abyss", -4.0)
			Puff.burst(ride, here, 30, 70.0, 5.0, theme.crumbs, 0.12, 0.8)
			ride.runner.quack()
			Buzz.go(40)
		"top":
			Sounds.play(ride, "cheer", -12.0)
		"load":
			Sounds.play(ride, "slide_swallow", -3.0)
			Puff.burst(ride, here, 26, 70.0, 5.0, theme.crumbs, 0.15, 0.7)
			Buzz.go(50)
		"pop":
			Sounds.play(ride, "slide_popup", -3.0)
			Puff.burst(ride, now.posture(ride.camera.position).origin, 14, 80.0, 3.5, Color("#ffffff"), 0.12, 0.6)
			ride.runner.quack()
		"look":
			ride.runner.quack()
		"fuse":
			Sounds.play(ride, "slide_fuse", -3.0)
			Sounds.play(ride, "slide_popup", -9.0, 0.7)
			Buzz.go(500, 0.3)
		"boom":
			Sounds.play(ride, "slide_cannon", -2.0)
			ride._hud.shout("SLIDE_BOOM", Color("#ff8a4d"), true)
			Sounds.play(ride, "slide_whistle", -8.0)
			ride._quake = 1.0
			var mouth := now.place(q + 0.8, 0.0, 0.3)
			var way := -now.frame(q).basis.z
			for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b")]:
				Puff.burst(ride, mouth, 24, 32.0, 15.0, color, 0.11, 1.8, way)
			Puff.burst(ride, mouth, 40, 60.0, 6.0, Color("#ffffff"), 0.34, 0.9, way, -1.0)
			Puff.burst(ride, mouth, 26, 16.0, 26.0, Color("#ffe06a"), 0.15, 0.5, way, 0.0)
			ride.rush.ring(mouth, way, Color("#ffffff"), 6.5, 0.9)
			ride.rush.ring(mouth + way * 1.6, way, Color("#ffd23c"), 4.2, 0.7)
			ride.rush.ring(mouth + way * 3.4, way, Color("#ff8a4d"), 2.8, 0.6)
			ride.runner.quack()
			Buzz.go(120)
		"clouds":
			Sounds.play(ride, "slide_clouds", -5.0)
			ride._hud.shout("SLIDE_CLOUDS", Color("#ffffff"), true)
			Puff.burst(ride, now.place(q + 3.0, 0.0), 40, 75.0, 4.0, theme.cloud, 0.22, 1.0, Vector3.UP, -3.0)
		"inside":
			var place := SlideInside.PLACES[theme.id]
			Sounds.play(ride, "slide_inside", -4.0)
			ride._hud.shout("SLIDE_IN_" + theme.id.to_upper(), Color("#ffe14d"), true)
			if not is_instance_valid(_hum):
				_hum = Sounds.loop(self, place.loop, -8.0)
				_hum.play()
			Buzz.go(40)
		"outside":
			_quiet()
			Sounds.play(ride, "slide_wave", -10.0, 1.3)
		"hop":
			Sounds.play(ride, "jump", -5.0)
			if now.turbo:
				Sounds.play(ride, "slide_turbo", -7.0, 1.1)
				if q > now.long * 0.45:  # over the first one stands the name of the place
					ride._hud.shout("SLIDE_TURBO", Color("#ff6a2b"), true)
			Sounds.play(ride, "slide_abyss", -10.0, 1.3)
			ride.runner.quack()
			Buzz.go(35)
		"land":
			Sounds.play(ride, "slide_flop", -6.0, 1.2)
			Puff.burst(ride, now.place(q + 1.0, ride.u), 34, 80.0, 5.0, Color("#ffffff"), 0.16, 0.8)
			Buzz.go(45)
		"road":  # the loop of light
			Sounds.play(ride, "slide_lightway", -2.0)
			Sounds.play(ride, "cheer", -12.0)
			Buzz.go(60)
		"leap":
			Sounds.play(ride, "slide_abyss", -3.0, 1.1)
			Sounds.play(ride, "slide_whistle", -10.0)
			Sounds.play(ride, "cheer", -11.0)
			Puff.burst(ride, here, 36, 70.0, 7.0, theme.crumbs, 0.15, 0.9)
			ride.runner.quack()
			Buzz.go(60)
		"bang":  # down again like a comet
			Sounds.play(ride, "slide_sonic", -5.0, 1.1)
			var land := now.on(q + 1.5, ride.u, 0.4)
			ride.rush.ring(land.origin, land.basis.y, Color("#ffffff"), 7.0, 0.6)
			ride.rush.ring(land.origin, land.basis.y, Color("#ffb13c"), 4.6, 0.5)
			Puff.burst(ride, land.origin, 44, 75.0, 9.0, Color("#ffffff"), 0.18, 0.9, land.basis.y)
			Puff.burst(ride, land.origin, 20, 60.0, 11.0, Color("#ffc53a"), 0.11, 0.7, land.basis.y)
			ride._quake = maxf(ride._quake, 0.6)
			Buzz.go(90)
		"firework":
			_firework()
		"rainbow":
			Sounds.play(ride, "slide_steep", -6.0)
		"flop":
			Sounds.play(ride, "slide_flop", -2.0)
			Puff.burst(ride, now.place(q + 2.0, 0.0), 50, 80.0, 6.0, theme.pillow, 0.20, 1.0)
			ride.runner.eyes = "happy"
			Buzz.go(60)


## Far away in the sky, where the camera looks.
func _firework() -> void:
	var from := ride.camera.global_transform
	var way := Vector3(-from.basis.z.x, 0, -from.basis.z.z).normalized()
	var at := from.origin + way * randf_range(55.0, 70.0) + way.cross(Vector3.UP) * randf_range(16.0, 32.0) * (1.0 if _passed % 2 else -1.0) + Vector3(0, randf_range(7.0, 17.0), 0)
	var color := SlideRush.HUES[_passed % SlideRush.HUES.size()]
	Puff.burst(ride, at, 60, 180.0, 21.0, color, 0.42, 1.5, Vector3.UP, -3.0)
	Puff.burst(ride, at, 24, 180.0, 10.0, Color.WHITE, 0.32, 1.1, Vector3.UP, -2.5)
	Sounds.play(ride, "fireworks", -14.0, randf_range(0.9, 1.15))


## The noise of the place gets quiet.
func _quiet() -> void:
	if is_instance_valid(_hum):
		var old := _hum
		_hum = null
		var fade := old.create_tween()
		fade.tween_property(old, "volume_db", -50.0, 0.8)
		fade.tween_callback(old.queue_free)


func _end() -> void:
	var bonus := BONUS_FAST if now.turbo else BONUS
	now = null
	ride._rush = clampf(ride.speed - ride.track.pace(ride.s), 0.0, 9.0)
	_quiet()
	ride.climate.go_inside([], 0.0)
	ride.kit.wait(false)
	ride.runner.eyes = "open"
	ride._rig.set_meta("yaw", PI)
	ride._rig.set_meta("tilt", 0.0)
	ride._safe = maxf(ride._safe, 1.5)
	ride.coins += bonus
	ride._hud.set_coins(ride.coins)
	ride._hud.shout("+%d" % bonus, Color("#ffd23c"))
	Sounds.play(ride, "cheer", -5.0)
	Sounds.play(ride, "floe_coins", -8.0)
	ride._confetti(ride.s + 7.0)


## Where one is who follows the penguin so many metres behind it, or null: on the track as usual.
func behind(far: float, u: float, h: float) -> Variant:
	if now and now.kind == "fork" and q < far and now.role != "split":  # the friends are still on the piece before
		var piece: SlideMoment = now.before if now.role != "join" else _before
		if piece:
			return piece.on(piece.long + q - far, piece.back(now.x_at_begin(u)), h)
	if now:
		return now.on(q - far, u, h + now.lift(q - far))
	if _last and ride.s - _last.to < far and ride.s >= _last.to:
		return _last.on(_last.long + ride.s - _last.to - far, u, h)
	return null


## Everything about the penguin that depends on the place.
func pose(delta: float) -> void:
	var rig := ride._rig
	var runner := ride.runner
	var at := now.on(q, ride.u, ride.height + HEART)
	var tilt := 0.12 if now.kind == "steep" and _down else 0.0
	var air := now.air(q)
	runner.visible = not now.hidden(q)
	if now.stop > 0.0 and q == now.stop and now.held > 0.0:
		_wait_there(delta)
		return
	rig.transform = Transform3D(at.basis * Basis.from_euler(now.spin(q)) * Basis(Vector3.UP, PI - ride._swerve * 0.06) * Basis(Vector3.RIGHT, -tilt) * Basis(Vector3.BACK, clampf(ride._swerve * 0.055, -0.4, 0.4)), at.origin)
	var long := now.stretch(q)
	if long != 1.0:
		rig.basis = rig.basis.scaled_local(Vector3(1.0 / sqrt(long), 1.0 / sqrt(long), long))
	if _chased():
		chase.pose(rig)
	runner.stance = ride.gear.stance()
	runner.wings = lerpf(runner.wings, 1.0 + 0.10 * sin(_time * 16.0) if air else 0.10 + 0.05 * sin(_time * 30.0) if ride.rush.tier > 0 else 0.85 + 0.12 * sin(_time * 11.0), 1.0 - exp(-8.0 * delta))
	if ride.gear.has_gear():
		ride.gear.show()
		ride.gear.step(delta, runner, -HEART, true, false, 0.0, ride._swerve)
	else:
		runner.transform = Transform3D(Basis.IDENTITY, Vector3(0, -HEART, 0))
	if not runner.visible:
		ride.gear.hide()
	var low := now.on(q, ride.u, 0.05)
	ride._shadow.visible = not air
	ride._shadow.transform = low
	var wet := ride.track.theme_at(ride.s).wet
	var after := now.on(q - 0.45, ride.u, 0.08)
	ride._spray.emitting = not wet and not air
	ride._spray.position = after.origin
	ride._spray.direction = (after.basis * Vector3(-ride._swerve * 0.25, 0.8, 1.0)).normalized()
	ride._spray.speed_scale = 1.4
	ride._flames.emitting = ride.powers.turbo > 0.0 or now.kind == "steep" and not _down or now.rockets(q) or ride.rush.tier == 3
	ride._flames.transform = Transform3D(at.basis, now.on(q - 0.7, ride.u, HEART).origin)
	ride._bubbles.emitting = wet and runner.visible
	ride._bubbles.position = after.origin


## In the barrel of the cannon: the head comes out, looks round and goes down again.
func _wait_there(delta: float) -> void:
	var runner := ride.runner
	ride._rig.transform = now.posture(ride.camera.position)
	runner.stance = "stand"
	runner.transform = Transform3D(Basis.IDENTITY, Vector3(0, -HEART, 0))
	runner.wings = lerpf(runner.wings, 0.6 + 0.4 * sin(_time * 14.0), 1.0 - exp(-12.0 * delta))
	ride.gear.hide()
	ride._shadow.hide()
	ride._spray.emitting = false
	ride._flames.emitting = false
	ride._bubbles.emitting = false
