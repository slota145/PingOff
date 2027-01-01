class_name SeaWorld
extends Node3D
## Water, sky, light and islands of the open sea. The weather changes slowly on the way from one sea to another.

## deep, shallow, foam, haze (also the horizon), top, middle, cloud, shade, light, sun (colour), ambient; numbers: energy, own light, disc, stars, aurora, glow
const LOOKS: Dictionary[String, Dictionary] = {
	"sunny": {"deep": Color("#1580ae"), "shallow": Color("#3fc8c6"), "foam": Color("#f2ffff"), "haze": Color("#bfe6f8"), "top": Color("#3b9ce2"), "middle": Color("#7cc8f3"), "cloud": Color("#ffffff"),
		"shade": Color("#cfe4f5"), "light": Color("#fff6d8"), "sun": Color("#fff1d6"), "ambient": Color("#c2def6"), "energy": 0.80, "own": 0.62, "disc": 0.35, "stars": 0.0, "aurora": 0.0, "glow": 0.0},
	"ice": {"deep": Color("#1f5f8c"), "shallow": Color("#58b4c4"), "foam": Color("#f4fdff"), "haze": Color("#9fd0dc"), "top": Color("#1c4574"), "middle": Color("#4a93ab"), "cloud": Color("#d3e8f0"),
		"shade": Color("#8fb9cc"), "light": Color("#e6fbff"), "sun": Color("#dcecff"), "ambient": Color("#aacbe8"), "energy": 0.62, "own": 0.66, "disc": 0.1, "stars": 0.7, "aurora": 1.0, "glow": 0.06},
	"sunset": {"deep": Color("#5f62a8"), "shallow": Color("#e79a94"), "foam": Color("#fff3e2"), "haze": Color("#ffcf9a"), "top": Color("#9a72b8"), "middle": Color("#f3a58e"), "cloud": Color("#ffdcc0"),
		"shade": Color("#dc94a0"), "light": Color("#ffe9a0"), "sun": Color("#ffc48a"), "ambient": Color("#e8b8c4"), "energy": 0.78, "own": 0.58, "disc": 1.0, "stars": 0.0, "aurora": 0.0, "glow": 0.0},
	"night": {"deep": Color("#152f6e"), "shallow": Color("#2a88a8"), "foam": Color("#a6fff2"), "haze": Color("#3a4c94"), "top": Color("#141643"), "middle": Color("#29307a"), "cloud": Color("#4e5aa2"),
		"shade": Color("#353f82"), "light": Color("#eef8ff"), "sun": Color("#a9c4ff"), "ambient": Color("#8194dc"), "energy": 0.60, "own": 0.80, "disc": 1.0, "stars": 1.0, "aurora": 0.0, "glow": 0.75},
	"storm": {"deep": Color("#1b5068"), "shallow": Color("#4a9c9c"), "foam": Color("#f2fbff"), "haze": Color("#8aa3b2"), "top": Color("#3c4d66"), "middle": Color("#637c90"), "cloud": Color("#74889a"),
		"shade": Color("#4a5a6c"), "light": Color("#dfe8f2"), "sun": Color("#d6e2f0"), "ambient": Color("#a6bcd4"), "energy": 0.52, "own": 0.70, "disc": 0.0, "stars": 0.0, "aurora": 0.0, "glow": 0.05},
}
const FAR := 330.0
const SIMPLE := 105.0

var clock := 0.0
var shadows := true:
	set(value):
		shadows = value
		if sun:
			sun.shadow_enabled = value
var environment: Environment
var sun: DirectionalLight3D
var water: MeshInstance3D
var sea: ShaderMaterial
## The same for all ribbons behind ships.
var wake: ShaderMaterial
## The same for all sails.
var cloth: ShaderMaterial
## More of it with pictures (sea_look.gd).
var cloths: Array[ShaderMaterial] = []
## Rain, lightning and the dark cloud of a storm.
var gale: SeaGale
var _gloom := 0.0
var now: Dictionary = {}
var _sky: MeshInstance3D
var _air: ShaderMaterial
var _spins: Array[Node3D] = []
var _flags: Array[ShaderMaterial] = []


