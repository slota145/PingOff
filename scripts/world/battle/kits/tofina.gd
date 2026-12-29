extends BattleKit
## Tofina, the spaniel: her tennis ball with a paw jumps from one enemy (or wall) to the next and always comes back to her; caught = the next one is
## ready sooner. Her star: she shakes her wet fur, and a big swirl of water turns around her: it pushes and slows the others, and friends get snow back.

const THROW := {"snow": 8.0, "speed": 4.3, "load": 1.7, "pause": 0.40, "range": 7.0, "aim": "line", "throw": [{"do": "own", "what": "ball", "fly": 11.0}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 3.4, "long": 1.9, "blocks": [{"do": "own", "what": "shake"}]}
const LOOKS := {"tofina_ball": ["tennis_ball", 0.2, "roll", ["#ffffff"]]}
const SPLATS := {"tofina_ball": [Color("#d9f07a"), "tennis_bounce", -11.0, 0.9]}
const CLIPS: Array[String] = ["tennis_bounce", "ball_catch", "wet_shake", "dog_bark", "bubbles"]
const THROW_SOUND: Array = ["tennis_bounce", -8.0, 1.1]
const STAR_SOUND: Array = ["wet_shake", -1.0, 1.0]
const THROW_MOVE := "tofina_toss"
const STAR_MOVE := "tofina_shake"
const BALL := {"look": "tofina_ball", "own": true, "pierce": true, "fly": 11.0, "size": 0.27, "damage": 1.45, "push": 3.5, "bounce": 3}
## After the jump to the next one it is a little weaker.
const WEAKER := 0.8
const LONG := 1.8
const WIDE := 3.1

var _left := 0.0
var _tick := 0.0
var _swirls: Array[Node3D] = []
var _drops := 0.0
var _turn := 0.0
var _touched := 0
var _touch_seen := 0
var _touch_at := Vector2.ZERO
var _caught := 0
var _caught_seen := 0


# --- the rules ---

func act(block: Dictionary, _turn_: int) -> void:
	if block.what == "ball":
		var shot := battle._shoot(me, BALL, me.at + me.show_way * 0.5, me.show_way * float(BALL.fly), 4.0)
		shot.to = shot.at + me.show_way * me.reach
		return
	_left = LONG
	_tick = 0.0
	for who in friends():
		if who.at.distance_to(me.at) < (WIDE + 0.6) * me.star_more and who.health < who.most:
			who.health = minf(who.most, who.health + 2.0)
			battle.healed.emit(who)


func fallen() -> void:
	_left = 0.0


func fly(shot: BattleShot, delta: float) -> void:
	shot.at += shot.velocity * delta
	shot.height = 0.24 + 0.55 * absf(cos(shot.age * 8.5))
	if shot.back:
		var home := me.at - shot.at
		if not me.playing() or shot.age > shot.life:
			battle._burst(shot)
			return
		if home.length_squared() < 0.45:
			me.ammo = minf(3.0, me.ammo + 0.25)
			_caught += 1
			battle._end(shot)
			return
		shot.velocity = home.normalized() * float(BALL.fly) * 1.1
		return  # on the way home it is only a ball
	var wall := battle.arena.touched(shot.at, 0.2)
	if wall != -1:
		battle._bounce(shot, wall, delta)
		var next := _next(shot, null)
		if shot.bounce <= 0 or next == null:
			_home(shot)
			return
		_send(shot, next)
	elif shot.at.distance_squared_to(shot.from) >= shot.to.distance_squared_to(shot.from):
		_home(shot)
		return
	battle._touch(shot)


## The nearest one the ball can see from here.
func _next(shot: BattleShot, but: BattleFighter) -> BattleFighter:
	var best: BattleFighter = null
	var least := 5.0
	for who in enemies():
		var far := who.at.distance_to(shot.at)
		if who != but and who.visible and who.safe <= 0.0 and far < least and battle.arena.clear(shot.at, who.at):
			least = far
			best = who
	return best


func _send(shot: BattleShot, to: BattleFighter) -> void:
	shot.velocity = (to.at + to.velocity * 0.15 - shot.at).normalized() * float(BALL.fly)
	shot.from = shot.at
	shot.to = shot.at + shot.velocity.normalized() * 5.5


func _home(shot: BattleShot) -> void:
	shot.back = true
	shot.marks = -1


func touched(shot: BattleShot, who: BattleFighter) -> void:
	_touched += 1
	_touch_at = who.at
	shot.bounce -= 1
	shot.damage *= WEAKER
	var next := _next(shot, who) if shot.bounce > 0 else null
	if next == null:
		_home(shot)
		return
	shot.marks = 1 << who.index
	_send(shot, next)


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	_tick -= delta
	var strike := _tick <= 0.0
	if strike:
		_tick = 0.45
	for who in enemies():
		var out := who.at - me.at
		if out.length() > WIDE * me.star_more or who.safe > 0.0:
			continue
		who.push = who.push.lerp(out.normalized().rotated(0.95) * 4.2, 1.0 - exp(-14.0 * delta))
		if strike:
			battle._touch_with(who, {"slow": 1.1})
			battle._strike(who, 0.85 * me.star_more, out.rotated(0.95), 2.5, me, false)
	for shot in battle.shots:  # wet snow falls down
		if shot.alive and shot.team != me.team and not shot.heavy and not shot.soft and shot.way != BattleShot.ORBIT and shot.height < 1.6 and shot.at.distance_to(me.at) < 1.6 * me.star_more:
			shot.alive = false
			battle.splat.emit(shot, shot.radius)


# --- the pictures ---

func ready() -> void:
	for i in 2:
		_swirls.append(prop("tofina_swirl"))


func show(delta: float) -> void:
	var on_ := _left > 0.0 and on()
	_turn -= delta * 8.5
	for i in 2:
		_swirls[i].visible = on_
		if on_:
			var size := KitBits.pop(LONG - _left, _left, 4.0) * me.star_more * (WIDE * (0.96 if i == 0 else 0.60))
			_swirls[i].position = Vector3(me.at.x, 0.10 if i == 0 else 0.62, me.at.y)
			_swirls[i].rotation.y = _turn * (1.0 if i == 0 else 1.35) + i * 1.0
			_swirls[i].scale = Vector3(size, 1.55 + 0.25 * sin(_turn * 1.3 + i), size)
	_drops -= delta
	if on_ and _drops <= 0.0:
		_drops = 0.07
		var out := Vector2.from_angle(-_turn * 1.7)
		effects.puff(Vector3(me.at.x + out.x * 0.5, 1.0, me.at.y + out.y * 0.5), Color("#8fd6fa"), 0.055, 6.0, 0.55, false, 28.0, Vector3(out.x, 0.55, out.y))
		if fmod(_left, 0.42) < 0.07:
			effects.ring(me.at, WIDE * me.star_more, Color("#8fd6fa"), 0.45)
	if _touched != _touch_seen:
		_touch_seen = _touched
		effects.puff(Vector3(_touch_at.x, 0.8, _touch_at.y), Color("#d9f07a"), 0.06, 3.4, 0.4)
		effects.ring(_touch_at, 0.9, Color("#d9f07a"), 0.25)
		sound("tennis_bounce", -6.0, 1.0 + 0.12 * (_touched % 4), 45, _touch_at)
	if _caught != _caught_seen:
		_caught_seen = _caught
		sound("ball_catch", -11.0, 1.4)
		effects.puff(Vector3(me.at.x, 1.0, me.at.y), Color("#ffe27a"), 0.04, 2.2, 0.4)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"tofina_toss":  # out of the mouth, with a swing of the head
			m.to(0.05, {"nod": 0.32, "bend": 0.22, "squash": -0.10, "jaw": 0.3, "cock": -0.12}, PenguinMove.OUT)
			m.to(0.10, {"nod": -0.36, "bend": 0.06, "squash": 0.08, "jaw": 1.0, "lift": 0.9, "fwd": -0.3, "joy": 1.0, "cock": 0.10}, PenguinMove.OUT)
			for i in 2:
				m.to(0.07, {"flame": 0.7 if i == 0 else -0.7, "nod": -0.1})
			m.rest(0.22, PenguinMove.BACK)
		"tofina_shake":
			m.to(0.12, {"bend": 0.28, "nod": 0.20, "squash": -0.12, "lift": 0.5, "shut": 1.0, "feet_x": 0.05}, PenguinMove.OUT)
			for i in 14:
				var way := 1.0 if i % 2 == 0 else -1.0
				m.to(0.055, {"twist": 0.62 * way, "cock": -0.42 * way, "sx": 0.05 * way, "flame": 0.9 * way, "lift": 0.75, "tilt": 0.10 * way})
			for i in 12:
				var way := 1.0 if i % 2 == 0 else -1.0
				m.to(0.060, {"twist": 0.42 * way, "cock": -0.55 * way, "sx": -0.04 * way, "flame": -0.8 * way, "bend": 0.12, "tilt": -0.08 * way})
			m.to(0.12, {"twist": 0.0, "cock": 0.0, "sx": 0.0, "tilt": 0.0, "bend": 0.0, "nod": -0.15, "flame": 0.0, "shut": 0.0, "joy": 1.0, "jaw": 0.7}, PenguinMove.BACK)
			m.wait(0.15)
			m.rest(0.25)
		_:
			return null
	return m
