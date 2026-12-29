extends BattleKit
## The wizard: a star that finds its way, even round the walls. And his big wand writes a ribbon of light on the snow:
## whoever is touched by it is a funny snow hen for a moment (only for the eyes; its feet are short and slow).

const THROW := {"snow": 8.0, "speed": 4.2, "load": 2.3, "pause": 0.42, "range": 8.4, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "wizard_star", "own": true, "fly": 6.8, "size": 0.28, "damage": 1.6, "far": 9.8}}]}
const STAR := {"need": 9.0, "aim": "line", "reach": 7.0, "long": 1.3, "blocks": [{"do": "own"}]}
const LOOKS := {"wizard_star": ["star", 0.27, "wheel", ["#ffffff"]]}
const SPLATS := {"wizard_star": [Color("#ffe14d"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["wizard_star", "wizard_ribbon", "wizard_hen", "poof"]
const THROW_SOUND: Array = ["wizard_star", -10.0, 1.0]
const STAR_SOUND: Array = ["wizard_ribbon", -3.0, 1.0]
const STAR_MOVE := "write"
## The ribbon: points, metres, seconds for writing, seconds altogether, metres to each side; seconds as a hen.
const POINTS := 33
const FAR := 8.8
const WRITE := 0.9
const LONG := 2.5
const WIDE := 0.9
const HEN := 2.6

var _age := 99.0
var _from := Vector2.ZERO
var _way := Vector2.RIGHT
var _hit := 0
## Seconds left as a hen, for each penguin.
var _hen := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
var _hens: Array[Node3D] = []
var _was := 0
var _actors: Array[BattleActor] = []
var _wand: Node3D
var _band: MeshInstance3D
var _dust: CPUParticles3D
var _trails: Array[CPUParticles3D] = []
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_age = 0.0
	_from = me.at
	_way = me.show_way
	_hit = 0


func fallen() -> void:
	_age = 99.0


## The ribbon in metres: ahead (y) and to the side (x), t = 0..1.
static func bend(t: float) -> Vector2:
	return Vector2(1.35 * sin(t * TAU * 1.25) * minf(1.0, t * 4.0), 0.5 + FAR * t)


func place(t: float) -> Vector2:
	var one := bend(t)
	return _from + _way * one.y + _way.orthogonal() * -one.x


func step(delta: float) -> void:
	for i in battle.fighters.size():
		_hen[i] = maxf(0.0, _hen[i] - delta)
	if _age > LONG:
		return
	_age += delta
	var grown := minf(1.0, _age / WRITE)
	for who in enemies():
		if _hit & (1 << who.index) or who.safe > 0.0:
			continue
		for i in ceili(grown * POINTS):
			if who.at.distance_squared_to(place(float(i) / (POINTS - 1))) < pow(WIDE * me.star_more, 2):
				_hit |= 1 << who.index
				_hen[who.index] = HEN
				battle._touch_with(who, {"slow": HEN})
				battle._strike(who, 2.0 * me.star_more, _way, 1.0, me, false)
				break


## Towards the nearest one it can see, on the way a penguin would walk.
func fly(shot: BattleShot, delta: float) -> void:
	var goal := Vector2.INF
	var least := INF
	for who in battle.fighters:
		if who.team != shot.team and who.playing() and who.visible and who.at.distance_to(shot.at) < least:
			least = who.at.distance_to(shot.at)
			goal = who.at
	if goal != Vector2.INF and shot.age > 0.08:
		if not battle.arena.clear(shot.at, goal, 0.25):
			for point in battle.arena.way(shot.at, goal):
				if point.distance_squared_to(shot.at) > 0.5:
					goal = point
					break
		shot.velocity = shot.velocity.rotated(clampf(shot.velocity.angle_to(goal - shot.at), -4.6 * delta, 4.6 * delta))
	shot.at = battle.arena.keep(shot.at + shot.velocity * delta, 0.2)  # it slides along the walls
	shot.height = 0.75 + 0.16 * sin(shot.age * 9.0)
	if shot.age >= shot.life:
		battle._burst(shot)
		return
	battle._touch(shot)


# --- the pictures ---

func ready() -> void:
	for i in 3:
		_trails.append(KitBits.trail(field, "star", 30, 0.62, 0.65))
	_wand = prop("wizard_wand")
	var points := PackedVector3Array()
	var wide := PackedFloat32Array()
	for i in POINTS * 2:
		var t := float(i) / (POINTS * 2 - 1)
		var one := bend(t)
		points.append(Vector3(one.x, 0.34 + 0.08 * sin(t * 20.0), one.y))
		wide.append(0.50 * minf(1.0, minf(t * 9.0, (1.0 - t) * 9.0) + 0.05))
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/battle_rainbow.gdshader")
	_band = piece(KitBits.ribbon(points, wide, [Color.WHITE, Color.WHITE]), look)
	_dust = KitBits.trail(field, "star", 40, 0.95, 0.9)
	_dust.emission_sphere_radius = 0.35
	_dust.initial_velocity_max = 2.2
	for who in battle.fighters:
		_actors.append(actor_of(who))
		_hens.append(prop("wizard_hen"))


func show(delta: float) -> void:
	_time += delta
	KitBits.follow(self, "wizard_star", _trails)
	var on := _age < LONG and not battle.over
	_band.visible = on
	_wand.visible = on and _age < WRITE + 0.35 and me.playing()
	_dust.emitting = on and _age < WRITE
	if on:
		var t := minf(1.0, _age / WRITE)
		_band.position = Vector3(_from.x, 0, _from.y)
		_band.rotation.y = atan2(_way.x, _way.y)
		_band.scale = Vector3(me.star_more, 1, 1)
		var look := _band.material_override as ShaderMaterial
		look.set_shader_parameter("grown", t)
		look.set_shader_parameter("gone", clampf((_age - LONG + 0.5) * 2.0, 0.0, 1.0))
		var tip := place(t)
		_dust.position = Vector3(tip.x, 0.35, tip.y)
		if _wand.visible:  # it runs along the ribbon, the star down on the snow
			var size := KitBits.pop(_age, WRITE + 0.35 - _age)
			_wand.position = Vector3(tip.x - 0.35, 1.45, tip.y - 0.1)
			_wand.rotation = Vector3(-0.5, 0, -2.55 + 0.25 * sin(_time * 16.0))
			_wand.scale = Vector3.ONE * size * 1.15
	_show_hens()


func _show_hens() -> void:
	for who in battle.fighters:
		var i := who.index
		var other := _actors[i]
		var is_hen := _hen[i] > 0.0 and who.playing() and not battle.over and is_instance_valid(other)
		var bit := 1 << i
		if is_hen != bool(_was & bit):
			_was ^= bit
			effects.puff(Vector3(who.at.x, 0.7, who.at.y), Color("#f3e4ff"), 0.15, 3.6, 0.6, true, 180.0, Vector3.UP, 1.0)
			sound("wizard_hen" if is_hen else "poof", -6.0 if is_hen else -12.0, 1.0 + 0.08 * (i % 3), 45, who.at)
		_hens[i].visible = is_hen and other.visible
		if not is_hen:
			continue
		other.penguin.hide()
		var run := minf(1.0, who.velocity.length())
		var hop := absf(sin(_time * 11.0 + i))
		var grown := clampf((HEN - _hen[i]) * 6.0, 0.05, 1.0)
		_hens[i].position = Vector3(who.at.x, 0.16 * hop * (0.35 + run), who.at.y)
		_hens[i].rotation = Vector3(0.18 * sin(_time * 11.0 + i), atan2(who.facing.x, who.facing.y), 0.12 * sin(_time * 5.5 + i))
		_hens[i].scale = Vector3(1.0 + 0.08 * hop, 1.08 - 0.10 * hop, 1.0 + 0.08 * hop) * grown * 1.25
		for side: String in ["WingL", "WingR"]:
			(_hens[i].find_child(side) as Node3D).rotation.z = (0.55 + 0.55 * sin(_time * 26.0)) * (1.0 if side == "WingL" else -1.0)


static func move(what: String) -> PenguinMove:
	if what != "write":
		return null
	var m := PenguinMove.new()
	m.to(0.10, {"lift_r": 1.6, "fwd_r": 0.6, "bend": -0.12, "nod": -0.15}, PenguinMove.OUT)
	for i in 3:
		m.to(0.15, {"fwd_r": 1.7, "lift_r": 0.9, "twist": 0.45, "bend": 0.12, "jaw": 0.6, "joy": 1.0})
		m.to(0.15, {"fwd_r": 1.0, "lift_r": 1.7, "twist": -0.35, "bend": 0.05, "jaw": 0.2})
	m.to(0.14, {"lift": 1.8, "fwd": 0.0, "twist": 0.0, "bend": -0.1, "y": 0.15, "jaw": 0.9}, PenguinMove.BACK)
	m.to(0.12, {"y": 0.0}, PenguinMove.IN)
	m.wait(0.15)
	m.rest(0.25)
	return m
