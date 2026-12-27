class_name KartFlag
extends Control
## The chequered flag before the number of the lap.


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	draw_line(Vector2(4, 0), Vector2(4, 62), Color("#26486b"), 8.0, true)
	draw_rect(Rect2(4, 0, 50, 40), Color("#26486b"))
	for i in 12:
		if (i + i / 4) % 2 == 0:
			draw_rect(Rect2(8 + i % 4 * 11, 4 + i / 4 * 11, 11, 11), Color.WHITE)
