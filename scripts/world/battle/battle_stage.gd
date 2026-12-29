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
## Big maps: what turns by itself {node: [axis, speed]}, what rolls, what gets thin when the player is behind it.
var _spins: Array[Array] = []
var _rolling: Array[Node3D] = []
var _tall: Array[Node3D] = []
var _thin_tall := PackedByteArray()
var _arrows: MultiMesh
## The ways the arrows run: from, along, metres, speed, turn.
var _belts: Array[BattleArena.Belt] = []


func build(number: int) -> void:
	arena = BattleArena.new(number)
	var model := BattleModel.make(BattleArena.id_of(number))
	add_child(model)
	_find_spins(model)
	var looks: Dictionary = arena.data.looks
	var tall: Array = arena.data.get("fade", [])
	for id: String in looks:
		if not ResourceLoader.exists(BattleModel.FILE % id):
			continue
		for place: Array in looks[id]:
			var prop := BattleModel.make(id)
			prop.position = Vector3(place[0], place[4] if place.size() > 4 else 0.0, place[1])
			prop.rotation.y = deg_to_rad(place[2])
			prop.scale = Vector3.ONE * float(place[3])
			add_child(prop)
			_find_spins(prop)
			if id in tall:
				_tall.append(prop)
				_thin_tall.append(0)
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


	for one: Dictionary in arena.data.get("movers", []):
		var thing := BattleModel.make(one.look)
		add_child(thing)
		_rolling.append(thing)
	_belts = arena.belts
	if not _belts.is_empty():
		_lay_arrows()
	_roll()


## Nodes whose names begin with SpinX, SpinY or SpinZ turn; a number behind it is the speed ("SpinZ2Gear"), an M in front of that turns it back.
func _find_spins(model: Node3D) -> void:
	for node: Node3D in model.find_children("Spin*", "Node3D", true, false):
		var text := String(node.name).substr(5)
		var speed := -1.0 if text.begins_with("M") else 1.0
		text = text.trim_prefix("M")
		speed *= float(text[0]) if text != "" and text[0].is_valid_int() else 1.0
		_spins.append([node, {"X": Vector3.RIGHT, "Y": Vector3.UP, "Z": Vector3.BACK}[String(node.name)[4]], speed * 0.7, node.basis])


## Yellow arrows run along the belts.
func _lay_arrows() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side: float in [1.0, -1.0]:
		var points := [Vector3(0.28, 0, 0), Vector3(0.08, 0, 0), Vector3(-0.22, 0, 0.34 * side), Vector3(-0.02, 0, 0.34 * side)]
		for k: int in ([0, 1, 2, 0, 2, 3] if side < 0.0 else [0, 2, 1, 0, 3, 2]):
			tool.set_color(Color.WHITE)
			tool.set_normal(Vector3.UP)
			tool.add_vertex(points[k])
	_arrows = MultiMesh.new()
	_arrows.transform_format = MultiMesh.TRANSFORM_3D
	_arrows.mesh = tool.commit()
	for belt in _belts:
		_arrows.instance_count += int(belt.half.x * 2.0 / 1.3)
	var node := MultiMeshInstance3D.new()
	node.multimesh = _arrows
	node.material_override = BattleMeshes.film(Color("#ffcf3a"))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-22, -1, -16), Vector3(44, 3, 32))
	add_child(node)


func _roll() -> void:
	for i in _rolling.size():
		var mover := arena.movers[i]
		var thing := _rolling[i]
		var one: Dictionary = arena.data.movers[i]
		thing.position = Vector3(mover.wall.at.x, mover.wall.radius * 0.9 if one.roll else 0.0, mover.wall.at.y)
		var to := Basis(Vector3.UP, atan2(mover.way.x, mover.way.y))
		thing.basis = to * Basis(Vector3.RIGHT, mover.gone / maxf(mover.wall.radius, 0.3)) if one.roll else to * Basis(Vector3.BACK, 0.05 * sin(_time * 9.0))
	if _arrows:
		var number := 0
		for belt in _belts:
			var count := int(belt.half.x * 2.0 / 1.3)
			var turn := Basis(Vector3.UP, -belt.along.angle())
			for k in count:
				var far := fposmod(k * belt.half.x * 2.0 / count + _time * belt.fast, belt.half.x * 2.0)
				var at := belt.at + belt.along * (far - belt.half.x)
				var size := minf(1.0, minf(far, belt.half.x * 2.0 - far) * 2.5)
				_arrows.set_instance_transform(number, Transform3D(turn.scaled(Vector3.ONE * maxf(size, 0.01)), Vector3(at.x, 0.085, at.y)))
				number += 1


## High things get thin when one of these points (the player) is right behind them.
func uncover(at: Vector2) -> void:
	for i in _tall.size():
		var from := at - Vector2(_tall[i].position.x, _tall[i].position.z)
		var hides := absf(from.x) < 1.7 and from.y < 0.3 and from.y > -3.3
		if hides == (_thin_tall[i] == 1):
			continue
		_thin_tall[i] = int(hides)
		_thinner(_tall[i], hides)


static func _thinner(model: Node3D, on: bool) -> void:
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for k in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(k) as StandardMaterial3D
			if look and on:
				look = look.duplicate()
				look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				look.albedo_color.a = 0.38
				part.set_surface_override_material(k, look)
			else:
				part.set_surface_override_material(k, null)


func _process(delta: float) -> void:
	_time += delta
	for one in _spins:
		(one[0] as Node3D).basis = (one[3] as Basis) * Basis(one[1], fmod(_time * one[2], TAU))
	_roll()
	for flag in _flags:
		flag.set_shader_parameter("time", _time)
	for i in _bushes.size():
		if _rustle[i] > 0.0:
			_rustle[i] = maxf(0.0, _rustle[i] - delta * 1.6)
			_bushes[i].rotation.z = sin(_rustle[i] * 26.0) * 0.10 * _rustle[i]


## The bush with the player in it is drawn thin.
func see_through(number: int) -> void:
	if number == _thin or number >= 0 and _thin >= 0 and arena.patch_of(number) == arena.patch_of(_thin):
		return
	_thin = number
	for i in _bushes.size():
		_thinner(_bushes[i], number >= 0 and arena.patch_of(_places[i]) == arena.patch_of(number))


## Somebody goes in or out.
func rustle(at: Vector2) -> void:
	for i in _bushes.size():
		if Vector2(_bushes[i].position.x, _bushes[i].position.z).distance_to(at) < 1.8:
			_rustle[i] = 1.0