func build() -> void:
	sea = _shader("sea_water")
	wake = _shader("sea_wake")
	cloth = _shader("sea_sail")
	_air = _shader("sea_sky")
	_air.render_priority = -100  # behind everything that one sees through: rain, the far cloud, a rainbow
	if ResourceLoader.exists("res://assets/models/sea/shore.png"):
		sea.set_shader_parameter("shore", load("res://assets/models/sea/shore.png"))
		wake.set_shader_parameter("shore", load("res://assets/models/sea/shore.png"))
	var e := SeaChart.EDGE
	SeaWaves.storm.w = 0.0
	for look: ShaderMaterial in [sea, wake]:
		look.set_shader_parameter("edge", Vector4(e.position.x, e.position.y, e.size.x, e.size.y))
	water = MeshInstance3D.new()
	water.mesh = _net()
	water.material_override = sea
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water.custom_aabb = AABB(Vector3(-900, -9, -900), Vector3(1800, 18, 1800))
	add_child(water)
	gale = SeaGale.new()
	add_child(gale)
	gale.build()
	_place_all()
	_light()
	show_weather(Vector2(SeaChart.START.x, SeaChart.START.y))


func _shader(file: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/%s.gdshader" % file)
	return look


## Rings round the camera: narrow ones near, wide ones far away.
static func _net() -> ArrayMesh:
	var sides := 72
	var points := PackedVector3Array([Vector3.ZERO])
	var r := 1.3
	var rings := 0
	while r < 880.0:
		for i in sides:
			var a := TAU * (i + 0.5 * (rings % 2)) / sides
			points.append(Vector3(cos(a) * r, 0, sin(a) * r))
		r += maxf(1.3, r * 0.115)
		rings += 1
	var order := PackedInt32Array()
	for i in sides:
		order.append_array([0, 1 + i, 1 + (i + 1) % sides])
	for k in rings - 1:
		for i in sides:
			var a := 1 + k * sides + i
			var b := 1 + k * sides + (i + 1) % sides
			var c := a + sides
			var d := b + sides
			if k % 2 == 0:
				order.append_array([a, c, b, b, c, d])
			else:
				order.append_array([a, c, d, a, d, b])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = order
	var up := PackedVector3Array()
	up.resize(points.size())
	up.fill(Vector3.UP)
	arrays[Mesh.ARRAY_NORMAL] = up
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## The ship is taken away with its cloth.
func forget_cloths() -> void:
	cloths.clear()


func _place_all() -> void:
	for id: String in SeaChart.PLACES:
		var place: Dictionary = SeaChart.PLACES[id]
		if not SeaKit.has(place.model):
			continue
		var node := SeaKit.model(place.model)
		node.name = id
		node.position = Vector3(place.at.x, 0, place.at.y)
		node.rotation.y = place.yaw
		add_child(node)
		var twin := node.find_child("Low", true, false) != null
		for part: GeometryInstance3D in node.find_children("*", "GeometryInstance3D", true, false):
			var what := str(part.name)
			if what.begins_with("Low"):
				part.visibility_range_begin = SIMPLE
				part.visibility_range_end = FAR + 90.0
			else:
				part.visibility_range_end = SIMPLE if twin and not what.begins_with("Glow") and not what.begins_with("Spin") else FAR + 90.0
			if not what.begins_with("Near"):
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if what.begins_with("Spin"):
				_spins.append(part)
			elif what.begins_with("Flag"):
				var look := _shader("flutter")
				look.set_shader_parameter("grow", Vector3.FORWARD)
				look.set_shader_parameter("way", Vector3.RIGHT)
				look.set_shader_parameter("high", 0.12)
				part.material_override = look
				_flags.append(look)


func flag_look() -> ShaderMaterial:
	var look := _shader("flutter")
	look.set_shader_parameter("grow", Vector3.FORWARD)
	look.set_shader_parameter("way", Vector3.RIGHT)
	look.set_shader_parameter("high", 0.16)
	_flags.append(look)
	return look


func _light() -> void:
	_sky = MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 800.0
	ball.height = 1600.0
	ball.radial_segments = 32
	ball.rings = 16
	_sky.mesh = ball
	_sky.material_override = _air
	_sky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_sky)
	environment = Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.fog_enabled = true
	environment.fog_mode = Environment.FOG_MODE_DEPTH
	environment.fog_density = 0.9
	environment.fog_depth_begin = 90.0
	environment.fog_depth_end = FAR + 110.0
	environment.fog_depth_curve = 1.0
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)
	sun = DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.75, 0)
	sun.light_specular = 0.4
	sun.shadow_enabled = shadows
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 60.0
	sun.directional_shadow_fade_start = 0.7
	sun.shadow_opacity = 0.55
	sun.shadow_blur = 1.3
	add_child(sun)


