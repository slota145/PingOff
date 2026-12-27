class_name FootballStadium
extends Node3D
## A football stadium with everything that lives in it: the model and the numbers from assets/models/football/stadium_<id>.glb and .json, sky, sun, flags,
## the audience, the nets, the confetti. Works for every stadium that keeps to the names: NetLeft, NetRight, Cloth*, materials glow*.
## json: seats and cannons [x, y, z, yaw], sky, sun, ambient; at will "aurora": true (curtains in the sky and their light on the ice) and "fans": own light 0..1.

const FILE := "res://assets/models/football/stadium_%s"
const FAN := "res://assets/models/football/fan.glb"
const SHADERS := "res://assets/shaders/"
const CONFETTI: Array[Color] = [Color("#ff5a5f"), Color("#ffd23f"), Color("#3fa7ff"), Color("#4fd07a"), Color("#ff8fd0"), Color("#b18cff")]
## How long the wave runs once around the stands and how fast the joy goes by (per second).
const WAVE := 2.6
const CALM := 0.22

## 0 = the audience sways gently, 1 = it jumps wildly. The game sets it, it goes down by itself.
var joy := 0.0
## Set before build(): real shadows of the sun.
var shadows := true
## What was read from the json.
var data: Dictionary = {}
var id := ""

var environment: Environment
var sun: DirectionalLight3D
var _fans: ShaderMaterial
var _flags: Array[ShaderMaterial] = []
var _nets: Array[ShaderMaterial] = [null, null]
var _hits: Array[float] = [9.0, 9.0]
var _powers: Array[float] = [0.0, 0.0]
var _cannons: Array[CPUParticles3D] = []
var _time := 0.0
var _beat := 0.0
var _front := -1.0


static func exists(which: String) -> bool:
	return ResourceLoader.exists(FILE % which + ".glb") and FileAccess.file_exists(FILE % which + ".json")


## Call it for every model of assets/models/football/ that is not part of a stadium (gift, cup, bumper...): turns on the painted points; surfaces called glow*
## shine by themselves. The materials are shared, so this costs nothing the second time.
static func painted(model: Node) -> void:
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for k in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(k) as BaseMaterial3D
			if look == null:
				continue
			if part.mesh is ArrayMesh and (part.mesh as ArrayMesh).surface_get_format(k) & Mesh.ARRAY_FORMAT_COLOR:
				look.vertex_color_use_as_albedo = true
			if look.resource_name.begins_with("glow") and not look.emission_enabled:
				look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED


func build(which: String) -> void:
	id = which if exists(which) else "snow"
	if not exists(id):
		push_warning("No football stadium: %s" % id)
		return
	data = JSON.parse_string(FileAccess.get_file_as_string(FILE % id + ".json"))
	var model: Node3D = (load(FILE % id + ".glb") as PackedScene).instantiate()
	add_child(model)
	painted(model)
	_fill_sea(model)
	for flat: String in ["Ground", "Far", "Sea"]:
		var part := model.find_child(flat, true, false) as GeometryInstance3D
		if part:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_hang_nets(model)
	_hang_flags(model)
	_seat_fans()
	_load_cannons()
	_air()  # last: see ShaderWarm
	if data.get("aurora", false):
		_aurora()


func _process(delta: float) -> void:
	_time += delta
	joy = clampf(joy, 0.0, 1.0)
	_beat = fmod(_beat + delta * (2.4 + 6.6 * joy), TAU * 100.0)
	for flag in _flags:
		flag.set_shader_parameter("time", _time)
		flag.set_shader_parameter("wind", joy * 0.5)
	if _fans:
		if _front >= 0.0:
			_front += delta / WAVE * 1.2
			if _front > 1.15:
				_front = -1.0
			_fans.set_shader_parameter("front", _front)
		_fans.set_shader_parameter("beat", _beat)
		_fans.set_shader_parameter("joy", joy)
	joy = move_toward(joy, 0.0, delta * CALM)
	for i in 2:
		if _hits[i] < 3.0:
			_hits[i] += delta
			var t := _hits[i]
			if _nets[i]:
				var swing := cos(t * 8.5) * exp(-t * 2.4) * smoothstep(0.0, 0.05, t) if t < 3.0 else 0.0
				_nets[i].set_shader_parameter("push", _powers[i] * swing)
				_nets[i].set_shader_parameter("shiver", _powers[i] * exp(-t * 2.2) if t < 3.0 else 0.0)


## A wave runs through the stands once, from the left goal along the back to the right one.
func wave() -> void:
	_front = 0.0


## The ball hits the net at this place (of the stadium) with a power 0..1.
func bulge(left: bool, at: Vector3, power: float) -> void:
	var i := 0 if left else 1
	_hits[i] = 0.0
	_powers[i] = clampf(power, 0.0, 1.0) * 0.75
	if _nets[i]:
		_nets[i].set_shader_parameter("at", at - Vector3(-FootballPitch.LONG if left else FootballPitch.LONG, 0, 0))


