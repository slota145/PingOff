extends BattleKit
## The astronaut: a rocket that listens to the thumb while it flies. And the moon comes down for a visit: everybody near it is as light as a feather
## and floats, snowballs hang in the air, then it sits down with a bump.

const THROW := {"snow": 8.0, "speed": 4.2, "load": 2.35, "pause": 0.45, "range": 9.2, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "astro_rocket", "own": true, "fly": 7.0, "gain": 5.0, "size": 0.32, "damage": 1.6, "splash": 1.15, "push": 4.0, "turn": 1.6}}]}
const STAR := {"need": 9.0, "aim": "spot", "reach": 6.5, "long": 0.5, "blocks": [{"do": "own"}]}
const LOOKS := {"astro_rocket": ["astro_rocket", 0.21, "fly", ["#ffffff"]]}
const SPLATS := {"astro_rocket": [Color("#fff2c4"), "snow_boom", -13.0, 1.4]}
const CLIPS: Array[String] = ["astro_rocket", "astro_moon"]
const THROW_SOUND: Array = ["astro_rocket", -10.0, 1.0]
const STAR_SOUND: Array = ["astro_moon", -3.0, 1.0]
const STAR_MOVE := "float"
## The moon: seconds until it sits, seconds altogether, metres around it.
const DOWN := 2.1
const LONG := 2.75
const WIDE := 2.8

var _age := 99.0
var _at := Vector2.ZERO
var _sat := true
var _steered := false  # by the computer
var _trails: Array[CPUParticles3D] = []
var _moon: Node3D
var _glow: MeshInstance3D
var _stars: CPUParticles3D
var _actors: Array[BattleActor] = []
var _bumped := true
var _time := 0.0


# --- the rules ---

func begin() -> void:
	for bot in battle.bots:
		_steered = _steered or bot.who == me


func act(_block: Dictionary, _turn: int) -> void:
	_age = 0.0
	_sat = false
	_bumped = false
	_at = battle.arena.keep_in(me.at + me.show_way * me.show_far, 0.6)


func fallen() -> void:
	if not _sat:
		_age = 99.0


func step(delta: float) -> void:
	if _age > LONG:
		return
	_age += delta
	if _sat:
		return
	var wide := WIDE * me.star_more
	for who in enemies():
		if _age < 0.3 or who.at.distance_to(_at) > wide or who.safe > 0.0:
			continue
		who.slow = maxf(who.slow, 0.15)
		who.slip = maxf(who.slip, 0.15)
		who.pause = maxf(who.pause, 0.1)  # one cannot throw upside down
		who.push = who.push.lerp((_at - who.at).limit_length(1.0) * 1.8, 1.0 - exp(-4.0 * delta))
	for shot in battle.shots:
		if shot.alive and shot.team != me.team and shot.way == BattleShot.STRAIGHT and not shot.spec.has("own") and shot.at.distance_to(_at) < wide:
			shot.velocity *= exp(-5.0 * delta)
	if _age >= DOWN:
		_sat = true
		for who in enemies():
			if who.at.distance_to(_at) < wide:
				battle._touch_with(who, {"dizzy": 1.0})
				battle._strike(who, 2.0 * me.star_more, who.at - _at, 9.0, me, false)


## Gets faster and turns to where the thumb shows; without a thumb it looks a little for somebody itself.
func fly(shot: BattleShot, delta: float) -> void:
	shot.velocity += shot.velocity.normalized() * shot.gain * delta
	var bend := shot.velocity.angle_to(me.want) if me.want != Vector2.ZERO else 9.0
	if not _steered and me.playing() and absf(bend) < 1.9:  # who runs away does not call it back
		shot.velocity = shot.velocity.rotated(clampf(bend, -3.4 * delta, 3.4 * delta))
	else:
		battle._follow(shot, delta)
	shot.at += shot.velocity * delta
	shot.height = 0.7 + 0.08 * sin(shot.age * 14.0)
	if shot.age >= shot.life or battle.arena.touched(shot.at, 0.22) != -1:
		battle._burst(shot)
		return
	battle._touch(shot)


