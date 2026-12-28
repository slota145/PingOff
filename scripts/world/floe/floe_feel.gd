class_name FloeFeel
extends Node3D
## What makes running, throwing and hitting feel good for the player: every launcher kicks in its own way, hits get higher the closer the other one is to
## the ice cube, and the last hit is a small feast: time stands nearly still for a moment, ice, and the coins it is worth fly over.

## back: metres the view jumps back; roll: radians it tilts; wide: degrees of the lens; hum: milliseconds the phone trembles;
## loud, high: volume and pitch of the thump under the sound of the launcher.
const KICKS: Dictionary[String, Dictionary] = {
	"hand": {"back": 0.05, "roll": 0.006, "wide": 0.6, "hum": 0, "loud": -22.0, "high": 1.5},
	"sling": {"back": 0.12, "roll": 0.012, "wide": 1.4, "hum": 12, "loud": -14.0, "high": 1.35},
	"crank": {"back": 0.06, "roll": 0.010, "wide": 0.7, "hum": 9, "loud": -16.0, "high": 1.6},
	"trumpet": {"back": 0.26, "roll": 0.022, "wide": 3.4, "hum": 30, "loud": -8.0, "high": 1.0},
	"straw": {"back": 0.34, "roll": 0.018, "wide": 5.0, "hum": 35, "loud": -8.0, "high": 1.2},
	"fish": {"back": 0.42, "roll": 0.034, "wide": 4.6, "hum": 45, "loud": -5.0, "high": 0.8},
	"melon": {"back": 0.36, "roll": 0.030, "wide": 4.0, "hum": 40, "loud": -5.0, "high": 0.9},
	"catfish": {"back": 0.20, "roll": 0.018, "wide": 2.4, "hum": 22, "loud": -10.0, "high": 1.1},
	"rod": {"back": 0.12, "roll": 0.014, "wide": 1.4, "hum": 14, "loud": -14.0, "high": 1.3},
}
## Seconds of slow time after the last hit, and how slow.
const SLOW := 0.32
const SLOWER := 0.22

var back := 0.0
var roll := 0.0
var wide := 0.0
var _slow := 0.0
var _side := 1.0
var _heard := 0.0
var _coin: Mesh
## Coins on their way: node, at, move, age, wait.
var _coins: Array[Dictionary] = []
var _tings := 0


func _ready() -> void:
	_coin = FlockKit.mesh("coin").duplicate()
	var gold := _coin.surface_get_material(0)
	if gold is StandardMaterial3D:  # shines also in the shade
		gold = gold.duplicate()
		gold.emission_enabled = true
		gold.emission = Color("#a86a00")
		_coin.surface_set_material(0, gold)


## Real seconds -> seconds of the round.
func time(delta: float) -> float:
	_heard += delta
	back *= exp(-11.0 * delta)
	roll *= exp(-9.0 * delta)
	wide *= exp(-8.0 * delta)
	if _slow <= 0.0:
		return delta
	_slow -= delta
	return delta * SLOWER


func shot(kind: String) -> void:
	var kick: Dictionary = KICKS.get(kind, KICKS["hand"])
	_side = -_side
	back = minf(0.5, back + float(kick.back))
	roll += float(kick.roll) * _side
	wide = minf(7.0, wide + float(kick.wide))
	Sounds.play(self, "floe_kick", float(kick.loud), float(kick.high) * randf_range(0.95, 1.05))
	if int(kick.hum) > 0:
		Buzz.go(int(kick.hum), 0.5)


## A snowball of the player has hit: the pitch climbs until the ice cube.
func hit(who: FloeFighter, much: float) -> void:
	if _heard < 0.045:  # the seven snowballs of the trumpet at once
		return
	_heard = 0.0
	var near := 1.0 - clampf(who.life / maxf(1.0, who.most), 0.0, 1.0)
	Sounds.play(self, "floe_splat", -7.0 if much > 8.0 else -10.0, lerpf(0.85, 1.5, near) * randf_range(0.98, 1.02))
	if much > 28.0:
		Sounds.play(self, "floe_splat_big", -6.0, lerpf(1.0, 1.2, near))
	Buzz.go(clampi(roundi(much), 10, 40), 0.35)


## The ice cube. coins = what it is worth.
func finale(at: Vector3, coins: int, slow := 1.0) -> void:
	_slow = SLOW * slow
	wide -= 6.0
	back = 0.0
	Sounds.play(self, "floe_splat_big", -4.0, 0.85)
	Sounds.play(self, "floe_cube", -4.0)
	Buzz.go(90)
	Puff.burst(self, at + Vector3(0, 0.7, 0), 26, 180.0, 8.5, Color("#ffffff"), 0.13, 0.7)
	Puff.burst(self, at + Vector3(0, 0.7, 0), 18, 180.0, 6.5, Color("#7fd8ff"), 0.10, 0.9)
	if coins > 0:
		Sounds.play(self, "floe_coins", -9.0)
	for i in mini(coins, 14):
		var node := MeshInstance3D.new()
		node.mesh = _coin
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.position = at + Vector3(0, 0.9, 0)
		node.rotation.y = randf() * TAU
		add_child(node)
		var way := Vector2.from_angle(i * TAU / mini(coins, 14) + randf() * 0.5) * randf_range(1.2, 2.6)
		_coins.append({"node": node, "move": Vector3(way.x, randf_range(5.0, 7.5), way.y), "age": 0.0, "wait": 0.75 + 0.07 * i, "low": at.y + 0.2})


## The coins jump out of the snow, bounce once and fly to the player; how many have arrived in this frame.
func fly_coins(delta: float, to: Vector3) -> int:
	var came := 0
	var left: Array[Dictionary] = []
	for one in _coins:
		var node: MeshInstance3D = one.node
		one.age += delta
		var move: Vector3 = one.move
		if one.age < one.wait:
			move.y -= 17.0 * delta
			node.position += move * delta
			if node.position.y < one.low and move.y < 0.0:
				node.position.y = one.low
				move = Vector3(move.x * 0.5, -move.y * 0.45, move.z * 0.5)
			one.move = move
		else:
			var way := to - node.position
			var step := (9.0 + 38.0 * (float(one.age) - float(one.wait))) * delta
			if way.length() <= step + 0.35:
				node.queue_free()
				came += 1
				_tings += 1
				Sounds.play(self, "coin", -9.0, 1.0 + 0.05 * (_tings % 10))
				continue
			node.position += way.normalized() * step
		node.rotate_y(9.0 * delta)
		left.append(one)
	_coins = left
	if left.is_empty():
		_tings = 0
	return came
