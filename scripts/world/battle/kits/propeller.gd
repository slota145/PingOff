extends BattleKit
## The one with the propeller: his snowball hangs under a small propeller, flies over the walls and drops on whoever is below. And he rides on a
## whirlwind: the thumb steers it, the others fly round in it.

const THROW := {"snow": 9.0, "speed": 4.4, "load": 1.38, "pause": 0.40, "range": 8.4, "aim": "spot",
	"throw": [{"do": "shots", "shot": {"look": "propeller_ball", "own": true, "fly": 9.8, "size": 0.34, "damage": 2.0, "splash": 1.35, "push": 5.0}}]}
const STAR := {"need": 9.0, "aim": "dash", "reach": 5.0, "long": 3.0, "blocks": [{"do": "own"}, {"do": "dash", "seconds": 3.0, "fly": 5.8, "damage": 1.0, "push": 0.0, "wide": 1.45, "upright": true}]}
const LOOKS := {"propeller_ball": ["propeller_ball", 0.22, "spin", ["#ffffff"]]}
const CLIPS: Array[String] = ["propeller_toy", "propeller_tornado", "poof"]
const THROW_SOUND: Array = ["propeller_toy", -9.0, 1.1]
const STAR_SOUND: Array = ["propeller_tornado", -3.0, 1.0]
const STAR_MOVE := "whirl"
const LONG := 3.0
## How high the propeller carries the snow.
const HIGH := 2.3

var _left := 0.0
var _wind: Array[MeshInstance3D] = []
var _snow: CPUParticles3D
var _toys: Array[Node3D] = []
## Propellers that have let go of their snow: where, seconds, for which snowball.
var _free: Array[Node3D] = []
var _free_age := PackedFloat32Array([9.0, 9.0, 9.0])
var _dropped := 0
var _actors: Array[BattleActor] = []
var _up := 0.0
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
	me.safe = maxf(me.safe, 0.1)
	var end := _left <= 0.0
	for who in enemies():
		var to := me.at - who.at
		if to.length() > 1.9 * me.star_more or who.safe > 0.0:
			continue
		if end:
			battle._strike(who, 1.0 * me.star_more, -to, 13.0, me, false)
		else:
			who.push = to.normalized().rotated(1.15) * 6.5 + me.velocity * 0.6
			who.slow = maxf(who.slow, 0.2)
			who.dizzy = maxf(who.dizzy, 0.9)


## Up and away; over somebody (or over the aimed place) it lets go. angle = 1: it knows where to; hop = seconds of falling.
func fly(shot: BattleShot, delta: float) -> void:
	if shot.angle == 0.0:
		shot.angle = 1.0
		shot.to = battle.arena.keep_in(me.at + me.show_way * me.show_far, 0.3)
		shot.velocity = (shot.to - shot.at).normalized() * float(shot.spec.fly)
	if not shot.back:
		shot.at += shot.velocity * delta
		shot.height = lerpf(0.7, HIGH, smoothstep(0.0, 0.28, shot.age))
		var drop := shot.at.distance_squared_to(shot.from) >= shot.to.distance_squared_to(shot.from)
		for who in battle.fighters:
			drop = drop or who.team != shot.team and who.playing() and who.visible and shot.age > 0.2 and who.at.distance_squared_to(shot.at) < 0.12
		if drop:
			shot.back = true
			shot.look = "snow"
			shot.velocity *= 0.12
		return
	shot.hop += delta
	shot.at += shot.velocity * delta
	shot.height = maxf(0.2, HIGH * (1.0 - pow(shot.hop / 0.30, 2)))
	if shot.hop >= 0.30:
		battle._burst(shot)


# --- the pictures ---

func ready() -> void:
	for i in 2:
		_wind.append(piece(_funnel(i), BattleMeshes.film(Color.WHITE)))
	_snow = (field as BattleShows)._foam(BattleMeshes.of("snow"), 30, 1.0, 0.6)
	_snow.initial_velocity_max = 3.5
	_snow.gravity = Vector3(0, -5, 0)
	for i in 3:
		_toys.append(prop("propeller_toy"))
		_free.append(prop("propeller_toy"))
	for who in battle.fighters:
		_actors.append(actor_of(who))


