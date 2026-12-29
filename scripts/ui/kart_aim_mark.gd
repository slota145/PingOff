class_name KartAimMark
extends Control
## The ring round the one the snowball would fly to.

var on := false
var _size := 0.0
var _time := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	_time += delta
	_size = lerpf(_size, 1.0 if on else 0.0, 1.0 - exp(-14.0 * delta))
	visible = _size > 0.05
	queue_redraw()


func _draw() -> void:
	var r := lerpf(90.0, 46.0, _size) + 3.0 * sin(_time * 9.0)
	for i in 4:
		var from := TAU * i / 4.0 + 0.3 + _time * 1.4
		draw_arc(Vector2.ZERO, r, from, from + 0.98, 12, Color("#26486b", _size), 13.0, true)
		draw_arc(Vector2.ZERO, r, from + 0.04, from + 0.94, 12, Color(1.0, 0.86, 0.2, _size), 7.0, true)
