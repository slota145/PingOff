class_name SlideChase
extends Node3D
## The giant ball that rolls after the penguin (moments/chase.gd): it waits on its mound, drops, chases, and bursts at the end. Whoever is caught
## rolls along with it for a while and pops out in front of it: nothing gets lost.

const CHASE := preload("res://scripts/world/slide/moments/chase.gd")
const BIG := 1.75
## Metres a second of the penguin: usual, on an arrow, in a drift.
const RUN := 17.0
const QUICK := 25.0
const SLOW := 8.5
const ARROW := 0.8
const DRIFT := 0.45
## Metres between the penguin and the middle of the ball: at first and at most, and when it is caught.
const FAR := 8.6
const NEAR := 2.5
## So near it comes just before it bursts.
const LAST := 5.6
## How much faster than the penguin the ball rolls.
const CLOSER := 2.1
const ROLL := 2.2
const HOP := 0.65
const HEART := Slide.HEART
## Coins for who got away.
const PRIZE := 10

var ride: Slide
var one: CHASE
var ball: MeshInstance3D
var state := "wait"
## Metres along the way and to the side; metres from the penguin.
var at := 0.0
var u := 0.0
var gap := FAR
var caught := false
var pushed := 0.0
var _quick := 0.0
var _slow := 0.0
var _since := 0.0
var _flew := false
var _time := 0.0
var _angle := 0.0
var _begin := 0.0
var _coin := 0.0
var _hum: AudioStreamPlayer
var _met: Array[Vector2] = []
var _shadow: MeshInstance3D
var _last := Transform3D.IDENTITY


static func make(slide: Slide, moment: SlideMoment) -> SlideChase:
	var it := SlideChase.new()
	it.ride = slide
	it.one = moment
	slide.add_child(it)
	return it


func _ready() -> void:
	ball = MeshInstance3D.new()
	ball.mesh = SlideTheme.moment_model(ride.track.theme_at(one.from).ball)
	ball.scale = Vector3.ONE * BIG
	ball.position = one.waiting(BIG * 0.97)
	add_child(ball)
	_shadow = MeshInstance3D.new()
	_shadow.mesh = SlideTrack._shadow_mesh(2.1)
	_shadow.hide()
	add_child(_shadow)
	_hum = Sounds.loop(self, "slide_ball_loop", -60.0)


## Beside the way it looks at who comes and can hardly wait.
func _process(delta: float) -> void:
	_time += delta
	if state != "wait":
		return
	var to := ride.camera.global_position - ball.position
	ball.basis = (Basis(Vector3.UP, atan2(to.x, to.z)) * Basis(Vector3.BACK, 0.16 * sin(_time * 5.0)) * Basis(Vector3.RIGHT, 0.10 * sin(_time * 3.7))).scaled(Vector3.ONE * BIG)
	ball.position.y = one.waiting(BIG * 0.97).y + 0.22 * absf(sin(_time * 5.0))


## How fast the penguin goes.
func pace(q: float) -> float:
	if state == "wait" or state == "fall":
		return lerpf(maxf(20.0, ride.moments.carry), RUN * times(), smoothstep(12.0, one.LAND, q))
	if state == "over":
		return maxf(21.0, ride.moments.carry * 1.05)
	return times() * (QUICK + 5.0 if _since < 0.0 else QUICK if _quick > 0.0 else SLOW if _slow > 0.0 else RUN)


## Everything here is so much faster for who comes fast, the ball too.
func times() -> float:
	return clampf(ride.moments.carry / 21.0, 1.0, 1.7)


## Once in every frame while the penguin is in the moment. Gives back where it is now.
func step(delta: float, q: float) -> float:
	match state:
		"wait":
			if q > one.MOUND + 3.0:
				state = "fall"
				_begin = _time
				Sounds.play(ride, "boing", -6.0, 0.7)
				ride._hud.shout("SLIDE_BALL", Color("#ff8a4d"), true)
				ride.runner.quack()
		"fall":
			_fall(q)
		"roll":
			q = _chase(delta, q)
		"with":
			q = _together(delta, q)
	if state in ["roll", "with"] and q > one.long - one.REST:
		_burst()
	elif state == "over":
		_since += delta
	if state in ["roll", "over"]:
		_fly()
	return q


