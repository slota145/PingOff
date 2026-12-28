class_name KartDots
extends Control
## Five lamps: so many steps of a part are done.

const MANY := 5

var full := 0:
	set(value):
		full = value
		queue_redraw()
## 1..0: the newest lamp is still big.
var pop := 0.0:
	set(value):
		pop = value
		queue_redraw()


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size = Vector2(MANY * 36.0, 34)


func _draw() -> void:
	for i in MANY:
		var at := Vector2(18.0 + i * 36.0, 17)
		var r := 14.0 * (1.0 + (0.8 * pop if i == full - 1 else 0.0))
		draw_circle(at, r, Ice.INK)
		draw_circle(at, r - 3.0, Color("#3ad06a") if i < full else Color("#c4d7e6"))
		if i < full:
			draw_circle(at - Vector2(3, 4) * r / 14.0, r * 0.28, Color(1, 1, 1, 0.8))
