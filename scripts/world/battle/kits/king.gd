extends BattleKit
## The king does not throw himself: he orders. A small guard of snow with a crown stands up beside him and throws; as long as it stands, every
## order is a big throw at once, and in between it throws little ones by itself. His star: a giant crown for his whole team.

const BALL := {"look": "snow", "fly": 13.0, "size": 0.32, "damage": 1.8, "push": 3.0}
const LITTLE := {"look": "snow", "fly": 11.5, "size": 0.21, "damage": 0.65}
const THROW := {"snow": 8.0, "speed": 4.0, "load": 1.45, "pause": 0.38, "range": 8.4, "aim": "line", "throw": [{"do": "own", "part": "order", "shot": BALL}]}
const STAR := {"need": 9.5, "aim": "around", "reach": 5.5, "long": 1.2, "blocks": [{"do": "own", "part": "crown"}, {"do": "shield", "at": 0.45, "radius": 40.0, "seconds": 2.6},
	{"do": "heal", "at": 0.45, "radius": 40.0, "snow": 3.0}, {"do": "boom", "at": 0.45, "radius": 3.0, "damage": 2.0, "push": 9.0}]}
const CLIPS: Array[String] = ["king_order", "crown_down", "throw", "snow_hit"]
const THROW_SOUND: Array = ["throw", -12.0, 1.0]
const STAR_SOUND: Array = ["crown_down", -3.0, 1.0]
const THROW_MOVE := "order"
const STAR_MOVE := "royal"
## Seconds the guard stands, how far from the king it still listens, how many snowballs it stops, seconds between its own throws.
const STAND := 5.0
const HEARS := 4.5
const STOPS := 3
const EVERY := 1.7
## The giant crown: down after, gone after so many seconds.
const DOWN := 0.45
const GONE := 2.3

var post := Vector2.ZERO
var stand := 0.0
var _stops := 0
var _next := 0.0
var _look := Vector2.RIGHT
var _threw := 9.0
var _crown_age := 9.0
var _guard: Node3D
var _head: Node3D
var _arms: Array[Node3D] = []
var _ball: Node3D
var _up := 0.0
var _ring: MeshInstance3D
var _crown: Node3D
var _little: Array[Node3D] = []
var _rays: MeshInstance3D
var _beams: Array[MeshInstance3D] = []
var _shown := 9.0
var _time := 0.0
var _hop := 0.0


# --- the rules ---

func act(what: Dictionary, _turn: int) -> void:
	if what.part == "crown":
		_crown_age = 0.0
		return
	var way := me.show_way
	if stand <= 0.0 or post.distance_to(me.at) > HEARS:
		post = battle.arena.keep(me.at + way * 1.05, 0.4)
		_stops = 0
	else:  # from where it stands to the place the king points at
		way = (me.at + way * maxf(2.0, me.show_far) - post).normalized()
	stand = STAND
	_throw(way, BALL, 8.4)


func fallen() -> void:
	stand = 0.0
	_crown_age = 9.0


func _throw(way: Vector2, what: Dictionary, far: float) -> void:
	_look = way
	_threw = 0.0
	_next = EVERY
	battle._shoot(me, what, post + way * 0.45, way * float(what.fly), far / float(what.fly))


func step(delta: float) -> void:
	_crown_age += delta
	_threw += delta
	if stand <= 0.0:
		return
	stand -= delta
	_next -= delta
	if _next <= 0.0:
		_next = 0.3
		for who in enemies():
			if who.visible and who.at.distance_to(post) < 6.0 and battle.arena.clear(post, who.at):
				_throw((who.at + who.velocity * 0.3 - post).normalized(), LITTLE, 7.0)
				break
	for shot in battle.shots:
		if shot.alive and shot.team != me.team and not shot.heavy and not shot.soft and shot.height < 1.5 and shot.at.distance_squared_to(post) < 0.36:
			battle._burst(shot)
			_stops += 1
			if _stops >= STOPS:
				stand = 0.0
				return


# --- the pictures ---

func ready() -> void:
	_guard = prop("snowguard")
	_head = _guard.find_child("Head") as Node3D
	_arms.assign([_guard.find_child("ArmL"), _guard.find_child("ArmR")])
	_ball = _guard.find_child("Ball") as Node3D
	_ring = piece(BattleMeshes.disc(0.76, 0.09, 32), BattleMeshes.film(BattleFlying.TEAM[me.side()]))
	_crown = prop("royalcrown")
	for i in 3:
		_little.append(prop("royalcrown"))
		_beams.append(piece(BattleShows._beam_mesh(), BattleMeshes.film(Color("#ffe27a"))))
	_rays = piece(_ray_mesh(), BattleMeshes.film(Color("#ffd94a")))


## Twelve rays of light on the snow, radius 1.
static func _ray_mesh() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 12:
		var a := i * TAU / 12.0
		for one: Array in [[a, 0.2, 0.8], [a - 0.13, 1.0, 0.0], [a + 0.13, 1.0, 0.0]]:
			tool.set_color(Color(1, 1, 1, one[2]))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(Vector3(cos(one[0]), 0, sin(one[0])) * float(one[1]))
	return tool.commit()


