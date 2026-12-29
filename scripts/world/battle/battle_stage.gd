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
var _broad := PackedFloat32Array()
var _arrows: MultiMesh
## Running rings on the pads: node, size, delay.
var _rings: Array[Array] = []
## The ways the arrows run: from, along, metres, speed, turn.
var _belts: Array[BattleArena.Belt] = []


func build(number: int) -> void:
	arena = BattleArena.new(number)
	var model := BattleModel.make(BattleArena.id_of(number))
	add_child(model)
	_find_spins(model)
	var ground := model.find_child("Ground") as MeshInstance3D
	if ground:
		ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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
				var box := _box_of(prop)
				_broad.append(clampf(maxf(box.end.x, -box.position.x) + 0.2, 1.6, 3.4))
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
	for one: Dictionary in arena.data.get("pads", []):
		_make_pad(one)
	for spring in arena.springs:
		_make_spring(spring)
	if not _belts.is_empty():
		_lay_arrows()
	if BattleArena.id_of(number) == "land_sea":  # slow bubbles everywhere
		var air := _rising(BattleMeshes.of("bubble"), 46, Vector3(0, 0.4, 0), 1.0)
		air.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		air.emission_box_extents = Vector3(arena.size.x, 0.4, arena.size.y)
		air.lifetime = 5.0
		air.preprocess = 5.0
		air.scale_amount_min = 0.15
		air.scale_amount_max = 0.5
	_roll()


## Nodes whose names begin with SpinX, SpinY or SpinZ turn; a number behind it is the speed ("SpinZ2Gear"), an M in front of that turns it back.
func _find_spins(model: Node3D) -> void:
	for node: Node3D in model.find_children("Spin*", "Node3D", true, false):
		var text := String(node.name).substr(5)
		var speed := -1.0 if text.begins_with("M") else 1.0
		text = text.trim_prefix("M")
		speed *= float(text[0]) if text != "" and text[0].is_valid_int() else 1.0
		_spins.append([node, {"X": Vector3.RIGHT, "Y": Vector3.UP, "Z": Vector3.BACK}[String(node.name)[4]], speed * 0.7, node.basis])


## A place that throws you: rings run together on it, bubbles rise or sparks jump.
func _make_pad(one: Dictionary) -> void:
	var at := Vector3(one.at[0], 0.13, one.at[1])
	var bubbles: bool = one.look == "bubbles"
	for i in 2:
		var ring := MeshInstance3D.new()
		ring.mesh = BattleMeshes.disc(0.80, 0.14, 28)
		ring.material_override = BattleMeshes.film(Color("#c9fbff") if bubbles else Color("#ffd23c"))
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ring.position = at
		add_child(ring)
		_rings.append([ring, float(one.round), i * 0.5])
	var drops := _rising(BattleMeshes.of("bubble" if bubbles else "star"), 16 if bubbles else 7, at, float(one.round) * 0.6)
	drops.initial_velocity_min = 2.4 if bubbles else 1.2
	drops.initial_velocity_max = 3.8 if bubbles else 2.0


## Little hearts rise where they come back faster.
func _make_spring(spring: Vector3) -> void:
	var drops := _rising(BattleMeshes.of("heart"), 14, Vector3(spring.x, 0.3, spring.y), spring.z)
	drops.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	drops.emission_ring_axis = Vector3.UP
	drops.emission_ring_radius = spring.z
	drops.emission_ring_inner_radius = spring.z * 0.75
	drops.emission_ring_height = 0.1


func _rising(mesh: Mesh, amount: int, at: Vector3, wide: float) -> CPUParticles3D:
	var drops := CPUParticles3D.new()
	drops.mesh = mesh
	drops.amount = amount
	drops.lifetime = 1.5
	drops.preprocess = 1.5
	drops.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	drops.emission_sphere_radius = wide
	drops.direction = Vector3.UP
	drops.spread = 6.0
	drops.gravity = Vector3.ZERO
	drops.initial_velocity_min = 0.7
	drops.initial_velocity_max = 1.3
	drops.scale_amount_min = 0.35
	drops.scale_amount_max = 0.8
	var shrink := Curve.new()
	shrink.add_point(Vector2(0, 0.2))
	shrink.add_point(Vector2(0.2, 1))
	shrink.add_point(Vector2(0.75, 1))
	shrink.add_point(Vector2(1, 0))
	drops.scale_amount_curve = shrink
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drops.position = at
	add_child(drops)
	return drops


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
	for one in _rings:
		var t := fposmod(-_time * 0.7 + float(one[2]), 1.0)
		(one[0] as Node3D).scale = Vector3.ONE * float(one[1]) * (0.45 + 0.85 * t) * minf(1.0, (1.0 - t) * 6.0 + 0.01)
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
				var long := belt.half.x * 2.0 - 0.8
				var far := fposmod(k * long / count + _time * belt.fast, long)
				var at := belt.at + belt.along * (far - long / 2.0)
				var size := minf(1.0, minf(far, long - far) * 2.5)
				_arrows.set_instance_transform(number, Transform3D(turn.scaled(Vector3.ONE * maxf(size, 0.01)), Vector3(at.x, 0.085, at.y)))
				number += 1


## High things get thin when somebody (these points) is right behind them.
func uncover(points: PackedVector2Array) -> void:
	for i in _tall.size():
		var place := Vector2(_tall[i].position.x, _tall[i].position.z)
		var hides := false
		for at in points:
			hides = hides or absf(at.x - place.x) < _broad[i] and at.y < place.y + 0.3 and at.y > place.y - 3.3
		if hides == (_thin_tall[i] == 1):
			continue
		_thin_tall[i] = int(hides)
		_thinner(_tall[i], hides)


## How far the model reaches around its own place (turned as it stands).
static func _box_of(prop: Node3D) -> AABB:
	var out := AABB()
	for part: MeshInstance3D in prop.find_children("*", "MeshInstance3D", true, false):
		var turn := Transform3D.IDENTITY
		var node: Node3D = part
		while node != prop:
			turn = node.transform * turn
			node = node.get_parent() as Node3D
		out = out.merge(Transform3D(prop.basis, Vector3.ZERO) * turn * part.get_aabb())
	return out


static func _thinner(model: Node3D, on: bool) -> void:
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for k in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(k) as StandardMaterial3D
			if look and on:
				look = look.duplicate()
				look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				look.albedo_color.a = 0.30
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
