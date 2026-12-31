class_name SlideRush
extends Node3D
## How fast it feels: wind at the wings, then sparks and a burning trail on the ice, then a bang and the penguin is a comet.
## Only looks and sounds: slide.gd says how fast, here is what one sees of it.

## Metres a second where each begins: about 100, 140 and 180 km/h.
const WINDY := 27.8
const HOT := 38.9
const SONIC := 50.0
## Once there it stays, until it is so much slower.
const STAYS := 3.0
## Seconds before the next bang.
const AGAIN := 9.0
## All of them, for the rings of a turbo run.
const HUES: Array[Color] = [Color("#ff4b4b"), Color("#ff9a35"), Color("#ffdf3e"), Color("#5cd868"), Color("#43b0ff"), Color("#9d74ff")]
const RAINBOW: Array[Color] = [Color("#ff5250"), Color("#ffdf3e"), Color("#43b0ff"), Color("#5cd868")]

var ride: Slide
## 0 = nothing, 1 = wind, 2 = sparks, 3 = a comet.
var tier := 0
## How often it has banged.
var booms := 0
## Lines in the air and on the ice: {points: [[place, to the side, age, new line]], life, wide, colors: [core, edge]}.
var _lines: Array[Dictionary] = []
var _mesh := ImmediateMesh.new()
var _comet: MeshInstance3D
var _fire: ShaderMaterial
var _burns := 0.0
var _sparks: CPUParticles3D
var _roar: AudioStreamPlayer
var _way := Vector3.FORWARD
var _before := Vector3.INF
var _wait := 0.0
var _rings: Array[Dictionary] = []


func _ready() -> void:
	for i in 4:  # two on the ice, two at the wings
		_lines.append({"points": [], "life": 0.42 if i < 2 else 0.30, "wide": [0.78, 0.30, 0.07, 0.07][i]})
	var film := StandardMaterial3D.new()
	film.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	film.vertex_color_use_as_albedo = true
	film.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	film.cull_mode = BaseMaterial3D.CULL_DISABLED
	var drawn := MeshInstance3D.new()
	drawn.mesh = _mesh
	drawn.material_override = film
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drawn.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(drawn)
	_fire = ShaderMaterial.new()
	_fire.shader = load("res://assets/shaders/slide_comet.gdshader")
	_comet = MeshInstance3D.new()
	_comet.mesh = _drop()
	_comet.material_override = _fire
	_comet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_comet.hide()
	add_child(_comet)
	_sparks = CPUParticles3D.new()
	_sparks.mesh = Puff.ball(Color("#ffd84a"), 0.05)
	_sparks.amount = 46
	_sparks.lifetime = 0.45
	_sparks.spread = 34.0
	_sparks.gravity = Vector3(0, -14.0, 0)
	_sparks.scale_amount_min = 0.5
	_sparks.scale_amount_max = 1.7
	_sparks.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	_sparks.emission_sphere_radius = 0.25
	_sparks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sparks.emitting = false
	add_child(_sparks)
	_roar = Sounds.loop(self, "slide_rush_loop", -60.0)
	_roar.play()


## 0..1 for whoever wants to know how wild it is: the camera, the wind at the edges of the screen.
static func wild(speed: float) -> float:
	return clampf((speed - 20.0) / 32.0, 0.0, 1.0)


