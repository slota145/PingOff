class_name SeaWaves
extends RefCounted
## The waves of the open sea. The same numbers as in assets/shaders/sea_waves.gdshaderinc, so that ships really float on what is drawn.

const WAVES: Array[Vector4] = [Vector4(0.105, 0.050, 0.95, 0.48), Vector4(-0.062, 0.142, 1.18, 0.33), Vector4(0.225, -0.170, 1.62, 0.17)]


static func height(at: Vector2, time: float) -> float:
	var h := 0.0
	for w in WAVES:
		h += sin(at.x * w.x + at.y * w.y + time * w.z) * w.w
	return h


## Height, pitch and roll of something so long and wide which lies on the water and looks along (sin yaw, cos yaw).
static func lie(at: Vector2, yaw: float, long: float, wide: float, time: float) -> Vector3:
	var ahead := Vector2(sin(yaw), cos(yaw)) * long * 0.4
	var side := Vector2(cos(yaw), -sin(yaw)) * wide * 0.5
	var front := height(at + ahead, time)
	var back := height(at - ahead, time)
	var left := height(at + side, time)
	var right := height(at - side, time)
	return Vector3((front + back + left + right) * 0.25, -atan2(front - back, long * 0.8), atan2(left - right, wide))
