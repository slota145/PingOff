class_name HugsBits
extends RefCounted
## Bits of snow, sparks and sugar that fly about: all of them are drawn at once by HugsMany.

const MOST := 540

var _at := PackedVector3Array()
var _way := PackedVector3Array()
var _look := PackedColorArray()
var _size := PackedFloat32Array()
var _left := PackedFloat32Array()
var _fall := PackedFloat32Array()
var _next := 0


func _init() -> void:
	_at.resize(MOST)
	_way.resize(MOST)
	_look.resize(MOST)
	_size.resize(MOST)
	_left.resize(MOST)
	_fall.resize(MOST)


func burst(at: Vector3, many: int, color: Color, speed := 3.5, size := 0.16, last := 0.55, fall := 11.0, up := 0.8) -> void:
	for i in many:
		var a := randf() * TAU
		var way := Vector3(cos(a), up * randf_range(0.4, 1.6), sin(a)).normalized()
		_at[_next] = at + way * 0.12
		_way[_next] = way * speed * randf_range(0.45, 1.1)
		_look[_next] = color.lerp(Color.WHITE, randf() * 0.25)
		_size[_next] = size * randf_range(0.6, 1.35)
		_left[_next] = last * randf_range(0.7, 1.15)
		_fall[_next] = fall
		_next = (_next + 1) % MOST


func frame(delta: float, many: HugsMany) -> void:
	for i in MOST:
		if _left[i] <= 0.0:
			continue
		_left[i] -= delta
		var way := _way[i]
		way.y -= _fall[i] * delta
		var at := _at[i] + way * delta
		if at.y < 0.05:
			at.y = 0.05
			way = Vector3(way.x * 0.6, 0.0, way.z * 0.6)
		_way[i] = way
		_at[i] = at
		many.put("bit", at, Basis.from_scale(Vector3.ONE * _size[i] * minf(1.0, _left[i] * 4.0)), _look[i])
