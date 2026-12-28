extends BattleKit
## The pug: ah... ah... CHOO! A round snow cloud that grows as it flies, not far, but it blows everybody away. Its star: it falls asleep on a
## snowball, and the snowball rolls, grows and bumps into everybody while the pug snores on top; the running thumb steers it.

const THROW := {"snow": 9.5, "speed": 4.5, "load": 1.35, "pause": 0.42, "range": 5.2, "aim": "cone",
	"throw": [{"do": "shots", "at": 0.10, "shot": {"look": "pug_cloud", "fly": 10.0, "size": 0.40, "grow": 1.05, "damage": 1.9, "push": 6.5, "slow": 0.9, "pierce": true, "soft": true}}]}
const STAR := {"need": 9.0, "aim": "dash", "reach": 6.5, "long": 0.6, "blocks": [{"do": "own"}]}
const LOOKS := {"pug_cloud": ["sneeze_cloud", 0.5, "wheel", ["#ffffff"]]}
const CLIPS: Array[String] = ["pug_sneeze", "pug_snore", "giant_roll", "snow_boom", "bubble_pop", "snow_flop"]
const THROW_SOUND: Array = ["pug_sneeze", -7.0, 1.0]
const STAR_SOUND: Array = ["pug_snore", -1.0, 1.0]
const THROW_MOVE := "pug_sneeze"
const STAR_MOVE := "pug_sleep"
const LONG := 2.5
const FAST := 6.0
const ROLL := {"do": "dash", "fly": FAST, "damage": 1.7, "push": 10.0, "wide": 1.0}

var _left := 0.0
var _roll: Dictionary = {}
var _ball: Node3D
var _shade: MeshInstance3D
var _letters: Array[Node3D] = []
var _turned := Basis.IDENTITY
var _up := 0.0
var _rolled := false
var _snow := 0.0
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_left = LONG
	_roll = ROLL.duplicate()
	me.dash = LONG
	me.dash_way = me.show_way
	me.dash_block = _roll
	me.dash_star = true
	me.marks = 0


func fallen() -> void:
	_left = 0.0


func big() -> float:
	return lerpf(0.45, 1.05, minf(1.0, (LONG - _left) / 1.7)) * me.star_more


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	me.dash = maxf(_left, 0.0)
	_roll["wide"] = big() + 0.45
	for shot in battle.shots:  # the snowball takes the snowballs of the others along
		if shot.alive and shot.team != me.team and not shot.heavy and not shot.soft and shot.way != BattleShot.ORBIT and shot.at.distance_to(me.at) < big() + 0.1:
			shot.alive = false
			battle.splat.emit(shot, shot.radius)
	if _left <= 0.0:  # and falls apart
		me.velocity *= 0.3
		for who in enemies():
			if who.at.distance_to(me.at) < 2.1 * me.star_more:
				battle._touch_with(who, {"slow": 1.0})
				battle._strike(who, 0.9 * me.star_more, who.at - me.at, 8.0, me, false)


# --- the pictures ---

func ready() -> void:
	_ball = prop("bigball")  # radius 0.5
	_shade = piece(BattleMeshes.disc(0.0, 0.4, 24), BattleMeshes.film(Color(0.16, 0.28, 0.50, 0.36)))
	for i in 3:
		_letters.append(prop("zzz"))


func show(delta: float) -> void:
	_time += delta
	var rolling := _left > 0.0 and on()
	if _rolled and not rolling and not battle.over:
		var at := Vector3(me.at.x, 0.6, me.at.y)
		effects.puff(at, Color("#f4faff"), 0.20, 7.0, 0.8, true, 90.0)
		effects.ring(me.at, 2.3 * me.star_more, Color.WHITE, 0.45)
		sound("snow_boom", -5.0, 0.95)
		sound("bubble_pop", -6.0, 1.0)
	_rolled = rolling
	_ball.visible = rolling
	_shade.visible = rolling
	for i in 3:
		_letters[i].visible = rolling
	if not rolling:
		if _up > 0.01 and on():  # down from the ball
			_up = move_toward(_up, 0.0, delta * 7.0)
			actor.penguin.position.y += _up
		else:
			_up = 0.0
		return
	var size := big()
	var way := me.dash_way
	_turned = (Basis(Vector3(way.y, 0, -way.x).normalized(), FAST * delta / size) * _turned).orthonormalized()
	var hop := 0.05 * absf(sin(_time * 13.0))
	_ball.transform = Transform3D(_turned.scaled(Vector3.ONE * size * 2.0), Vector3(me.at.x, size * 0.95 + hop, me.at.y))
	_shade.position = Vector3(me.at.x + 0.12, 0.05, me.at.y + 0.08)
	_shade.scale = Vector3(size, 1, size) * 1.2
	_up = move_toward(_up, size * 1.86 + hop, delta * 6.0)
	actor.penguin.position.y = _up
	actor.penguin.eyes = "sleep"
	actor.penguin.lean.y = 0.10 * sin(_time * 5.0)
	for i in 3:
		var t := fposmod(_time * 0.8 + i / 3.0, 1.0)
		_letters[i].position = Vector3(me.at.x + 0.30 + 0.5 * t, _up + 0.75 + 0.95 * t, me.at.y - way.y * 0.2)
		_letters[i].scale = Vector3.ONE * (0.45 + 0.8 * t) * minf(1.0, (1.0 - t) * 5.0)
		_letters[i].rotation = Vector3(-0.5, 0, 0.25 * sin(_time * 4.0 + i))
	_snow -= delta
	if _snow <= 0.0:
		_snow = 0.08
		effects.puff(Vector3(me.at.x - way.x * size * 0.7, 0.12, me.at.y - way.y * size * 0.7), Color("#f4faff"), 0.11, 3.6, 0.45, false, 50.0, Vector3(-way.x, 1.0, -way.y))


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own":
		sound("giant_roll", -7.0, 1.2)
		return
	var way := me.show_way
	effects.puff(Vector3(me.at.x + way.x * 0.6, 0.9, me.at.y + way.y * 0.6), Color("#eef8ff"), 0.08, 6.5, 0.4, true, 32.0, Vector3(way.x, 0.12, way.y))


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"pug_sneeze":  # aah... CHOO: the whole pug slides back
			m.to(0.09, {"nod": -0.42, "bend": -0.12, "jaw": 0.8, "shut": 1.0, "squash": 0.08, "lift": 0.8}, PenguinMove.OUT)
			m.to(0.06, {"nod": 0.42, "bend": 0.40, "jaw": 1.3, "squash": -0.18, "lift": 1.5, "fwd": -0.9, "y": 0.10}, PenguinMove.IN)
			m.to(0.10, {"y": 0.0, "jaw": 0.4}, PenguinMove.IN)
			m.to(0.09, {"nod": 0.10, "bend": 0.05, "cock": 0.22, "shut": 0.0})
			m.rest(0.24, PenguinMove.BACK)
		"pug_sleep":
			m.to(0.12, {"nod": 0.30, "shut": 1.0, "squash": -0.10}, PenguinMove.OUT)
			for i in 4:
				m.to(0.32, {"prop": 4.0 if i % 2 == 0 else 2.0, "squash": 0.05 if i % 2 == 0 else -0.06, "shut": 1.0})
				m.to(0.26, {"prop": 1.0, "nod": 0.22})
			m.also(0.0, 0.01, {"prop": 0.0}, PenguinMove.LINEAR)
			m.rest(0.2)
		_:
			return null
	return m