## A whirlwind 2.1 m high: white stripes that wind upwards, see-through in between.
static func _funnel(layer: int) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var around := 28
	var rows := 16
	for j in rows:
		for i in around:
			for one: Array in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]:
				var t := float(one[1]) / rows
				var a := float(one[0]) * TAU / around
				var wide := (0.22 + 1.05 * pow(t, 1.2)) * (1.0 if layer == 0 else 0.80) + 0.07 * sin(t * 22.0)
				var stripe := 0.5 + 0.5 * sin(a * 2.0 + t * 15.0 + layer * 1.5)
				tool.set_color(Color(0.36, 0.62, 0.94, 0.50).lerp(Color(1, 1, 1, 0.95), smoothstep(0.40, 0.70, stripe)) if layer == 0 else Color(0.28, 0.52, 0.86, 0.35 + 0.35 * stripe))
				tool.set_normal(Vector3.UP)
				tool.add_vertex(Vector3(cos(a) * wide + 0.10 * sin(t * 5.0), t * 2.1, sin(a) * wide + 0.10 * cos(t * 5.0)))
	return tool.commit()


func show(delta: float) -> void:
	_time += delta
	_let_go(delta)
	var on := _left > 0.0 and not battle.over
	_snow.emitting = on
	for one in _wind + _toys:
		one.visible = on
	_up = move_toward(_up, 1.0 if on else 0.0, delta * 5.0)
	if _up > 0.0 and me.playing() and not battle.over:
		actor.penguin.position.y = 1.75 * _up + 0.12 * sin(_time * 6.0) * _up
		actor.penguin.rotation.y = _time * 13.0
	if not on:
		return
	var size := KitBits.pop(LONG - _left, _left) * me.star_more
	var at := Vector3(me.at.x, 0.02, me.at.y)
	for i in 2:
		_wind[i].position = at
		_wind[i].scale = Vector3(size, minf(size, 1.0), size)
		_wind[i].rotation = Vector3(0.07 * sin(_time * 5.0), -_time * (11.0 if i == 0 else 7.0), 0.07 * cos(_time * 4.3))
	_snow.position = at + Vector3(0, 0.1, 0)
	for i in 3:
		var turn := -_time * 5.0 + i * TAU / 3.0
		var high := 0.6 + 0.55 * i
		var wide := (0.95 + 0.38 * high) * size
		_toys[i].position = at + Vector3(cos(turn) * wide, high, sin(turn) * wide)
		_toys[i].rotation = Vector3(0.7, _time * 16.0, 0.4)
		_toys[i].scale = Vector3.ONE * size * 0.95
	for who in enemies():
		var other := _actors[who.index]
		if is_instance_valid(other) and who.at.distance_to(me.at) < 2.0 * me.star_more and who.safe <= 0.0:
			other.penguin.position.y = 0.55 + 0.25 * sin(_time * 9.0 + who.index)
			other.penguin.rotation.y = -_time * 12.0


## A propeller without its snow is light: up it goes.
func _let_go(delta: float) -> void:
	for shot in battle.shots:
		var bit := 1 << (shot.number % 62)
		if not shot.alive or not shot.back or shot.owner != me or not shot.spec.has("own"):
			_dropped &= ~bit
		elif not _dropped & bit:
			_dropped |= bit
			var i := 0
			for k in 3:
				i = k if _free_age[k] > _free_age[i] else i
			_free_age[i] = 0.0
			_free[i].position = Vector3(shot.at.x, HIGH + 0.5, shot.at.y)
			_free[i].scale = Vector3.ONE * 1.5
	for i in 3:
		_free_age[i] += delta
		_free[i].visible = _free_age[i] < 0.7
		if _free[i].visible:
			_free[i].position += Vector3(sin(_free_age[i] * 9.0) * 0.6, 3.4, 0) * delta
			_free[i].rotation = Vector3(0.25 * sin(_free_age[i] * 9.0), _time * 26.0, 0)
			_free[i].scale = Vector3.ONE * 1.5 * minf(1.0, (0.7 - _free_age[i]) * 4.0)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own":
		effects.ring(me.at, 2.4, Color("#eaf6ff"), 0.5)


static func move(what: String) -> PenguinMove:
	if what != "whirl":
		return null
	var m := PenguinMove.new()
	m.to(0.12, {"squash": -0.16, "lift": 0.3}, PenguinMove.OUT)
	m.to(0.18, {"squash": 0.10, "lift": 1.5, "joy": 1.0, "jaw": 0.9, "spin": TAU * 2.0}, PenguinMove.OUT)
	for i in 9:
		m.to(0.30, {"lift_l": 1.8 if i % 2 else 1.1, "lift_r": 1.1 if i % 2 else 1.8, "tilt": 0.14 if i % 2 else -0.14, "spin": TAU * (4.0 + i * 2.0)}, PenguinMove.LINEAR)
	m.rest(0.25)
	return m