# --- the pictures ---

func ready() -> void:
	for i in 3:
		var smoke := KitBits.trail(field, "snow", 26, 1.05, 0.55, 0.5)
		_trails.append(smoke)
	_moon = prop("astro_moon")
	_glow = piece(BattleMeshes.disc(0.0, 0.8, 36), BattleMeshes.film(Color(1.0, 0.88, 0.40, 0.62)))
	_stars = KitBits.trail(field, "star", 30, 0.75, 1.3, 1.2)
	for who in battle.fighters:
		_actors.append(actor_of(who))


func show(delta: float) -> void:
	_time += delta
	KitBits.follow(self, "astro_rocket", _trails, 0.55)
	var on := _age < LONG and not battle.over
	_moon.visible = on
	_glow.visible = on
	_stars.emitting = on and _age < DOWN
	if not on:
		return
	if _sat and not _bumped:
		_bumped = true
		effects.puff(Vector3(_at.x, 0.3, _at.y), Color("#fff0b0"), 0.13, 7.0, 0.8, true, 85.0)
		effects.puff(Vector3(_at.x, 0.3, _at.y), Color("#ffffff"), 0.13, 5.0, 0.7, true, 85.0)
		effects.ring(_at, WIDE + 0.5, Color("#ffdf6b"), 0.5)
		sound("snow_boom", -4.0, 0.9, 45, _at)
	var t := clampf(_age / DOWN, 0.0, 1.0)
	var high := lerpf(5.2, 2.1, smoothstep(0.0, 0.75, t)) + 0.10 * sin(_time * 3.0)
	if t > 0.86:
		high = lerpf(2.1, 1.15, smoothstep(0.86, 1.0, t))
	var end := clampf((LONG - _age) * 4.0, 0.0, 1.0)
	var bump := 0.16 * sin(clampf((_age - DOWN) / 0.25, 0.0, 1.0) * PI)
	_moon.position = Vector3(_at.x, high - bump, _at.y - 0.2)
	_moon.rotation = Vector3(-0.42, 0.12 * sin(_time * 1.6), 0.10 * sin(_time * 2.1) - 0.12)
	_moon.scale = Vector3(1.0 + bump, 1.0 - bump, 1.0 + bump) * maxf(0.01, minf(1.0, _age * 4.0) * end) * 1.05
	var wide := WIDE * me.star_more * minf(1.0, _age * 4.0) * (1.0 + 0.03 * sin(_time * 5.0)) * maxf(0.05, end)
	_glow.position = Vector3(_at.x, 0.06, _at.y)
	_glow.scale = Vector3(wide, 1, wide)
	_stars.position = Vector3(_at.x, 0.5, _at.y)
	_stars.emission_sphere_radius = 1.7
	if _sat:
		return
	for who in enemies():
		var other := _actors[who.index]
		if is_instance_valid(other) and who.at.distance_to(_at) < WIDE * me.star_more and who.safe <= 0.0:
			var up := smoothstep(0.3, 0.9, _age) * smoothstep(DOWN, DOWN - 0.2, _age)
			other.penguin.position.y = up * (0.80 + 0.18 * sin(_time * 3.4 + who.index * 2.0))
			other.penguin.rotation.y += _age * 1.6
			other.penguin.rotation.z = up * 0.45 * sin(_time * 2.2 + who.index)


static func move(what: String) -> PenguinMove:
	if what != "float":
		return null
	var m := PenguinMove.new()  # beckons it down
	m.to(0.18, {"lift": 1.9, "nod": -0.35, "squash": 0.08, "jaw": 0.7, "joy": 1.0}, PenguinMove.OUT)
	for i in 3:
		m.to(0.20, {"lift": 1.1, "fwd": 0.7, "y": 0.0}, PenguinMove.SMOOTH)
		m.to(0.20, {"lift": 1.9, "fwd": 0.0, "y": 0.12}, PenguinMove.SMOOTH)
	m.rest(0.3)
	return m
