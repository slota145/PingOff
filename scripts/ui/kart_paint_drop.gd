class_name KartPaintDrop
extends Control
## A splash of paint for a card (KartLook.PAINTS); without a paint a crossed circle: nothing.

var paint := ""


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var middle := size / 2.0
	var r := minf(size.x, size.y) / 2.0
	if paint == "":
		draw_arc(middle, r * 0.66, 0, TAU, 40, Color("#8fa5ba"), r * 0.2, true)
		draw_line(middle + Vector2(-0.46, -0.46) * r, middle + Vector2(0.46, 0.46) * r, Color("#8fa5ba"), r * 0.2, true)
		return
	var edge := _blob(middle, r * 0.98)
	draw_colored_polygon(edge, Color("#26486b"))
	edge.append(edge[0])
	draw_polyline(edge, Color("#26486b"), 2.0, true)
	if KartLook.BLENDS.has(paint):
		var all: Array = KartLook.BLENDS[paint]
		var rings := all.size() if paint != "candy" else 5
		for i in rings:
			draw_colored_polygon(_blob(middle, r * (0.86 - 0.80 / rings * i)), Color(all[i % all.size()] as String))
	elif paint != "rainbow":
		draw_colored_polygon(_blob(middle, r * 0.86), KartLook.PAINTS[paint])
	else:
		for i in 6:
			draw_colored_polygon(_blob(middle, r * (0.86 - 0.14 * i)), Color.from_hsv(i / 7.0, 0.72, 1.0))
	draw_circle(middle + Vector2(-0.28, -0.34) * r, r * 0.13, Color(1, 1, 1, 0.75), true, -1.0, true)


## A round splash with soft bumps.
static func _blob(middle: Vector2, r: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in 90:
		var a := TAU * i / 90.0
		out.append(middle + Vector2.from_angle(a) * r * (0.93 + 0.05 * sin(a * 6.0) + 0.02 * sin(a * 3.0 + 1.0)))
	return out