## Once in every frame, after the penguin has moved.
func step(delta: float) -> void:
	var rig := ride._rig
	var moment: SlideMoment = ride.moments.now
	var turbo := moment != null and moment.turbo
	var shot := moment != null and (moment.kind == "cannon" or turbo) and moment.air(ride.moments.q) and ride.runner.visible and ride.speed > 1.0
	var free := ride.state == "run" and ride.deep == null and not ride._diving and (moment != null or ride.kit.carry == "") and ride.runner.visible
	var speed := ride.speed if free else 0.0
	_wait = maxf(0.0, _wait - delta)
	var was := tier
	tier = 0
	for i in 3:
		var from: float = [WINDY, HOT, SONIC][i]
		if speed > (from - STAYS if was > i else from):
			tier = i + 1
	if tier == 3 and was < 3 and not shot and not turbo:
		_bang()
	if shot or turbo and speed > 1.0:
		tier = 3
	var moved := rig.position - _before if _before != Vector3.INF else Vector3.ZERO
	if moved.length() > 9.0:  # carried to another place
		for line in _lines:
			line.points.clear()
	elif moved.length() > 0.02:
		_way = _way.lerp(moved.normalized(), 1.0 - exp(-14.0 * delta)).normalized()
	_before = rig.position
	_draw_lines(delta, shot)
	_burn(delta)
	_move_rings(delta)
	var on_ice := ride.height < 0.35 and not (moment != null and moment.air(ride.moments.q))
	_sparks.emitting = tier >= 2 and on_ice
	_sparks.position = ride._shadow.position - _way * 0.3
	_sparks.direction = (-_way + Vector3.UP * 0.55 - ride._shadow.basis.x.normalized() * ride._swerve * 0.05).normalized()
	_sparks.initial_velocity_min = 3.0
	_sparks.initial_velocity_max = 9.0 if tier < 3 else 13.0
	var loud := clampf((speed - 24.0) / 26.0, 0.0, 1.0)
	_roar.volume_db = lerpf(_roar.volume_db, lerpf(-34.0, -8.0, pow(loud, 0.6)) if loud > 0.0 else -60.0, 1.0 - exp(-5.0 * delta))
	_roar.pitch_scale = 0.85 + 0.4 * loud


## Faster than ever: a bang, rings of air, and everybody cheers.
func _bang() -> void:
	if _wait > 0.0:
		return
	_wait = AGAIN
	booms += 1
	Sounds.play(ride, "slide_sonic", -2.0)
	Sounds.play(ride, "cheer", -9.0, 1.08)
	var spot := ride.track.spot_at(ride.s)
	var signs: bool = not spot.is_empty() and ride.s > float(spot.from) - 110.0  # it has a word of its own, or signs
	if ride.moments.now == null and not ride.dashing() and not signs:  # those have words of their own
		ride._hud.shout("SLIDE_COMET", Color("#ffb14d"), true)
	ride._quake = maxf(ride._quake, 0.45)
	Buzz.go(110)
	ring(Vector3.ZERO, _way, Color("#9fe9ff"), 5.2, 0.55, true)
	ring(Vector3.ZERO, _way, Color("#ffc93c"), 3.4, 0.45, true)
	Puff.burst(ride, ride._rig.position, 34, 80.0, 7.0, Color("#ffffff"), 0.15, 0.7)
	ride.runner.eyes = "happy"
	ride.runner.quack()


## A ring of air that grows and fades. along = it flies with the penguin (then at is from there).
func ring(at: Vector3, way: Vector3, color: Color, big: float, time: float, along := false) -> void:
	var node := MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = 0.78
	torus.outer_radius = 1.0
	torus.rings = 40
	torus.ring_segments = 8
	node.mesh = torus
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color = color
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	_rings.append({"node": node, "look": look, "at": at, "way": way, "big": big, "time": time, "gone": 0.0, "along": along})
	_move_rings(0.0)


func _move_rings(delta: float) -> void:
	for one in _rings.duplicate():
		one.gone += delta
		var t: float = one.gone / one.time
		if t >= 1.0:
			(one.node as Node).queue_free()
			_rings.erase(one)
			continue
		var way: Vector3 = _way if one.along else one.way
		var size: float = lerpf(0.5, one.big, 1.0 - pow(1.0 - t, 2.4))
		(one.node as Node3D).transform = Transform3D(_facing(way) * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3(size, size * 0.5, size)), one.at + (ride._rig.position + way * 1.2 if one.along else Vector3.ZERO))
		(one.look as StandardMaterial3D).albedo_color.a = 0.85 * (1.0 - t * t)


## -z looks along the way.
static func _facing(way: Vector3) -> Basis:
	return Basis.looking_at(way, Vector3.UP if absf(way.y) < 0.95 else Vector3.BACK)


func _burn(delta: float) -> void:
	_burns = move_toward(_burns, 1.0 if tier == 3 else 0.0, delta * (5.0 if tier == 3 else 3.0))
	_comet.visible = _burns > 0.02 and ride.runner.visible
	if not _comet.visible:
		return
	_fire.set_shader_parameter("strong", _burns)
	var size := lerpf(0.5, 1.0, _burns) * (1.35 if ride.gear.has_gear() else 1.0)
	_comet.transform = Transform3D(_facing(_way) * Basis.from_scale(Vector3(size, size, lerpf(0.4, 1.0, _burns))), ride._rig.position)


