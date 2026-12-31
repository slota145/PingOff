class_name SlideClimate
extends Node3D
## The light of the slide and of the race: sky, fog, sun and sea of a SlideTheme, and how they change into the next one.

var world: Environment
var sun: DirectionalLight3D
var sea: MeshInstance3D
var _from: SlideTheme
var _to: SlideTheme
var _from_mood: Array
var _to_mood: Array
var _part := 1.0
var _time := 0.0
## Somebody else paints the world now (under the ice).
var paused := false
## The light of a place behind a gate (SlideInside.mood), and how far the penguin is inside, 0..1.
var _room: Array = []
var _room_part := 0.0
## Things round the camera, by climate.
var _around: Dictionary[String, Node3D] = {}


func set_up(env: Environment, light: DirectionalLight3D, water: MeshInstance3D, first: SlideTheme) -> void:
	world = env
	sun = light
	sea = water
	_from = first
	_to = first
	_from_mood = first.mood(0)
	_to_mood = _from_mood
	_part = 1.0
	_surround(first)
	paint()


## Slowly into another climate; loop = how many times the penguin has been round all of them.
func go(theme: SlideTheme, loop := 0) -> void:
	_from = _to
	_from_mood = _to_mood
	_to = theme
	_to_mood = theme.mood(loop)
	_part = 0.0
	for id: String in _around.keys():  # a land from before, when the penguin was faster than the light
		if id != _from.id and id != _to.id:
			_around[id].queue_free()
			_around.erase(id)
	_surround(theme)


## Inside of something the light is its own.
func go_inside(room: Array, part: float) -> void:
	if part == _room_part:
		return
	_room = room if not room.is_empty() else _room
	_room_part = part
	if not paused:
		paint()


func _process(delta: float) -> void:
	_time += delta
	if _part < 1.0:
		_part = move_toward(_part, 1.0, delta * _to.quick)
		if not paused:
			paint()
		if _part >= 1.0:
			for id: String in _around.keys():
				if id != _to.id:
					_around[id].queue_free()
					_around.erase(id)
	var camera := get_viewport().get_camera_3d()
	if camera:
		global_position = camera.global_position
	visible = not paused
	if not paused:
		sea.visible = not (_to.floats and (_from == _to or _part >= 1.0))
	for id in _around:
		var theme := _to if id == _to.id else _from
		theme.breathe(_around[id], 1.0 if _from == _to else _part if theme == _to else 1.0 - _part, _time)


func _surround(theme: SlideTheme) -> void:
	if _around.has(theme.id):
		return
	var node := theme.around()
	if node:
		add_child(node)
		_around[theme.id] = node


func paint() -> void:
	var sky := world.sky.sky_material as ProceduralSkyMaterial
	var horizon := (_from_mood[1] as Color).lerp(_to_mood[1], _part)
	sky.sky_top_color = (_from_mood[0] as Color).lerp(_to_mood[0], _part)
	sky.sky_horizon_color = horizon
	sky.ground_bottom_color = horizon
	sky.ground_horizon_color = horizon
	world.fog_light_color = horizon
	world.fog_depth_begin = lerpf(_from.fog_begin, _to.fog_begin, _part)
	world.fog_depth_end = lerpf(_from.fog_end, _to.fog_end, _part)
	world.ambient_light_color = (_from_mood[4] as Color).lerp(_to_mood[4], _part)
	sun.light_color = (_from_mood[2] as Color).lerp(_to_mood[2], _part)
	sun.light_energy = lerpf(_from_mood[3], _to_mood[3], _part)
	if _room_part > 0.0:
		for what: String in ["sky_top_color", "sky_horizon_color", "ground_bottom_color", "ground_horizon_color"]:
			sky.set(what, (sky.get(what) as Color).lerp(_room[0], _room_part))
		world.fog_light_color = world.fog_light_color.lerp(_room[0], _room_part)
		world.fog_depth_begin = lerpf(world.fog_depth_begin, 26.0, _room_part)
		world.fog_depth_end = lerpf(world.fog_depth_end, 120.0, _room_part)
		sun.light_color = sun.light_color.lerp(_room[1], _room_part)
		sun.light_energy = lerpf(sun.light_energy, _room[2], _room_part)
		world.ambient_light_color = world.ambient_light_color.lerp(_room[3], _room_part)
	var water := (sea.mesh as PlaneMesh).material as ShaderMaterial
	for i in 3:
		water.set_shader_parameter(["deep", "shallow", "foam"][i], _from.sea[i].lerp(_to.sea[i], _part))
