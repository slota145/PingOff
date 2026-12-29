class_name KartWorld
extends Node3D
## The world of a kart track with everything that lives in it: model and numbers from assets/models/kart/world_<id>.glb and .json, sky, sun, fog, fans and moving
## things. Models are built with tools/blender/kart_road.py. Names of nodes, in any world:
## Part0.. (cast shadows) and Low0.. (the same pieces, simpler, from SIMPLE metres on), Ground0.. , Far, Glow (no shadows), Spin* (turns round y), Bob* (floats up and down), Sway* (nods gently), Cloth* (flutters),
## Late* (hidden until the last lap begins, then they pop up; their pivot is where they grow from),
## Drive<Path><number> (follows a closed path, several one behind the other), Sea, Lava. Materials glow* shine by themselves.
## json: sky {top, horizon, ground}, sun {color, energy, yaw, pitch}, ambient {color, energy}, fog {color, density, begin, end} (at will), seats [x, y, z, yaw],
## paths {Path: {points: [[x, y, z], ...], speed: metres per second, gap: metres between two of them}}, bubbles (at will: they rise round the camera), sea or lava {deep, shallow, foam} (lava without colours: the shader
## of the volcano), spin / bob / sway {node: speed} (at will), fans: own light 0..1, dust: colour behind the wheels, road: name of the ground for sounds.

const FILE := "res://assets/models/kart/world_%s"
const FAN := "res://assets/models/football/fan.glb"
const SHADERS := "res://assets/shaders/"
const HOME := "town"
## Things without shadows of their own.
const FLAT: Array[String] = ["Late", "Ground", "Far", "Glow", "Sea", "Lava", "Cloth", "Low", "Glass"]
## From this distance to its middle a piece is drawn in its simple version.
const SIMPLE := 84.0
## How long the wave runs once through all the stands and how fast the joy goes by (per second).
const WAVE := 3.0
const CALM := 0.22

## 0 = the audience sways gently, 1 = it jumps wildly. The game sets it, it goes down by itself.
var joy := 0.0
## Set before build(): real shadows of the sun.
var shadows := true
## What was read from the json.
var data: Dictionary = {}
var id := ""

## "night" or "dusk": another sky, moon or evening sun; set before build().
var sky := ""
const SKIES: Dictionary[String, Dictionary] = {
	"night": {"sky": {"top": "#0a1140", "horizon": "#3a4fae", "ground": "#26387c"}, "ambient": {"color": "#7f97f0", "energy": 0.50}, "sun": {"color": "#b9cdff", "energy": 0.42, "pitch": -0.85}, "fog": "#2b3c8c"},
	"dusk": {"sky": {"top": "#5a4bb0", "horizon": "#ffb27a", "ground": "#e58a7c"}, "ambient": {"color": "#e3b4d8", "energy": 0.52}, "sun": {"color": "#ffb066", "energy": 0.80, "pitch": -0.42}, "fog": "#f5a688"}}

var environment: Environment
var _bubbles: CPUParticles3D
var sun: DirectionalLight3D
var _fans: ShaderMaterial
var _flags: Array[ShaderMaterial] = []
var _time := 0.0
var _beat := 0.0
var _front := -1.0
var _late: Array[Node3D] = []


## One thing that turns, floats or nods.
class Mover:
	var node: Node3D
	var kind := ""
	var at: Transform3D
	var speed := 1.0
	var own := 0.0


## A row of things that follow a path.
class Convoy:
	var nodes: Array[Node3D] = []
	var points := PackedVector3Array()
	var ends := PackedFloat32Array()  # metres from the start to the end of every piece
	var long := 0.0
	var speed := 5.0
	var gap := 4.0

	func at(gone: float) -> Vector3:
		var s := fposmod(gone, long)
		var k := ends.bsearch(s)
		k = mini(k, ends.size() - 1)
		var from := ends[k - 1] if k > 0 else 0.0
		return points[k].lerp(points[(k + 1) % points.size()], (s - from) / maxf(ends[k] - from, 0.001))


var _movers: Array[Mover] = []
var _convoys: Array[Convoy] = []


