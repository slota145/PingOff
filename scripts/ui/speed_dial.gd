class_name SpeedDial
extends Control
## The speedometer of the belly slide: a coloured arc with a needle and a big number in km/h.

const SIZE := 176.0
## The end of the scale, km/h.
const MOST := 240.0
const FROM := 0.80 * PI
const LONG := 1.40 * PI
const COLORS: Array[Color] = [Color("#7be36b"), Color("#ffd93b"), Color("#ff9a2e"), Color("#ff5f4d")]

## km/h
var speed := 0.0
## The fastest of this ride.
var top := 0
## The big rocket burns: the dial glows.
var hot := false
var _shown := 0.0
var _time := 0.0
var _number: Label


func _init() -> void:
	custom_minimum_size = Vector2(SIZE, SIZE)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	_number = _word(58, 24.0)
	_word(24, 76.0).text = "km/h"


func _word(font: int, y: float) -> Label:
	var word := Label.new()
	Hud.outlined(word, font)
	word.add_theme_constant_override("outline_size", int(font * 0.32))
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.size = Vector2(SIZE, font * 1.4)
	word.position = Vector2(0, SIZE / 2.0 - 30.0 + y - font * 0.5)
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(word)
	return word


func _process(delta: float) -> void:
	_time += delta
	_shown = lerpf(_shown, speed, 1.0 - exp(-10.0 * delta))
	top = maxi(top, roundi(_shown))
	_number.text = str(roundi(_shown))
	queue_redraw()


func _draw() -> void:
	var middle := size / 2.0
	var far := SIZE * 0.5
	if hot:
		draw_circle(middle, far * (1.06 + 0.04 * sin(_time * 22.0)), Color(1.0, 0.65, 0.2, 0.45), true, -1.0, true)
	draw_circle(middle, far * 0.97, Color(0.10, 0.27, 0.48, 0.78), true, -1.0, true)
	draw_arc(middle, far * 0.80, FROM, FROM + LONG, 48, Color(1, 1, 1, 0.22), 15.0, true)
	var part := clampf(_shown / MOST, 0.0, 1.0)
	var steps := int(ceilf(part * 28.0))
	for i in steps:  # green, yellow, orange, red
		var a := i / 28.0
		var b := minf((i + 1) / 28.0, part)
		var at := a * (COLORS.size() - 1)
		var color := COLORS[int(at)].lerp(COLORS[mini(int(at) + 1, COLORS.size() - 1)], at - int(at))
		draw_arc(middle, far * 0.80, FROM + LONG * a, FROM + LONG * b + 0.01, 4, color, 15.0)
	var way := Vector2.from_angle(FROM + LONG * part + (0.02 * sin(_time * 40.0) if part > 0.6 else 0.0))
	var side := way.orthogonal() * 7.0
	draw_colored_polygon(PackedVector2Array([middle + way * far * 0.92, middle + way * far * 0.52 + side, middle + way * far * 0.52 - side]), Color.WHITE)
