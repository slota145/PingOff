class_name BattleHeistView
extends Node3D
## What one sees of the two safes (battle_heist.gd): they shake, the wheel turns, the door hangs wider and wider, coins jump out, and at last everything
## bursts open in a fountain of coins.

const GOLD := Color("#ffd23c")
const COINS := 110
const FALL := -13.0

class Coin:
	var at: Vector3
	var speed: Vector3
	var turn: Vector3
	var age := 9.0
	var long := 1.0

var heist: BattleHeist
var effects: BattleEffects
## The door of the broken safe has flown off: which one, or null.
var burst: BattleHeist.Safe
var _safes: Array[Node3D] = []
var _doors: Array[Node3D] = []
var _wheels: Array[Node3D] = []
var _spin: Array[float] = [0.0, 0.0]
var _open: Array[float] = [0.0, 0.0]
var _fly := Vector3.ZERO
var _coins: Array[Coin] = []
var _many := MultiMesh.new()
var _next := 0
var _pour := 0.0
var _time := 0.0


func setup(rules: BattleHeist, effects_: BattleEffects) -> void:
	heist = rules
	effects = effects_
	effects.learn(["safe_clang", "safe_burst", "safe_alarm", "coin"])
	for safe in heist.safes:
		var model := BattleModel.make("safe_blue" if safe.team == 0 else "safe_red")
		model.position = Vector3(safe.at.x, 0, safe.at.y)
		model.rotation.y = 0.55 if safe.team == 0 else -0.55  # half to the middle, half to the camera
		add_child(model)
		var door := model.find_child("Door") as Node3D
		var wheel := model.find_child("Wheel") as Node3D
		wheel.reparent(door)
		_safes.append(model)
		_doors.append(door)
		_wheels.append(wheel)
	_many.transform_format = MultiMesh.TRANSFORM_3D
	_many.mesh = BattleMeshes._merge(BattleModel.make("fishcoin"))
	_many.instance_count = COINS
	_many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = _many
	node.custom_aabb = AABB(Vector3(-16, -1, -12), Vector3(32, 12, 24))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	for i in COINS:
		_coins.append(Coin.new())
	heist.safe_hit.connect(_on_hit)
	heist.safe_broken.connect(_on_broken)


func _process(delta: float) -> void:
	_time += delta
	for i in _safes.size():
		var safe := heist.safes[i]
		var t := safe.shaken + (0.0 if heist.battle and not heist.battle.over else _time - _ended)
		var beat := exp(-7.0 * t)
		var danger := 1.0 if safe.in_danger() else 0.0
		_safes[i].scale = Vector3(1.0 + 0.10 * beat * cos(t * 30.0), 1.0 - 0.12 * beat * cos(t * 30.0), 1.0 + 0.10 * beat * cos(t * 30.0))
		_safes[i].rotation.z = 0.09 * beat * sin(t * 42.0) + 0.018 * danger * sin(_time * 23.0)
		_spin[i] = move_toward(_spin[i], 0.0, delta * 9.0)
		if safe == burst:
			continue
		_wheels[i].rotation.z += _spin[i] * delta
		_open[i] = lerpf(_open[i], 0.75 * pow(1.0 - safe.part(), 1.6) + 0.10 * beat, 1.0 - exp(-12.0 * delta))
		_doors[i].rotation.y = -_open[i]
	if burst:
		_move_burst(delta)
	_move_coins(delta)

var _ended := 0.0


func _move_burst(delta: float) -> void:
	var door := _doors[burst.team]
	if door.position.y > -1.5:
		_fly.y += FALL * delta
		door.position += _fly * delta
		door.rotation += Vector3(-7.0, 3.0, 1.5) * delta
		if door.position.y < 0.15 and _fly.y < -1.0:  # hops once more
			door.position.y = 0.15
			_fly *= Vector3(0.6, -0.45, 0.6)
			effects.sound("shield_dong", -13.0, 0.7)
	else:
		door.hide()
	_pour -= delta
	if _time - _ended < 1.3 and _pour <= 0.0:
		_pour = 0.05
		_throw_coins(burst, 4, 1.35)


