extends BattleKit
## The little blue one plays: a shining yo-yo flies out on its string and comes back into his wing, hitting both times. His star: dozens of
## blue rubber balls burst out of the snow and hop everywhere, and he bobs on the biggest one.

const THROW := {"snow": 8.0, "speed": 4.4, "load": 1.2, "pause": 0.34, "range": 6.0, "aim": "line", "throw": [{"do": "own", "what": "yoyo", "fly": 14.0}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 4.2, "long": 1.25, "blocks": [{"do": "own", "what": "balls"},
	{"do": "shots", "at": 0.22, "times": 4, "every": 0.22, "count": 7, "ring": true, "shot": {"look": "blue_ball", "fly": 8.0, "size": 0.27, "damage": 0.85, "bounce": 8, "hop": 1.5, "far": 17.0}}]}
const LOOKS := {"blue_yoyo": ["yoyo", 0.30, "axle", ["#ffffff"]], "blue_ball": ["blueball", 0.25, "roll", ["#ffffff", "#c9e6ff", "#ffffff"]]}
const SPLATS := {"blue_ball": [Color("#6db6ff"), "", 0.0, 1.0], "blue_yoyo": [Color("#6db6ff"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["yoyo", "ball_party", "boing"]
const THROW_SOUND: Array = ["yoyo", -9.0, 1.1]
const STAR_SOUND: Array = ["ball_party", -2.0, 1.0]
const THROW_MOVE := "fling"
const STAR_MOVE := "bob"
const YOYO := {"look": "blue_yoyo", "own": true, "pierce": true, "fly": 14.0, "size": 0.32, "damage": 1.45, "push": 2.5}
const STRINGS := 3

var _strings: Array[MeshInstance3D] = []
var _big: Node3D
var _ride := 0.0
var _time := 0.0


# --- the rules ---

func act(block: Dictionary, _turn: int) -> void:
	if block.what == "balls":
		me.facing = Vector2.DOWN
		_ride = 1.5
		return
	var shot := battle._shoot(me, YOYO, me.at + me.show_way * 0.5, me.show_way * float(YOYO.fly), 2.0)
	shot.to = me.at + me.show_way * me.reach


func fallen() -> void:
	_ride = 0.0


func step(delta: float) -> void:
	_ride = maxf(0.0, _ride - delta)


func fly(shot: BattleShot, delta: float) -> void:
	var fast: float = YOYO.fly
	if shot.back:
		var home := me.at - shot.at
		if not me.playing() or shot.age > shot.life or home.length_squared() < 0.4:
			battle._end(shot)
			return
		shot.velocity = home.normalized() * fast
	else:
		var way := (shot.to - shot.from).normalized()
		var far := shot.to.distance_to(shot.from)
		var gone := shot.at.distance_to(shot.from)
		shot.velocity = way * fast * lerpf(1.0, 0.45, clampf(gone / far, 0.0, 1.0))  # slower at the end of the string
		if gone >= far * 0.97 or battle.arena.touched(shot.at, 0.2) != -1:
			shot.back = true
			shot.marks = 0
	shot.at += shot.velocity * delta
	shot.height = 0.5
	battle._touch(shot)


# --- the pictures ---

func ready() -> void:
	for i in STRINGS:
		var string := piece(BattleMeshes._round(0.022, 1.0), BattleMeshes.film(Color("#fffbe8")))
		_strings.append(string)
	_big = prop("blueball")


func show(delta: float) -> void:
	_time += delta
	var number := 0
	for shot in battle.shots:
		if shot.alive and shot.owner == me and shot.look == "blue_yoyo" and number < STRINGS and on():
			var side := me.facing.orthogonal()
			var from := Vector3(me.at.x + me.facing.x * 0.42 + side.x * 0.15, 0.82, me.at.y + me.facing.y * 0.42 + side.y * 0.15)
			var to := Vector3(shot.at.x, shot.height, shot.at.y)
			var along := to - from
			if along.length() < 0.05:
				continue
			var string := _strings[number]
			number += 1
			string.show()
			var up := along.normalized()
			var right := up.cross(Vector3.BACK).normalized() if absf(up.z) < 0.95 else Vector3.RIGHT
			string.transform = Transform3D(Basis(right, along, right.cross(up)), (from + to) * 0.5)
	for i in range(number, STRINGS):
		_strings[i].hide()
	_big.visible = _ride > 0.0 and on()
	if _big.visible:
		var size := minf(1.0, minf((1.5 - _ride) * 6.0, _ride * 6.0) + 0.05)
		var press := 0.10 * sin(_time * 22.0)
		_big.position = Vector3(me.at.x, 0.62 * size, me.at.y + 0.02)
		_big.scale = Vector3(1.0 + press * 0.5, 1.0 - press, 1.0 + press * 0.5) * 2.6 * size
		_big.rotation = Vector3(0.25, _time * 1.5, 0.3)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own" and what.what == "balls":
		effects.puff(Vector3(me.at.x, 0.3, me.at.y), Color("#6db6ff"), 0.10, 6.5, 0.7, true, 60.0)
	elif what.do == "shots":
		effects.puff(Vector3(me.at.x, 0.8, me.at.y), Color("#fff3a0"), 0.06, 5.0, 0.4, false, 80.0)
		sound("boing", -13.0, randf_range(1.0, 1.6), 90)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"fling":  # the wing flicks down and waits for it
			m.to(0.05, {"fwd_r": 2.0, "lift_r": 1.2, "bend": -0.08}, PenguinMove.OUT)
			m.to(0.08, {"fwd_r": 1.5, "lift_r": 0.4, "bend": 0.22, "twist": 0.4, "jaw": 0.6, "joy": 1.0}, PenguinMove.OUT)
			m.wait(0.30)
			m.to(0.08, {"fwd_r": 1.7, "lift_r": 0.7, "bend": 0.0, "squash": 0.05}, PenguinMove.OUT)
			m.rest(0.2, PenguinMove.BACK)
		"bob":  # on top of the biggest ball
			m.to(0.12, {"y": 1.25, "lift": 1.8, "jaw": 1.0, "joy": 1.0, "squash": 0.10}, PenguinMove.OUT)
			m.to(0.10, {"y": 1.05, "squash": -0.12}, PenguinMove.IN)
			for i in 3:
				m.to(0.16, {"y": 1.75, "squash": 0.10, "lift": 1.9, "tilt": 0.2 if i % 2 else -0.2}, PenguinMove.OUT)
				m.to(0.15, {"y": 1.00, "squash": -0.14, "lift": 1.1}, PenguinMove.IN)
			m.to(0.20, {"y": 0.0, "squash": 0.0, "tilt": 0.0}, PenguinMove.IN)
			m.rest(0.22, PenguinMove.BACK)
		_:
			return null
	return m
