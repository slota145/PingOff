extends BattleKit
## Husky digs like a dog: clods of snow with the print of his paw fly in a fan, and the heap he has dug stops the snowballs of the others for
## a moment. His star: a big husky of snow and fur howls with him, and bones rain and fly after everybody.

const THROW := {"snow": 8.5, "speed": 4.1, "load": 1.7, "pause": 0.45, "range": 4.8, "aim": "cone",
	"throw": [{"do": "shots", "count": 5, "spread": 0.95, "once": true, "shot": {"look": "husky_clod", "fly": 10.5, "size": 0.26, "damage": 1.45, "push": 3.5}}, {"do": "own", "what": "heap"}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 5.0, "long": 1.7, "blocks": [{"do": "own", "what": "howl"},
	{"do": "rain", "at": 0.45, "here": true, "times": 12, "every": 0.09, "area": 4.2, "shot": {"look": "husky_bone", "fly": 9.5, "size": 0.36, "damage": 1.0, "splash": 1.0, "fall": true}},
	{"do": "shots", "at": 0.60, "times": 5, "every": 0.18, "wobble": 3.1, "shot": {"look": "husky_bone", "fly": 8.5, "size": 0.34, "damage": 1.0, "turn": 4.5, "far": 11.0}}]}
const LOOKS := {"husky_clod": ["pawclod", 0.22, "tumble", ["#ffffff"]], "husky_bone": ["dogbone", 0.30, "spin", ["#ffffff"]]}
const SPLATS := {"husky_bone": [Color("#fff1d0"), "bone_clack", -14.0, 1.1]}
const CLIPS: Array[String] = ["paw_dig", "husky_howl", "bone_clack", "poof"]
const THROW_SOUND: Array = ["paw_dig", -9.0, 1.05]
const STAR_SOUND: Array = ["husky_howl", -2.0, 1.0]
const THROW_MOVE := "dig"
const STAR_MOVE := "howl"
## The heap stands so many seconds and stops snow so far around its middle.
const LONG := 1.1
const WIDE := 0.95

var _left := 0.0
var _at := Vector2.ZERO
var _way := Vector2.RIGHT
var _howl := 0.0
var _heap: Node3D
var _dog: Node3D
var _head: Node3D
var _tail: Node3D
var _time := 0.0


# --- the rules ---

func act(block: Dictionary, _turn: int) -> void:
	if block.what == "heap":
		_left = LONG
		_way = me.show_way
		_at = battle.arena.keep(me.at + _way * 0.85, 0.2)
		return
	me.facing = Vector2.DOWN
	_howl = 2.0
	for who in enemies():  # they listen
		if who.at.distance_to(me.at) < 4.6 * me.star_more:
			battle._touch_with(who, {"slow": 1.3})


func fallen() -> void:
	_howl = 0.0


func step(delta: float) -> void:
	_howl = maxf(0.0, _howl - delta)
	if _left <= 0.0:
		return
	_left -= delta
	for shot in battle.shots:
		if shot.alive and shot.team != me.team and not shot.heavy and not shot.soft and shot.way != BattleShot.ORBIT and shot.height < 1.4 and shot.at.distance_to(_at) < WIDE:
			shot.alive = false
			battle.splat.emit(shot, shot.radius)


# --- the pictures ---

func ready() -> void:
	_heap = prop("huskyheap")
	_dog = prop("howldog")
	_head = _dog.find_child("Head") as Node3D
	_tail = _dog.find_child("Tail") as Node3D


func show(delta: float) -> void:
	_time += delta
	_heap.visible = _left > 0.0 and battle != null and not battle.over
	if _heap.visible:
		var up := minf(1.0, (LONG - _left) * 9.0) * minf(1.0, _left * 6.0 + 0.05)
		_heap.position = Vector3(_at.x, 0, _at.y)
		_heap.rotation.y = atan2(_way.x, _way.y)
		_heap.scale = Vector3(0.75 + 0.25 * up, up, 0.75 + 0.25 * up)
	_dog.visible = _howl > 0.0 and on()
	if _dog.visible:
		var age := 2.0 - _howl
		var up := smoothstep(0.0, 0.22, age) * smoothstep(0.0, 0.2, _howl)
		_dog.position = Vector3(me.at.x - 0.15, 0, me.at.y - 1.05)
		_dog.scale = Vector3(1.0, 0.1 + 0.9 * up, 1.0) * (1.12 + 0.03 * sin(_time * 26.0) * float(age > 0.3))
		_dog.rotation.y = 0.12
		var sing := smoothstep(0.15, 0.40, age) * smoothstep(0.0, 0.4, _howl)
		_head.rotation = Vector3(-0.62 * sing + 0.05 * sin(_time * 30.0) * sing, 0.10 * sin(_time * 7.0), 0.08 * sin(_time * 5.0))
		_tail.rotation = Vector3(0, 0, 0.4 * sin(_time * 16.0))


func block(what: Dictionary, _at_: Vector2) -> void:
	if what.do != "own":
		return
	if what.what == "heap":
		effects.puff(Vector3(_at.x, 0.3, _at.y), Color("#f4faff"), 0.12, 5.0, 0.55, true, 50.0, Vector3(_way.x, 1.1, _way.y))
		return
	effects.puff(Vector3(me.at.x, 0.4, me.at.y - 1.0), Color("#f6fbff"), 0.18, 5.0, 0.7, true, 85.0)
	effects.ring(me.at, 5.0, Color("#bcd6ff"), 0.9)
	sound("poof", -8.0, 0.8)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"dig":  # both wings scoop, fast, one after the other
			m.to(0.05, {"bend": 0.55, "nod": 0.2, "fwd_r": 1.9, "lift_r": 0.9, "squash": -0.12, "joy": 1.0}, PenguinMove.OUT)
			for i in 3:
				m.to(0.07, {"fwd_r": 0.7 if i % 2 == 0 else 1.9, "fwd_l": 1.9 if i % 2 == 0 else 0.7, "lift_l": 0.9, "twist": 0.25 if i % 2 == 0 else -0.25, "jaw": 0.7}, PenguinMove.OUT)
			m.rest(0.24, PenguinMove.BACK)
		"howl":  # awoooo
			m.to(0.16, {"squash": -0.10, "nod": 0.25, "lift": 0.3}, PenguinMove.OUT)
			m.to(0.22, {"squash": 0.12, "nod": -0.65, "bend": -0.20, "lift": 0.9, "fwd": -0.5, "jaw": 1.0, "shut": 1.0}, PenguinMove.OUT)
			for i in 4:
				m.to(0.13, {"cock": 0.10, "squash": 0.15})
				m.to(0.13, {"cock": -0.10, "squash": 0.10})
			m.to(0.12, {"shut": 0.0, "joy": 1.0, "nod": 0.0, "cock": 0.0})
			m.rest(0.25)
		_:
			return null
	return m
