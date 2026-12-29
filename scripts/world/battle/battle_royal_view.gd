class_name BattleRoyalView
extends Node3D
## What one sees of the last penguin game (battle_royal.gd): crates, stars that jump out of them, the snowstorm that comes nearer.

const GOLD := Color("#ffd23c")

var royal: BattleRoyal
var effects: BattleEffects
## How deep the player is in the storm, 0..1 (battle_marks.gd covers the edge of the screen with snow).
var deep := 0.0
var _crates: MultiMesh
var _stars: MultiMesh
var _halos: MultiMesh
var _sheets: Array[ShaderMaterial] = []
var _wall: MeshInstance3D
var _flakes: CPUParticles3D
var _time := 0.0
var _bite := 0.0


func setup(rules: BattleRoyal, effects_: BattleEffects) -> void:
	royal = rules
	effects = effects_
	effects.learn(["crate_open", "crate_knock", "power_up", "storm_comes", "snow_hit"])
	_crates = _many(BattleMeshes._merge(BattleModel.make("royal_crate")), royal.crates.size(), true)
	_stars = _many(BattleMeshes._merge(BattleModel.make("star")), BattleRoyal.STARS)
	_halos = _many(BattleMeshes.disc(0.60, 0.18, 24), BattleRoyal.STARS, false, BattleMeshes.film(Color(1.0, 0.80, 0.16, 0.95)))
	for one: Array in [[0.16, 0.85], [2.3, 0.42]]:  # on the ground, where it is exact, and over the heads
		var plane := PlaneMesh.new()
		plane.size = Vector2(90, 80)
		_sheet(plane, one[1], 0.0).position.y = one[0]
	_wall = _sheet(_ring(), 0.8, 1.0)
	_flakes = CPUParticles3D.new()
	var ball := Puff.ball(Color.WHITE, 0.07)
	_flakes.mesh = ball
	_flakes.amount = 60
	_flakes.lifetime = 0.9
	_flakes.emitting = false
	_flakes.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_flakes.emission_box_extents = Vector3(9, 2, 6)
	_flakes.direction = Vector3(-1, -0.25, 0.3)
	_flakes.spread = 8.0
	_flakes.gravity = Vector3.ZERO
	_flakes.initial_velocity_min = 11.0
	_flakes.initial_velocity_max = 17.0
	_flakes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_flakes)
	royal.crate_hit.connect(_on_hit)
	royal.crate_broken.connect(_on_broken)
	royal.star_taken.connect(_on_taken)
	_draw_all()


func _many(mesh: Mesh, most: int, shadow := false, look: Material = null) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = mesh
	many.instance_count = most
	many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = look
	if not shadow:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-30, -1, -24), Vector3(60, 8, 48))
	add_child(node)
	return many


func _sheet(mesh: Mesh, strong: float, wall: float) -> MeshInstance3D:
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/battle_storm.gdshader")
	look.set_shader_parameter("middle", royal.middle)
	look.set_shader_parameter("strong", strong)
	look.set_shader_parameter("wall", wall)
	look.render_priority = 3
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	_sheets.append(look)
	return node


## A standing ring, radius 1, 1 high; UV.y = 1 at its foot.
static func _ring() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 64:
		var a := Vector3(cos(i * TAU / 64.0), 0, sin(i * TAU / 64.0))
		var b := Vector3(cos((i + 1) * TAU / 64.0), 0, sin((i + 1) * TAU / 64.0))
		for one: Array in [[a, 1.0], [b, 1.0], [b, 0.0], [a, 1.0], [b, 0.0], [a, 0.0]]:
			tool.set_uv(Vector2(0, one[1]))
			tool.set_normal(Vector3.UP)
			tool.add_vertex((one[0] as Vector3) + Vector3(0, 1.0 - float(one[1]), 0))
	return tool.commit()