## From the mound onto the ice, just behind the penguin.
func _fall(q: float) -> void:
	var t := clampf((_time - _begin) / 0.62, 0.0, 1.0)
	var from := one.waiting(BIG)
	at = lerpf(one.MOUND, one.LAND - FAR, t)
	var to := one.place(at, 0.0, BIG)
	ball.position = from.lerp(to, t)
	ball.position.y = lerpf(from.y, to.y, t * t) + 1.6 * sin(minf(t * 1.25, 1.0) * PI)
	_turn(one.frame(at), 0.12)
	if t >= 1.0:
		state = "roll"
		at = minf(q - NEAR - 1.5, maxf(at, q - FAR))
		gap = q - at
		u = 0.0
		Sounds.play(ride, "slide_ball_drop", -1.0)
		_hum.play()
		_shadow.show()
		ride._quake = 0.9
		Buzz.go(130)
		var crumbs: Color = ride.track.theme_at(one.from).crumbs
		for k in 5:
			Puff.burst(ride, one.place(at, (k - 2) * 1.2, 0.2), 14, 75.0, 5.0, crumbs, 0.18, 0.9)


func _chase(delta: float, q: float) -> float:
	_quick = maxf(0.0, _quick - delta)
	_slow = maxf(0.0, _slow - delta)
	_since += delta
	for spot in one.arrows:
		if absf(q - spot.x) < 1.2 and absf(ride.u - spot.y) < 1.45 and not spot in _met and ride.height < 0.6:
			_met.append(spot)
			_quick = ARROW
			_slow = 0.0
			ride.runner.eyes = "happy"
			Sounds.play(ride, "boost", -5.0, 1.0 + 0.05 * _met.size())
			Puff.burst(ride, ride._rig.position, 26, 60.0, 4.0, Color("#6ff5ff"), 0.08)
			Buzz.go(25, 0.5)
	for spot in one.drifts:
		if absf(q - spot.x) < 0.9 and absf(ride.u - spot.y) < 1.35 and not spot in _met and ride.height < 0.6:
			_met.append(spot)
			if ride.dashing() or ride.powers.turbo > 0.0:
				continue
			_slow = DRIFT
			_quick = 0.0
			ride.speed = SLOW * times()
			Sounds.play(ride, "snow_step", -2.0, 0.8)
			Puff.burst(ride, ride._rig.position, 40, 80.0, 5.0, ride.track.theme_at(one.from).crumbs, 0.16, 0.9)
			ride.runner.quack()
			Buzz.go(50)
	# never out of the picture, and near the end or after a ride together it only looks dangerous
	var run := RUN * times()
	var closer := CLOSER * times()
	var rolls := maxf(ride.speed, run) + closer if ride.speed < run + 1.0 else run + closer
	at += rolls * delta
	at = maxf(at, q - lerpf(FAR, LAST, smoothstep(one.late(), one.late() + 20.0, q)))
	if caught or q > one.late():
		at = minf(at, q - NEAR - 1.4)
	gap = q - at
	var close := 1.0 - smoothstep(NEAR, FAR, gap)
	_hum.volume_db = lerpf(-13.0, -3.0, close)
	_hum.pitch_scale = 0.92 + 0.14 * close
	ride._quake = maxf(ride._quake, 0.10 + 0.22 * close)
	if _since > 0.0 and _quick <= 0.0:
		ride.runner.eyes = "happy" if close < 0.5 else "open"
	u = lerpf(u, ride.u * 0.75, 1.0 - exp(-3.0 * delta))
	_roll(delta, rolls)
	if gap <= NEAR and _since >= 0.0:
		state = "with"
		caught = true
		_since = 0.0
		_coin = 0.0
		Sounds.play(ride, "belly_boing", -2.0, 0.9)
		ride._hud.shout("SLIDE_CAUGHT", Color("#ffe14d"), true)
		ride.runner.eyes = "happy"
		ride.runner.quack()
		Puff.burst(ride, ride._rig.position, 30, 80.0, 4.0, Color("#ffffff"), 0.18, 0.8)
		Buzz.go(90)
	return q


## Out of the ball in a high arc.
func _fly() -> void:
	if _since < 0.0:
		ride.height = 2.6 * sin(PI * clampf(-_since / HOP, 0.0, 1.0))
	elif _flew:
		ride.height = 0.0
	_flew = _since < 0.0


