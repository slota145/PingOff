extends BattleKit
## The robot: a boxing glove on a spring that shoots out, bumps somebody far away and comes home; a big shield of blue light with four gears
## round it: snowballs turn back, and at the end the gears fly off.

const THROW := {"snow": 8.0, "speed": 4.2, "load": 1.6, "pause": 0.62, "range": 5.5, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "robot_glove", "own": true, "pierce": true, "fly": 17.0, "size": 0.38, "damage": 1.75, "push": 12.0}}]}
const STAR := {"need": 10.0, "aim": "around", "reach": 3.2, "long": 3.0, "blocks": [{"do": "own"}, {"do": "shield", "radius": 0.5, "seconds": 3.1},
	{"do": "orbit", "count": 4, "seconds": 3.0, "wide": 2.2, "speed": 4.4, "shot": {"look": "robot_gear", "size": 0.5, "damage": 1.2, "push": 6.0}}]}
const LOOKS := {"robot_glove": ["robot_glove", 0.25, "fly", ["#ffffff"]], "robot_gear": ["robot_gear", 0.42, "wheel", ["#ffffff", "#ffe9b0"]]}
const SPLATS := {"robot_gear": [Color("#dfe8f4"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["robot_glove", "robot_gears", "shield_dong"]
const THROW_SOUND: Array = ["robot_glove", -9.0, 1.0]
const STAR_SOUND: Array = ["robot_gears", -4.0, 1.0]
const THROW_MOVE := "punch"
const STAR_MOVE := "power"
const LONG := 3.0
## The gears when they leave.
const GEAR := {"look": "robot_gear", "size": 0.5, "damage": 1.2, "push": 6.0}

var _left := 0.0
var _springs: Array[Node3D] = []
var _shield: Node3D
var _light: MeshInstance3D
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_left = LONG


func fallen() -> void:
	_left = 0.0


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	me.sweep = 0.1  # all around: snowballs of the others go home
	me.sweep_way = me.facing
	me.sweep_radius = 1.7
	me.sweep_angle = 4.0
	if _left <= 0.0:
		me.sweep = 0.0
		for i in 4:
			var out := Vector2.from_angle(i * TAU / 4.0 + 0.4)
			var gear := battle._shoot(me, GEAR, me.at + out * 1.5, out * 11.0, 0.42)
			gear.from_star = true


## Out as far as the spring is long, or until it meets something; then home.
func fly(shot: BattleShot, delta: float) -> void:
	if not me.playing():
		battle._end(shot)
		return
	if not shot.back:
		shot.at += shot.velocity * delta
		if battle.arena.touched(shot.at, 0.22) != -1:
			battle.bounced.emit(shot.at)
			shot.back = true
			return
		battle._touch(shot)
		shot.back = shot.back or shot.age >= shot.life
		return
	var home := me.at - shot.at
	if home.length_squared() < 0.6:
		battle._end(shot)
		return
	shot.at += home.normalized() * 14.0 * delta
	shot.velocity = -home.normalized() * 0.6  # it still looks away from him


func touched(shot: BattleShot, _who: BattleFighter) -> void:
	if shot.look == "robot_glove":
		shot.back = true


# --- the pictures ---

func ready() -> void:
	for i in 2:
		_springs.append(prop("robot_spring"))
	_shield = prop("robot_shield")
	_light = piece(BattleMeshes.disc(0.0, 0.9, 32), BattleMeshes.film(Color(0.25, 0.62, 1.0, 0.45)))


func show(delta: float) -> void:
	_time += delta
	var used := 0
	for shot in battle.shots:
		if used < 2 and shot.alive and shot.look == "robot_glove" and shot.owner == me and shot.spec.has("own"):
			var spring := _springs[used]
			used += 1
			var hand := me.at + (shot.at - me.at).limit_length(0.35)
			var way := shot.at - hand
			var far := maxf(0.05, way.length() - 0.42)
			spring.position = Vector3(hand.x, 0.66, hand.y)
			spring.rotation = Vector3(0, atan2(way.x, way.y), 0)
			spring.scale = Vector3(1.15, 1.15, far)
			spring.show()
	for i in range(used, 2):
		_springs[i].hide()
	var on := _left > 0.0 and not battle.over
	_shield.visible = on
	_light.visible = on
	if on:
		var size := KitBits.pop(LONG - _left, _left)
		_shield.position = Vector3(me.at.x, 2.0 + 0.06 * sin(_time * 5.0), me.at.y - 0.55)
		_shield.rotation = Vector3(-0.45, 0.16 * sin(_time * 2.6), 0)
		_shield.scale = Vector3.ONE * size * 1.3
		_light.position = Vector3(me.at.x, 0.06, me.at.y)
		_light.scale = Vector3(2.1, 1, 2.1) * size * (1.0 + 0.05 * sin(_time * 8.0))


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"punch":
			m.to(0.05, {"fwd_r": 1.8, "lift_r": 0.75, "twist": 0.6, "bend": 0.2, "jaw": 0.7}, PenguinMove.OUT)
			m.wait(0.30)
			m.to(0.12, {"fwd_r": 0.8, "lift_r": 0.9, "twist": -0.15, "bend": -0.12, "squash": -0.05}, PenguinMove.OUT)
			m.rest(0.2, PenguinMove.BACK)
		"power":  # wings up, and it turns like a machine, bit by bit
			m.to(0.12, {"squash": -0.14, "lift": 0.2}, PenguinMove.OUT)
			m.to(0.14, {"squash": 0.06, "lift": 1.6, "joy": 1.0, "jaw": 0.7}, PenguinMove.BACK)
			for i in 5:
				m.to(0.10, {"twist": 0.35, "lift_l": 1.8, "lift_r": 1.1}, PenguinMove.OUT)
				m.wait(0.14)
				m.to(0.10, {"twist": -0.35, "lift_l": 1.1, "lift_r": 1.8}, PenguinMove.OUT)
				m.wait(0.14)
			m.rest(0.25)
		_:
			return null
	return m
