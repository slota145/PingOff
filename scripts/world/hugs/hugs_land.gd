class_name HugsLand
extends Node3D
## The picture of a land of the hug game: the endless ground, the things of hugs_field.gd round the player (one MultiMesh for every part of a model, nothing is made or
## freed during the game), its light and weather. build() once, then frame() with the place of the penguin.

const FILE := "res://assets/models/hugs/%s.glb"
## How far from the penguin things are shown: to the sides, up the screen (away), down the screen (towards the player).
const SIDE := 25.0
const FAR := 16.0
const NEAR := 9.5
## A thing in front of the penguin may be so high for every metre it stands nearer to the camera (which looks down at 55 degrees); higher ones sink.
const SIGHT := 1.4
const ROOM := 40

## ground: base, patches, grain, marks, kind (hugs_ground.gdshader); sun, how strong; light from everywhere, how strong; weather and its colour.
const MOODS: Dictionary[String, Dictionary] = {
	"meadow": {"ground": ["#cfe2f6", "#b5d1ef", "#ffffff", "#9fc2e6", 0], "sun": "#fff2dc", "sunny": 0.80, "air": "#bcd6ff", "airy": 0.68, "weather": "snow", "flakes": "#ffffff"},
	"fair": {"ground": ["#cbd7f4", "#a9bbe8", "#f4f7ff", "#9db1e2", 0], "sun": "#d8dcff", "sunny": 0.66, "air": "#b4beee", "airy": 0.70, "weather": "snow", "flakes": "#e6ecff"},
	"candy": {"ground": ["#ffd0df", "#fbb9d0", "#fff4f8", "#ffffff", 1], "sun": "#fff0e4", "sunny": 0.78, "air": "#ffd0e4", "airy": 0.66, "weather": "sugar", "flakes": "#fffafd"},
	"beach": {"ground": ["#fbe2a6", "#f1cd86", "#fff6d8", "#e2b56c", 2], "sun": "#fff0cf", "sunny": 0.84, "air": "#c4d8ff", "airy": 0.62, "weather": "", "flakes": "#ffffff"},
	"room": {"ground": ["#a9dcda", "#95cfce", "#c8f0ec", "#88c3c4", 3], "sun": "#fff2de", "sunny": 0.76, "air": "#d2e0ff", "airy": 0.62, "weather": "", "flakes": "#ffffff"},
	"moon": {"ground": ["#b4b9c4", "#9fa5b3", "#e2e6ee", "#8b91a2", 4], "sun": "#fbf6ff", "sunny": 0.84, "air": "#a4add4", "airy": 0.56, "weather": "stars", "flakes": "#dfe8ff"},
}
## Pools of warm light on the snow of the fair: thing -> [x, z, radius].
const GLOWS: Dictionary[String, Array] = {
	"fair_lamps": [Vector3(-2.5, 0.25, 2.3), Vector3(2.5, 0.25, 2.3)], "fair_stall_red": [Vector3(0, 1.3, 2.3)], "fair_stall_blue": [Vector3(0, 1.3, 2.3)], "fair_stall_wood": [Vector3(0, 1.3, 2.3)],
	"fair_carousel": [Vector3(0, 0.4, 4.2)],
}


## One node of a model, drawn for all the things of its kind at once.
class Part:
	var many: MultiMesh
	var points := PackedFloat32Array()
	var base: Transform3D
	var spins := false


class Thing:
	var id: String
	var at: Vector2
	var turned: Basis
	var tall: float
	var wide: float
	var down := 0.0
	var goal := 0.0


var field: HugsField
var sun: DirectionalLight3D
var env: Environment
var _parts: Dictionary[String, Array] = {}
var _cells: Dictionary[Vector2i, Array] = {}
var _now: Dictionary[String, Array] = {}
var _tall: Array[Thing] = []
var _dirty: Dictionary[String, bool] = {}
var _where := Vector2(INF, INF)
var _ground: MeshInstance3D
var _weather: CPUParticles3D
var _glow: Part
var _time := 0.0


func build(from: HugsField) -> void:
	field = from
	for id in HugsField.kinds_of(field.land):
		_know(id)
	if field.land == "fair":
		_glow = _part(_disc(), Transform3D.IDENTITY, false)
	_make_ground()
	_make_weather()
	_light()
	frame(Vector2.ZERO, 0.0)


