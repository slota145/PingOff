class_name FootballPad
extends Control
## The thumbs of the football: the left half is a stick, on the right one big button (shoot, slide or the super shot) and, with the ball, a smaller
## one that passes.

signal big_pressed
signal small_pressed

const STICK := 92.0
const BIG := 112.0
const SMALL := 82.0

var stick := Vector2.ZERO
## shot, slide or super.
var big := "slide":
	set(value):
		if big != value:
			big = value
			_pop = 1.0
var small := false:
	set(value):
		if small != value:
			small = value
			_pop_small = 1.0
## How full the super shot is, 0..1.
var charge := 0.0
var _stick_finger := -1
var _stick_from := Vector2.ZERO
var _press := 0.0
var _press_small := 0.0
var _pop := 0.0
var _pop_small := 0.0
var _time := 0.0
var _art: Dictionary[String, Texture2D] = {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	for what: String in ["shot", "slide", "super", "pass"]:
		_art[what] = load("res://assets/ui/football_%s.png" % what)


func big_at() -> Vector2:
	return size - Vector2(142, 142)


func small_at() -> Vector2:
	return size - Vector2(352, 98)


func _process(delta: float) -> void:
	_time += delta
	_press = maxf(0.0, _press - delta * 5.0)
	_press_small = maxf(0.0, _press_small - delta * 5.0)
	_pop = maxf(0.0, _pop - delta * 4.0)
	_pop_small = maxf(0.0, _pop_small - delta * 4.0)
	queue_redraw()


func let_go() -> void:
	_stick_finger = -1
	stick = Vector2.ZERO


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		let_go()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var back := get_global_transform_with_canvas().affine_inverse()
	var touch := event as InputEventScreenTouch
	if touch:
		if not touch.pressed:
			if touch.index == _stick_finger:
				let_go()
			return
		var at := back * touch.position
		if at.y < size.y * 0.2 and at.x > size.x * 0.86:
			return  # the home button
		if small and at.distance_to(small_at()) < SMALL * 1.25:
			_press_small = 1.0
			small_pressed.emit()
		elif at.x > size.x * 0.55:
			_press = 1.0
			big_pressed.emit()
		elif _stick_finger < 0:
			_stick_finger = touch.index
			_stick_from = at.clamp(Vector2(STICK, STICK), size - Vector2(STICK, STICK))
			stick = Vector2.ZERO
		return
	var drag := event as InputEventScreenDrag
	if drag and drag.index == _stick_finger:
		var at := back * drag.position
		var way := (at - _stick_from) / STICK
		if way.length() > 1.0:
			_stick_from = at - way.normalized() * STICK
			way = way.normalized()
		stick = way if way.length() > 0.16 else Vector2.ZERO


func _draw() -> void:
	var from := _stick_from if _stick_finger >= 0 else Vector2(170, size.y - 160)
	var strong := 1.0 if _stick_finger >= 0 else 0.6
	draw_circle(from, STICK, Color(0.10, 0.30, 0.55, 0.22 * strong), true, -1.0, true)
	draw_arc(from, STICK, 0, TAU, 48, Color(1, 1, 1, 0.75 * strong), 7.0, true)
	draw_circle(from + stick * STICK * 0.72, 42.0, Color(1, 1, 1, 0.92 * strong), true, -1.0, true)
	draw_arc(from + stick * STICK * 0.72, 42.0, 0, TAU, 32, Color(0.18, 0.44, 0.72, 0.6 * strong), 5.0, true)
	var middle := big_at()
	var gold := big == "super"
	var r := BIG * (1.0 - 0.12 * _press + 0.16 * _pop + (0.06 * sin(_time * 7.0) if gold else 0.0))
	if gold:
		for i in 12:
			var way := Vector2.from_angle(i * TAU / 12 + _time * 0.9)
			draw_colored_polygon(PackedVector2Array([middle + way.rotated(-0.11) * r, middle + way * (r + 36.0 + 8.0 * sin(_time * 8.0 + i)), middle + way.rotated(0.11) * r]), Color(1.0, 0.84, 0.2, 0.85))
	else:  # the golden ring fills up
		draw_arc(middle, r + 11.0, 0, TAU, 48, Color(0.10, 0.27, 0.48, 0.35), 16.0, true)
		if charge > 0.01:
			draw_arc(middle, r + 11.0, -PI / 2.0, -PI / 2.0 + TAU * minf(charge, 1.0), 48, Color("#ffcf26"), 14.0, true)
	_put(big, middle, r)
	if small or _pop_small > 0.0:
		var s := SMALL * (1.0 - 0.12 * _press_small) * (1.0 + 0.16 * _pop_small if small else _pop_small)
		_put("pass", small_at(), s)


func _put(what: String, middle: Vector2, r: float) -> void:
	draw_texture_rect(_art[what], Rect2(middle - Vector2(r, r), Vector2(r, r) * 2.0), false)
