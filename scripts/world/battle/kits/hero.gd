extends BattleKit
## The hero: two beams of snow light out of his mask: they are there at once and go through everybody up to the next wall. And he flies: flat over
## the snow, one wing in front, the big cape behind him; at the end he lands with a boom.

const THROW := {"snow": 8.0, "speed": 4.2, "load": 1.65, "pause": 0.55, "range": 7.4, "aim": "line", "throw": [{"do": "own"}]}
const STAR := {"need": 9.5, "aim": "dash", "reach": 5.5, "long": 1.9, "blocks": [{"do": "shield", "radius": 0.5, "seconds": 2.0},
	{"do": "dash", "seconds": 1.7, "fly": 10.0, "damage": 1.5, "push": 9.0, "wide": 1.25, "upright": true, "land": {"do": "boom", "radius": 2.7, "damage": 1.4, "push": 9.0}}]}
const CLIPS: Array[String] = ["hero_beam", "hero_fly"]
const THROW_SOUND: Array = ["hero_beam", -10.0, 1.0]
const STAR_SOUND: Array = ["hero_fly", -4.0, 1.0]
const THROW_MOVE := "stare"
const STAR_MOVE := "fly"
## Seconds the beams shine.
const SHINE := 0.34

var _left := 0.0
var _way := Vector2.RIGHT
var _far := 1.0
var _hit := 0
var _beams: Array[MeshInstance3D] = []
var _spot: MeshInstance3D
var _cape: Node3D
var _tail: Node3D
var _swirl: MeshInstance3D
var _stars: CPUParticles3D
var _up := 0.0
var _next := 0.0
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_left = SHINE
	_way = me.show_way
	_hit = 0
	_shine()


func fallen() -> void:
	_left = 0.0


func step(delta: float) -> void:
	if _left > 0.0:
		_left -= delta
		me.facing = _way
		_shine()


## Everybody on the line, up to the first wall.
func _shine() -> void:
	_far = me.reach
	for i in range(2, ceili(me.reach / 0.25)):
		if battle.arena.touched(me.at + _way * i * 0.25, 0.1) != -1:
			_far = i * 0.25
			break
	for who in enemies():
		var to := who.at - me.at
		var along := to.dot(_way)
		if _hit & (1 << who.index) or along < 0.0 or along > _far + 0.3 or absf(to.dot(_way.orthogonal())) > 0.62:
			continue
		_hit |= 1 << who.index
		battle._touch_with(who, {"slow": 0.7})
		battle._strike(who, 1.5, _way, 3.5, me, true)


# --- the pictures ---

func ready() -> void:
	var beam := KitBits.beam()
	for i in 4:
		_beams.append(piece(beam, BattleMeshes.film(Color(0.20, 0.72, 1.0, 1.0) if i < 2 else Color.WHITE, 0 if i < 2 else 1)))
	_spot = piece(BattleMeshes.disc(0.0, 0.9, 24), BattleMeshes.film(Color(0.75, 0.96, 1.0, 0.9)))
	_cape = prop("hero_cape")
	_tail = _cape.find_child("Tail") as Node3D
	var points := PackedVector3Array()
	var wide := PackedFloat32Array()
	for i in 49:  # wind that turns round him
		var t := i / 48.0
		points.append(Vector3(cos(t * TAU * 2.0), sin(t * TAU * 2.0), 1.0 - 2.6 * t) * Vector3(0.75 + 0.35 * t, 0.75 + 0.35 * t, 1.0))
		wide.append(0.085 * sin(t * PI) + 0.004)
	_swirl = piece(KitBits.ribbon(points, wide, [Color("#ffffff"), Color("#7fdcff"), Color("#d9f6ff"), Color(0.5, 0.86, 1.0, 0.0)], Vector3.BACK), BattleMeshes.film(Color.WHITE))
	_stars = KitBits.trail(field, "star", 22, 0.7, 0.6)


