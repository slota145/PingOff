class_name KartLamps
extends Control
## The three lamps before the start: red, yellow, green.

const COLORS: Array[Color] = [Color("#ff4b4b"), Color("#ffd02e"), Color("#46e06a")]

var lit := 0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var box := StyleBoxFlat.new()
	box.bg_color = Color("#3c4d63")
	box.border_color = Color("#22364f")
	box.set_border_width_all(6)
	box.set_corner_radius_all(48)
	draw_style_box(box, Rect2(0, 0, 300, 104))
	for i in 3:
		var at := Vector2(54 + i * 96, 52)
		if i == lit - 1:
			draw_circle(at, 48.0, Color(COLORS[i], 0.45), true, -1.0, true)
		draw_circle(at, 37.0, COLORS[i] if i == lit - 1 else COLORS[i].darkened(0.68), true, -1.0, true)
		draw_circle(at + Vector2(-11, -13), 9.0, Color(1, 1, 1, 0.75 if i == lit - 1 else 0.18), true, -1.0, true)