func show(delta: float) -> void:
	_time += delta
	var on := not battle.over
	var here := on and stand > 0.0
	if not here and _up > 0.0 and _guard.visible:
		if on:
			effects.puff(Vector3(post.x, 0.5, post.y), Color("#f6fbff"), 0.13, 4.5, 0.6, true, 85.0)
			sound("snow_hit", -13.0, 0.8, 45, post)
		_up = 0.0
	_guard.visible = here
	_ring.visible = here
	_ring.position = Vector3(post.x, 0.04, post.y)
	_ring.scale = Vector3(0.62, 1, 0.62)
	if here:
		if _up == 0.0:
			_hop = 9.0
		_up = minf(1.0, _up + delta * 4.5)
		var grown := 1.0 - pow(2.0, -8.0 * _up) * cos(_up * TAU * 1.3)
		var hop := sin(minf(1.0, _threw / 0.26) * PI)
		_guard.position = Vector3(post.x, 0.16 * hop, post.y)
		_guard.rotation.y = lerp_angle(_guard.rotation.y, atan2(_look.x, _look.y) * (1.0 if _threw < 0.7 else 0.4), 1.0 - exp(-(40.0 if _threw < 0.1 else 10.0) * delta))
		_guard.scale = Vector3(1.0 / sqrt(maxf(0.3, grown)), maxf(0.05, grown), 1.0 / sqrt(maxf(0.3, grown))) * 1.32
		_guard.rotation.z = 0.05 * sin(_time * 3.0) + (0.12 * sin(_time * 40.0) if stand < 0.5 else 0.0)
		_arms[0].rotation.z = 0.25 * sin(_time * 4.0)
		_arms[1].rotation = Vector3(1.9 * sin(minf(1.0, _threw / 0.3) * PI), 0, -0.15 * sin(_time * 4.0))
		_ball.visible = _threw > 0.5
		_head.rotation = Vector3(-0.2 * hop, 0.25 * sin(_time * 1.7), 0.05 * sin(_time * 5.0))
	_show_crown(_crown_age if on and me.playing() else 9.0)


func _show_crown(age: float) -> void:
	_crown.visible = age < GONE
	_rays.visible = age > DOWN and age < GONE + 0.3
	var at := Vector3(me.at.x, 0, me.at.y)
	if _crown.visible:
		var t := minf(1.0, age / DOWN)
		var after := maxf(0.0, age - DOWN)
		var squash := 0.22 * exp(-7.0 * after) * cos(after * 22.0) if after > 0.0 else 0.0
		var up := smoothstep(GONE - 0.35, GONE, age)
		_crown.position = at + Vector3(0, 7.0 * (1.0 - t * t) + 2.5 * up, 0)
		_crown.scale = Vector3(1.0 + squash * 0.5, 1.0 - squash, 1.0 + squash * 0.5) * 1.28 * maxf(0.01, 1.0 - up)
		_crown.rotation.y = age * 1.1
	if _rays.visible:
		var light := smoothstep(DOWN, DOWN + 0.2, age) * (1.0 - smoothstep(GONE - 0.2, GONE + 0.3, age))
		_rays.position = at + Vector3(0, 0.06, 0)
		_rays.scale = Vector3(4.2, 1, 4.2) * maxf(0.01, light)
		_rays.rotation.y = -age * 0.8
	var team := battle.fighters.filter(func(who: BattleFighter) -> bool: return who.team == me.team)
	for i in team.size():
		var who: BattleFighter = team[i]
		var shine := age > DOWN and age < GONE + 0.7 and who.playing()
		_beams[i].visible = shine
		_little[i].visible = shine and who != me
		if shine:
			var size := smoothstep(DOWN, DOWN + 0.25, age) * (1.0 - smoothstep(GONE + 0.4, GONE + 0.7, age))
			_beams[i].position = Vector3(who.at.x, 0, who.at.y)
			_beams[i].scale = Vector3(maxf(0.01, size), 1, maxf(0.01, size))
			_little[i].position = Vector3(who.at.x, 1.95 + 0.08 * sin(_time * 6.0), who.at.y)
			_little[i].scale = Vector3.ONE * 0.42 * maxf(0.01, size)
			_little[i].rotation.y = _time * 1.5
	if _shown < DOWN and age >= DOWN and age < GONE:
		effects.puff(at + Vector3(0, 1.2, 0), Color("#ffe27a"), 0.09, 6.5, 0.9, true, 85.0)
		effects.ring(me.at, 3.0, Color("#ffd23c"), 0.5)
	_shown = age


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own" and what.part == "order" and _up == 0.0:  # a new guard: tarantara
		sound("king_order", -14.0 if me.index == 0 else -20.0, 1.0, 400)
		effects.puff(Vector3(post.x, 0.3, post.y), Color("#f6fbff"), 0.10, 3.5, 0.5, false, 85.0)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"order":  # that one there!
			m.to(0.07, {"fwd_r": 1.6, "lift_r": 0.6, "twist": 0.35, "nod": -0.12, "bend": -0.06, "jaw": 0.8, "squash": 0.06}, PenguinMove.OUT)
			m.wait(0.18)
			m.rest(0.24, PenguinMove.BACK)
		"royal":  # wings to the sky, a deep breath, and he shines
			m.to(0.16, {"lift": 2.0, "fwd": 0.3, "nod": -0.35, "squash": 0.10}, PenguinMove.OUT)
			m.wait(0.25)
			m.to(0.10, {"lift": 0.9, "squash": -0.18, "nod": 0.1, "joy": 1.0, "jaw": 0.9}, PenguinMove.OUT)
			m.to(0.22, {"lift": 1.5, "squash": 0.06, "nod": -0.15}, PenguinMove.BACK)
			m.to(0.9, {"yaw": TAU}, PenguinMove.SMOOTH)
			m.rest(0.25)
		_:
			return null
	return m
