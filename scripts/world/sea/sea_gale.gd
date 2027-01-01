class_name SeaGale
extends Node3D
## What a storm looks like besides its waves (sea_storm.gd): the dark cloud on the horizon, rain, lightning with thunder and the rainbow afterwards.

signal thundered(far: float)

const DROPS := 460

## Light of the lightning now, 0..1
var flash := 0.0
var _rain: MeshInstance3D
var _cloud: MeshInstance3D
var _bolt: MeshInstance3D
var _bow: MeshInstance3D
var _waits := 5.0
var _thunder := -1.0
var _far := 0.0
var _arch := 0.0
var _way := Vector3.FORWARD


func build() -> void:
	_rain = _part(_drops(), "sea_rain", 6000.0)
	_cloud = _part(_tube(), "sea_squall", 400.0)
	_bow = _part(_arc(), "bow", 10.0)
	_bow.scale = Vector3(50.0, 30.0, 1.0)
	_bolt = MeshInstance3D.new()
	_bolt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	look.disable_fog = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	_bolt.material_override = look
	_bolt.hide()
	add_child(_bolt)


func _part(mesh: Mesh, file: String, big: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/%s.gdshader" % file)
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if big > 1000.0:
		node.custom_aabb = AABB(Vector3.ONE * -big, Vector3.ONE * big * 2.0)
	node.hide()
	add_child(node)
	return node


static func _mesh(points: PackedVector3Array, order: PackedInt32Array, uvs: PackedVector2Array, colors := PackedColorArray(), ways := PackedVector3Array()) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = order
	if not uvs.is_empty():
		arrays[Mesh.ARRAY_TEX_UV] = uvs
	if not colors.is_empty():
		arrays[Mesh.ARRAY_COLOR] = colors
	if not ways.is_empty():
		arrays[Mesh.ARRAY_NORMAL] = ways
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


static func _drops() -> ArrayMesh:
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	var colors := PackedColorArray()
	var order := PackedInt32Array()
	for i in DROPS:
		var p := Vector3(dice.randf(), dice.randf(), dice.randf())
		for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(0.5, 1)]:
			points.append(p)
			uvs.append(corner)
			colors.append(Color((i + 0.5) / DROPS, 0, 0))
		order.append_array([i * 3, i * 3 + 1, i * 3 + 2])
	return _mesh(points, order, uvs, colors)


static func _tube() -> ArrayMesh:
	var points := PackedVector3Array()
	var ways := PackedVector3Array()
	var uvs := PackedVector2Array()
	var order := PackedInt32Array()
	for i in 37:
		var a := TAU * i / 36.0
		for k in 2:
			points.append(Vector3(sin(a) * 82.0, -3.0 + 56.0 * k, cos(a) * 82.0))
			ways.append(Vector3(sin(a), 0, cos(a)))
			uvs.append(Vector2(i / 36.0, k))
		if i > 0:
			var q := i * 2
			order.append_array([q - 2, q - 1, q, q, q - 1, q + 1])
	return _mesh(points, order, uvs, PackedColorArray(), ways)


static func _arc() -> ArrayMesh:
	var points := PackedVector3Array()
	var order := PackedInt32Array()
	var uvs := PackedVector2Array()
	for i in 33:
		var a := PI * i / 32.0
		for r: float in [1.55, 2.0]:
			points.append(Vector3(cos(a) * r, sin(a) * r, 0))
			uvs.append(Vector2(i / 32.0, (2.0 - r) / 0.45))
		if i > 0:
			var q := i * 2
			order.append_array([q - 2, q - 1, q, q, q - 1, q + 1])
	return _mesh(points, order, uvs)


