class_name KartPad
extends Control
## The thumbs of the kart race: the left half steers (only to the sides), on the right a big gas pedal and the button with the power. Every finger on
## the right holds the gas, also the one on the power button, so nobody has to choose.

signal power_pressed

const REACH := 105.0
const PEDAL := Vector2(168, 236)
const ROUND := 92.0
## So long the gas stays down when the thumb changes from one button to the other.
const LINGER := 0.3

var steer := 0.0
var gas := false
## The gas presses itself: no pedal.
var auto := false
var who: KartRacer
var _left := -1
var _from := Vector2.ZERO
var _right: Array[int] = []
var _on_power: Array[int] = []
var _late := 0.0
var _down := 0.0
var _press := 0.0
var _pop := 0.0
var _time := 0.0
var _power := ""
var _art: Dictionary[String, Texture2D] = {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	for what: String in KartRound.POWERS + (["horn"] as Array[String]):
		_art[what] = load("res://assets/ui/kart_%s.png" % what)


func pedal_at() -> Rect2:
	return Rect2(size - PEDAL - Vector2(18, 14), PEDAL)


func power_at() -> Vector2:
	return size - (Vector2(132, 136) if auto else Vector2(306, 126))


func let_go() -> void:
	_left = -1
	steer = 0.0
	_right.clear()
	_on_power.clear()


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		let_go()


func _process(delta: float) -> void:
	_time += delta
	_late = LINGER if not _right.is_empty() else maxf(0.0, _late - delta)
	gas = auto or _late > 0.0
	_down = lerpf(_down, 1.0 if not _right.is_empty() else 0.0, 1.0 - exp(-18.0 * delta))
	_press = maxf(0.0, _press - delta * 5.0)
	_pop = maxf(0.0, _pop - delta * 3.5)
	if who:
		if who.power != "" and _power == "":
			_pop = 1.0
		_power = who.power
	queue_redraw()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var back := get_global_transform_with_canvas().affine_inverse()
	var touch := event as InputEventScreenTouch
	if touch:
		if not touch.pressed:
			if touch.index == _left:
				_left = -1
				steer = 0.0
			_right.erase(touch.index)
			_on_power.erase(touch.index)
			return
		var at := back * touch.position
		if at.y < size.y * 0.2 and at.x > size.x * 0.86:
			return  # the home button
		if at.x > size.x * 0.52:
			_right.append(touch.index)
			_touch_power(touch.index, at)
		elif _left < 0:
			_left = touch.index
			_from = at.clamp(Vector2(REACH, REACH * 0.6), size)
			_turn(at)
		return
	var drag := event as InputEventScreenDrag
	if not drag:
		return
	var at := back * drag.position
	if drag.index == _left:
		if absf(at.x - _from.x) > REACH:  # the middle comes along
			_from.x = at.x - signf(at.x - _from.x) * REACH
		_turn(at)
	elif drag.index in _right:
		_touch_power(drag.index, at)


func _turn(at: Vector2) -> void:
	var by := (at.x - _from.x) / REACH
	steer = 0.0 if absf(by) < 0.08 else signf(by) * clampf((absf(by) - 0.08) / 0.7, 0.0, 1.0)


## A thumb may also slide from the pedal to the button.
func _touch_power(finger: int, at: Vector2) -> void:
	var on := at.distance_to(power_at()) < ROUND * 1.2
	if on and not finger in _on_power:
		_on_power.append(finger)
		_press = 1.0
		power_pressed.emit()
	elif not on:
		_on_power.erase(finger)


func _draw() -> void:
	var here := _from if _left >= 0 else Vector2(200, size.y - 150)
	var strong := 1.0 if _left >= 0 else 0.7
	var bar := StyleBoxFlat.new()
	bar.bg_color = Color(0.10, 0.30, 0.55, 0.28 * strong)
	bar.border_color = Color(1, 1, 1, 0.8 * strong)
	bar.set_border_width_all(7)
	bar.set_corner_radius_all(56)
	bar.corner_detail = 14
	draw_style_box(bar, Rect2(here - Vector2(REACH + 56, 56), Vector2(REACH + 56, 56) * 2.0))
	for side: float in [-1.0, 1.0]:
		var tip := here + Vector2(side * (REACH + 26), 0)
		draw_colored_polygon(PackedVector2Array([tip, tip + Vector2(-side * 26, -24), tip + Vector2(-side * 26, 24)]), Color(1, 1, 1, (0.95 if steer * side > 0.3 else 0.6) * strong))
	var knob := here + Vector2(steer * REACH * 0.62, 0)
	draw_circle(knob, 47.0, Color(1, 1, 1, 0.95 * strong), true, -1.0, true)
	draw_arc(knob, 47.0, 0, TAU, 32, Color(0.18, 0.44, 0.72, 0.7 * strong), 6.0, true)
	if not auto:
		_draw_pedal()
	_draw_power()


## A thick pedal of metal with rubber stripes; it goes down under the thumb.
func _draw_pedal() -> void:
	var box := pedal_at()
	var by := _down * 12.0
	var calls := _right.is_empty() and _time < 9.0  # here!
	if calls:
		var halo := StyleBoxFlat.new()
		halo.bg_color = Color(1.0, 0.82, 0.2, 0.35 + 0.3 * sin(_time * 6.0))
		halo.set_corner_radius_all(50)
		draw_style_box(halo, box.grow(14.0))
	var side := StyleBoxFlat.new()
	side.bg_color = Color("#26486b")
	side.set_corner_radius_all(40)
	side.corner_detail = 12
	draw_style_box(side, Rect2(box.position + Vector2(0, 14), box.size - Vector2(0, 8)))
	var top := StyleBoxFlat.new()
	top.bg_color = Color("#43c95d").lerp(Color("#2fae4b"), _down)
	top.border_color = Color("#eafff0")
	top.set_border_width_all(7)
	top.set_corner_radius_all(40)
	top.corner_detail = 12
	var face := Rect2(box.position + Vector2(0, by), box.size - Vector2(0, 16))
	draw_style_box(top, face)
	for i in 3:
		var y := face.position.y + face.size.y * 0.56 + i * 28.0
		draw_line(Vector2(face.position.x + 36, y), Vector2(face.end.x - 36, y), Color("#1d7f37"), 12.0)
	var middle := face.position + Vector2(face.size.x / 2.0, 74.0)
	draw_colored_polygon(PackedVector2Array([middle + Vector2(0, -46), middle + Vector2(48, 6), middle + Vector2(20, 6), middle + Vector2(20, 34), middle + Vector2(-20, 34),
		middle + Vector2(-20, 6), middle + Vector2(-48, 6)]), Color.WHITE)


func _draw_power() -> void:
	var at := power_at()
	var ready_ := _power != ""
	var rolling := who != null and who.rolling > 0.0
	var r := ROUND * (1.0 - 0.12 * _press + 0.3 * _pop + (0.05 * sin(_time * 7.0) if ready_ else 0.0)) * (1.0 if ready_ or rolling else 0.8)
	if ready_:
		draw_circle(at, r * 1.15, Color(1.0, 0.72, 0.18, 0.6 + 0.35 * sin(_time * 7.0)), true, -1.0, true)
	var what := _power if ready_ else "horn"
	if rolling:
		what = KartRound.POWERS[int(_time * 13.0) % KartRound.POWERS.size()]
	draw_texture_rect(_art[what], Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0), false, Color.WHITE if ready_ or rolling else Color(1, 1, 1, 0.8))
	var left := 0.0
	if who:
		for one: String in KartRound.SECONDS:
			left = maxf(left, float(who.get(one)) / KartRound.SECONDS[one])
	if left > 0.0:
		draw_arc(at, r * 1.12, -PI / 2.0, -PI / 2.0 + TAU * left, 48, Color("#ff9a2e"), 13.0, true)
