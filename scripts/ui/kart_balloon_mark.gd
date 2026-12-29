class_name KartBalloonMark
extends Control
## A balloon for the score.

var color := Color("#2f9bff")


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var r := size.x * 0.38
	var at := Vector2(size.x / 2.0, r + 5.0)
	draw_line(at + Vector2(0, r), Vector2(at.x + 4.0, size.y - 2.0), Color("#26486b"), 4.0, true)
	draw_colored_polygon(PackedVector2Array([at + Vector2(0, r * 0.9), at + Vector2(9, r + 12), at + Vector2(-9, r + 12)]), Color("#26486b"))
	draw_circle(at, r + 4.0, Color("#26486b"), true, -1.0, true)
	draw_circle(at, r, color, true, -1.0, true)
	draw_circle(at + Vector2(-r, -r) * 0.36, r * 0.24, Color(1, 1, 1, 0.9), true, -1.0, true)
