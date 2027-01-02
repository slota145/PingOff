class_name HeroWave
extends Node3D
## The wave under the captain of the waves, from the street up to his feet, and the stream of water he shoots.

const WIDE := 3.4
const ACROSS := 22
## Cut along the way it runs: [forward, height], from the long back over the crest and the lip to the foot in front.
const CUT: Array[Vector2] = [Vector2(-4.6, 0.0), Vector2(-3.3, 0.07), Vector2(-2.3, 0.20), Vector2(-1.65, 0.36), Vector2(-1.25, 0.53), Vector2(-0.95, 0.70), Vector2(-0.62, 0.85), Vector2(-0.15, 0.96), Vector2(0.45, 1.0),
	Vector2(1.05, 0.98), Vector2(1.5, 0.89), Vector2(1.6, 0.76), Vector2(1.25, 0.66), Vector2(0.85, 0.52), Vector2(0.68, 0.32), Vector2(0.9, 0.12), Vector2(1.5, 0.0)]

static var _look: ShaderMaterial

var _wave: MeshInstance3D
var _here := 0.0
var _foam := 0.0


static func look() -> ShaderMaterial:
	if _look == null:
		_look = ShaderMaterial.new()
		_look.shader = load("res://assets/shaders/hero_wave.gdshader")
	return _look


func _init() -> void:
	_wave = MeshInstance3D.new()
	_wave.mesh = _shape()
	_wave.material_override = look()
	_wave.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_wave.hide()
	add_child(_wave)


static func _shape() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var deep := Color("#0b7f9a")
	var light := Color("#5fe0dc")
	for j in CUT.size():
		for i in ACROSS + 1:
			var u := (float(i) / ACROSS) * 2.0 - 1.0
			var low := 1.0 - 0.5 * pow(absf(u), 4.0) - 0.07 * absf(sin(u * 8.0))  # lower at the sides, which hang back
			var high := CUT[j].y * low
			tool.set_color(deep.lerp(light, smoothstep(0.1, 1.0, high)))
			tool.set_uv(Vector2(float(i) / ACROSS, float(j) / (CUT.size() - 1)))
			tool.set_uv2(Vector2(CUT[j].y, 0))
			tool.add_vertex(Vector3(u * WIDE * (1.0 - 0.14 * CUT[j].y), high, CUT[j].x * lerpf(1.0, 0.72, absf(u)) - 1.9 * u * u))
	for j in CUT.size() - 1:
		for i in ACROSS:
			var n := j * (ACROSS + 1) + i
			for k: int in [n, n + ACROSS + 2, n + 1, n, n + ACROSS + 1, n + ACROSS + 2]:
				tool.add_index(k)
	tool.generate_normals()
	return tool.commit()


func show_at(delta: float, body: HeroBody, view: HeroView) -> void:
	_here = move_toward(_here, 1.0 if body.state == "surf" else 0.0, delta * (5.0 if body.state == "surf" else 3.0))
	_wave.visible = _here > 0.01
	if not _wave.visible:
		return
	var high := maxf(body.at.y - body.foot, 0.0) + 0.75
	if body.state != "surf":
		high *= _here
	var size := 1.0 + high * 0.06
	var fast := clampf(body.fast() / 30.0, 0.0, 1.0)
	_wave.global_transform = Transform3D(Basis(Vector3.UP, body.turn) * Basis(Vector3.BACK, body.lean * -0.16) * Basis.from_scale(Vector3(size, high, size * (0.8 + 0.35 * fast))),
		Vector3(body.at.x, body.at.y + 0.72 - high if body.state == "surf" else body.foot - 0.1, body.at.z) - body.front() * 0.35 * size)
	_foam += delta
	if body.state == "surf" and _foam > 0.07:
		_foam = 0.0
		var side := Vector3.UP.cross(body.front())
		var s := 1.0 if randf() < 0.5 else -1.0
		view.puff(body.at + side * s * WIDE * 0.8 * size + Vector3(0, -0.2 - 0.4 * randf() * minf(high, 3.0), 0), 3, 3.0 + 4.0 * fast, Color("#f2ffff"), 0.15, 0.5)
		if fast > 0.3:
			view.puff(Vector3(body.at.x, body.foot + 0.2, body.at.z) + side * randf_range(-3.0, 3.0) + body.front() * 1.0, 3, 5.0, Color("#bff3f5"), 0.17, 0.55)


## Water shoots from one place to another, splashes and is gone.
func pour(from: Vector3, to: Vector3) -> void:
	var node := _water()
	var wet := node.material_override as ShaderMaterial
	var way := to - from
	var up := way.normalized()
	var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.UP).normalized()
	var put := func(t: float) -> void:
		var long := maxf(0.2, way.length() * minf(1.0, t * 4.5))
		var wide := 0.5 * (1.0 - smoothstep(0.75, 1.0, t))
		node.global_transform = Transform3D(Basis(side * wide, up * long, side.cross(up) * wide), from + up * long / 2.0)
		wet.set_shader_parameter("fade", smoothstep(0.6, 1.0, t))
	put.call(0.01)
	var tween := node.create_tween()
	tween.tween_method(put, 0.01, 1.0, 0.55)
	tween.tween_callback(node.queue_free)


func _water() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var tube := CylinderMesh.new()
	tube.top_radius = 1.0
	tube.bottom_radius = 0.45
	tube.height = 1.0
	tube.radial_segments = 14
	tube.rings = 14
	tube.cap_bottom = false
	var tool := SurfaceTool.new()
	tool.create_from(tube, 0)
	var arrays := tool.commit_to_arrays()
	var colors := PackedColorArray()
	var second := PackedVector2Array()
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	for k in uv.size():
		colors.append(Color("#3fc9d6"))
		second.append(Vector2(0.5, 0))
		uv[k] = Vector2(uv[k].x, 1.0 - clampf(uv[k].y * 2.0, 0.0, 1.0))
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = second
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	node.mesh = mesh
	var wet := look().duplicate() as ShaderMaterial
	wet.set_shader_parameter("stream", 1.0)
	node.material_override = wet
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node


var _hose: MeshInstance3D


## The stream that goes on and on, as from a fire engine.
func hose(from: Vector3, to: Vector3, on: bool, wide := 0.75) -> void:
	if not on:
		if _hose:
			_hose.hide()
		return
	if _hose == null:
		_hose = _water()
	var way := to - from
	if way.length() < 0.5:
		_hose.hide()
		return
	var up := way.normalized()
	var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.UP).normalized()
	_hose.global_transform = Transform3D(Basis(side * wide, way, side.cross(up) * wide), (from + to) / 2.0)
	_hose.show()
