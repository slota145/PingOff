class_name SeaPad
extends Control
## The thumbs on the open sea: on the left a steering wheel (or a stick on the deck), on the right round buttons with pictures; a finger dragged
## anywhere else on the right turns the view.

signal pressed(what: String)
## by = way of the finger as a part of the height of the screen.
signal turned(by: Vector2)

const WHEEL := 118.0
const STICK := 92.0
## Where buttons are (from the lower right corner) and how big.
const PLACES: Array[Vector3] = [Vector3(150, 150, 104), Vector3(352, 104, 72), Vector3(118, 352, 66), Vector3(330, 286, 72), Vector3(520, 92, 62)]

var steer := 0.0
var stick := Vector2.ZERO
## A wheel (true) or a stick.
var wheel := true:
	set(value):
		if wheel != value:
			wheel = value
			_left = -1
			steer = 0.0
			stick = Vector2.ZERO
## Seconds since the view was turned by hand.
var idle := 99.0
## The big button is held.
var held := ""
## What is on the buttons now: "" = nothing; the ring round the first one 0..1.
var buttons: Array[String] = ["", "", "", "", ""]
var ring := 1.0
## This button calls: look here!
var calls := ""
var _left := -1
var _from := Vector2.ZERO
var _look := -1
var _hold := -1
var _turn := 0.0
var _time := 0.0
var _down: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var _art: Dictionary[String, Texture2D] = {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func art(what: String) -> Texture2D:
	if not _art.has(what):
		_art[what] = load("res://assets/ui/sea_%s.png" % what)
	return _art[what]


func at(i: int) -> Vector2:
	return size - Vector2(PLACES[i].x, PLACES[i].y)


func let_go() -> void:
	_left = -1
	_look = -1
	_hold = -1
	held = ""
	steer = 0.0
	stick = Vector2.ZERO


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		let_go()


func _process(delta: float) -> void:
	_time += delta
	idle = 0.0 if _look >= 0 else idle + delta
	_turn = lerpf(_turn, steer, 1.0 - exp(-12.0 * delta))
	while buttons.size() < 5:
		buttons.append("")
	for i in 5:
		_down[i] = maxf(0.0, _down[i] - delta * 5.0)
	if _hold >= 0:
		held = buttons[0]
	queue_redraw()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var back := get_global_transform_with_canvas().affine_inverse()
	var touch := event as InputEventScreenTouch
	if touch:
		if touch.pressed:
			_press(touch.index, back * touch.position)
			return
		if touch.index == _left:
			_left = -1
			steer = 0.0
			stick = Vector2.ZERO
		if touch.index == _look:
			_look = -1
		if touch.index == _hold:
			_hold = -1
			held = ""
		return
	var drag := event as InputEventScreenDrag
	if not drag:
		return
	if drag.index == _left:
		_move(back * drag.position)
	elif drag.index == _look:
		idle = 0.0
		turned.emit(drag.relative / maxf(1.0, get_viewport_rect().size.y))


func _press(finger: int, where: Vector2) -> void:
	if where.y < size.y * 0.2 and (where.x > size.x * 0.76 or where.x < 300.0):
		return  # home, map and coins
	for i in mini(5, buttons.size()):
		if buttons[i] != "" and where.distance_to(at(i)) < PLACES[i].z * 1.2:
			_down[i] = 1.0
			if i == 0:
				_hold = finger
				held = buttons[0]
			pressed.emit(buttons[i])
			return
	if where.x < size.x * 0.46:
		if _left < 0:
			_left = finger
			var room := WHEEL if wheel else STICK
			_from = where.clamp(Vector2(room, room), (size - Vector2(room, room)).max(Vector2(room, room)))
			if wheel:
				_from.x = minf(_from.x, WHEEL + 60.0)
			_move(where)
	elif _look < 0:
		_look = finger


func _move(where: Vector2) -> void:
	var by := where - _from
	if wheel:
		if absf(by.x) > WHEEL:
			_from.x = where.x - signf(by.x) * WHEEL
			by.x = signf(by.x) * WHEEL
		var part := by.x / WHEEL
		steer = 0.0 if absf(part) < 0.10 else signf(part) * clampf((absf(part) - 0.10) / 0.65, 0.0, 1.0)
		return
	by /= STICK
	if by.length() > 1.0:
		_from = where - by.normalized() * STICK
		by = by.normalized()
	stick = by if by.length() > 0.16 else Vector2.ZERO


func _draw() -> void:
	var strong := 1.0 if _left >= 0 else 0.8
	if wheel:
		var here := _from if _left >= 0 else Vector2(WHEEL + 34, size.y - WHEEL - 22)
		draw_circle(here, WHEEL + 12.0, Color(0.10, 0.30, 0.55, 0.25 * strong), true, -1.0, true)
		draw_set_transform(here, _turn * 1.5, Vector2.ONE)
		draw_texture_rect(art("wheel"), Rect2(-Vector2.ONE * WHEEL, Vector2.ONE * WHEEL * 2.0), false, Color(1, 1, 1, strong))
		draw_set_transform(Vector2.ZERO)
		for side: float in [-1.0, 1.0]:
			var tip := here + Vector2(side * (WHEEL + 46), 0)
			draw_colored_polygon(PackedVector2Array([tip, tip + Vector2(-side * 26, -24), tip + Vector2(-side * 26, 24)]), Color(1, 1, 1, 0.95 if steer * side > 0.3 else 0.6))
	else:
		var here := _from if _left >= 0 else Vector2(170, size.y - 160)
		draw_circle(here, STICK, Color(0.10, 0.30, 0.55, 0.28 * strong), true, -1.0, true)
		draw_arc(here, STICK, 0, TAU, 48, Color(1, 1, 1, 0.8 * strong), 7.0, true)
		draw_circle(here + stick * STICK * 0.72, 42.0, Color(1, 1, 1, 0.95 * strong), true, -1.0, true)
	for i in mini(5, buttons.size()):
		if buttons[i] == "":
			continue
		var r := PLACES[i].z * (1.0 - 0.10 * _down[i])
		var middle := at(i)
		if calls == buttons[i]:
			r *= 1.05 + 0.06 * sin(_time * 7.0)
			draw_circle(middle, r + 16.0, Color(1.0, 0.78, 0.2, 0.75), true, -1.0, true)
		draw_circle(middle, r + 8.0, Color(0.10, 0.27, 0.48, 0.35), true, -1.0, true)
		draw_texture_rect(art(buttons[i]), Rect2(middle - Vector2.ONE * r, Vector2.ONE * r * 2.0), false, Color.WHITE if i > 0 or ring >= 1.0 else Color(0.78, 0.84, 0.92))
		if i == 0 and ring < 1.0:
			draw_arc(middle, r + 4.0, -PI / 2.0, -PI / 2.0 + TAU * ring, 48, Color("#ffd23c"), 11.0, true)