func _throw_coins(safe: BattleHeist.Safe, count: int, strong := 1.0) -> void:
	var front := Vector3(sin(_safes[safe.team].rotation.y), 0, cos(_safes[safe.team].rotation.y))
	for i in count:
		var coin := _coins[_next]
		_next = (_next + 1) % COINS
		coin.at = Vector3(safe.at.x, 1.0, safe.at.y) + front * 0.9
		coin.speed = (front.rotated(Vector3.UP, randf_range(-1.1, 1.1)) * randf_range(1.2, 3.4) + Vector3(0, randf_range(3.8, 7.0), 0)) * strong
		coin.turn = Vector3(randf() * TAU, randf() * TAU, randf_range(6.0, 13.0))
		coin.age = 0.0
		coin.long = randf_range(1.1, 1.6) * (1.5 if strong > 1.0 else 1.0)


func _move_coins(delta: float) -> void:
	var shown := 0
	for coin in _coins:
		if coin.age >= coin.long:
			continue
		coin.age += delta
		coin.speed.y += FALL * delta
		coin.at += coin.speed * delta
		if coin.at.y < 0.16 and coin.speed.y < 0.0:
			coin.at.y = 0.16
			coin.speed *= Vector3(0.6, -0.42, 0.6)
		var size := 0.62 * clampf((coin.long - coin.age) * 5.0, 0.01, 1.0)
		_many.set_instance_transform(shown, Transform3D(Basis(Vector3.UP, coin.turn.y + coin.age * 3.0) * Basis(Vector3.RIGHT, coin.turn.x + coin.age * coin.turn.z * clampf(absf(coin.speed.y), 0.1, 1.0)) * Basis.from_scale(Vector3.ONE * size), coin.at))
		shown += 1
	_many.visible_instance_count = shown


func _near(at: Vector2) -> float:
	return -minf(9.0, at.distance_to(heist.battle.fighters[0].at) * 0.6) if heist.battle and not heist.battle.fighters.is_empty() else 0.0


func _on_hit(safe: BattleHeist.Safe, by: BattleFighter) -> void:
	_spin[safe.team] = 11.0
	_throw_coins(safe, 3)
	effects.puff(Vector3(safe.at.x, 1.0, safe.at.y + 0.8), Color("#f4faff"), 0.09, 3.6, 0.45)
	effects.sound("safe_clang", (-6.0 if by.index == 0 else -12.0) + _near(safe.at), randf_range(0.94, 1.08))
	if by.index == 0:
		effects.puff(Vector3(safe.at.x, 1.2, safe.at.y + 0.8), GOLD, 0.06, 4.0, 0.5)
		effects.sound("coin", -11.0, 1.0 + 0.02 * mini(by.cracks, 20))
		Buzz.go(16)


func _on_broken(safe: BattleHeist.Safe, _by: BattleFighter) -> void:
	burst = safe
	_ended = _time
	var front := Vector3(sin(_safes[safe.team].rotation.y), 0, cos(_safes[safe.team].rotation.y))
	_fly = front.rotated(Vector3.UP, 0.5) * 3.2 + Vector3(0, 7.5, 0)
	var door := _doors[safe.team]
	door.reparent(self)
	for color: Color in [GOLD, Color("#fff3a8"), Color.WHITE]:
		effects.puff(Vector3(safe.at.x, 1.0, safe.at.y), color, 0.12, 7.0, 0.9, true, 85.0)
	for i in 3:
		effects.ring(safe.at, 4.4 - 1.1 * i, [GOLD, Color("#fff3a8"), Color.WHITE][i], 0.5 + 0.15 * i)
	effects.sound("safe_burst", -2.0)
	Buzz.go(60)
