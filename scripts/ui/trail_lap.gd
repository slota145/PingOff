class_name TrailLap
extends Control
## The medal with the number of the walk along the trail; its edge has another colour every time.

const EDGES: Array[Color] = [Color("#ffb52e"), Color("#7f9dff"), Color("#ff7f9a"), Color("#5fc4f0"), Color("#ff7fd0"), Color("#ffd23c")]

var number := 1


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	draw_circle(Vector2.ZERO, 40.0, Color("#26486b"), true, -1.0, true)
	draw_circle(Vector2.ZERO, 35.0, EDGES[(number - 1) % EDGES.size()], true, -1.0, true)
	draw_circle(Vector2.ZERO, 26.0, Color("#f7fcff"), true, -1.0, true)
	var font := get_theme_default_font()
	var text := str(number)
	var size_ := 40 if text.length() < 2 else 32 if text.length() < 3 else 24
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x
	draw_string(font, Vector2(-wide / 2.0, size_ * 0.36), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, Color("#26486b"))
