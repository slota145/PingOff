class_name FlockWorld
extends Node3D
## What lies round the crowd: pieces of road of four lands, the horizon, sky, sea, a whale with a fountain, rainbows between the lands and the finish.

const AHEAD := 170.0
const SEA := -1.1
## top of the sky, horizon, sun, how strong, light from everywhere, how strong, deep sea, shallow sea, foam.
const MOODS: Dictionary[String, Array] = {
	"ice": ["#3f9be6", "#c6eafb", "#fff3dc", 0.80, "#a9ccff", 0.62, "#1c93b8", "#4cc3d8", "#e2fbff"],
	"candy": ["#8ec8ff", "#ffd9ea", "#ffeedd", 0.76, "#ffd0e6", 0.62, "#f28bb4", "#ffb4d0", "#fff0f6"],
	"beach": ["#2f93e8", "#cdf1fb", "#fff0cf", 0.86, "#b4d4ff", 0.60, "#18a0c2", "#43cfd6", "#f2ffff"],
	"night": ["#11164a", "#4a4a9c", "#b9b4ff", 0.46, "#8a90ee", 0.72, "#1a2468", "#2c3f8e", "#8fa8f0"],
}

## How often the whale jumps and how long it flies.
const WHALE := 11.0
const LEAP := 2.8

var road: FlockRoad
var sun: DirectionalLight3D
var env: Environment
var camera: Camera3D
var _sky: ProceduralSkyMaterial
var _water: ShaderMaterial
var _sea: MeshInstance3D
var _pieces: Dictionary[int, Node3D] = {}
var _pool: Dictionary[String, Array] = {}
var _far: Dictionary[String, Node3D] = {}
var _arches: Array[Node3D] = []
var _whale: Node3D
var _fountain: CPUParticles3D
var _whale_time := WHALE - 2.0
var _whale_turn := -1
var _now := ""
var _from: Array = []
var _to: Array = []
var _part := 1.0
var _time := 0.0
var _snow: CPUParticles3D


func build(way: FlockRoad, eye: Camera3D) -> void:
	road = way
	camera = eye
	for i in range(1, road.lands.size()):
		var bow := FlockKit.model("rainbow", false)
		bow.position.z = -FlockRoad.LAND * i
		bow.scale = Vector3(1.22, 1.22, 1.0)
		add_child(bow)
		_arches.append(bow)
	var arch := FlockKit.model("arch")
	arch.position.z = -road.length + 17.0
	add_child(arch)
	_arches.append(arch)
	if "ice" in road.lands or "beach" in road.lands:
		_whale = SeaKit.light("whale")
		add_child(_whale)
		_fountain = CPUParticles3D.new()
		_fountain.mesh = Puff.ball(Color("#eefcff"), 0.16)
		_fountain.amount = 40
		_fountain.lifetime = 1.3
		_fountain.direction = Vector3.UP
		_fountain.spread = 14.0
		_fountain.initial_velocity_min = 5.0
		_fountain.initial_velocity_max = 8.0
		_fountain.gravity = Vector3(0, -9, 0)
		_fountain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_fountain)
	for land in road.lands:  # read before the run
		if not _pool.has(land):
			_pool[land] = []
			for i in 2:
				var piece := _piece(land)
				piece.hide()
				(_pool[land] as Array).append(piece)
		_horizon(land)
	_pave(0.0)
	_snow = CPUParticles3D.new()
	_snow.mesh = Puff.ball(Color("#ffffff"), 0.045)
	_snow.amount = 70
	_snow.lifetime = 4.0
	_snow.preprocess = 4.0
	_snow.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_snow.emission_box_extents = Vector3(14, 1, 14)
	_snow.direction = Vector3.DOWN
	_snow.spread = 20.0
	_snow.gravity = Vector3(0, -0.6, 0)
	_snow.initial_velocity_min = 1.0
	_snow.initial_velocity_max = 2.0
	_snow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_snow)
	_light()


## Sky, sun and sea come last: see ShaderWarm.
func _light() -> void:
	sun = DirectionalLight3D.new()
	sun.rotation = Vector3(-0.92, 0.60, 0)
	sun.shadow_enabled = Game.shadows()
	sun.shadow_opacity = 0.62
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 48.0
	add_child(sun)
	_water = ShaderMaterial.new()
	_water.shader = load("res://assets/shaders/water.gdshader")
	var plane := PlaneMesh.new()
	plane.size = Vector2(700, 700)
	plane.material = _water
	_sea = MeshInstance3D.new()
	_sea.mesh = plane
	_sea.position.y = SEA
	_sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_sea)
	_sky = ProceduralSkyMaterial.new()
	_sky.use_debanding = false
	_sky.sun_angle_max = 0.0
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = _sky
	env.sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.sky.radiance_size = Sky.RADIANCE_SIZE_32
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_density = 1.0
	env.fog_depth_begin = 70.0
	env.fog_depth_end = 168.0
	env.fog_depth_curve = 1.3
	env.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	go(road.lands[0], true)


## Into another land: its sky comes slowly, its horizon at once behind the rainbow.
func go(land: String, at_once := false) -> void:
	if land == _now:
		return
	_from = _to if not _to.is_empty() else MOODS[land]
	_to = MOODS[land]
	_part = 1.0 if at_once else 0.0
	_now = land
	_horizon(land)
	for id in _far:
		_far[id].visible = id == land
	_snow.emitting = land in ["ice", "night"]
	_paint()


