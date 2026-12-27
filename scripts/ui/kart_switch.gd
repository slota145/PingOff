class_name KartSwitch
extends Control
## A small switch as everybody knows it from telephones.

var on := false


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var back := StyleBoxFlat.new()
	back.bg_color = Color("#3fc45c") if on else Color("#9fb4c6")
	back.border_color = Color("#26486b")
	back.set_border_width_all(4)
	back.set_corner_radius_all(22)
	draw_style_box(back, Rect2(0, 0, 74, 42))
	draw_circle(Vector2(52 if on else 22, 21), 15.0, Color.WHITE, true, -1.0, true)
