class_name BattleAim
extends Node3D
## What the finger is aiming at, drawn on the snow: a line, a fan, a breath, a spot, a slide or a circle around.

var _lines: Array[MeshInstance3D] = []
var _cone: MeshInstance3D
var _spot: MeshInstance3D
var _look: StandardMaterial3D


func _ready() -> void:
	_look = BattleMeshes.film(Color(0.2, 0.55, 1.0, 0.5))
	var strip := _strip()
	for i in 3:
		_lines.append(_add(strip))
	_cone = _add(_sector())
	_spot = _add(BattleMeshes.disc(0.55, 0.12, 36))
	hide()


func _add(mesh: Mesh) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = _look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node


## One metre wide and long, from the feet to +Z, with an arrow head.
static func _strip() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for one: Array in [[-0.5, 0.0, 0.35], [0.5, 0.0, 0.35], [0.5, 0.88, 0.9], [-0.5, 0.0, 0.35], [0.5, 0.88, 0.9], [-0.5, 0.88, 0.9], [-0.95, 0.88, 1.0], [0.95, 0.88, 1.0], [0.0, 1.0, 1.0]]:
		tool.set_color(Color(1, 1, 1, one[2]))
		tool.set_normal(Vector3.UP)
		tool.add_vertex(Vector3(one[0], 0, one[1]))
	return tool.commit()


## A piece of a cake, half angle one radian; made narrower by its width.
static func _sector() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 14:
		for one: Array in [[0.0, 0.0], [1.0, i], [1.0, i + 1.0]]:
			var a := (float(one[1]) / 14.0 - 0.5) * 1.5
			tool.set_color(Color(1, 1, 1, 0.25 + 0.75 * float(one[0])))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(Vector3(sin(a), 0, cos(a)) * float(one[0]))
	return tool.commit()


## how = BattleStyles aim, way = direction on the snow, far = metres (for a spot), reach = metres of the throw.
func draw(how: String, at: Vector2, way: Vector2, far: float, reach: float, star: bool) -> void:
	show()
	_look.albedo_color = Color(1.0, 0.62, 0.0, 0.85) if star else Color(0.05, 0.42, 1.0, 0.78)
	position = Vector3(at.x, 0.07, at.y)
	rotation.y = atan2(way.x, way.y)
	for i in 3:
		_lines[i].visible = how in ["line", "dash", "charge"] and i == 0 or how == "fan"
		var wide := 1.1 if how == "dash" else 0.42
		_lines[i].transform = Transform3D(Basis(Vector3.UP, (i - 1) * 0.21 if how == "fan" else 0.0) * Basis.from_scale(Vector3(wide, 1, reach)), Vector3.ZERO)
	_cone.visible = how in ["cone", "charge"]
	_cone.scale = Vector3(reach, 1, reach)
	_cone.position.z = 0.0
	if how == "charge":  # a run, and a fan of snow at its end
		_lines[0].scale = Vector3(1.0, 1, 3.0)
		_cone.position.z = 2.9
		_cone.scale = Vector3.ONE * (reach - 2.9)
	_spot.visible = how in ["spot", "around"]
	_spot.position = Vector3(0, 0, far if how == "spot" else 0.0)
	_spot.scale = Vector3.ONE * (1.5 if how == "spot" else reach)
