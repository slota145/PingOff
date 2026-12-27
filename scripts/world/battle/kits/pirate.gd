extends BattleKit
## The pirate: he pushes a real ship's cannon in front of him; it rolls back at every shot and takes him along. And his ship comes: it sails over
## the snow and the walls and fires snowballs from both sides.

const THROW := {"snow": 9.0, "speed": 3.9, "load": 2.0, "pause": 0.55, "range": 9.6, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "cannonball", "fly": 12.0, "size": 0.38, "damage": 2.0, "push": 8.0, "splash": 1.25, "from": 1.1}}, {"do": "own", "kick": true}]}
const STAR := {"need": 9.0, "aim": "dash", "reach": 7.0, "long": 0.7, "blocks": [{"do": "own"}]}
const BALL := {"look": "cannonball", "fly": 9.5, "size": 0.34, "damage": 1.5, "push": 6.0, "splash": 1.2}
const CLIPS: Array[String] = ["pirate_cannon", "pirate_ship", "poof"]
const THROW_SOUND: Array = ["pirate_cannon", -10.0, 1.0]
const STAR_SOUND: Array = ["pirate_ship", -3.0, 1.0]
const STAR_MOVE := "ahoy"
const THROW_MOVE := "fire"
## The ship: seconds, metres in a second, seconds between two snowballs, how far behind him it begins.
const LONG := 3.1
const FAST := 5.0
const EVERY := 0.27
const BEHIND := 3.6

var _age := 99.0
var _from := Vector2.ZERO
var _way := Vector2.RIGHT
var _next := 0.0
var _shots := 0
var _hit := 0
var _cannon: Node3D
var _barrel: Node3D
var _yaw := 0.0
var _kick := 0.0
var _ship: Node3D
var _spray: CPUParticles3D
var _seen := 0
var _side := 1.0
var _time := 0.0


# --- the rules ---

func act(what: Dictionary, _turn: int) -> void:
	if what.has("kick"):
		me.push -= me.show_way * 4.5
		return
	_age = 0.0
	_next = 0.35
	_shots = 0
	_seen = 0
	_hit = 0
	_way = me.show_way
	_from = me.at - _way * BEHIND


func fallen() -> void:
	_age = 99.0


func ship() -> Vector2:
	return _from + _way * FAST * _age


func step(delta: float) -> void:
	if _age > LONG:
		return
	_age += delta
	var at := ship()
	for who in enemies():  # the wave in front of it
		var to := who.at - at
		if not _hit & (1 << who.index) and absf(to.dot(_way)) < 1.7 and absf(to.dot(_way.orthogonal())) < 1.0:
			_hit |= 1 << who.index
			battle._strike(who, 1.0 * me.star_more, to.dot(_way.orthogonal()) * _way.orthogonal() + _way * 0.4, 11.0, me, false)
	_next -= delta
	if _next > 0.0 or _age > LONG - 0.25:
		return
	_next = EVERY
	_shots += 1
	var side := _way.orthogonal() * (1.0 if _shots % 2 == 0 else -1.0)
	var goal := Vector2.INF
	var least := 6.5
	for who in enemies():
		var to := who.at - at
		if who.visible and to.length() < least and to.dot(side) > -0.4:
			least = to.length()
			goal = who.at + who.velocity * 0.5
	if goal == Vector2.INF:
		goal = at + side * battle.random.randf_range(2.2, 4.0) + _way * battle.random.randf_range(-1.0, 1.5)
	_fire(at + side * 0.7, goal + Vector2.from_angle(battle.random.randf() * TAU) * 0.55)


func _fire(from: Vector2, to: Vector2) -> void:
	to = battle.arena.keep_in(to, 0.3)
	var time := clampf(from.distance_to(to) / float(BALL.fly), 0.42, 0.9)
	var shot := battle._shoot(me, BALL, from, (to - from) / time, time)
	shot.way = BattleShot.LOB
	shot.to = to
	if not shot.from_star:  # he may throw again while the ship is still there
		shot.from_star = true
		shot.damage *= me.star_more


# --- the pictures ---

