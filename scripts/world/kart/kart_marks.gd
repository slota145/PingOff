class_name KartMarks
extends MeshInstance3D
## Dark tracks of the back tyres on the road after a drift; they fade away behind the kart.

const MOST := 70
const LIFE := 3.5

var _points: Array[Dictionary] = []
var _mesh := ImmediateMesh.new()
var _time := 0.0


func _ready() -> void:
	mesh = _mesh
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	material_override = KartCar._look("dust")


## at = between the back wheels on the road, side = to the right wheel; on = the tyres draw now.
func go_on(at: Vector3, side: Vector3, on: bool, delta: float) -> void:
	_time += delta
	if on and (_points.is_empty() or not _points[-1].on or (_points[-1].at as Vector3).distance_to(at) > 0.7):
		_points.append({"at": at, "side": side, "on": true, "born": _time})
	elif not on and not _points.is_empty() and _points[-1].on:
		_points.append({"at": at, "side": side, "on": false, "born": _time})
	while not _points.is_empty() and (_points.size() > MOST or _time - float(_points[0].born) > LIFE):
		_points.pop_front()
	_mesh.clear_surfaces()
	if _points.size() < 2:
		return
	_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	_mesh.surface_set_normal(Vector3.UP)
	for i in _points.size() - 1:
		if not _points[i].on:
			continue
		for wheel: float in [-1.0, 1.0]:
			var corners: Array[Vector3] = []
			var shades: Array[Color] = []
			for one in [_points[i], _points[i + 1]]:
				var thick: Vector3 = one.side.normalized() * 0.13
				var middle: Vector3 = one.at + one.side * wheel
				corners.append_array([middle - thick, middle + thick])
				var there := clampf(1.0 - (_time - float(one.born)) / LIFE, 0.0, 1.0)
				shades.append(Color(0.16, 0.20, 0.34, 0.42 * there))
			for k: int in [0, 1, 3, 0, 3, 2]:
				_mesh.surface_set_color(shades[k / 2])
				_mesh.surface_add_vertex(corners[k])
	_mesh.surface_end()