static func exists(which: String) -> bool:
	return ResourceLoader.exists(FILE % which + ".glb") and FileAccess.file_exists(FILE % which + ".json")


## Call it for every model painted with coloured points (karts, gates, presents...): surfaces called glow* shine by themselves.
## The materials are shared, so this costs nothing the second time.
static func painted(model: Node) -> void:
	FootballStadium.painted(model)
	if RenderingServer.get_current_rendering_method() != "gl_compatibility":
		return
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if part.mesh is ArrayMesh:
			part.mesh = _plain(part.mesh as ArrayMesh)


## Phones without Vulkan: that renderer takes the coloured points as they are, so they have to be sRGB there.
static func _plain(mesh: ArrayMesh) -> ArrayMesh:
	if mesh.has_meta("plain"):
		return mesh.get_meta("plain")
	var out := ArrayMesh.new()
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		if arrays[Mesh.ARRAY_COLOR] != null:
			var points: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
			for k in points.size():
				points[k] = points[k].linear_to_srgb()
			arrays[Mesh.ARRAY_COLOR] = points
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		out.surface_set_material(i, mesh.surface_get_material(i))
	mesh.set_meta("plain", out)
	return out


## An arena of the balloon battle: assets/models/kart/arena_<id>.glb, numbers in arenas.json; the nodes have the same names.
func build_arena(arena: KartArena) -> void:
	id = "arena_" + arena.id
	data = arena.data
	var model: Node3D = (load("res://assets/models/kart/%s.glb" % id) as PackedScene).instantiate()
	add_child(model)
	painted(model)
	for part: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false):
		for flat in FLAT:
			if part.name.begins_with(flat):
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_make_glass(model)
	_fill_sea(model)
	if data.has("bubbles"):
		_make_bubbles()
	_find_movers(model)
	_find_convoys(model)
	_hang_cloth(model)
	_air()


func build(which: String) -> void:
	id = which if exists(which) else HOME
	if not exists(id):
		push_warning("No kart world: %s" % id)
		return
	data = JSON.parse_string(FileAccess.get_file_as_string(FILE % id + ".json"))
	var model: Node3D = (load(FILE % id + ".glb") as PackedScene).instantiate()
	add_child(model)
	painted(model)
	for part: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false):
		for flat in FLAT:
			if part.name.begins_with(flat):
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if part.name.begins_with("Part") and model.has_node("Low" + str(part.name).trim_prefix("Part")):
			part.visibility_range_end = SIMPLE
		elif part.name.begins_with("Low"):
			part.visibility_range_begin = SIMPLE
	_make_glass(model)
	for node: Node3D in model.find_children("Late*", "Node3D", true, false):
		node.hide()
		_late.append(node)
	_fill_sea(model)
	if data.has("bubbles"):
		_make_bubbles()
	_find_movers(model)
	_find_convoys(model)
	_hang_cloth(model)
	_seat_fans()
	_air()  # last: see ShaderWarm


func _process(delta: float) -> void:
	_time += delta
	joy = clampf(joy, 0.0, 1.0)
	_beat = fmod(_beat + delta * (2.4 + 6.6 * joy), TAU * 100.0)
	for flag in _flags:
		flag.set_shader_parameter("time", _time)
	if _fans:
		if _front >= 0.0:
			_front += delta / WAVE * 1.2
			if _front > 1.15:
				_front = -1.0
			_fans.set_shader_parameter("front", _front)
		_fans.set_shader_parameter("beat", _beat)
		_fans.set_shader_parameter("joy", joy)
	joy = move_toward(joy, 0.0, delta * CALM)
	for one in _movers:
		var t := _time * one.speed + one.own
		match one.kind:
			"Spin":
				one.node.transform = one.at.rotated_local(Vector3.UP, fmod(t * 0.5, TAU))
			"Bob":
				one.node.position = one.at.origin + Vector3.UP * sin(t * 1.3) * 0.45
			"Sway":
				one.node.transform = one.at.rotated_local(Vector3.BACK, sin(t * 1.1) * 0.035).rotated_local(Vector3.RIGHT, sin(t * 0.7 + 1.0) * 0.02)
	if _bubbles:
		var eye := get_viewport().get_camera_3d()
		if eye:
			_bubbles.global_position = eye.global_position - eye.global_basis.z * 15.0 - Vector3.UP * 3.0
	for row in _convoys:
		for i in row.nodes.size():
			var gone := _time * row.speed - i * row.gap
			var here := row.at(gone)
			var way := row.at(gone + 0.8) - row.at(gone - 0.8)
			row.nodes[i].position = here
			if way.length_squared() > 0.0001:
				row.nodes[i].rotation = Vector3(-atan2(way.y, Vector2(way.x, way.z).length()), atan2(way.x, way.z), 0)