func ready() -> void:
	_cannon = prop("pirate_cannon")
	_barrel = _cannon.find_child("Barrel") as Node3D
	_ship = prop("pirate_ship")
	_spray = (field as BattleShows)._foam(BattleMeshes.of("snow"), 44, 1.15, 0.6)
	_spray.gravity = Vector3(0, -6, 0)
	_spray.initial_velocity_min = 1.0
	_spray.initial_velocity_max = 3.6
	_yaw = atan2(me.facing.x, me.facing.y)


func show(delta: float) -> void:
	_time += delta
	_kick = move_toward(_kick, 0.0, delta * 2.6)
	_cannon.visible = me.playing() and not battle.over and actor.visible
	if _cannon.visible:
		_yaw = lerp_angle(_yaw, atan2(me.facing.x, me.facing.y), 1.0 - exp(-(30.0 if _kick > 0.6 else 11.0) * delta))
		var out := Vector2(sin(_yaw), cos(_yaw))
		var at := me.at + out * (0.98 - 0.42 * _kick)
		_cannon.position = Vector3(at.x, 0.04 * absf(sin(_time * 15.0)) * minf(1.0, me.velocity.length() * 0.3), at.y)
		_cannon.rotation = Vector3(-0.16 * _kick, _yaw, 0)
		_cannon.scale = Vector3(1.0 + 0.12 * _kick, 1.0 - 0.10 * _kick, 1.0) * 0.82
		_barrel.rotation.x = -0.30 * _kick
	var on := _age < LONG and not battle.over
	_ship.visible = on
	_spray.emitting = on
	if not on:
		return
	var at := ship()
	var size := KitBits.pop(_age, LONG - _age, 4.5)
	_ship.position = Vector3(at.x, 0.12 + 0.09 * sin(_time * 5.0), at.y)
	_ship.rotation = Vector3(0.07 * sin(_time * 4.2), atan2(_way.x, _way.y), 0.07 * sin(_time * 3.1))
	_ship.scale = Vector3.ONE * size * 0.92
	_spray.position = Vector3(at.x + _way.x * 1.4, 0.2, at.y + _way.y * 1.4)
	while _seen < _shots:
		_seen += 1
		var side := _way.orthogonal() * (1.0 if _seen % 2 == 0 else -1.0)
		effects.puff(Vector3(at.x + side.x * 0.9, 0.75, at.y + side.y * 0.9), Color("#ffffff"), 0.10, 3.4, 0.4, false, 30.0, Vector3(side.x, 0.4, side.y), 0.0)
		sound("pirate_cannon", -15.0, 1.25, 60, at)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.has("kick"):
		_kick = 1.0
		var out := me.at + me.show_way * 1.5
		var way := Vector3(me.show_way.x, 0.25, me.show_way.y)
		effects.puff(Vector3(out.x, 0.8, out.y), Color("#ffffff"), 0.12, 4.0, 0.5, true, 28.0, way, 0.5)
		effects.puff(Vector3(out.x, 0.8, out.y), Color("#ffd764"), 0.06, 3.0, 0.25, false, 25.0, way, 0.0)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"fire":  # ears shut, and a hop
			m.to(0.05, {"fwd": 1.0, "lift": 1.7, "shut": 1.0, "bend": -0.22, "y": 0.10, "squash": -0.06}, PenguinMove.OUT)
			m.to(0.12, {"y": 0.0, "bend": -0.10}, PenguinMove.IN)
			m.rest(0.25, PenguinMove.BACK)
		"ahoy":  # a wing over the eyes, then: that way!
			m.to(0.14, {"fwd_l": 1.9, "lift_l": 1.35, "nod": -0.15, "bend": -0.10}, PenguinMove.OUT)
			m.wait(0.25)
			m.to(0.12, {"fwd_l": 0.2, "lift_l": 0.8, "fwd_r": 1.45, "lift_r": 0.9, "bend": 0.16, "jaw": 1.0, "joy": 1.0, "y": 0.18}, PenguinMove.BACK)
			m.to(0.12, {"y": 0.0}, PenguinMove.IN)
			for i in 3:
				m.to(0.13, {"y": 0.12, "lift_l": 1.8}, PenguinMove.OUT)
				m.to(0.13, {"y": 0.0, "lift_l": 1.1}, PenguinMove.IN)
			m.rest(0.25)
		_:
			return null
	return m
