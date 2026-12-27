extends BattleKit
## The alchemist: a flask with a surprise. The next one floats over his head: green = sticky glue, pink = bubbles, blue = ice.
## And a cauldron boils over: a rainbow jumps out of it and rains down in all colours.

const THROW := {"snow": 8.0, "speed": 4.1, "load": 2.2, "pause": 0.45, "range": 7.6, "aim": "spot", "throw": [{"do": "own", "fly": 9.5}]}
const FLASKS: Array[Dictionary] = [
	{"way": "lob", "look": "alchemist_green", "fly": 9.5, "size": 0.32, "damage": 1.2, "splash": 1.25, "slow": 1.0, "leave": {"radius": 1.55, "seconds": 3.2, "damage": 0.3, "stick": 1.0, "look": "alchemist_glue"}},
	{"way": "lob", "look": "alchemist_pink", "fly": 9.5, "size": 0.32, "damage": 1.2, "splash": 1.25, "push": 5.0},
	{"way": "lob", "look": "alchemist_blue", "fly": 9.5, "size": 0.32, "damage": 1.2, "splash": 1.25, "freeze": 0.7, "leave": {"radius": 1.55, "seconds": 3.0, "slip": 0.5, "look": "alchemist_ice"}}]
const BUBBLE := {"look": "alchemist_bubble", "fly": 4.6, "size": 0.32, "damage": 0.75, "push": 6.0, "slow": 0.6}
const STAR := {"need": 11.0, "aim": "spot", "reach": 6.5, "long": 1.9, "blocks": [{"do": "own", "pot": true},
	{"do": "rain", "at": 0.6, "times": 14, "every": 0.1, "area": 2.0, "shot": {"look": "alchemist_drop", "fly": 9.5, "size": 0.32, "damage": 0.8, "splash": 1.0, "slow": 0.5, "fall": true}},
	{"do": "zone", "at": 1.0, "radius": 2.3, "seconds": 3.0, "damage": 0.3, "heal": 0.7, "look": "alchemist_rainbow"}]}
const LOOKS := {"alchemist_green": ["alchemist_green", 0.27, "tumble", ["#ffffff"]], "alchemist_pink": ["alchemist_pink", 0.27, "tumble", ["#ffffff"]],
	"alchemist_blue": ["alchemist_blue", 0.27, "tumble", ["#ffffff"]], "alchemist_bubble": ["soapbubble", 0.5, "face", ["#ff9adf", "#ffc6ee"]],
	"alchemist_drop": ["", 0.3, "square", ["#ff5d6c", "#ffa43c", "#ffe14d", "#62dc6a", "#4db4ff", "#b983ff"]]}
