class_name RaceMedal
extends Control
## A round medal with the place: gold, silver, bronze, or plain ice.

const LOOKS: Array[Array] = [[Color("#ffd23c"), Color("#e0930f")], [Color("#e6eff6"), Color("#9db4c8")], [Color("#f3ae72"), Color("#b96a34")], [Color("#c9ebfa"), Color("#7fb9da")]]

var place := 1:
	set(value):
		place = value
		queue_redraw()


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(44, 44)
	size = custom_minimum_size


func _draw() -> void:
	var look := LOOKS[mini(place, 4) - 1]
	var middle := size / 2.0
	var r := minf(size.x, size.y) / 2.0
	draw_circle(middle, r, Ice.INK)
	draw_circle(middle, r * 0.93, look[1])
	draw_circle(middle, r * 0.78, look[0])
	var font := Ice.FONT
	var tall := int(r * 1.35)
	var text := str(place)
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x
	draw_string(font, middle + Vector2(-wide / 2.0, tall * 0.34), text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, Ice.INK)
