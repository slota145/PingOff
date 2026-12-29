extends BattleKit
## The ninja: two snowflakes turn like throwing stars and he is gone in a little cloud for a moment. His star: a purple cloud, and out of it run
## four ninjas more. Nobody knows which one is real; the copies throw, too, and a snowball that hits one of them hits only smoke.

const FLAKE := {"look": "ninjaflake", "fly": 15.5, "size": 0.32, "damage": 0.88}
const THROW := {"snow": 8.0, "speed": 4.4, "load": 1.3, "pause": 0.34, "range": 8.0, "aim": "line",
	"throw": [{"do": "shots", "times": 2, "every": 0.12, "wobble": 0.03, "shot": FLAKE}, {"do": "own", "at": 0.22, "part": "vanish"}]}
const STAR := {"need": 9.5, "aim": "around", "reach": 7.0, "long": 0.6, "blocks": [{"do": "own", "part": "copies"}]}
const LOOKS := {"ninjaflake": ["ninjaflake", 0.40, "spin", ["#ffffff"]]}
const SPLATS := {"ninjaflake": [Color("#a8e2ff"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["flake_spin", "ninja_vanish", "poof"]
const THROW_SOUND: Array = ["flake_spin", -11.0, 1.0]
const STAR_SOUND: Array = ["ninja_vanish", -4.0, 1.0]
const THROW_MOVE := "star"
const STAR_MOVE := "vanish"
## Seconds unseen after a throw; how many copies, how long they stay, what they throw.
const GONE := 0.7
const COPIES := 4
const LONG := 3.6
const SMALL := {"look": "ninjaflake", "fly": 12.5, "size": 0.27, "damage": 0.6}
const LILAC := Color("#b596ec")

## A ninja made of smoke.
class Copy:
	var at := Vector2.ZERO
	var way := Vector2.RIGHT
	var left := 0.0
	var next := 0.0
	var side := 1.0

var copies: Array[Copy] = []
var _dolls: Array[Penguin] = []
var _rings: Array[MeshInstance3D] = []
var _alive := PackedByteArray()
var _cloud: MeshInstance3D
var _flakes: Array[MeshInstance3D] = []
var _wisp: MeshInstance3D
var _wisp_age := 9.0
var _wisp_at := Vector2.ZERO
var _cloud_at := Vector2.ZERO
var _cloud_age := 9.0
var _time := 0.0


# --- the rules ---

func begin() -> void:
	for i in COPIES:
		copies.append(Copy.new())


func act(what: Dictionary, _turn: int) -> void:
	if what.part == "vanish":
		me.hidden = maxf(me.hidden, GONE)
		me.seen = 0.0
		return
	me.hidden = LONG
	me.seen = 0.0
	for i in COPIES:
		var one := copies[i]
		one.at = me.at
		one.way = Vector2.from_angle((i + 0.5) * TAU / COPIES)
		one.left = LONG * me.star_more
		one.next = 0.55 + 0.17 * i
		one.side = 1.0 if i % 2 == 0 else -1.0


func fallen() -> void:
	for one in copies:
		one.left = 0.0


func step(delta: float) -> void:
	for one in copies:
		if one.left <= 0.0:
			continue
		one.left -= delta
		var enemy := _nearest(one.at)
		var goal := one.way
		if enemy and one.left < LONG - 0.5:  # runs round the enemy, never quite straight
			var to := enemy.at - one.at
			goal = to.normalized().rotated(one.side * (1.35 if to.length() < 3.2 else 0.55))
		one.way = one.way.lerp(goal, 1.0 - exp(-6.0 * delta)).normalized()
		one.at = battle.arena.keep(one.at + one.way * 4.8 * delta, BattleFighter.RADIUS)
		one.next -= delta
		if one.next <= 0.0 and enemy and one.at.distance_to(enemy.at) < 7.0:
			one.next = 0.85
			var way := (enemy.at + enemy.velocity * 0.25 - one.at).normalized()
			one.way = way
			battle._shoot(me, SMALL, one.at + way * 0.4, way * float(SMALL.fly), 0.55).from_star = true
		for shot in battle.shots:
			if shot.alive and shot.team != me.team and not shot.heavy and not shot.soft and shot.height < 1.6 and shot.at.distance_squared_to(one.at) < 0.45:
				one.left = 0.0  # only smoke
				battle._burst(shot)
				break


func _nearest(at: Vector2) -> BattleFighter:
	var best: BattleFighter = null
	var least := 99.0
	for who in battle.fighters:
		if who.team != me.team and who.playing() and who.at.distance_to(at) < least:
			least = who.at.distance_to(at)
			best = who
	return best


# --- the pictures ---

func ready() -> void:
	for i in COPIES:
		var doll := Penguin.new()
		doll.species = "ninja"
		doll.playful = false
		doll.unseen = true
		doll.scale = actor.penguin.scale
		field.add_child(doll)
		BattleModel.dress(doll, ["blue", "orange", "red"][me.side()], me.team == 1)
		doll.hide()
		_dolls.append(doll)
		_rings.append(piece(BattleMeshes.disc(0.76, 0.09, 32), BattleMeshes.film(BattleFlying.TEAM[me.side()])))
		_alive.append(0)
	var parts: Array[Array] = []
	for i in 26:  # a round heap of balls, small ones on top
		var high := 0.15 + 1.75 * (i + 0.5) / 26.0
		var wide := 0.82 * sqrt(maxf(0.0, 1.0 - pow((high - 0.85) / 1.15, 2.0)))
		var way := Vector2.from_angle(i * 2.4) * wide
		parts.append([BattleMeshes._ball(0.36 + 0.07 * (i * 7 % 3)), Vector3(way.x, high, way.y), Vector3.ONE, [Color("#b99bf0"), Color("#d8c4ff"), Color("#c4a8f5")][i % 3]])
	_cloud = piece(BattleMeshes.put_together(parts))
	_wisp = piece(_cloud.mesh)
	for i in 7:
		_flakes.append(piece(BattleMeshes.of("ninjaflake")))


func show(delta: float) -> void:
	_time += delta
	var on := not battle.over
	_cloud_age += delta
	var age := _cloud_age
	_cloud.visible = on and age < 1.0
	if _cloud.visible:
		var size := smoothstep(0.0, 0.16, age) * (1.0 - smoothstep(0.65, 1.0, age))
		_cloud.position = Vector3(_cloud_at.x, 0, _cloud_at.y)
		_cloud.rotation.y = age * 1.6
		_cloud.scale = Vector3(1.0 + 0.4 * age, 1.0, 1.0 + 0.4 * age) * maxf(0.01, size) * 1.25
	_wisp_age += delta
	_wisp.visible = on and _wisp_age < 0.45
	if _wisp.visible:  # after a throw: a little one
		_wisp.position = Vector3(_wisp_at.x, 0.15 + 0.6 * _wisp_age, _wisp_at.y)
		_wisp.rotation.y = _wisp_age * 3.0
		_wisp.scale = Vector3.ONE * maxf(0.01, 0.78 * smoothstep(0.0, 0.08, _wisp_age) * (1.0 - smoothstep(0.2, 0.45, _wisp_age)))
	for i in _flakes.size():  # round and round the cloud, then away
		_flakes[i].visible = on and age < 1.3
		if _flakes[i].visible:
			var turn := i * TAU / _flakes.size() + age * 5.5
			var wide := 1.5 + 1.5 * smoothstep(0.7, 1.3, age)
			_flakes[i].position = Vector3(_cloud_at.x + cos(turn) * wide, 0.9 + 0.6 * sin(i * 2.3 + age * 3.0), _cloud_at.y + sin(turn) * wide)
			_flakes[i].basis = Basis(Vector3.RIGHT, 0.6) * Basis(Vector3.UP, age * 7.0) * Basis.from_scale(Vector3.ONE * maxf(0.01, 0.95 * smoothstep(0.0, 0.2, age) * (1.0 - smoothstep(1.0, 1.3, age))))
	for i in COPIES:
		var one := copies[i]
		var here := on and one.left > 0.0
		if here != (_alive[i] == 1):
			_alive[i] = int(here)
			_dolls[i].unseen = not here
			if not here and on:
				_smoke(one.at)
		_dolls[i].visible = here and age > 0.2
		_rings[i].visible = _dolls[i].visible
		if not here:
			continue
		var doll := _dolls[i]
		doll.position = Vector3(one.at.x, 0, one.at.y)
		doll.rotation.y = lerp_angle(doll.rotation.y, atan2(one.way.x, one.way.y), 1.0 - exp(-14.0 * delta))
		doll.walked += 4.8 * delta / doll.scale.x
		doll.waddle = 1.0
		doll.lean.x = 0.14
		_rings[i].position = Vector3(one.at.x, 0.04, one.at.y)
		_rings[i].scale = Vector3(0.68, 1, 0.68)
	if on and me.playing() and me.hidden > 0.0 and me.hidden < LONG and _any():  # he looks just like them
		actor.visible = true
		actor.penguin.visible = age > 0.2
		actor.penguin.unseen = false


func _any() -> bool:
	for one in copies:
		if one.left > 0.0:
			return true
	return false


func _smoke(at: Vector2) -> void:
	effects.puff(Vector3(at.x, 0.7, at.y), LILAC.lightened(0.25), 0.13, 3.2, 0.6, true, 180.0, Vector3.UP, 1.0)
	sound("poof", -12.0, 1.2, 90, at)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do != "own":
		return
	if what.part == "vanish":
		_wisp_at = me.at
		_wisp_age = 0.0
		effects.puff(Vector3(me.at.x, 0.7, me.at.y), LILAC.lightened(0.35), 0.10, 2.4, 0.5, false, 180.0, Vector3.UP, 1.0)
		return
	_cloud_at = me.at
	_cloud_age = 0.0
	effects.ring(me.at, 3.0, LILAC, 0.6)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"star":  # both wings, one after the other, flat from the chest
			m.to(0.04, {"fwd_r": 1.5, "lift_r": 0.9, "twist": 0.6, "bend": 0.16, "squash": -0.08}, PenguinMove.OUT)
			m.to(0.10, {"fwd_r": 0.3, "lift_r": 1.2, "fwd_l": 1.6, "lift_l": 0.8, "twist": -0.5}, PenguinMove.OUT)
			m.to(0.10, {"fwd_l": 0.3, "lift_l": 1.2, "twist": 0.0, "squash": -0.14}, PenguinMove.OUT)
			m.rest(0.2, PenguinMove.BACK)
		"vanish":  # the wings together before the chest, and a whirl
			m.to(0.10, {"fwd": 2.1, "lift": 0.5, "squash": -0.12, "nod": 0.25, "shut": 1.0}, PenguinMove.OUT)
			m.to(0.35, {"yaw": TAU, "squash": 0.05, "nod": 0.0, "shut": 0.0}, PenguinMove.SMOOTH)
			m.rest(0.2)
		_:
			return null
	return m
