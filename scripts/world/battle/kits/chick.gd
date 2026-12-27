extends BattleKit
## The chick still has its egg: pieces of the shell fly, and for a moment it sits in the shell again and nothing gets in. Its star: three little
## brothers in hats and scarves march and waddle at the enemies all by themselves and bump them with their bellies.

const THROW := {"snow": 8.0, "speed": 4.4, "load": 1.5, "pause": 0.42, "range": 6.8, "aim": "fan",
	"throw": [{"do": "shots", "count": 3, "spread": 0.45, "shot": {"look": "chick_shard", "fly": 11.5, "size": 0.25, "damage": 0.75}}, {"do": "own", "what": "shell"}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 7.0, "long": 0.7, "blocks": [{"do": "own", "what": "march", "at": 0.15}]}
const LOOKS := {"chick_shard": ["shellshard", 0.25, "tumble", ["#ffffff"]]}
const SPLATS := {"chick_shard": [Color("#f3e3c3"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["egg_crack", "chick_march", "boing"]
const THROW_SOUND: Array = ["egg_crack", -10.0, 1.5]
const STAR_SOUND: Array = ["chick_march", -2.0, 1.0]
const THROW_MOVE := "peep"
const STAR_MOVE := "march"
## Seconds in the shell; seconds the brothers stay, how fast they are.
const SHELL := 0.55
const LONG := 4.0
const FAST := 4.7

var _shell := 0.0
var _left := 0.0
var _at := PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])
var _way := PackedVector2Array([Vector2.RIGHT, Vector2.RIGHT, Vector2.RIGHT])
var _rest := PackedFloat32Array([0.0, 0.0, 0.0])
var _bumps := 0
var _bottom: Node3D
var _top: Node3D
var _egg: Node3D
var _brothers: Array[Penguin] = []
var _size := 1.0
var _heard := 0
var _time := 0.0


# --- the rules ---

func act(block: Dictionary, _turn: int) -> void:
	if block.what == "shell":
		_shell = SHELL
		return
	_left = LONG
	for i in 3:
		_at[i] = battle.arena.keep(me.at + me.show_way * (0.9 - 0.5 * absf(i - 1.0)) + me.show_way.orthogonal() * (i - 1) * 0.95, 0.3)
		_way[i] = me.show_way
		_rest[i] = 0.12 * i


func fallen() -> void:
	_shell = 0.0


func step(delta: float) -> void:
	if _shell > 0.0:
		_shell -= delta
		for shot in battle.shots:
			if shot.alive and shot.team != me.team and not shot.heavy and not shot.soft and shot.way != BattleShot.ORBIT and shot.height < 1.4 and shot.at.distance_to(me.at) < 0.95:
				shot.alive = false
				battle.splat.emit(shot, shot.radius)
	if _left <= 0.0:
		return
	_left -= delta
	for i in 3:
		_rest[i] = maxf(0.0, _rest[i] - delta)
		_waddle(i, delta)


## One of the brothers: to the nearest enemy, round the walls, and bump.
func _waddle(i: int, delta: float) -> void:
	var goal: BattleFighter = null
	var least := INF
	for who in enemies():
		var far := who.at.distance_to(_at[i])
		for k in i:  # not all to the same one, if there are more
			if _way[k].dot(who.at - _at[k]) > 0.0 and who.at.distance_to(_at[k]) < far:
				far += 1.5
		if far < least and (who.visible or far < 3.0) and who.safe <= 0.3:
			least = far
			goal = who
	if goal == null:
		return
	var to := goal.at - _at[i]
	if _rest[i] > 0.0:  # bounces back a little
		_at[i] = battle.arena.keep(_at[i] - _way[i] * 1.6 * delta * _rest[i], 0.3)
		return
	if to.length() < 0.85:
		_way[i] = to.normalized()
		_rest[i] = 0.75
		_bumps += 1
		battle._touch_with(goal, {"slow": 0.3})
		battle._strike(goal, 1.0 * me.star_more, to, 5.0, me, false)
		return
	var next := goal.at
	if not battle.arena.clear(_at[i], goal.at):
		var path := battle.arena.way(_at[i], goal.at)
		if path.size() > 1:
			next = path[1] if path[1].distance_to(_at[i]) > 0.3 or path.size() < 3 else path[2]
	if next.distance_squared_to(_at[i]) > 0.001:
		_way[i] = Vector2.from_angle(rotate_toward(_way[i].angle(), (next - _at[i]).angle(), 9.0 * delta))
	_at[i] = battle.arena.keep(_at[i] + _way[i] * FAST * delta, 0.3)


# --- the pictures ---

func ready() -> void:
	_egg = prop("eggshell")
	_bottom = _egg.find_child("Bottom") as Node3D
	_top = _egg.find_child("Top") as Node3D
	var size := BattleActor.TALL / (float(Penguin.SHAPES.chick.head_z) + float(Penguin.SHAPES.chick.head))
	_size = size * 0.64
	for i in 3:
		var one := Penguin.new()
		one.species = "chick"
		one.playful = false
		one.pitch = 1.6 + 0.15 * i
		one.scale = Vector3.ONE * _size
		field.add_child(one)
		BattleModel.dress(one, "blue" if me.team == 0 else "orange", i != 1)
		one.unseen = true
		one.hide()
		_brothers.append(one)


func show(delta: float) -> void:
	_time += delta
	_egg.visible = on() and _shell > 0.0
	if _egg.visible:
		var age := SHELL - _shell
		var up := smoothstep(0.0, 0.08, age)
		var off := smoothstep(0.16, 0.0, _shell)  # hops off at the end
		_egg.position = Vector3(me.at.x, actor.penguin.position.y, me.at.y)
		_egg.rotation.y = atan2(me.facing.x, me.facing.y)
		_egg.scale = Vector3.ONE * 1.12 * (0.3 + 0.7 * up)
		_bottom.position.y = 0.56 - 0.35 * off
		_bottom.rotation.z = 0.10 * sin(_time * 34.0)
		_top.position.y = 1.08 + 0.25 * (1.0 - up) + 1.1 * off
		_top.rotation = Vector3(-0.38, 0, 0.12 * sin(_time * 31.0) + 1.2 * off)
	var marching := _left > 0.0 and battle != null and not battle.over
	for i in 3:
		var one := _brothers[i]
		if one.visible != marching:
			one.visible = marching
			one.unseen = not marching
			if marching:
				one.position = Vector3(_at[i].x, 0, _at[i].y)
				one.rotation.y = atan2(_way[i].x, _way[i].y)
			effects.puff(Vector3(_at[i].x, 0.4, _at[i].y), Color("#f6fbff"), 0.10, 3.6, 0.55, false, 85.0)
		if not marching:
			continue
		var to := Vector3(_at[i].x, 0, _at[i].y)
		var went := Vector2(to.x - one.position.x, to.z - one.position.z).length()
		one.walked += went / _size
		one.waddle = move_toward(one.waddle, 1.0 if _rest[i] <= 0.0 else 0.0, delta * 9.0)
		var hop := sin(PI * clampf((_rest[i] - 0.45) / 0.30, 0.0, 1.0)) * 0.55 if _rest[i] > 0.45 else 0.06 * absf(sin(_time * 14.0 + i))
		one.position = to + Vector3(0, hop, 0)
		one.rotation.y = lerp_angle(one.rotation.y, atan2(_way[i].x, _way[i].y), 1.0 - exp(-14.0 * delta))
		one.scale = Vector3.ONE * _size * minf(1.0, minf((LONG - _left) * 6.0, _left * 5.0) + 0.1)
		one.eyes = "happy" if _rest[i] > 0.2 else "open"
	if _bumps != _heard:
		_heard = _bumps
		sound("boing", -10.0, 1.7, 80)


func block(what: Dictionary, _at_: Vector2) -> void:
	if what.do == "own" and what.what == "shell":
		effects.puff(Vector3(me.at.x, 0.7, me.at.y), Color("#f3e3c3"), 0.05, 3.4, 0.45, false, 80.0)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"peep":
			m.to(0.05, {"squash": 0.12, "lift": 1.5, "nod": -0.2, "jaw": 1.0, "joy": 1.0}, PenguinMove.OUT)
			m.to(0.09, {"squash": -0.22, "lift": 0.2, "nod": 0.2, "jaw": 0.2}, PenguinMove.OUT)
			m.wait(0.22)
			m.to(0.10, {"squash": 0.10, "lift": 1.2, "nod": -0.1}, PenguinMove.OUT)
			m.rest(0.2, PenguinMove.BACK)
		"march":  # a salute, and left, right, left, right
			m.to(0.12, {"fwd_r": 2.0, "lift_r": 1.2, "squash": 0.08, "nod": -0.15, "joy": 1.0, "jaw": 0.8}, PenguinMove.OUT)
			m.wait(0.25)
			for i in 4:
				m.to(0.12, {"ly": 0.16 if i % 2 == 0 else 0.0, "ry": 0.0 if i % 2 == 0 else 0.16, "lift_l": 1.0 if i % 2 == 0 else 0.3, "lift_r": 0.3 if i % 2 == 0 else 1.0, "fwd_r": 0.0, "tilt": 0.10 if i % 2 == 0 else -0.10})
			m.rest(0.25)
		_:
			return null
	return m
