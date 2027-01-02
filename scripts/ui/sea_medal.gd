class_name SeaMedal
extends Control
## The medal of pirate fame (family "sea") and of the heroes ("hero"): wood, copper, silver, gold and the crown, a ring that fills up to the next one and a number that grows for ever. Drawn round its middle.

var family := "sea":
	set(value):
		family = value
		rank = rank
var radius := 46.0
var rank := 1:
	set(value):
		rank = value
		_art = load("res://assets/ui/%s_rank_%d.png" % [family, which(value)])
		queue_redraw()
## Part of the way to the next one.
var part := 0.0:
	set(value):
		part = value
		queue_redraw()
var ring := true
var _art: Texture2D = load("res://assets/ui/sea_rank_0.png")
var _font: Font = load("res://ui/fonts/baloo2_800.ttf")


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


static func which(level: int) -> int:
	return 0 if level < 3 else 1 if level < 6 else 2 if level < 10 else 3 if level < 15 else 4


func show_rank(now: Dictionary) -> void:
	rank = now.rank
	part = float(now.have) / float(now.need)


func _draw() -> void:
	if ring:
		draw_circle(Vector2.ZERO, radius * 1.10, Color.WHITE, true, -1.0, true)
		draw_arc(Vector2.ZERO, radius * 0.98, 0.0, TAU, 56, Color("#31547c"), radius * 0.15, true)
		if part > 0.01:
			draw_arc(Vector2.ZERO, radius * 0.98, -PI / 2.0, -PI / 2.0 + TAU * minf(part, 1.0), 56, Color("#ffd23c"), radius * 0.15, true)
	var far := radius * (0.94 if ring else 1.0)
	draw_texture_rect(_art, Rect2(-Vector2.ONE * far, Vector2.ONE * far * 2.0), false)
	var text := str(rank)
	var tall := int(radius * [0.62, 0.55, 0.44, 0.36][clampi(text.length() - 1, 0, 3)])
	var wide := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x
	var at := Vector2(0, radius * 0.84)
	draw_circle(at, radius * 0.40, Color.WHITE, true, -1.0, true)
	draw_circle(at, radius * 0.33, Color("#e2483d"), true, -1.0, true)
	draw_string(_font, at + Vector2(-wide / 2.0, tall * 0.34), text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall)
