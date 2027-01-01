class_name SeaInk
extends Control
## The Kraken's ink on the glass: purple splashes near the edges that run down and fade. They never cover the middle or the thumbs for long.

const LONG := 2.6
var _spots: Array[Dictionary] = []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func splash() -> void:
	for i in 4:
		var side := i % 2
		var at := Vector2(randf_range(0.10, 0.30) if side == 0 else randf_range(0.70, 0.90), randf_range(0.10, 0.45)) * size
		var drops: Array[Vector3] = []
		for k in 9:
			var way := Vector2.from_angle(TAU * k / 9.0 + randf() * 0.5) * randf_range(0.7, 1.25)
			drops.append(Vector3(way.x, way.y, randf_range(0.16, 0.42)))
		_spots.append({"at": at, "r": randf_range(54, 92), "time": -0.05 * i, "drops": drops})
	queue_redraw()


func _process(delta: float) -> void:
	if _spots.is_empty():
		return
	for spot in _spots.duplicate():
		spot.time += delta
		if spot.time > LONG:
			_spots.erase(spot)
	queue_redraw()


func _draw() -> void:
	for spot in _spots:
		if spot.time < 0.0:
			continue
		var t: float = spot.time
		var r: float = spot.r * (1.0 - pow(1.0 - minf(1.0, t / 0.14), 2.0))
		var color := Color(0.33, 0.13, 0.62, 0.86 * smoothstep(LONG, LONG * 0.55, t))
		var at: Vector2 = spot.at + Vector2(0, 46.0 * t * t / LONG)
		# one shape for everything, otherwise one sees where the circles lie over each other
		var line := PackedVector2Array()
		for i in 54:
			var way := Vector2.from_angle(TAU * i / 54.0)
			var far := 0.72
			for drop: Vector3 in spot.drops:
				far = maxf(far, Vector2(drop.x, drop.y).length() * smoothstep(0.90, 0.998, way.dot(Vector2(drop.x, drop.y).normalized())))
			line.append(at + way * far * r + Vector2(0, maxf(0.0, way.y) * 26.0 * t))
		draw_colored_polygon(line, color)
		draw_circle(at + Vector2(-0.28, -0.3) * r, r * 0.16, Color(1, 1, 1, 0.35 * color.a), true, -1.0, true)
