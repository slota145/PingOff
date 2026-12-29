class_name KartPuff
extends Control
## A little cloud of a kart's smoke (KartLook.SMOKES) for a card.

const SPOTS: Array[Vector3] = [Vector3(-0.42, 0.34, 0.34), Vector3(0.10, 0.48, 0.24), Vector3(0.36, 0.06, 0.40), Vector3(-0.20, -0.22, 0.30), Vector3(0.26, -0.58, 0.32), Vector3(-0.62, -0.34, 0.18)]

var smoke := ""
var _shape: ArrayMesh


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var look := KartLook.SMOKES[smoke]
	if _shape == null:
		_shape = FloeSparks.outlined((look.shapes as Array)[0])
	var r := minf(size.x, size.y) / 2.0
	var tints: Array = look.tints
	for i in SPOTS.size():
		var at := size / 2.0 + Vector2(SPOTS[i].x, SPOTS[i].y) * r
		draw_mesh(_shape, null, Transform2D(0.3 * sin(i * 2.0), Vector2(1, -1) * SPOTS[i].z * r * 1.15, 0.0, at), Color(tints[i % tints.size()] as String))