## A wave runs through the stands once.
func wave() -> void:
	_front = 0.0


## The last lap: what was hidden pops up, the sky gets deeper.
func finale() -> void:
	wave()
	for i in _late.size():
		var node := _late[i]
		var size := node.scale
		node.scale = size * 0.02
		node.show()
		node.create_tween().tween_property(node, "scale", size, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(0.12 * i)


## Under the sea bubbles rise everywhere round the one who looks.
func _make_bubbles() -> void:
	_bubbles = CPUParticles3D.new()
	_bubbles.name = "Bubbles"
	_bubbles.mesh = Puff.ball(Color("#d4f8ff"), 0.13)
	_bubbles.amount = 34
	_bubbles.lifetime = 4.0
	_bubbles.preprocess = 4.0
	_bubbles.local_coords = false
	_bubbles.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_bubbles.emission_box_extents = Vector3(17, 1.5, 17)
	_bubbles.direction = Vector3.UP
	_bubbles.spread = 14.0
	_bubbles.gravity = Vector3(0, 0.5, 0)
	_bubbles.initial_velocity_min = 0.8
	_bubbles.initial_velocity_max = 2.2
	_bubbles.scale_amount_min = 0.35
	_bubbles.scale_amount_max = 1.5
	_bubbles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_bubbles)


func _fill_sea(model: Node3D) -> void:
	for what: String in ["Sea", "Lava"]:
		var colors: Dictionary = data.get(what.to_lower(), {})
		var look: ShaderMaterial = null
		for sea: MeshInstance3D in model.find_children(what + "*", "MeshInstance3D", true, false):
			if look == null:
				look = _shader("lava.gdshader" if what == "Lava" and colors.is_empty() else "water.gdshader")
				for part: String in colors:
					look.set_shader_parameter(part, Color(str(colors[part])))
			sea.material_override = look


## Light that falls through the water, bridges of glass.
func _make_glass(model: Node3D) -> void:
	for tube: MeshInstance3D in model.find_children("Glass*", "MeshInstance3D", true, false):
		var clear := StandardMaterial3D.new()
		clear.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		clear.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		clear.vertex_color_use_as_albedo = true
		clear.albedo_color = Color(1, 1, 1, 0.24)
		tube.material_override = clear


func _find_movers(model: Node3D) -> void:
	for kind: String in ["Spin", "Bob", "Sway"]:
		var speeds: Dictionary = data.get(kind.to_lower(), {})
		for node: Node3D in model.find_children(kind + "*", "Node3D", true, false):
			var one := Mover.new()
			one.node = node
			one.kind = kind
			one.at = node.transform
			one.speed = float(speeds.get(str(node.name), 1.0))
			one.own = _movers.size() * 1.7
			_movers.append(one)


func _find_convoys(model: Node3D) -> void:
	var paths: Dictionary = data.get("paths", {})
	for key: String in paths:
		var path: Dictionary = paths[key]
		var row := Convoy.new()
		row.speed = float(path.get("speed", 5.0))
		row.gap = float(path.get("gap", 4.0))
		for p: Array in path.get("points", []):
			row.points.append(Vector3(p[0], p[1], p[2]))
		for i in row.points.size():
			row.long += row.points[i].distance_to(row.points[(i + 1) % row.points.size()])
			row.ends.append(row.long)
		var i := 0
		while true:
			var node := model.find_child("Drive%s%d" % [key, i], true, false) as Node3D
			if node == null:
				break
			row.nodes.append(node)
			i += 1
		if row.long > 0.1 and not row.nodes.is_empty():
			_convoys.append(row)