## The cannons at this end fire once.
func confetti(left: bool) -> void:
	for cannon in _cannons:
		if (cannon.position.x < 0.0) == left:
			cannon.visible = true
			cannon.restart()


func _air() -> void:
	var sky: Dictionary = data.get("sky", {})
	var ambient: Dictionary = data.get("ambient", {})
	var light: Dictionary = data.get("sun", {})
	var look := ProceduralSkyMaterial.new()
	look.sky_top_color = Color(str(sky.get("top", "#5aa9ea")))
	look.sky_horizon_color = Color(str(sky.get("horizon", "#d6ecfb")))
	look.ground_horizon_color = look.sky_horizon_color
	look.ground_bottom_color = Color(str(sky.get("ground", "#cfe6f8")))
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
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)
	sun = DirectionalLight3D.new()
	sun.light_color = Color(str(light.get("color", "#fff1dc")))
	sun.light_energy = float(light.get("energy", 0.75))
	sun.rotation = Vector3(-absf(_angle(light.get("pitch", -0.95), PI / 2)), _angle(light.get("yaw", 0.6), TAU), 0)
	sun.light_specular = 0.35
	sun.shadow_enabled = shadows
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 42.0
	sun.shadow_opacity = 0.62
	sun.shadow_blur = 1.4
	add_child(sun)


## Radians, also when the file has degrees.
static func _angle(value: float, most: float) -> float:
	return deg_to_rad(value) if absf(value) > most + 0.01 else value