func _process(delta: float) -> void:
	if royal == null or royal.battle == null:  # the round has been closed
		return
	_time += delta
	_draw_all()
	var me := royal.battle.fighters[0]
	var out := not royal.inside(me.at) and me.playing() and not royal.battle.over
	deep = move_toward(deep, 1.0 if out else 0.0, delta * 3.0)
	effects.windy = deep
	_flakes.emitting = out
	_flakes.position = Vector3(me.at.x + 4.0, 2.0, me.at.y)
	_bite -= delta
	if out and _bite <= 0.0:
		_bite = 0.8
		effects.sound("snow_hit", -12.0, 1.3)


func _draw_all() -> void:
	var shown := 0
	for crate in royal.crates:
		if not crate.alive:
			continue
		var t := crate.shaken
		var shake := 0.22 * exp(-6.0 * t) * sin(t * 38.0)
		var size := 1.0 + 0.12 * exp(-7.0 * t)
		_crates.set_instance_transform(shown, Transform3D(Basis(Vector3.UP, crate.turn) * Basis(Vector3.BACK, shake) * Basis.from_scale(Vector3.ONE * size), Vector3(crate.at.x, 0, crate.at.y)))
		shown += 1
	_crates.visible_instance_count = shown
	shown = 0
	for star in royal.stars:
		if not star.alive:
			continue
		var t := minf(1.0, star.age / 0.5)
		var at := star.from.lerp(star.at, t)
		var high := 0.62 + sin(t * PI) * 1.7 + 0.10 * sin(_time * 3.5 + star.number)
		var size := 1.35 * (0.4 + 0.6 * t)
		_stars.set_instance_transform(shown, Transform3D(Basis(Vector3.RIGHT, -0.5) * Basis(Vector3.UP, 0.75 * sin(_time * 2.6 + star.number)) * Basis.from_scale(Vector3.ONE * size), Vector3(at.x, high, at.y)))
		_halos.set_instance_transform(shown, Transform3D(Basis.from_scale(Vector3.ONE * (0.62 + 0.09 * sin(_time * 5.0 + star.number)) * t + Vector3.ONE * 0.01), Vector3(at.x, 0.06, at.y)))
		shown += 1
	_stars.visible_instance_count = shown
	_halos.visible_instance_count = shown
	var radius := royal.radius()
	for look in _sheets:
		look.set_shader_parameter("radius", radius)
		look.set_shader_parameter("clock", _time)
	_wall.visible = radius > 0.1
	_wall.position = Vector3(royal.middle.x, 0.0, royal.middle.y)
	_wall.scale = Vector3(maxf(radius, 0.1), 2.3, maxf(radius, 0.1))


func _near(at: Vector2) -> float:
	return -minf(12.0, at.distance_to(royal.battle.fighters[0].at) * 0.9)


func _on_hit(crate: BattleRoyal.Crate) -> void:
	effects.puff(Vector3(crate.at.x, 0.9, crate.at.y), Color("#c98a4b"), 0.07, 3.0, 0.45)
	effects.sound("crate_knock", -8.0 + _near(crate.at), randf_range(0.92, 1.1))


func _on_broken(crate: BattleRoyal.Crate) -> void:
	effects.puff(Vector3(crate.at.x, 0.6, crate.at.y), Color("#c98a4b"), 0.15, 5.5, 0.7, true, 80.0)
	effects.puff(Vector3(crate.at.x, 0.9, crate.at.y), GOLD, 0.08, 4.5, 0.7, true, 70.0)
	effects.ring(crate.at, 1.9, GOLD, 0.4)
	effects.sound("crate_open", -6.0 + _near(crate.at), randf_range(0.95, 1.08))


func _on_taken(star: BattleRoyal.Star, who: BattleFighter) -> void:
	effects.puff(Vector3(star.at.x, 1.0, star.at.y), GOLD, 0.07, 3.6, 0.5, who.index == 0, 75.0)
	if who.team == 0:
		effects.ring(who.at, 1.5, GOLD, 0.4)
	if who.index == 0:
		effects.sound("power_up", -5.0, 1.0 + 0.06 * mini(who.power - 1, BattleRoyal.MOST), 20)
		Buzz.go(18)
	else:
		effects.sound("power_up", -15.0 + _near(who.at), 0.9, 120)
