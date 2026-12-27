extends BattleKit
## Emperor, the careful father: a big egg wobbles over the snow and always comes back to him (caught = the next one is ready sooner).
## His star is a giant snowball that grows and takes everybody along; the running thumb steers it.

const THROW := {"snow": 9.0, "speed": 3.9, "load": 1.7, "pause": 0.50, "range": 6.8, "aim": "line", "throw": [{"do": "own", "what": "egg", "fly": 9.0}]}
const STAR := {"need": 9.0, "aim": "line", "reach": 7.0, "long": 0.8, "blocks": [{"do": "own", "what": "giant", "at": 0.22}]}
const LOOKS := {"emperor_egg": ["emperoregg", 0.25, "roll", ["#ffffff"]]}
const SPLATS := {"emperor_egg": [Color("#fff3d6"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["egg_roll", "giant_roll", "egg_land"]
const THROW_SOUND: Array = ["egg_roll", -9.0, 1.05]
const STAR_SOUND: Array = ["giant_roll", -2.0, 1.0]
const THROW_MOVE := "bowl"
const STAR_MOVE := "shove"
const EGG := {"look": "emperor_egg", "own": true, "pierce": true, "fly": 9.0, "size": 0.38, "damage": 1.5, "push": 6.0}
const FAST := 7.0
const LONG := 2.3

var _left := 0.0
var _at := Vector2.ZERO
var _way := Vector2.RIGHT
var _hit := 0
var _ball: Node3D
var _shade: MeshInstance3D
var _turned := Basis.IDENTITY
var _snow := 0.0
var _burst_seen := true


# --- the rules ---

func act(block: Dictionary, _turn: int) -> void:
	if block.what == "egg":
		var shot := battle._shoot(me, EGG, me.at + me.show_way * 0.5, me.show_way * float(EGG.fly), 3.0)
		shot.to = me.at + me.show_way * me.reach
		return
	_left = LONG
	_way = me.show_way
	_at = me.at + _way * 0.9
	_hit = 0


func fly(shot: BattleShot, delta: float) -> void:
	shot.at += shot.velocity * delta
	var turned := shot.age * float(EGG.fly) / shot.radius
	shot.height = shot.radius * 1.12 * Vector2(1.36 * cos(turned), sin(turned)).length()  # stands up, lies down
	if shot.back:
		var home := me.at - shot.at
		if not me.playing() or shot.age > shot.life:
			battle._burst(shot)
			return
		if home.length_squared() < 0.5:
			me.ammo = minf(3.0, me.ammo + 0.4)
			battle._end(shot)
			return
		shot.velocity = shot.velocity.slerp(home.normalized() * float(EGG.fly), 1.0 - exp(-12.0 * delta)).normalized() * float(EGG.fly)
	elif shot.at.distance_squared_to(shot.from) >= shot.to.distance_squared_to(shot.from) or battle.arena.touched(shot.at, 0.25) != -1:
		shot.back = true
		shot.marks = 0
		shot.velocity = -shot.velocity
		battle.bounced.emit(shot.at)
	battle._touch(shot)


## Nobody but the player steers with the thumb; for the computer the ball looks for somebody itself.
func _steer(delta: float) -> void:
	var goal := Vector2.ZERO
	if battle.bots.any(func(bot: BattleBot) -> bool: return bot.who == me):
		var least := 9.0
		for who in enemies():
			var far := who.at.distance_to(_at)
			if far < least and not _hit & (1 << who.index):
				least = far
				goal = who.at - _at
	else:
		goal = me.want
	if goal != Vector2.ZERO:
		_way = Vector2.from_angle(rotate_toward(_way.angle(), goal.angle(), 2.0 * delta))


func big() -> float:
	return lerpf(0.55, 1.45, minf(1.0, (LONG - _left) / 1.5)) * me.star_more


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	_steer(delta)
	_at += _way * FAST * delta
	var kept := battle.arena.keep_in(_at, 0.8)
	if kept != _at:
		var out := (kept - _at).normalized()
		if _way.dot(out) < 0.0:
			_way = _way.bounce(out)
		_at = kept
		battle.bounced.emit(_at)
	for who in enemies():
		if who.safe > 0.0 or who.at.distance_to(_at) > big() + 0.45:
			continue
		if not _hit & (1 << who.index):
			_hit |= 1 << who.index
			battle._strike(who, 2.2 * me.star_more, _way, 5.0, me, false)
		else:
			who.push = _way * FAST * 0.95
	for shot in battle.shots:
		if shot.alive and shot.team != me.team and not shot.heavy and not shot.soft and shot.way != BattleShot.ORBIT and shot.at.distance_to(_at) < big():
			shot.alive = false
			battle.splat.emit(shot, shot.radius)
	if _left <= 0.0:  # it falls apart
		for who in enemies():
			if who.at.distance_to(_at) < 2.6 * me.star_more:
				battle._touch_with(who, {"slow": 1.2})
				battle._strike(who, 1.0 * me.star_more, who.at - _at, 8.0, me, false)


# --- the pictures ---

func ready() -> void:
	_ball = prop("giantball")
	_shade = piece(BattleMeshes.disc(0.0, 0.4, 24), BattleMeshes.film(Color(0.16, 0.28, 0.50, 0.36)))


func show(delta: float) -> void:
	var rolling := _left > 0.0 and battle != null and not battle.over
	if _ball.visible and not rolling and not battle.over:
		var at := Vector3(_at.x, 0.8, _at.y)
		effects.puff(at, Color("#f4faff"), 0.24, 8.0, 0.9, true, 90.0)
		effects.puff(at, Color("#ffffff"), 0.13, 6.0, 0.8, true, 70.0)
		effects.ring(_at, 2.9 * me.star_more, Color.WHITE, 0.5)
		sound("snow_boom", -3.0, 0.75, 45, _at)
	_ball.visible = rolling
	_shade.visible = rolling
	if not rolling:
		return
	var size := big()
	var axis := Vector3(_way.y, 0, -_way.x)
	_turned = (Basis(axis, FAST * delta / size) * _turned).orthonormalized()
	_ball.transform = Transform3D(_turned.scaled(Vector3.ONE * size), Vector3(_at.x, size * 0.95 + 0.06 * absf(sin(_left * 14.0)), _at.y))
	_shade.position = Vector3(_at.x + 0.15, 0.05, _at.y + 0.1)
	_shade.scale = Vector3(size, 1, size) * 1.15
	_snow -= delta
	if _snow <= 0.0:
		_snow = 0.08
		effects.puff(Vector3(_at.x - _way.x * size * 0.7, 0.15, _at.y - _way.y * size * 0.7), Color("#f4faff"), 0.13, 4.0, 0.5, false, 50.0, Vector3(-_way.x, 1.0, -_way.y))


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"bowl":  # bends down and rolls the egg off his feet
			m.to(0.08, {"bend": 0.42, "nod": 0.25, "fwd": 1.3, "lift": 0.25, "squash": -0.10}, PenguinMove.OUT)
			m.to(0.12, {"fwd": 1.9, "lift": 0.45, "bend": 0.30, "jaw": 0.6, "joy": 1.0}, PenguinMove.OUT)
			m.wait(0.08)
			m.rest(0.26, PenguinMove.BACK)
		"shove":  # leans against it with both wings
			m.to(0.12, {"bend": -0.20, "fwd": -0.5, "lift": 0.8, "squash": -0.08}, PenguinMove.OUT)
			m.to(0.12, {"bend": 0.45, "fwd": 1.7, "lift": 0.5, "squash": 0.05, "jaw": 0.9, "joy": 1.0}, PenguinMove.OUT)
			for i in 3:
				m.to(0.12, {"lz": 0.16, "rz": -0.14}, PenguinMove.SMOOTH)
				m.to(0.12, {"lz": -0.14, "rz": 0.16}, PenguinMove.SMOOTH)
			m.to(0.12, {"feet_z": 0.0, "lift": 1.8, "fwd": 0.2, "bend": -0.05}, PenguinMove.OUT)
			m.wait(0.3)
			m.rest(0.25)
		_:
			return null
	return m