## gloom: how deep the camera is in the storm.
func move(delta: float, eye: Vector3, clock: float, gloom: float, _haze: Color) -> void:
	var s := SeaWaves.storm
	flash = maxf(0.0, flash - delta * 1.9)
	_bolt.visible = flash > 0.62
	_rain.visible = gloom > 0.05
	if _rain.visible:
		_rain.position = Vector3.ZERO
		_say(_rain, "clock", clock)
		_say(_rain, "strong", gloom)
	_cloud.visible = s.w > 0.01 and gloom < 0.98
	if _cloud.visible:
		_cloud.position = Vector3(s.x, 0, s.y)
		_say(_cloud, "clock", clock)
		_say(_cloud, "flash", flash)
		_say(_cloud, "strong", s.w * smoothstep(92.0, 140.0, Vector2(eye.x, eye.z).distance_to(Vector2(s.x, s.y))))
	if s.w > 0.5:
		_waits -= delta
		if _waits <= 0.0:
			_waits = randf_range(6.0, 11.0)
			_strike(eye, Vector2(s.x, s.y), gloom)
	if _thunder > 0.0:
		_thunder -= delta
		if _thunder <= 0.0:
			thundered.emit(_far)
	if _arch > 0.0:
		_arch -= delta
		_bow.visible = _arch > 0.0
		_bow.position = Vector3(eye.x, -6.0, eye.z) + _way * 215.0
		_bow.rotation.y = atan2(_way.x, _way.z) + PI
		_say(_bow, "drawn", minf(1.1, (18.0 - _arch) * 0.45))
		_say(_bow, "strength", 0.9 * smoothstep(0.0, 4.0, _arch))


func _say(node: MeshInstance3D, what: String, value: Variant) -> void:
	(node.material_override as ShaderMaterial).set_shader_parameter(what, value)


## A bolt stands in front of the camera, far away; the thunder comes later.
func _strike(eye: Vector3, middle: Vector2, gloom: float) -> void:
	var there := Vector3(middle.x, 0, middle.y)
	var camera := get_viewport().get_camera_3d()
	if gloom > 0.4 and camera:
		var ahead := -camera.global_basis.z
		ahead = ahead.rotated(Vector3.UP, randf_range(-0.55, 0.55)) * Vector3(1, 0, 1)
		there = eye * Vector3(1, 0, 1) + ahead.normalized() * randf_range(150.0, 210.0)
	_far = clampf(eye.distance_to(there) / 300.0, 0.0, 1.0)
	flash = 1.0
	_thunder = 0.35 + _far
	var side := (there - eye).cross(Vector3.UP).normalized()
	var points := PackedVector3Array()
	var colors := PackedColorArray()
	var order := PackedInt32Array()
	_branch(points, colors, order, Vector3(0, 78, 0), side, 78.0, 9, 2.1)
	_branch(points, colors, order, points[8], side * (1.0 if randf() < 0.5 else -1.0) * 1.9, 26.0, 4, 1.0)
	_bolt.mesh = _mesh(points, order, PackedVector2Array(), colors)
	_bolt.position = there


func _branch(points: PackedVector3Array, colors: PackedColorArray, order: PackedInt32Array, from: Vector3, side: Vector3, high: float, many: int, wide: float) -> void:
	var across := side.normalized()
	var drift := maxf(side.length() - 1.0, 0.0)
	var x := 0.0
	for i in many + 1:
		var t := float(i) / many
		var first := points.size()
		var w := wide * (1.0 - t * 0.75)
		var p := from + across * (x + drift * t * high * 0.6) - Vector3.UP * high * t
		points.append(p - across * w * 0.5)
		points.append(p + across * w * 0.5)
		colors.append(Color(1.0, 0.98, 0.80))
		colors.append(Color(1.0, 0.98, 0.80))
		if i > 0:
			order.append_array([first - 2, first - 1, first, first, first - 1, first + 1])
		x += randf_range(3.0, 7.0) * (1.0 if i % 2 == 0 else -1.0)


## A rainbow stands in this direction for a while.
func rainbow(way: Vector2) -> void:
	_way = Vector3(way.x, 0, way.y).normalized()
	_arch = 18.0
