extends BattleKit
## Chubby, the heavy one: he flops onto his belly and a wave of snow runs away from him. His star: he jumps and lands three times, every splash
## is bigger, and everybody hops.

const THROW := {"snow": 9.0, "speed": 4.1, "load": 1.5, "pause": 0.44, "range": 4.8, "aim": "cone",
	"throw": [{"do": "own", "what": "surf", "at": 0.17, "fly": 9.0}, {"do": "dash", "fly": 6.5, "seconds": 0.20, "damage": 1.0, "push": 5.0}]}
const STAR := {"need": 8.0, "aim": "around", "reach": 3.4, "long": 1.75, "blocks": [{"do": "own", "what": "bounce", "at": 0.44, "times": 3, "every": 0.50}]}
const LOOKS := {"chubby_surf": ["snowsurf", 0.80, "front", ["#ffffff"]]}
const CLIPS: Array[String] = ["belly_flop", "belly_boing", "snow_boom"]
const THROW_SOUND: Array = ["belly_flop", -8.0, 1.0]
const STAR_SOUND: Array = ["jump", -4.0, 0.6]
const THROW_MOVE := "flop"
const STAR_MOVE := "bounce"
const SURF := {"look": "chubby_surf", "own": true, "pierce": true, "fly": 8.5, "size": 0.45, "damage": 2.3, "push": 7.0}
## How far the three splashes reach.
const REACH: Array[float] = [3.2, 3.7, 4.3]

var _crowns: Array[Node3D] = []
var _crown_age: Array[float] = []
var _crown_size: Array[float] = []
var _next := 0


# --- the rules ---

func act(block: Dictionary, turn: int) -> void:
	if block.what == "surf":
		battle._shoot(me, SURF, me.at + me.show_way * 0.5, me.show_way * float(SURF.fly), me.reach / float(SURF.fly))
		return
	me.facing = Vector2.DOWN  # everybody sees his happy face
	for who in enemies():
		if who.at.distance_to(me.at) < REACH[turn] * me.star_more:
			battle._touch_with(who, {"slow": 0.9})
			battle._strike(who, 1.7 * me.star_more, who.at - me.at, 6.0, me, false)


func fly(shot: BattleShot, delta: float) -> void:
	shot.at += shot.velocity * delta
	var t := shot.age / shot.life
	if t >= 1.0 or battle.arena.touched(shot.at, 0.3) != -1:
		battle._burst(shot)
		return
	shot.height = 0.02
	shot.radius = lerpf(0.45, 1.15, minf(1.0, t * 1.3)) * minf(1.0, (1.0 - t) * 5.0 + 0.4)
	battle._touch(shot)


# --- the pictures ---

func ready() -> void:
	for i in 3:
		_crowns.append(prop("snowcrown"))
		_crown_age.append(9.0)
		_crown_size.append(1.0)


func show(delta: float) -> void:
	for i in _crowns.size():
		_crown_age[i] += delta
		var t := _crown_age[i] / 0.55
		_crowns[i].visible = t < 1.0 and battle != null and not battle.over
		if t < 1.0:  # shoots up, falls back
			var wide := _crown_size[i] * (0.45 + 0.75 * (1.0 - (1.0 - t) * (1.0 - t)))
			_crowns[i].scale = Vector3(wide, _crown_size[i] * maxf(0.03, sin(minf(1.0, t * 1.02) * PI) * 1.35), wide)


func _crown(size: float) -> void:
	_crowns[_next].position = Vector3(me.at.x, 0.03, me.at.y)
	_crowns[_next].rotation.y = randf() * TAU
	_crown_age[_next] = 0.0
	_crown_size[_next] = size
	_next = (_next + 1) % _crowns.size()


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do != "own":
		return
	if what.what == "surf":
		_crown(0.85)
		effects.puff(Vector3(me.at.x, 0.2, me.at.y), Color("#f6fbff"), 0.10, 4.0, 0.5, false, 70.0)
		return
	var turn := me.show_done[0] - 1
	var far := REACH[clampi(turn, 0, 2)] * me.star_more
	_crown(1.15 + 0.22 * turn)
	effects.ring(me.at, far, Color("#9fdcff"), 0.45)
	effects.puff(Vector3(me.at.x, 0.3, me.at.y), Color("#ffffff"), 0.15, 6.5 + turn, 0.8, true, 60.0)
	sound("belly_boing", -4.0, 1.15 - 0.12 * turn)
	sound("snow_boom", -9.0, 0.9 - 0.1 * turn)
	for who in enemies() + friends():
		if who != me and who.at.distance_to(me.at) < far + 1.5:
			actor_of(who).hop(0.75 + 0.15 * turn, 0.42)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"flop":  # up, and down on the belly
			m.to(0.07, {"y": 0.38, "lift": 1.6, "nod": -0.3, "jaw": 0.8, "joy": 1.0}, PenguinMove.OUT)
			m.to(0.09, {"y": 0.0, "lift": 1.0}, PenguinMove.IN)
			m.to(0.05, {"squash": -0.26}, PenguinMove.OUT)
			m.to(0.12, {"squash": 0.08}, PenguinMove.BACK)
			m.rest(0.22, PenguinMove.BACK)
		"bounce":  # high, and sits down with a splash, feet up
			m.to(0.12, {"squash": -0.22, "lift": 0.3}, PenguinMove.OUT)
			for i in 3:
				var up := (0.22 if i == 0 else 0.25)
				m.to(up - 0.02, {"y": 1.25 + 0.2 * i, "squash": 0.12, "lift": 1.9, "pitch": -0.25, "jaw": 1.0, "joy": 1.0, "feet_y": 0.10, "feet_z": 0.12}, PenguinMove.OUT)
				m.to(0.12 if i == 0 else 0.15, {"y": 0.02, "pitch": -0.55, "feet_y": 0.22, "feet_z": 0.26, "feet_p": -0.7}, PenguinMove.IN)
				m.to(0.06, {"squash": -0.28, "lift": 1.0}, PenguinMove.OUT)
				m.to(0.06, {"squash": -0.05}, PenguinMove.OUT)
			m.wait(0.12)
			m.rest(0.28, PenguinMove.BACK)
		_:
			return null
	return m