func _know(id: String) -> void:
	var out := []
	var model: Node3D = (load(FILE % id) as PackedScene).instantiate()
	KartWorld.painted(model)
	var low: bool = float(HugsField.KINDS[id].tall) < 0.3
	for piece: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var at := piece.transform
		var up := piece.get_parent() as Node3D
		while up and up != model:
			at = up.transform * at
			up = up.get_parent() as Node3D
		var part := _part(piece.mesh, at, not low and not str(piece.name).begins_with("Lamp") and not str(piece.name).contains("Lamp"))
		part.spins = str(piece.name).begins_with("Spin")
		out.append(part)
	model.free()
	_parts[id] = out
	_now[id] = []


func _part(mesh: Mesh, at: Transform3D, shadow: bool) -> Part:
	var part := Part.new()
	part.base = at
	part.many = MultiMesh.new()
	part.many.transform_format = MultiMesh.TRANSFORM_3D
	part.many.mesh = mesh
	part.many.instance_count = ROOM
	part.many.visible_instance_count = 0
	part.points.resize(ROOM * 12)
	var node := MultiMeshInstance3D.new()
	node.multimesh = part.many
	node.custom_aabb = AABB(Vector3(-1e5, -10, -1e5), Vector3(2e5, 30, 2e5))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return part


## A round pool of light that fades to its edge.
func _disc() -> ArrayMesh:
	var points := PackedVector3Array([Vector3.ZERO])
	var colors := PackedColorArray([Color(1.0, 0.74, 0.08, 0.50)])
	var index := PackedInt32Array()
	for ring in 2:
		for i in 20:
			var a := TAU * i / 20.0
			points.append(Vector3(sin(a), 0, cos(a)) * (0.5 if ring == 0 else 1.0))
			colors.append(Color(1.0, 0.72, 0.08, 0.26 if ring == 0 else 0.0))
	for i in 20:
		var j := (i + 1) % 20
		index.append_array([0, 1 + j, 1 + i, 1 + i, 1 + j, 21 + j, 1 + i, 21 + j, 21 + i])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	look.vertex_color_use_as_albedo = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.disable_fog = true
	mesh.surface_set_material(0, look)
	return mesh


func _make_ground() -> void:
	var colors: Array = MOODS[field.land].ground
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/hugs_ground.gdshader")
	for i in 4:
		look.set_shader_parameter(["base", "patch_color", "grain", "mark"][i], Color(colors[i] as String))
	look.set_shader_parameter("kind", colors[4])
	var plane := PlaneMesh.new()
	plane.size = Vector2(110, 90)
	plane.material = look
	_ground = MeshInstance3D.new()
	_ground.mesh = plane
	_ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ground)


func _make_weather() -> void:
	var kind: String = MOODS[field.land].weather
	if kind == "":
		return
	_weather = CPUParticles3D.new()
	_weather.mesh = Puff.ball(Color(MOODS[field.land].flakes as String), 0.05 if kind == "snow" else 0.035)
	_weather.amount = 60 if kind == "snow" else 26
	_weather.lifetime = 5.0
	_weather.preprocess = 5.0
	_weather.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_weather.emission_box_extents = Vector3(17, 0.5, 11)
	_weather.direction = Vector3.DOWN if kind == "snow" else Vector3.UP
	_weather.spread = 25.0
	_weather.gravity = Vector3(0.1, -0.15, 0.05) if kind == "snow" else Vector3.ZERO
	_weather.initial_velocity_min = 0.9 if kind == "snow" else 0.1
	_weather.initial_velocity_max = 1.5 if kind == "snow" else 0.4
	_weather.scale_amount_min = 0.5
	_weather.scale_amount_max = 1.2
	if kind != "snow":  # they glimmer
		var curve := Curve.new()
		for p: Vector2 in [Vector2(0, 0), Vector2(0.3, 1), Vector2(0.5, 0.35), Vector2(0.7, 1), Vector2(1, 0)]:
			curve.add_point(p)
		_weather.scale_amount_curve = curve
	_weather.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_weather)


## The light comes last: see ShaderWarm.
func _light() -> void:
	var mood := MOODS[field.land]
	sun = DirectionalLight3D.new()
	sun.rotation = Vector3(-0.98, 0.62, 0)
	sun.light_color = Color(mood.sun as String)
	sun.light_energy = mood.sunny
	sun.light_specular = 0.25
	sun.shadow_enabled = Game.shadows()
	sun.shadow_opacity = 0.60
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 34.0
	add_child(sun)
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color((mood.ground as Array)[1] as String)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(mood.air as String)
	env.ambient_light_energy = mood.airy
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)