func show(delta: float) -> void:
	_time += delta
	var on := me.playing() and not battle.over
	_show_beams(on, delta)
	var flying := on and me.dash > 0.0 and me.dash_star
	_stars.emitting = flying
	_up = move_toward(_up, 1.0 if flying else 0.0, delta * (6.0 if flying else 9.0))
	_cape.visible = on and _up > 0.02
	_swirl.visible = flying
	if not _cape.visible:
		return
	var way := me.dash_way
	var end := 0.45 * sin(clampf(1.0 - me.dash / 0.45, 0.0, 1.0) * PI) if flying else 0.0  # once more up before he lands
	var high := (0.72 + 0.10 * sin(_time * 7.0) + end) * _up
	actor.penguin.position = Vector3(-way.x * 0.75, high, -way.y * 0.75) * Vector3(_up, 1, _up)
	var neck := me.at + way * 0.22 * _up
	_cape.position = Vector3(neck.x, high + lerpf(0.9, 0.50, _up), neck.y)
	_cape.rotation = Vector3(-0.12 + 0.07 * sin(_time * 13.0), atan2(way.x, way.y), 0.10 * sin(_time * 8.0))
	_cape.scale = Vector3.ONE * maxf(0.05, _up) * 1.0
	_tail.rotation = Vector3(0.22 * sin(_time * 13.0 - 1.4), 0, 0.12 * sin(_time * 8.0 - 1.0))
	_swirl.position = Vector3(me.at.x, high + 0.35, me.at.y)
	_swirl.rotation = Vector3(0, atan2(way.x, way.y), 0)
	_swirl.rotate_object_local(Vector3.BACK, -_time * 14.0)
	_stars.position = Vector3(me.at.x - way.x, high + 0.3, me.at.y - way.y)


func _show_beams(on: bool, delta: float) -> void:
	on = on and _left > 0.0
	_spot.visible = on
	for one in _beams:
		one.visible = on
	if not on:
		return
	var strong := minf(1.0, minf((SHINE - _left) * 22.0, _left * 9.0)) * (1.0 + 0.12 * sin(_time * 70.0))
	var side := _way.orthogonal()
	var end := Vector3(me.at.x + _way.x * _far, 0.42, me.at.y + _way.y * _far)
	for i in 4:
		var s := -1.0 if i % 2 == 0 else 1.0
		var eye := Vector3(me.at.x + _way.x * 0.34 + side.x * 0.17 * s, 1.08, me.at.y + _way.y * 0.34 + side.y * 0.17 * s)
		var to := end + Vector3(side.x, 0, side.y) * 0.13 * s - eye
		_beams[i].position = eye
		_beams[i].basis = Basis.looking_at(-to.normalized()) * Basis.from_scale(Vector3(maxf(0.01, strong) * (0.36 if i < 2 else 0.12), maxf(0.01, strong) * (0.36 if i < 2 else 0.12), to.length()))
	_spot.position = Vector3(end.x, 0.07, end.z)
	_spot.scale = Vector3(0.7, 1, 0.7) * maxf(0.01, strong)
	_next -= delta
	if _next <= 0.0:
		_next = 0.07
		effects.puff(end, Color("#dff8ff"), 0.07, 3.6, 0.4)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "dash":
		effects.puff(Vector3(me.at.x, 0.3, me.at.y), Color("#e8f7ff"), 0.13, 6.0, 0.6, true, 85.0)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"stare":  # both wings at the mask, the head in front
			m.to(0.05, {"nod": 0.12, "bend": 0.14, "lift": 1.25, "fwd": 1.9, "squash": -0.05}, PenguinMove.OUT)
			m.wait(0.30)
			m.rest(0.2, PenguinMove.BACK)
		"fly":
			m.to(0.10, {"squash": -0.18, "lift": 0.4}, PenguinMove.OUT)
			m.to(0.16, {"squash": 0.08, "pitch": 1.32, "lift_r": 1.95, "fwd_r": 0.4, "lift_l": 0.35, "fwd_l": -0.4, "nod": -0.75, "feet_p": 0.9, "joy": 1.0, "jaw": 0.4}, PenguinMove.OUT)
			for i in 6:
				m.to(0.22, {"roll": 0.16 if i % 2 == 0 else -0.16}, PenguinMove.SMOOTH)
			m.to(0.12, {"pitch": 0.0, "roll": 0.0, "nod": 0.25, "squash": -0.24, "lift_r": 0.3, "fwd_r": 1.4, "lift_l": 1.4, "fwd_l": -0.5, "feet_p": 0.0}, PenguinMove.OUT)
			m.wait(0.22)
			m.to(0.16, {"squash": 0.08, "nod": -0.15, "lift_r": 1.9, "fwd_r": 0.0, "lift_l": 0.8, "fwd_l": 1.0, "jaw": 0.9}, PenguinMove.BACK)
			m.wait(0.15)
			m.rest(0.25)
		_:
			return null
	return m