func _draw_lines(delta: float, shot: bool) -> void:
	var rig := ride._rig
	var ice := ride._shadow.transform.orthonormalized()
	var on_ice := ride.height < 0.35 and ride._shadow.visible
	if _mesh.get_surface_count() > 0:  # nothing to do while a land is loading in the background
		_mesh.clear_surfaces()
	var begun := false
	var eye := ride.camera.global_position
	for i in _lines.size():
		var line := _lines[i]
		var points: Array = line.points
		for point: Array in points:
			point[2] += delta
		while not points.is_empty() and float(points[0][2]) > float(line.life) * (1.7 if points[0][4] else 1.0):
			points.pop_front()
		var on := tier >= 2 and on_ice if i < 2 else tier >= 1
		if on:
			var at := ice.origin + ice.basis.y * (0.02 + 0.015 * i) if i < 2 else rig.transform * Vector3((i * 2 - 5) * 0.46, 0.02, -0.05)
			var side := ice.basis.x if i < 2 else rig.basis.x.normalized().cross(_way).normalized()
			if points.is_empty() or (points[-1][0] as Vector3).distance_to(at) > 0.3:
				points.append([at, side, 0.0, not line.get("was", false), shot])
		line["was"] = on
		var wide: float = line.wide * (1.35 if tier == 3 else 1.0)
		for k in range(1, points.size()):
			if points[k][3]:
				continue
			if not begun:
				_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
				begun = true
			var both: Array = [points[k - 1], points[k]]
			var edges: Array[Vector3] = []
			var colors: Array[Color] = []
			for point: Array in both:
				var life: float = line.life * (1.7 if point[4] else 1.0)
				var left := clampf(1.0 - float(point[2]) / life, 0.0, 1.0)
				var half := wide * (4.0 if point[4] and i >= 2 else 1.0) * (0.35 + 0.65 * left)
				edges.append_array([point[0] - point[1] * half, point[0], point[0] + point[1] * half])
				var color := _color(i, point[4], k)
				color.a *= left * (1.0 if i < 2 else smoothstep(2.0, 6.5, eye.distance_to(point[0])))  # never a wall of colour before the eyes
				colors.append_array([Color(color, 0.0), color, Color(color, 0.0)])  # soft edges
			for corner: int in [0, 1, 3, 3, 1, 4, 1, 2, 4, 4, 2, 5]:
				_mesh.surface_set_color(colors[corner])
				_mesh.surface_add_vertex(edges[corner])
	if begun:
		_mesh.surface_end()


func _color(line: int, shot: bool, _k: int) -> Color:
	if shot and line >= 2:
		return Color(RAINBOW[line - 2].srgb_to_linear(), 0.85)
	match line:
		0:
			return Color(Color("#ff6a12").srgb_to_linear(), 0.95)
		1:
			return Color(Color("#ffe75a").srgb_to_linear(), 1.0)
	return Color(1, 1, 1, 0.75)


## The shape of the fire: a drop round the penguin with a long tail, -z in front.
static func _drop() -> ArrayMesh:
	var rows: Array[Vector2] = [Vector2(-1.15, 0.02), Vector2(-1.05, 0.34), Vector2(-0.75, 0.62), Vector2(-0.25, 0.80), Vector2(0.35, 0.86), Vector2(1.0, 0.80), Vector2(1.8, 0.62), Vector2(2.7, 0.38), Vector2(3.5, 0.10)]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	const AROUND := 24
	for row in rows.size():
		for k in AROUND + 1:
			var a := TAU * k / AROUND
			tool.set_uv(Vector2(float(k) / AROUND, float(row) / (rows.size() - 1)))
			tool.add_vertex(Vector3(cos(a) * rows[row].y, sin(a) * rows[row].y, rows[row].x))
	for row in rows.size() - 1:
		for k in AROUND:
			var p := row * (AROUND + 1) + k
			for i: int in [p, p + AROUND + 1, p + 1, p + 1, p + AROUND + 1, p + AROUND + 2]:
				tool.add_index(i)
	tool.generate_normals()
	return tool.commit()
