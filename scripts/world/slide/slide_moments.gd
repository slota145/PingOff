class_name SlideMoments
extends Node3D
## Takes the penguin through a great moment of the belly slide (SlideMoment): moves it, takes the coins, turns it and the camera. Whatever carries
## the penguin waits outside, and the time of the powers stands still, so nothing gets lost. Nothing can hurt it here.

const BONUS := 10
const HEART := Slide.HEART
const NAMES: Dictionary[String, String] = {"loop": "SLIDE_LOOP", "steep": "SLIDE_STEEP", "spring": "SLIDE_SPRING", "tunnel": "SLIDE_TUNNEL"}
const LOUD: Dictionary[String, float] = {"loop": -5.0, "steep": -4.0, "spring": -6.0, "tunnel": -5.0}

var ride: Slide
## The one the penguin is in, or null.
var now: SlideMoment
var q := 0.0
var _last: SlideMoment
var _down := false
var _time := 0.0
var _view := 0.0


## In a great moment, or just going into one?
func step(delta: float) -> bool:
	_time += delta
	if now == null:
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


func _begin(one: SlideMoment) -> void:
	now = one
	_last = one
	q = ride.s - one.from
	_down = false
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
	Sounds.play(ride, "slide_climb" if one.kind == "steep" else "slide_" + one.kind, LOUD[one.kind])
	ride._hud.shout(NAMES[one.kind], Color("#ffe14d"), true)


func _go(delta: float) -> void:
	ride.speed = move_toward(ride.speed, now.pace(q), 22.0 * delta)
	q += ride.speed * delta
	ride.s = maxf(ride.s, now.s_at(q)) if q < now.long else now.to + q - now.long
	ride.height *= exp(-9.0 * delta)
	if now.kind == "steep" and not _down and ride.s > now.from + 42.0:
		_down = true
		Sounds.play(ride, "slide_steep", -3.0)
		ride._hud.shout("SLIDE_DOWN", Color("#7fe9ff"), true)
		Sounds.play(ride, "cheer", -11.0)
		ride.runner.quack()
	var far := Slide.PULL * 0.6 if ride.powers.magnet > 0.0 else 0.0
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
				ride._pull(prize)
			else:
				ride._collect(prize)
	if q >= now.long:
		_end()


func _end() -> void:
	now = null
	ride.kit.wait(false)
	ride.runner.eyes = "open"
	ride._rig.set_meta("yaw", PI)
	ride._rig.set_meta("tilt", 0.0)
	ride._safe = maxf(ride._safe, 1.5)
	ride.coins += BONUS
	ride._hud.set_coins(ride.coins)
	ride._hud.shout("+%d" % BONUS, Color("#ffd23c"))
	Sounds.play(ride, "cheer", -5.0)
	Sounds.play(ride, "floe_coins", -8.0)
	ride._confetti(ride.s + 7.0)


## Where one is who follows the penguin so many metres behind it, or null: on the track as usual.
func behind(far: float, u: float, h: float) -> Variant:
	if now:
		return now.on(q - far, u, h)
	if _last and ride.s - _last.to < far and ride.s >= _last.to:
		return _last.on(_last.long + ride.s - _last.to - far, u, h)
	return null


## Everything about the penguin that depends on the place.
func pose(delta: float) -> void:
	var rig := ride._rig
	var runner := ride.runner
	var at := now.on(q, ride.u, ride.height + HEART)
	var tilt := 0.12 if now.kind == "steep" and _down else 0.0
	rig.transform = Transform3D(at.basis * Basis(Vector3.UP, PI - ride._swerve * 0.06) * Basis(Vector3.RIGHT, -tilt) * Basis(Vector3.BACK, clampf(ride._swerve * 0.055, -0.4, 0.4)), at.origin)
	runner.stance = ride.gear.stance()
	runner.wings = lerpf(runner.wings, 0.85 + 0.12 * sin(_time * 11.0), 1.0 - exp(-8.0 * delta))
	if ride.gear.has_gear():
		ride.gear.show()
		ride.gear.step(delta, runner, -HEART, true, false, 0.0, ride._swerve)
	else:
		runner.transform = Transform3D(Basis.IDENTITY, Vector3(0, -HEART, 0))
	var low := now.on(q, ride.u, 0.05)
	ride._shadow.visible = true
	ride._shadow.transform = low
	var wet := ride.track.theme_at(ride.s).wet
	var after := now.on(q - 0.45, ride.u, 0.08)
	ride._spray.emitting = not wet
	ride._spray.position = after.origin
	ride._spray.direction = (after.basis * Vector3(-ride._swerve * 0.25, 0.8, 1.0)).normalized()
	ride._spray.speed_scale = 1.4
	ride._flames.emitting = ride.powers.turbo > 0.0 or now.kind == "steep" and not _down
	ride._flames.transform = Transform3D(at.basis, now.on(q - 0.7, ride.u, HEART).origin)
	ride._bubbles.emitting = wet
	ride._bubbles.position = after.origin