## Ashore the camera is near: finer shadows.
func near_shadows(on: bool) -> void:
	sun.directional_shadow_max_distance = 32.0 if on else 60.0


## Colours of this place.
func show_weather(here: Vector2) -> void:
	var parts := SeaChart.weather(here)
	var next: Dictionary = (LOOKS["sunny"] as Dictionary).duplicate()
	for one in parts:
		if parts[one] > 0.0:
			for key: String in next:
				next[key] = lerp(next[key], LOOKS[one][key], parts[one])
	_gloom = gloom(here)
	for key: String in next:
		next[key] = lerp(next[key], LOOKS["storm"][key], _gloom)
	if next == now:
		return
	now = next
	for key: String in ["deep", "shallow", "foam", "haze", "glow"]:
		sea.set_shader_parameter(key, now[key])
	wake.set_shader_parameter("foam", now.foam)
	for key: String in ["top", "middle", "cloud", "shade", "light", "disc", "stars", "aurora"]:
		_air.set_shader_parameter(key, now[key])
	_air.set_shader_parameter("horizon", now.haze)
	environment.background_color = now.haze
	environment.fog_light_color = now.haze
	environment.ambient_light_color = now.ambient
	var plain := RenderingServer.get_current_rendering_method() == "gl_compatibility"  # it adds light in another way
	environment.ambient_light_energy = float(now.own) * (0.72 if plain else 1.0)
	sun.light_color = now.sun
	sun.light_energy = float(now.energy) * (0.45 if plain else 1.0)


## How dark it is here because of a storm.
static func gloom(here: Vector2) -> float:
	var s := SeaWaves.storm
	return s.w * smoothstep(1.15, 0.45, here.distance_to(Vector2(s.x, s.y)) / s.z)


## eye: where the camera is.
func move(delta: float, eye: Vector3) -> void:
	clock = fmod(clock + delta, 3600.0)
	water.position = Vector3(snappedf(eye.x, 1.3), 0, snappedf(eye.z, 1.3))
	_sky.position = eye * Vector3(1, 0, 1)
	for look: ShaderMaterial in [sea, wake, _air]:
		look.set_shader_parameter("clock", clock)
	for look: ShaderMaterial in [sea, wake]:
		look.set_shader_parameter("storm", SeaWaves.storm)
		look.set_shader_parameter("storm_way", SeaWaves.way)
		look.set_shader_parameter("whirl", SeaWaves.whirl)
	cloth.set_shader_parameter("time", clock)
	cloth.set_shader_parameter("gale", _gloom)
	for one in cloths:
		one.set_shader_parameter("time", clock)
		one.set_shader_parameter("gale", _gloom)
	gale.move(delta, eye, clock, _gloom, now.haze)
	_air.set_shader_parameter("flash", gale.flash)
	for flag in _flags:
		flag.set_shader_parameter("time", clock)
	for one in _spins:
		one.rotate_y(delta * 0.5)