## Lights on for the final: at night it would be too dark to see the penguins.
func party() -> void:
	_from = _to
	_to = _to.duplicate()
	_to[2] = "#fff0dc"
	_to[3] = maxf(_to[3], 0.8)
	_to[4] = Color(_to[4] as String).lerp(Color("#d6d8ff"), 0.6).to_html(false)
	_part = 0.0


func _horizon(land: String) -> void:
	if not _far.has(land):
		_far[land] = FlockKit.model("far_" + land, false)
		for part: MeshInstance3D in _far[land].find_children("*", "MeshInstance3D", true, false):
			for i in part.mesh.get_surface_count():
				var look := part.mesh.surface_get_material(i) as BaseMaterial3D
				look.disable_fog = true
				if look.resource_name.begins_with("glowair"):
					look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
					look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_far[land].hide()
		add_child(_far[land])


func _mix(i: int) -> Color:
	return Color(_from[i] as String).lerp(Color(_to[i] as String), _part)


func _paint() -> void:
	var horizon := _mix(1)
	_sky.sky_top_color = _mix(0)
	_sky.sky_horizon_color = horizon
	_sky.ground_bottom_color = horizon
	_sky.ground_horizon_color = horizon
	env.fog_light_color = horizon
	sun.light_color = _mix(2)
	sun.light_energy = lerpf(_from[3], _to[3], _part)
	env.ambient_light_color = _mix(4)
	env.ambient_light_energy = lerpf(_from[5], _to[5], _part)
	_water.set_shader_parameter("deep", _mix(6))
	_water.set_shader_parameter("shallow", _mix(7))
	_water.set_shader_parameter("foam", _mix(8))


func frame(s: float, delta: float) -> void:
	_time += delta
	_pave(s)
	if _part < 1.0:
		_part = minf(1.0, _part + delta * 0.8)
		_paint()
	for id in _far:
		if _far[id].visible:
			_far[id].position = Vector3(camera.position.x, 0, camera.position.z)
	_sea.position = Vector3(0, SEA, camera.position.z - 200.0)
	_snow.position = Vector3(camera.position.x, 8.0, -s - 8.0)
	for bow in _arches:
		bow.visible = absf(-bow.position.z - s) < AHEAD + 40.0
	_swim(s, delta)


## Pieces of road from a little behind the camera to the haze.
func _pave(s: float) -> void:
	var first := maxi(-1, floori((s - 30.0) / FlockRoad.PIECE))
	var last := mini(int(road.length / FlockRoad.PIECE) - 1, int((s + AHEAD) / FlockRoad.PIECE))
	for i: int in _pieces.keys():
		if i < first or i > last:
			var piece := _pieces[i]
			_pieces.erase(i)
			piece.hide()
			(_pool[str(piece.get_meta("land"))] as Array).append(piece)
	for i in range(first, last + 1):
		if _pieces.has(i):
			continue
		var land := road.lands[road.land_at(maxf(0.0, i * FlockRoad.PIECE + 1.0))]
		if not _pool.has(land):
			_pool[land] = []
		var piece: Node3D
		if (_pool[land] as Array).is_empty():
			piece = _piece(land)
		else:
			piece = (_pool[land] as Array).pop_back()
			piece.show()
		var turned := posmod(i, 2) == 1  # every other piece the other way round: nobody sees that they are the same
		piece.position.z = -(i + (1 if turned else 0)) * FlockRoad.PIECE
		piece.rotation.y = PI if turned else 0.0
		_pieces[i] = piece


func _piece(land: String) -> Node3D:
	var piece := FlockKit.model("land_" + land)
	piece.set_meta("land", land)
	for part: GeometryInstance3D in piece.find_children("Lamp*", "GeometryInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(piece)
	return piece


## The whale jumps out of the water beside the road, higher than the trees, and splashes back.
func _swim(s: float, delta: float) -> void:
	if _whale == null:
		return
	_whale_time += delta
	var turn := int(_whale_time / WHALE)
	var t := fmod(_whale_time, WHALE) - 1.0
	if turn != _whale_turn:
		_whale_turn = turn
		_whale.position = Vector3(19.0 if turn % 2 else -19.0, SEA - 6.0, -s - 56.0)
		_whale.visible = _now in ["ice", "beach"] and s < road.length - 110.0
	if not _whale.visible:
		_fountain.emitting = false
		return
	var part := t / LEAP  # 0 = out of the water, 1 = back in it
	_whale.position.y = SEA - 3.5 + 8.6 * (1.0 - pow(2.0 * part - 1.0, 2.0))
	_whale.position.z += 2.0 * delta  # towards us, so that we see its face
	_whale.position.x += signf(_whale.position.x) * 1.2 * delta
	_whale.rotation = Vector3(lerpf(-0.9, 0.9, clampf(part, 0.0, 1.0)), -signf(_whale.position.x) * 0.4, 0.0)
	_fountain.emitting = absf(part - 0.10) < 0.14 or absf(part - 0.92) < 0.14
	_fountain.position = Vector3(_whale.position.x, SEA + 0.2, _whale.position.z)
	var tail := _whale.find_child("Tail", true, false) as Node3D
	if tail:
		tail.rotation.x = 0.35 * sin(_time * 5.0)