## Round and round, and a coin for every bit of it.
func _together(delta: float, q: float) -> float:
	_since += delta
	at += 14.0 * times() * delta
	u = lerpf(u, 0.0, 1.0 - exp(-2.0 * delta))
	_roll(delta, 14.0 * times())
	_coin -= delta
	if _coin <= 0.0:
		_coin = 0.24
		ride.coins += 1
		ride._hud.set_coins(ride.coins)
		Sounds.play(ride, "coin", -9.0, 1.0 + 0.06 * _since * 4.0)
		Puff.burst(ride, ride._rig.position, 6, 80.0, 3.5, Color("#ffd23c"), 0.11, 0.7)
	if _since > ROLL:
		state = "roll"
		_since = -HOP
		_quick = 0.0
		_slow = 0.0
		ride.speed = QUICK * times()
		ride.goal = clampf(ride.goal, -2.0, 2.0)
		Sounds.play(ride, "jump", -4.0)
		Sounds.play(ride, "slide_flop", -8.0, 1.3)
		ride._hud.shout("SLIDE_JUMP", Color("#7fe9ff"))
		ride.runner.quack()
		Puff.burst(ride, ride._rig.position, 34, 80.0, 5.0, Color("#ffffff"), 0.16, 0.9)
		return at + NEAR + 0.4
	return move_toward(q, at + NEAR * 0.5, (14.0 * times() + 5.0) * delta)


func _roll(delta: float, fast: float) -> void:
	var here := one.on(at, u)
	ball.position = here.origin + here.basis.y * BIG * 0.98
	_turn(here, fast * delta / BIG)
	_shadow.transform = one.on(at, u, 0.06)
	if ride.track.theme_at(one.from).wet:
		return
	pushed += delta
	if pushed > 0.09:
		pushed = 0.0
		Puff.burst(ride, one.place(at + 0.6, u + randf_range(-1.2, 1.2), 0.2), 3, 60.0, 3.0, ride.track.theme_at(one.from).crumbs, 0.13, 0.5)


## Rolls on by an angle, whichever way it lies.
func _turn(way: Transform3D, by: float) -> void:
	_angle += by
	ball.basis = (Basis(way.basis.orthonormalized()) * Basis(Vector3.RIGHT, -_angle)).scaled_local(Vector3.ONE * BIG)


## The penguin while it rolls along, and flying out of it.
func pose(rig: Node3D) -> void:
	if state == "with":
		var here := one.on(at, u).basis.orthonormalized()
		var a := -0.9 - _since * 14.0 / BIG
		var out := here * (Basis(Vector3.RIGHT, a) * Vector3(0, BIG + 0.30, 0))
		var lies := here * Basis(Vector3.RIGHT, a) * Basis(Vector3.UP, PI)
		_last = Transform3D(lies, ball.position + out)
		var t := smoothstep(0.0, 0.18, _since)
		rig.transform = Transform3D(rig.basis.orthonormalized().slerp(lies, t), rig.position.lerp(_last.origin, t))
		ride._shadow.hide()
		ride._spray.emitting = false
	elif _since < 0.0:
		var t := smoothstep(0.0, 0.45, 1.0 + _since / HOP)
		rig.transform = Transform3D(_last.basis.orthonormalized().slerp(rig.basis.orthonormalized(), t), _last.origin.lerp(rig.position, t))
		_last.origin += -one.frame(at).basis.z * ride.speed * get_process_delta_time() * 0.8


## The ball bursts, and who lives in it (SlideTheme.visitor) goes home.
func _burst() -> void:
	_since = -HOP if state == "with" else _since
	state = "over"
	_hum.stop()
	_shadow.hide()
	ball.hide()
	var theme := ride.track.theme_at(one.from)
	Sounds.play(ride, "snow_boom", 0.0, 0.85)
	Sounds.play(ride, "egg_burst", -8.0)
	ride._quake = 1.0
	Buzz.go(140)
	for k in 4:
		Puff.burst(ride, ball.position + Vector3(0, 0.4 * k, 0), 34, 85.0, 6.0 + k, theme.crumbs, 0.26 - 0.03 * k, 1.2)
	Puff.burst(ride, ball.position, 26, 85.0, 7.0, Color("#ffd23c"), 0.14, 1.2)
	ball.basis = one.frame(at).basis.orthonormalized()  # who lives in it runs away over the ice, however it has rolled
	ball.position = one.place(at, u, 0.2)
	ride._hatch(ball)
	if not caught:
		ride.coins += PRIZE
		ride._hud.set_coins(ride.coins)
		ride._hud.shout("SLIDE_ESCAPED", Color("#8dff9a"), true)
		Sounds.play(ride, "fanfare", -7.0, 1.15)
		ride._confetti(ride.s + 9.0)
	Sounds.play(ride, "cheer", -8.0)