func _shader(file: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load(SHADERS + file)
	return look


func _fill_sea(model: Node3D) -> void:
	var sea := model.find_child("Sea", true, false) as MeshInstance3D
	if sea == null:
		return
	var look := _shader("water.gdshader")
	var colors: Dictionary = data.get("sea", {})
	for part: String in colors:
		look.set_shader_parameter(part, Color(str(colors[part])))
	sea.material_override = look


func _hang_nets(model: Node3D) -> void:
	for i in 2:
		var net := model.find_child(["NetLeft", "NetRight"][i], true, false) as MeshInstance3D
		if net == null:
			continue
		var look := _shader("football_net.gdshader")
		var old := net.get_active_material(0) as BaseMaterial3D
		if old:
			look.set_shader_parameter("tint", old.albedo_color)
			if old.albedo_texture:
				look.set_shader_parameter("picture", old.albedo_texture)
				look.set_shader_parameter("cut", old.alpha_scissor_threshold if old.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR else 0.5)
		net.material_override = look
		net.extra_cull_margin = 1.0
		_nets[i] = look


## Flags with the same mesh are drawn at once. The cloth grows from its pivot: a pennant to the side, a string of little flags downwards.
func _hang_flags(model: Node3D) -> void:
	var same: Dictionary[Mesh, Array] = {}
	for cloth: MeshInstance3D in model.find_children("Cloth*", "MeshInstance3D", true, false):
		if not same.has(cloth.mesh):
			same[cloth.mesh] = []
		same[cloth.mesh].append(cloth)
	for mesh: Mesh in same:
		var box := mesh.get_aabb()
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
		_flags.append(look)
		var clothes: Array = same[mesh]
		if clothes.size() == 1:
			(clothes[0] as MeshInstance3D).material_override = look
			continue
		var many := MultiMeshInstance3D.new()
		many.multimesh = MultiMesh.new()
		many.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		many.multimesh.use_colors = true
		many.multimesh.mesh = mesh
		many.multimesh.instance_count = clothes.size()
		for i in clothes.size():
			var cloth: MeshInstance3D = clothes[i]
			many.multimesh.set_instance_transform(i, _place(cloth, model))
			many.multimesh.set_instance_color(i, Color.WHITE)
			cloth.free()
		many.material_override = look
		add_child(many)


static func _place(node: Node3D, top: Node3D) -> Transform3D:
	var at := node.transform
	var over := node.get_parent() as Node3D
	while over and over != top:
		at = over.transform * at
		over = over.get_parent() as Node3D
	return at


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
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = mesh
	many.instance_count = seats.size()
	for i in seats.size():
		var seat: Array = seats[i]
		var size := rnd.randf_range(0.80, 1.04)
		var turn := Basis(Vector3.UP, _angle(seat[3], TAU) + rnd.randf_range(-0.2, 0.2)).scaled(Vector3.ONE * size)
		many.set_instance_transform(i, Transform3D(turn, Vector3(seat[0], seat[1], seat[2])))
		many.set_instance_color(i, Color.WHITE)
		var coat: int = [0, 1, 0, 2, 3, 0, 4, 1, 2, 0][rnd.randi() % 10]
		many.set_instance_custom_data(i, Color(coat + 8.0 * (i % 2), rnd.randf(), clampf((float(seat[0]) + 18.0) / 36.0, 0.0, 1.0), rnd.randf()))
	var crowd := MultiMeshInstance3D.new()
	crowd.name = "Fans"
	crowd.multimesh = many
	crowd.material_override = _fans
	crowd.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	crowd.extra_cull_margin = 1.0
	add_child(crowd)


func _load_cannons() -> void:
	var paper := QuadMesh.new()
	paper.size = Vector2(0.13, 0.24)
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	paper.material = look
	var colors := Gradient.new()
	colors.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	colors.offsets = PackedFloat32Array(range(CONFETTI.size()).map(func(k: int) -> float: return float(k) / CONFETTI.size()))
	colors.colors = PackedColorArray(CONFETTI)
	var shrink := Curve.new()
	shrink.add_point(Vector2(0, 1))
	shrink.add_point(Vector2(0.8, 1))
	shrink.add_point(Vector2(1, 0))
	for place: Array in data.get("cannons", []):
		var burst := CPUParticles3D.new()
		burst.emitting = false
		burst.one_shot = true
		burst.amount = 80
		burst.lifetime = 3.4
		burst.explosiveness = 0.94
		burst.mesh = paper
		burst.position = Vector3(place[0], place[1], place[2])
		var to := Vector3(-signf(place[0]) * 7.0, 0, -float(place[2])).normalized()
		burst.direction = (to * 0.75 + Vector3.UP).normalized()
		burst.spread = 24.0
		burst.gravity = Vector3(0, -5.2, 0)
		burst.initial_velocity_min = 7.0
		burst.initial_velocity_max = 13.5
		burst.damping_min = 1.2
		burst.damping_max = 2.6
		burst.particle_flag_rotate_y = true
		burst.angle_min = -180.0
		burst.angle_max = 180.0
		burst.angular_velocity_min = -420.0
		burst.angular_velocity_max = 420.0
		burst.scale_amount_min = 0.7
		burst.scale_amount_max = 1.25
		burst.scale_amount_curve = shrink
		burst.color_initial_ramp = colors
		burst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		burst.visible = false
		burst.finished.connect(burst.hide)
		add_child(burst)
		_cannons.append(burst)


func _aurora() -> void:
	# from, to (degrees, 0 = behind the back stands), folds, foot and height (metres), colours
	var bands: Array[Array] = [[-120.0, -10.0, 1.6, 7.0, 20.0, Color(0.22, 1.0, 0.50), Color(0.70, 0.30, 1.0)], [-40.0, 60.0, 1.35, 9.0, 24.0, Color(0.28, 1.0, 0.62), Color(1.0, 0.30, 0.78)],
			[30.0, 135.0, 1.7, 7.0, 20.0, Color(0.20, 1.0, 0.62), Color(0.90, 0.32, 0.95)]]
	for k in bands.size():
		var band: Array = bands[k]
		var brush := SurfaceTool.new()
		brush.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in 33:
			var t := i / 32.0
			var a := deg_to_rad(lerpf(band[0], band[1], t))
			var far := 46.0 + 4.0 * sin(t * TAU * float(band[2]))
			for up in 2:
				brush.set_uv(Vector2(t, up))
				brush.add_vertex(Vector3(sin(a) * far, float(band[3]) + up * float(band[4]), -cos(a) * far))
		_veil(brush.commit(), {"own": k * 2.3, "low": band[5], "high": band[6], "strength": 0.9})
	# the light of the aurora on the ice
	var brush := SurfaceTool.new()
	brush.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wide := FootballPitch.WIDE
	for i in 20:
		var x0 := -FootballPitch.LONG + i
		for j in 6:
			for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				var x := x0 + corner.x
				var over := maxf(0.0, absf(x) - FootballPitch.LONG + FootballPitch.CORNER)
				var half := wide - FootballPitch.CORNER + sqrt(maxf(0.0, FootballPitch.CORNER ** 2 - over * over))
				var z := (j + corner.y - 3.0) / 3.0 * half
				brush.set_color(Color(1, 1, 1, (1.0 - pow(absf(x) / FootballPitch.LONG, 4.0) * 0.8) * (1.0 if absf(j + corner.y - 3.0) < 2.5 else 0.15)))
				brush.set_uv(Vector2(x, z))
				brush.add_vertex(Vector3(x, 0.02, z))
	_veil(brush.commit(), {"floor_light": 1.0, "low": Color(0.10, 0.80, 0.42), "high": Color(0.75, 0.15, 0.80), "strength": 0.5})


func _veil(mesh: Mesh, numbers: Dictionary) -> void:
	var look := _shader("football_aurora.gdshader")
	for key: String in numbers:
		look.set_shader_parameter(key, numbers[key])
	var veil := MeshInstance3D.new()
	veil.mesh = mesh
	veil.material_override = look
	veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(veil)
