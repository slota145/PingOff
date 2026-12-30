class_name PowerRing
extends Control
## A picture of a working power with a ring that gets shorter as the time runs out.

const SIZE := 108.0

var picture: Texture2D
var left := 1.0:
	set(value):
		left = value
		queue_redraw()


func _init() -> void:
	custom_minimum_size = Vector2(SIZE, SIZE)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var middle := Vector2.ONE * SIZE / 2.0
	draw_circle(middle, SIZE * 0.5, Color(0.10, 0.27, 0.48, 0.75), true, -1.0, true)
	draw_circle(middle, SIZE * 0.40, Color("#e6f7ff"), true, -1.0, true)
	if picture:  # the pictures are 600 x 320, the thing is in the middle
		var side := picture.get_height() * (1.0 if picture.get_width() > picture.get_height() else 0.70)  # round ice buttons: without their frame
		draw_texture_rect_region(picture, Rect2(middle - Vector2.ONE * SIZE * 0.36, Vector2.ONE * SIZE * 0.72),
			Rect2((picture.get_width() - side) / 2.0, (picture.get_height() - side) / 2.0, side, side))
	var color := Color("#ffc21f") if left > 0.25 else Color("#ff5f4d")
	draw_arc(middle, SIZE * 0.45, -PI / 2.0, -PI / 2.0 + TAU * clampf(left, 0.001, 1.0), 48, color, 9.0, true)
