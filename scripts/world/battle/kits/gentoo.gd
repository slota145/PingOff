extends BattleKit
## Gentoo, the fastest of all: three snowballs one after another while he runs on, even faster. His star is an avalanche: a front of snow
## with balls and a cloud rolls from behind him over the whole arena and takes everybody along.

const THROW := {"snow": 8.0, "speed": 4.5, "load": 1.3, "pause": 0.34, "range": 8.0, "aim": "line",
	"throw": [{"do": "shots", "times": 3, "every": 0.11, "wobble": 0.035, "shot": {"look": "gentoo_ball", "fly": 14.0, "size": 0.24, "damage": 0.8}}, {"do": "own", "what": "run"}]}
const STAR := {"need": 9.0, "aim": "line", "reach": 7.0, "long": 0.9, "blocks": [{"do": "own", "what": "front", "at": 0.2}]}
const LOOKS := {"gentoo_ball": ["gentoo_ball", 0.20, "fly", ["#ffffff"]]}
const CLIPS: Array[String] = ["avalanche", "rumble", "triple_swish"]
const THROW_SOUND: Array = ["triple_swish", -11.0, 1.15]
const STAR_SOUND: Array = ["avalanche", -2.0, 1.0]
const THROW_MOVE := "three"
const STAR_MOVE := "call"
## The front: metres in a second, seconds, half of its width.
const FAST := 8.0
const LONG := 1.75
const HALF := 2.7
const BALLS := 20

var _left := 0.0
var _at := Vector2.ZERO
var _way := Vector2.RIGHT
var _hit := 0
var _front: Node3D
var _balls: MultiMesh
var _balls_node: MultiMeshInstance3D
var _cloud := 0.0
var _time := 0.0


# --- the rules ---

func act(block: Dictionary, _turn: int) -> void:
	if block.what == "run":
		me.fast = maxf(me.fast, 0.55)
		return
	_left = LONG
	_way = me.show_way
	_at = me.at - _way * 2.4
	_hit = 0


func fallen() -> void:
	pass  # an avalanche does not stop because somebody has fallen


func half() -> float:
	return HALF * me.star_more


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	_at += _way * FAST * delta
	var side := _way.orthogonal()
	for who in enemies():
		var to := who.at - _at
		if absf(to.dot(side)) > half() + 0.2 or absf(to.dot(_way)) > 1.0 or who.safe > 0.0:
			continue
		if not _hit & (1 << who.index):
			_hit |= 1 << who.index
			battle._touch_with(who, {"slow": 1.2})
			battle._strike(who, 2.6 * me.star_more, _way, 6.0, me, false)
		elif _left > 0.35:
			who.push = _way * FAST * 0.85  # rides along
	for shot in battle.shots:  # and it swallows snowballs
		if shot.alive and shot.team != me.team and not shot.heavy and not shot.soft and shot.way != BattleShot.ORBIT:
			var to := shot.at - _at
			if absf(to.dot(side)) < half() and absf(to.dot(_way)) < 0.8:
				shot.alive = false
				battle.splat.emit(shot, shot.radius)


# --- the pictures ---

func ready() -> void:
	_front = prop("avalanche")
	_balls = MultiMesh.new()
	_balls.transform_format = MultiMesh.TRANSFORM_3D
	_balls.mesh = BattleMeshes.of("snow")
	_balls.instance_count = BALLS
	_balls_node = MultiMeshInstance3D.new()
	_balls_node.multimesh = _balls
	_balls_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_balls_node.custom_aabb = AABB(Vector3(-26, -1, -20), Vector3(52, 12, 40))
	_balls_node.hide()
	field.add_child(_balls_node)


func show(delta: float) -> void:
	_time += delta
	var rolling := _left > 0.0 and battle != null and not battle.over
	_front.visible = rolling
	_balls_node.visible = rolling
	if not rolling:
		return
	var big := minf(1.0, (LONG - _left) * 5.0) * minf(1.0, _left * 4.0 + 0.05)
	var turn := atan2(_way.x, _way.y)
	_front.position = Vector3(_at.x, -0.05, _at.y)
	_front.rotation = Vector3(0.10 + 0.09 * sin(_time * 17.0), turn, 0.02 * sin(_time * 23.0))
	_front.scale = Vector3(me.star_more, big * (1.0 + 0.10 * sin(_time * 21.0)), 0.6 + 0.4 * big)
	var side := _way.orthogonal()
	for i in BALLS:
		var phase := fmod(_time * (1.5 + 0.13 * (i % 5)) + i * 0.37, 1.0)
		var across := ((i * 0.618) - floorf(i * 0.618) - 0.5) * 2.0 * half() * 0.96
		var at := _at + side * across + _way * lerpf(-0.5, 1.75, phase)
		var size := (1.3 + 0.35 * (i % 4)) * big * (1.0 - 0.35 * phase)
		_balls.set_instance_transform(i, Transform3D(Basis(Vector3(side.x, 0, side.y), -_time * 9.0 - i).scaled(Vector3.ONE * size),
			Vector3(at.x, 0.2 + 1.35 * (1.0 - phase * phase) + 0.45 * sin(phase * PI), at.y)))
	_cloud -= delta
	if _cloud <= 0.0:
		_cloud = 0.07
		var at := _at + side * randf_range(-1.0, 1.0) * half() - _way * 0.7
		effects.puff(Vector3(at.x, 0.9, at.y), Color("#eaf4ff"), 0.13, 2.8, 0.6, false, 80.0, Vector3.UP, 0.4)


func block(what: Dictionary, _at_: Vector2) -> void:
	if what.do != "own":
		return
	if what.what == "run":  # snow under his fast feet
		effects.puff(Vector3(me.at.x, 0.1, me.at.y), Color("#f4faff"), 0.06, 3.0, 0.35, false, 30.0, Vector3(-me.velocity.x, 3.0, -me.velocity.y))
	else:
		sound("rumble", -10.0, 1.1)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"three":  # right, left, right
			for i in 3:
				var a := "r" if i % 2 == 0 else "l"
				var b := "l" if i % 2 == 0 else "r"
				m.to(0.10, {"fwd_" + a: 1.9, "lift_" + a: 0.9, "fwd_" + b: -0.6, "lift_" + b: 0.8, "twist": 0.5 if i % 2 == 0 else -0.5, "bend": 0.24, "jaw": 0.6, "joy": 1.0}, PenguinMove.OUT)
			m.rest(0.22, PenguinMove.BACK)
		"call":  # both wings up: here it comes; then forward
			m.to(0.12, {"squash": -0.14, "lift": 0.2}, PenguinMove.OUT)
			m.to(0.16, {"squash": 0.14, "lift": 1.95, "y": 0.35, "nod": -0.3, "jaw": 1.0, "joy": 1.0}, PenguinMove.OUT)
			m.to(0.14, {"y": 0.0, "squash": -0.08}, PenguinMove.IN)
			m.to(0.10, {"fwd": 1.8, "lift": 0.9, "bend": 0.30, "squash": 0.04}, PenguinMove.BACK)
			m.wait(0.45)
			m.rest(0.25)
		_:
			return null
	return m
