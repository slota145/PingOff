class_name Logo
extends Control
## The bouncy title made of single letters (until a painted logo arrives).

const FONT := preload("res://ui/fonts/baloo2_800.ttf")
const COLORS: Array[Color] = [Color("#ffffff"), Color("#c8efff")]
const NAVY := Color("#1f3d6b")

@export var font_size := 100

var _time := 0.0


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	_letters(true)  # all outlines first, so no letter covers its neighbour
	_letters(false)


func _letters(outline: bool) -> void:
	var text := tr("GAME_TITLE")
	# shrinks to the given width
	var fit := minf(1.0, size.x / FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x)
	var x := 0.0
	for i in text.length():
		var letter := text[i]
		var width := FONT.get_string_size(letter, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
		var lift := sin(_time * 2.2 - i * 0.55) * 5.0 + (7.0 if i % 2 else -4.0)
		var turn := sin(i * 2.3) * 0.06 + sin(_time * 1.6 + i) * 0.015
		draw_set_transform(Vector2((x + width / 2.0) * fit, size.y * 0.72 + lift), turn, Vector2(fit, fit))
		var at := Vector2(-width / 2.0, 0.0)
		if outline:
			draw_string_outline(FONT, at + Vector2(0, 9), letter, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 26, NAVY)
			draw_string_outline(FONT, at, letter, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 26, NAVY)
		else:
			draw_string(FONT, at, letter, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size,
				Color("#ffb03a") if letter == "!" else COLORS[i % 2])
		x += width
