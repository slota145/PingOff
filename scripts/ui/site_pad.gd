class_name SitePad
extends Control
## The thumbs of the building site: anywhere on the left is a stick, on the right one big button; dragging on the right (or from the button) looks round. A short tap somewhere else points at a place in the world.

signal pressed
signal tapped(at: Vector2)
## A thumb goes over the right half: look round. by = pixels.
signal looked(by: Vector2)

const REACH := 92.0
const BIG := 118.0

var stick := Vector2.ZERO
var held := false
## A thumb is looking round just now.
var looking := false
var call_look := false
var picture: Texture2D:
	set(value):
		if value != picture:
			picture = value
			_pop = 1.0
## Until somebody has found out: both call.
var call_stick := true
var call_button := true
var _left := -1
var _from := Vector2.ZERO
var _at := Vector2.ZERO
var _left_time := 0.0
var _far := false
var _right := -1
var _down := 0.0
var _pop := 0.0
var _time := 0.0
var _eye := -1
var _slid := Vector2.ZERO
var _seen_far := 0.0
var _others: Dictionary[int, Vector3] = {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)


func button_at() -> Vector2:
	return size - Vector2(168, 160)


func let_go() -> void:
	_left = -1
	_right = -1
	_eye = -1
	looking = false
	_others.clear()
	stick = Vector2.ZERO
	held = false


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		let_go()


func _process(delta: float) -> void:
	_time += delta
	_down = lerpf(_down, float(held), 1.0 - exp(-20.0 * delta))
	_pop = maxf(0.0, _pop - delta * 4.0)
	queue_redraw()


## Unhandled: buttons of the screen come first. What a finger does later is followed everywhere.
func _unhandled_input(event: InputEvent) -> void:
	var touch := event as InputEventScreenTouch
	if touch and touch.pressed and is_visible_in_tree():
		var at := get_global_transform_with_canvas().affine_inverse() * touch.position
		if at.distance_to(button_at()) < BIG * 1.25:
			_right = touch.index
			held = true
			_slid = Vector2.ZERO
			call_button = false
			pressed.emit()
		elif at.x < size.x * 0.5 and _left < 0:
			_left = touch.index
			_from = at.clamp(Vector2(REACH + 30, REACH + 30), size - Vector2(0, REACH + 24))
			_at = _from
			_left_time = _time
			_far = false
			stick = Vector2.ZERO
		else:
			_others[touch.index] = Vector3(at.x, at.y, _time)
			if _eye < 0 and at.x > size.x * 0.4:
				_eye = touch.index
				_slid = Vector2.ZERO


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var back := get_global_transform_with_canvas().affine_inverse()
	var touch := event as InputEventScreenTouch
	if touch and not touch.pressed:
		_lift(touch.index, back * touch.position, touch.position)
	var drag := event as InputEventScreenDrag
	if drag and drag.index == _left:
		_at = back * drag.position
		var off := _at - _from
		if off.length() > REACH:  # the stick comes along
			_from = _at - off.normalized() * REACH
		if off.length() > 16.0 or _time - _left_time > 0.3:
			_far = true
		var much := clampf((off.length() / REACH - 0.14) / 0.72, 0.0, 1.0)
		stick = off.normalized() * much
		if much > 0.3:
			call_stick = false
	elif drag and drag.index == _eye:
		_look(back.basis_xform(drag.relative), 14.0)
	elif drag and drag.index == _right and _eye < 0:
		_look(back.basis_xform(drag.relative), 38.0)


## A short way does not count: a tap or a press is never quite still.
func _look(by: Vector2, still: float) -> void:
	if not looking:
		_slid += by
		if _slid.length() < still:
			return
		looking = true
	_seen_far += by.length()
	if _seen_far > 160.0:
		call_look = false
	looked.emit(by)


func _lift(finger: int, at: Vector2, raw: Vector2) -> void:
	if finger == _left:
		_left = -1
		stick = Vector2.ZERO
		if not _far and _time - _left_time < 0.3:
			tapped.emit(raw)
	elif finger == _right:
		_right = -1
		held = false
		if _eye < 0:
			looking = false
	elif _others.has(finger):
		if finger == _eye:
			_eye = -1
			looking = false
		var from := _others[finger]
		_others.erase(finger)
		if _time - from.z < 0.35 and at.distance_to(Vector2(from.x, from.y)) < 30.0:
			tapped.emit(raw)


func _draw() -> void:
	var here := _from if _left >= 0 else Vector2(190, size.y - 175)
	var strong := 1.0 if _left >= 0 else 0.7
	if call_stick:
		draw_circle(here, REACH * (1.25 + 0.06 * sin(_time * 5.0)), Color(1.0, 0.82, 0.2, 0.3 + 0.2 * sin(_time * 5.0)), true, -1.0, true)
	draw_circle(here, REACH + 22.0, Color(0.10, 0.30, 0.55, 0.28 * strong), true, -1.0, true)
	draw_arc(here, REACH + 22.0, 0, TAU, 56, Color(1, 1, 1, 0.8 * strong), 7.0, true)
	for i in 4:
		var way := Vector2.UP.rotated(i * PI / 2.0)
		var tip := here + way * (REACH + 8)
		draw_colored_polygon(PackedVector2Array([tip, tip - way * 22 + way.orthogonal() * 18, tip - way * 22 - way.orthogonal() * 18]), Color(1, 1, 1, (0.95 if stick.dot(way) > 0.4 else 0.55) * strong))
	var knob := here + stick * REACH * 0.62
	if call_stick:
		knob += Vector2(sin(_time * 2.4), -absf(cos(_time * 2.4))) * 34.0
	draw_circle(knob, 45.0, Color(1, 1, 1, 0.95 * strong), true, -1.0, true)
	draw_arc(knob, 45.0, 0, TAU, 32, Color(0.18, 0.44, 0.72, 0.7 * strong), 6.0, true)
	var at := button_at()
	if call_button and not call_stick:
		draw_circle(at, BIG * (1.12 + 0.05 * sin(_time * 6.0)), Color(1.0, 0.82, 0.2, 0.45 + 0.3 * sin(_time * 6.0)), true, -1.0, true)
	if call_look and not call_stick and not call_button:  # a thumb goes to and fro
		var mid := Vector2(size.x * 0.66, size.y * 0.44)
		var on := 0.65 + 0.25 * sin(_time * 5.0)
		for way: float in [-1.0, 1.0]:
			var tip := mid + Vector2(way * 150, 0)
			for grow: float in [6.0, 0.0]:
				var paint := Color("#1b4470", on) if grow > 0.0 else Color(1, 1, 1, on)
				draw_line(mid + Vector2(way * (58 - grow), 0), tip - Vector2(way * 20, 0), paint, 14.0 + grow * 2.0, true)
				draw_colored_polygon(PackedVector2Array([tip + Vector2(way * (16 + grow * 1.6), 0), tip + Vector2(-way * (26 + grow), -34 - grow * 1.6), tip + Vector2(-way * (26 + grow), 34 + grow * 1.6)]), paint)
		var dot := mid + Vector2(sin(_time * 2.6) * 78.0, 0)
		draw_circle(dot, 44.0, Color(1.0, 0.82, 0.2, 0.95), true, -1.0, true)
		draw_arc(dot, 44.0, 0, TAU, 32, Color("#b86a00"), 6.0, true)
	if picture:
		var r := BIG * (1.0 - 0.10 * _down + 0.14 * sin(_pop * PI))
		draw_texture_rect(picture, Rect2(at - Vector2.ONE * r, Vector2.ONE * r * 2.0), false)
