class_name BattleStage
extends Node3D
## What one sees of an arena: its model and the props on the places from its json. Bushes rustle, flags wave.

var arena: BattleArena
var _bushes: Array[Node3D] = []
## The number of each bush in the rules, and which one the player is in.
var _places := PackedInt32Array()
var _thin := -1
var _rustle := PackedFloat32Array()
var _flags: Array[ShaderMaterial] = []
var _time := 0.0


func build(number: int) -> void:
	arena = BattleArena.new(number)
	add_child(BattleModel.make("arena_%d" % number))
	var looks: Dictionary = arena.data.looks
	for id: String in looks:
		if not ResourceLoader.exists(BattleModel.FILE % id):
			continue
		for place: Array in looks[id]:
			var prop := BattleModel.make(id)
			prop.position = Vector3(place[0], place[4] if place.size() > 4 else 0.0, place[1])
			prop.rotation.y = deg_to_rad(place[2])
			prop.scale = Vector3.ONE * float(place[3])
			add_child(prop)
			if arena.bush_at(Vector2(place[0], place[1])) >= 0:
				_places.append(arena.bush_at(Vector2(place[0], place[1])))
				_bushes.append(prop)
				_rustle.append(0.0)
			var cloth := prop.find_child("Cloth") as MeshInstance3D
			if cloth:
				var wave := ShaderMaterial.new()
				wave.shader = load("res://assets/shaders/flutter.gdshader")
				wave.set_shader_parameter("high", 0.10)
				cloth.material_override = wave
				_flags.append(wave)


func _process(delta: float) -> void:
	_time += delta
	for flag in _flags:
		flag.set_shader_parameter("time", _time)
	for i in _bushes.size():
		if _rustle[i] > 0.0:
			_rustle[i] = maxf(0.0, _rustle[i] - delta * 1.6)
			_bushes[i].rotation.z = sin(_rustle[i] * 26.0) * 0.10 * _rustle[i]


## The bush with the player in it is drawn thin.
func see_through(number: int) -> void:
	if number == _thin:
		return
	_thin = number
	for i in _bushes.size():
		for part: MeshInstance3D in _bushes[i].find_children("*", "MeshInstance3D", true, false):
			for k in part.mesh.get_surface_count():
				var look := part.mesh.surface_get_material(k) as StandardMaterial3D
				if look and _places[i] == number:
					look = look.duplicate()
					look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					look.albedo_color.a = 0.38
					part.set_surface_override_material(k, look)
				else:
					part.set_surface_override_material(k, null)


## Somebody goes in or out.
func rustle(at: Vector2) -> void:
	for i in _bushes.size():
		if Vector2(_bushes[i].position.x, _bushes[i].position.z).distance_to(at) < 1.8:
			_rustle[i] = 1.0