const POOLS := {"alchemist_glue": Color(0.36, 0.86, 0.20, 0.78), "alchemist_ice": Color(0.45, 0.80, 1.0, 0.72), "alchemist_rainbow": Color(1.0, 1.0, 1.0, 0.02)}
const SPLATS := {"alchemist_green": [Color("#7cf04e"), "alchemist_pop", -8.0, 0.8], "alchemist_pink": [Color("#ff8fd2"), "alchemist_pop", -8.0, 1.25],
	"alchemist_blue": [Color("#8fd6ff"), "alchemist_pop", -8.0, 1.0], "alchemist_bubble": [Color("#ffc6ee"), "", 0.0, 1.0], "alchemist_drop": [Color("#ffe9a8"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["alchemist_pop", "alchemist_pot"]
const STAR_SOUND: Array = ["alchemist_pot", -3.0, 1.0]
const STAR_MOVE := "stir"
const LONG := 2.6

var _next := 0
var _age := 99.0
var _to := Vector2.ZERO
var _from := Vector2.ZERO
var _flasks: Array[Node3D] = []
var _new := 0.0
var _shown := -1
var _pot: Node3D
var _bow: MeshInstance3D
var _pool: MeshInstance3D
var _bubbles: CPUParticles3D
var _time := 0.0


# --- the rules ---

func begin() -> void:
	_next = battle.random.randi() % 3


func act(what: Dictionary, _turn: int) -> void:
	if what.has("pot"):
		_age = 0.0
		var side := me.show_way.orthogonal()
		_from = battle.arena.keep(me.at + me.show_way * 0.95 + side * (0.35 if side.y > 0.0 else -0.35), 0.5)
		_to = battle.arena.keep_in(me.at + me.show_way * me.show_far, 0.5)
		return
	battle._lob(me, me.at + me.show_way * me.show_far, FLASKS[_next])
	_next = (_next + 1 + battle.random.randi() % 2) % 3  # never the same twice


func fallen() -> void:
	_age = 99.0


func step(delta: float) -> void:
	_age += delta


## The pink one: six bubbles float away and bump whoever they meet.
func burst(shot: BattleShot) -> void:
	if shot.look != "alchemist_pink":
		return
	var at := shot.at
	var near := 0
	for who in battle.fighters:
		if who.at.distance_to(at) < shot.splash:
			near |= 1 << who.index
	for i in 6:
		var out := Vector2.from_angle(i * TAU / 6.0 + 0.3)
		var bubble := battle._shoot(me, BUBBLE, at + out * 0.3, out * 4.6, 0.75)
		bubble.marks = near


# --- the pictures ---

static func mesh(look: String) -> Mesh:
	if look != "alchemist_drop":
		return null
	var ball := SphereMesh.new()  # a drop of paint with a pointed top
	ball.radius = 0.3
	ball.height = 0.6
	ball.radial_segments = 20
	ball.rings = 10
	var tip := CylinderMesh.new()
	tip.top_radius = 0.0
	tip.bottom_radius = 0.255
	tip.height = 0.42
	tip.radial_segments = 20
	tip.rings = 1
	return BattleMeshes.put_together([[ball, Vector3.ZERO, Vector3.ONE, Color("#f2f2f2")], [tip, Vector3(0, 0.36, 0), Vector3.ONE, Color("#f2f2f2")], [BattleMeshes._ball(0.075), Vector3(-0.10, 0.10, 0.255), Vector3(0.8, 1.4, 0.5), Color.WHITE]] as Array[Array])


func ready() -> void:
	for what in FLASKS:
		_flasks.append(prop(what.look))
	_pot = prop("alchemist_cauldron")
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/battle_rainbow.gdshader")
	_bow = piece(BattleShows._arch_mesh(), look)
	_bow.custom_aabb = AABB(Vector3(-1, 0, 0), Vector3(2, 3, 1))
	_pool = piece(KitBits.rings([Color("#b06dff"), Color("#4aa8ff"), Color("#5cd868"), Color("#ffe14a"), Color("#ff9f3d"), Color("#ff5b70")]), BattleMeshes.film(Color(1, 1, 1, 0.8)))
	_bubbles = KitBits.trail(field, "alchemist_drop", 26, 0.75, 0.8, -5.0)
	_bubbles.emission_sphere_radius = 0.35
	_bubbles.initial_velocity_min = 2.0
	_bubbles.initial_velocity_max = 3.8
	_bubbles.spread = 40.0
	var green := BattleMeshes.paint()
	green.albedo_color = Color("#7bf04c")
	_bubbles.material_override = green


func show(delta: float) -> void:
	_time += delta
	_new += delta
	if _shown != _next:
		_shown = _next
		_new = 0.0
	var on := me.playing() and not battle.over
	for i in 3:
		_flasks[i].visible = on and i == _next and actor.visible and _age > LONG
	if on:  # the next one waits over his head
		var ready_ := clampf((_new - 0.25) * 4.0, 0.0, 1.0)
		_flasks[_next].position = Vector3(me.at.x + 0.36, 2.12 + 0.07 * sin(_time * 3.5), me.at.y)
		_flasks[_next].rotation = Vector3(-0.35, 0.3 * sin(_time * 2.0), 0.18 * sin(_time * 3.0))
		_flasks[_next].scale = Vector3.ONE * maxf(0.01, ready_ + 0.3 * sin(ready_ * PI)) * 1.0
	var left := LONG - _age
	on = on and left > 0.0
	_pot.visible = on
	_bubbles.emitting = on and left > 0.5
	_bow.visible = on and _age > 0.4
	var dry := 4.0 - _age  # the puddle stays longer than the pot
	_pool.visible = _age > 1.0 and dry > 0.0 and not battle.over
	if _pool.visible:
		var wide := 2.3 * minf(1.0, (_age - 1.0) * 4.0) * minf(1.0, dry * 3.0)
		_pool.position = Vector3(_to.x, 0.07, _to.y)
		_pool.scale = Vector3(maxf(wide, 0.01), 1, maxf(wide, 0.01))
		_pool.rotation.y += delta * 1.2
	if not on:
		return
	var size := KitBits.pop(_age, left)
	var shake := 0.05 * sin(_time * 33.0) * smoothstep(0.0, 0.4, _age)
	_pot.position = Vector3(_from.x, 0.05 * absf(sin(_time * 18.0)), _from.y)
	_pot.rotation = Vector3(shake, 0.4, -shake)
	_pot.scale = Vector3(1.0 + shake, 1.0 - shake, 1.0 + shake) * size * 1.05
	_bubbles.position = Vector3(_from.x, 1.0, _from.y)
	if _bow.visible:
		var way := _to - _from
		var t := (_age - 0.4) / 0.6
		_bow.position = Vector3(_from.x, 0.85, _from.y)
		_bow.basis = Basis(Vector3.UP, atan2(way.x, way.y)) * Basis.from_scale(Vector3(0.95, 0.95, maxf(0.1, way.length())))
		var look := _bow.material_override as ShaderMaterial
		look.set_shader_parameter("grown", clampf(t, 0.02, 1.0))
		look.set_shader_parameter("gone", clampf(t - 2.0, 0.0, 1.0))


static func move(what: String) -> PenguinMove:
	if what != "stir":
		return null
	var m := PenguinMove.new()
	m.to(0.12, {"fwd": 1.4, "lift": 0.8, "bend": 0.16, "nod": 0.15, "joy": 1.0}, PenguinMove.OUT)
	for i in 3:
		m.to(0.13, {"twist": 0.35, "fwd_r": 1.8, "fwd_l": 1.0})
		m.to(0.13, {"twist": -0.35, "fwd_r": 1.0, "fwd_l": 1.8})
	m.to(0.14, {"twist": 0.0, "bend": -0.18, "nod": -0.3, "lift": 1.9, "fwd": 0.0, "jaw": 1.0, "y": 0.2}, PenguinMove.BACK)
	m.to(0.14, {"y": 0.0}, PenguinMove.IN)
	m.wait(0.7)
	m.rest(0.25)
	return m