## at: where the penguin is.
func frame(at: Vector2, delta: float) -> void:
	_time += delta
	if at.distance_squared_to(_where) > 1.0:
		_look_round(at)
	_ground.position = Vector3(at.x, 0, at.y - 6.0)
	if _weather:
		_weather.position = Vector3(at.x, 5.5 if MOODS[field.land].weather == "snow" else 0.5, at.y - 2.0)
	for one in _tall:
		var z := one.at.y - at.y
		one.goal = 0.0
		if z > 0.1 and absf(one.at.x - at.x) < one.wide * 0.8 + 0.45:
			var left := maxf(0.3, (z - 0.4 - (1.7 if one.id == "fair_carousel" else 0.25)) * SIGHT)
			one.goal = clampf(1.0 - left / one.tall, 0.0, 1.0)
		if one.down != one.goal:
			one.down = move_toward(one.down, one.goal, delta * 2.5)
			_dirty[one.id] = true
	for id in _parts:
		if _dirty.get(id, false):
			_dirty[id] = false
			for part: Part in _parts[id]:
				if not part.spins:
					_write(part, _now[id])
	if field.land == "fair":
		for part: Part in _parts["fair_carousel"]:
			if part.spins:
				_write(part, _now["fair_carousel"])


## Gathers what stands near enough.
func _look_round(at: Vector2) -> void:
	_where = at
	for id in _now:
		_now[id].clear()
		_dirty[id] = true
	_tall.clear()
	var from := HugsField.cell_at(at - Vector2(SIDE, FAR))
	var to := HugsField.cell_at(at + Vector2(SIDE, NEAR))
	for x in range(from.x, to.x + 1):
		for y in range(from.y, to.y + 1):
			var cell := Vector2i(x, y)
			if not _cells.has(cell):
				_cells[cell] = _read(cell)
			for one: Thing in _cells[cell]:
				var far := one.at - at
				if absf(far.x) > SIDE or far.y < -FAR - one.wide or far.y > NEAR or (_now[one.id] as Array).size() >= ROOM:
					one.down = 0.0
					continue
				_now[one.id].append(one)
				if one.tall > 1.3:
					_tall.append(one)
	if _glow:
		_shine()


func _read(cell: Vector2i) -> Array:
	var out := []
	for data: Dictionary in field.things(cell):
		var one := Thing.new()
		one.id = data.id
		one.at = data.at
		one.turned = Basis(Vector3.UP, data.turn).scaled(Vector3.ONE * float(data.size))
		one.tall = float(HugsField.KINDS[one.id].tall) * float(data.size)
		one.wide = float(HugsField.KINDS[one.id].wide) * float(data.size)
		out.append(one)
	return out


func _write(part: Part, list: Array) -> void:
	var k := 0
	var base := part.base
	if part.spins:
		base = Transform3D(Basis(Vector3.UP, _time * 0.5), Vector3.ZERO) * base
	for one: Thing in list:
		_point(part, k, Transform3D(one.turned, Vector3(one.at.x, -one.tall * one.down, one.at.y)) * base)
		k += 1
	part.many.visible_instance_count = k
	if k > 0:
		part.many.buffer = part.points


func _point(part: Part, k: int, t: Transform3D) -> void:
	k *= 12
	var p := part.points
	p[k] = t.basis.x.x
	p[k + 1] = t.basis.y.x
	p[k + 2] = t.basis.z.x
	p[k + 3] = t.origin.x
	p[k + 4] = t.basis.x.y
	p[k + 5] = t.basis.y.y
	p[k + 6] = t.basis.z.y
	p[k + 7] = t.origin.y
	p[k + 8] = t.basis.x.z
	p[k + 9] = t.basis.y.z
	p[k + 10] = t.basis.z.z
	p[k + 11] = t.origin.z
	part.points = p


func _shine() -> void:
	var k := 0
	for id in GLOWS:
		for one: Thing in _now.get(id, []):
			for spot: Vector3 in GLOWS[id]:
				if k < ROOM:
					var at := one.turned * Vector3(spot.x, 0, spot.y)
					_point(_glow, k, Transform3D(Basis.from_scale(Vector3(spot.z, 1, spot.z)), Vector3(one.at.x + at.x, 0.03 + 0.002 * k, one.at.y + at.z)))
					k += 1
	_glow.many.visible_instance_count = k
	if k > 0:
		_glow.many.buffer = _glow.points