## The cloth grows from its pivot: a flag to the side, a string of little flags downwards.
func _hang_cloth(model: Node3D) -> void:
	var looks: Dictionary[Mesh, ShaderMaterial] = {}
	for cloth: MeshInstance3D in model.find_children("Cloth*", "MeshInstance3D", true, false):
		if not looks.has(cloth.mesh):
			var box := cloth.mesh.get_aabb()
			var ends := box.position + box.end
			var grow := Vector3.ZERO
			grow[ends.abs().max_axis_index()] = signf(ends[ends.abs().max_axis_index()])
			var way := Vector3.ZERO
			way[box.size.min_axis_index()] = 1.0
			if way.abs() == grow.abs() or absf(way.y) > 0.5:
				way = Vector3.BACK if absf(grow.z) < 0.5 else Vector3.RIGHT
			var look := _shader("flutter.gdshader")
			look.set_shader_parameter("grow", grow)
			look.set_shader_parameter("way", way)
			look.set_shader_parameter("high", 0.12)
			looks[cloth.mesh] = look
			_flags.append(look)
		cloth.material_override = looks[cloth.mesh]
		cloth.extra_cull_margin = 0.5


## The same little penguins as in the football stadiums. Every stand is an own group, so that the engine skips those behind the player.
func _seat_fans() -> void:
	var seats: Array = data.get("seats", [])
	if seats.is_empty() or not ResourceLoader.exists(FAN):
		return
	var scene: Node = (load(FAN) as PackedScene).instantiate()
	var mesh := (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	scene.free()
	_fans = _shader("football_fan.gdshader")
	_fans.set_shader_parameter("light", float(data.get("fans", 0.10)))
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 7
	var stands: Array[Array] = []
	for seat: Array in seats:
		var home: Array = []
		for stand in stands:
			if Vector2(float(stand[0][0]) - float(seat[0]), float(stand[0][2]) - float(seat[2])).length() < 34.0:
				home = stand
				break
		if home.is_empty():
			stands.append(home)
		home.append(seat)
	for k in stands.size():
		var stand := stands[k]
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true
		many.use_custom_data = true
		many.mesh = mesh
		many.instance_count = stand.size()
		for i in stand.size():
			var seat: Array = stand[i]
			var size := rnd.randf_range(0.92, 1.18) * float(data.get("fan_size", 1.0))
			var turn := Basis(Vector3.UP, float(seat[3]) + rnd.randf_range(-0.2, 0.2)).scaled(Vector3.ONE * size)
			many.set_instance_transform(i, Transform3D(turn, Vector3(seat[0], seat[1], seat[2])))
			many.set_instance_color(i, Color.WHITE)
			var coat: int = [0, 1, 0, 2, 3, 0, 4, 1, 2, 0][rnd.randi() % 10]
			many.set_instance_custom_data(i, Color(coat + 8.0 * (i % 2), rnd.randf(), (k + float(i) / stand.size()) / stands.size(), rnd.randf()))
		var crowd := MultiMeshInstance3D.new()
		crowd.name = "Fans%d" % k
		crowd.multimesh = many
		crowd.material_override = _fans
		crowd.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		crowd.extra_cull_margin = 1.0
		crowd.visibility_range_end = 72.0
		add_child(crowd)


## The numbers of the world by night: its own fog stays as thick as it was.
func _darken() -> void:
	var new_ := SKIES[sky]
	data.sky = new_.sky
	data.ambient = new_.ambient
	data.sun = (data.get("sun", {}) as Dictionary).merged(new_.sun, true)
	data.dust = "#" + Color(str(data.get("dust", "#f4fbff"))).lerp(Color(str(new_.fog)), 0.5).to_html(false)
	if data.has("fog") and not (data.fog as Dictionary).is_empty():
		data.fog = (data.fog as Dictionary).merged({"color": new_.fog}, true)
	if sky == "night":
		data.fans = 0.0


func _stars() -> void:
	var luck := RandomNumberGenerator.new()
	luck.seed = 7
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 240:
		var way := Vector3.UP.rotated(Vector3.RIGHT, luck.randf_range(0.2, 1.42)).rotated(Vector3.UP, luck.randf() * TAU)
		var side := way.cross(Vector3.UP).normalized()
		var up := side.cross(way)
		var big := luck.randf_range(0.7, 1.9) if i % 9 else 3.2
		var color := Color("#fff6cf").lerp(Color("#bfe0ff"), luck.randf())
		for k: int in [0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]:  # two thin diamonds, crossed
			var a := k % 4 * PI / 2
			var far := 1.0 if (k % 2 == 0) == (k < 4) else 0.28
			tool.set_color(color)
			tool.add_vertex(way * 480.0 + (side * cos(a) + up * sin(a)) * big * far)
	var moon := Vector3(-0.42, 0.40, 0.81).normalized()
	var right := moon.cross(Vector3.UP).normalized()
	var top := right.cross(moon)
	for layer: Array in [[31.0, Color("#6f86d8"), 0.0, 0.0], [25.0, Color("#fff2c0"), 0.0, 1.0], [5.0, Color("#eed99a"), 9.0, 2.0], [3.5, Color("#eed99a"), -10.0, 2.0]]:
		for i in 28:
			for one: float in [-1.0, float(i), float(i + 1)]:
				var off := Vector2(layer[2], float(layer[2]) * 0.6) + (Vector2.ZERO if one < 0.0 else Vector2.from_angle(one * TAU / 28) * float(layer[0]))
				tool.set_color(layer[1])
				tool.add_vertex(moon * (470.0 - float(layer[3]) * 2.0) + right * off.x + top * off.y)
	var node := MeshInstance3D.new()
	node.mesh = tool.commit()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var film := StandardMaterial3D.new()
	film.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	film.vertex_color_use_as_albedo = true
	film.vertex_color_is_srgb = true
	film.cull_mode = BaseMaterial3D.CULL_DISABLED
	film.disable_fog = true
	node.material_override = film
	add_child(node)


func _air() -> void:
	if sky != "":
		_darken()
	if sky == "night":
		_stars()
	var above: Dictionary = data.get("sky", {})
	var ambient: Dictionary = data.get("ambient", {})
	var light: Dictionary = data.get("sun", {})
	var look := ProceduralSkyMaterial.new()
	look.sky_top_color = Color(str(above.get("top", "#5aa9ea")))
	look.sky_horizon_color = Color(str(above.get("horizon", "#d6ecfb")))
	look.ground_horizon_color = look.sky_horizon_color
	look.ground_bottom_color = Color(str(above.get("ground", "#cfe6f8")))
	look.sky_curve = 0.12
	look.ground_curve = 0.1
	look.sun_angle_max = 0.0
	look.sun_curve = 0.0001
	look.use_debanding = false
	environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = Sky.new()
	environment.sky.sky_material = look
	environment.sky.radiance_size = Sky.RADIANCE_SIZE_64
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(str(ambient.get("color", "#c4dcfa")))
	environment.ambient_light_energy = float(ambient.get("energy", 0.6))
	var fog: Dictionary = data.get("fog", {})
	if not fog.is_empty():
		environment.fog_enabled = true
		environment.fog_mode = Environment.FOG_MODE_DEPTH
		environment.fog_light_color = Color(str(fog.get("color", above.get("horizon", "#d6ecfb"))))
		environment.fog_density = float(fog.get("density", 0.4))
		environment.fog_depth_begin = float(fog.get("begin", 40.0))
		environment.fog_depth_end = float(fog.get("end", 220.0))
		environment.fog_depth_curve = 1.0
		environment.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)
	sun = DirectionalLight3D.new()
	sun.light_color = Color(str(light.get("color", "#fff1dc")))
	sun.light_energy = float(light.get("energy", 0.75))
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":  # it adds light in another way: snow would be plain white
		sun.light_energy *= 0.4
		environment.ambient_light_energy *= 0.72
	sun.rotation = Vector3(-absf(float(light.get("pitch", -0.95))), float(light.get("yaw", 0.6)), 0)
	sun.light_specular = 0.35
	sun.shadow_enabled = shadows
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 48.0
	sun.directional_shadow_fade_start = 0.7
	sun.shadow_opacity = 0.62
	sun.shadow_blur = 1.4
	add_child(sun)


func _shader(file: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load(SHADERS + file)
	return look
