class_name FloePad
extends Control
## The thumbs on the island: the left half is a stick, on the right a big button that throws as long as it is held and a smaller one that jumps;
## a finger dragged anywhere on the right half (also from the big button) turns the view.

## by = metres... of the finger as a part of the height of the screen.
signal turned(by: Vector2)
signal jump_pressed
signal swap_pressed
signal ride_pressed
signal shout_pressed
signal slide_pressed

const STICK := 92.0
const THROW := 104.0
const JUMP := 72.0
const SWAP := 70.0
const RIDE := 78.0
const SHOUT := 50.0
const SLIDE := 66.0

var stick := Vector2.ZERO
var firing := false
## The view has been moved by hand (seconds ago).
var idle := 99.0
var picture: Texture2D:
	set(value):
		if value != picture:
			picture = value
			queue_redraw()
## How full the launcher is, 0..1, and whether it is being filled.
var load_ := 1.0
var filling := false
var locked := false
## Only the jump button: in the whale and in the air.
var plain := false:
	set(value):
		if plain != value:
			plain = value
			queue_redraw()
## A launcher on the snow that can be changed for the one in hand (or null), with the colours of their rarities.
var offer: Texture2D:
	set(value):
		if value != offer:
			if not offer:
				_offered = 0.0
			offer = value
			queue_redraw()
var offer_color := Color.WHITE
var mine: Texture2D
var mine_color := Color.WHITE
## 1 = a sledge stands here, 2 = one sits on it.
var ride := 0:
	set(value):
		if value != ride:
			ride = value
			queue_redraw()
## The chosen shout (a picture in a bubble) or null.
var shout: Texture2D
## How much of the rest after a slide is still to come: 0..1.
var rest := 0.0
var _belly: Texture2D = load("res://assets/ui/floe_belly.png")
var _slide_time := 0.0
var _sledge: Texture2D = load("res://assets/ui/floe_sledge.png")
var _offered := 0.0
var _stick_finger := -1
var _stick_from := Vector2.ZERO
var _look_finger := -1
var _fire_finger := -1
var _jump_time := 0.0
var _time := 0.0
var _drawn := Vector3.ZERO


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)


func throw_at() -> Vector2:
	return size - Vector2(150, 150)


func jump_at() -> Vector2:
	return size - Vector2(150, 150) if plain else size - Vector2(342, 100)


func swap_at() -> Vector2:
	return size - Vector2(520, 130)


func slide_at() -> Vector2:
	return size - Vector2(322, 264)


func ride_at() -> Vector2:
	return size - Vector2(118, 356)


func shout_at() -> Vector2:
	return size - Vector2(56, 494)


func _process(delta: float) -> void:
	_offered = minf(1.0, _offered + delta * 5.0)
	_time += delta
	idle = 0.0 if _look_finger >= 0 else idle + delta
	_jump_time = maxf(0.0, _jump_time - delta * 5.0)
	_slide_time = maxf(0.0, _slide_time - delta * 5.0)
	var now := Vector3(load_, float(locked) + float(filling) * 2.0 + rest * 0.5, _jump_time + 2.0 * _slide_time)
	if now != _drawn or plain or offer or ride == 1:
		_drawn = now
		queue_redraw()


func let_go() -> void:
	_stick_finger = -1
	_look_finger = -1
	_fire_finger = -1
	stick = Vector2.ZERO
	firing = false
	queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		let_go()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var touch := event as InputEventScreenTouch
	if touch:
		if touch.pressed:
			_press(touch.index, get_global_transform_with_canvas().affine_inverse() * touch.position)
		else:
			_release(touch.index)
		return
	var drag := event as InputEventScreenDrag
	if not drag:
		return
	if drag.index == _stick_finger:
		var at := get_global_transform_with_canvas().affine_inverse() * drag.position
		var way := (at - _stick_from) / STICK
		if way.length() > 1.0:
			_stick_from = at - way.normalized() * STICK
			way = way.normalized()
		stick = way if way.length() > 0.16 else Vector2.ZERO
		queue_redraw()
	elif drag.index == _look_finger or drag.index == _fire_finger:
		idle = 0.0
		turned.emit(drag.relative / maxf(1.0, get_viewport_rect().size.y))


func _press(finger: int, at: Vector2) -> void:
	if at.y < size.y * 0.2 and at.x > size.x * 0.86:
		return  # the home button
	if shout and not plain and at.distance_to(shout_at()) < SHOUT * 1.15:
		shout_pressed.emit()
	elif ride > 0 and at.distance_to(ride_at()) < RIDE * 1.2:
		ride_pressed.emit()
		if _look_finger < 0:
			_look_finger = finger
	elif offer and at.distance_to(swap_at()) < SWAP * 1.25:
		swap_pressed.emit()
		if _look_finger < 0:
			_look_finger = finger
	elif not plain and at.distance_to(slide_at()) < SLIDE * 1.3:
		_slide_time = 1.0
		slide_pressed.emit()
		if _look_finger < 0:
			_look_finger = finger
	elif at.distance_to(jump_at()) < JUMP * (1.9 if plain else 1.3):
		_jump_time = 1.0
		jump_pressed.emit()
		if _look_finger < 0:
			_look_finger = finger
	elif at.x < size.x * 0.44:
		if _stick_finger < 0 and at.y > size.y * 0.16:
			_stick_finger = finger
			_stick_from = at.clamp(Vector2(STICK, STICK), size - Vector2(STICK, STICK))
			stick = Vector2.ZERO
			queue_redraw()
	elif not plain and at.distance_to(throw_at()) < THROW * 1.35 and _fire_finger < 0:
		_fire_finger = finger
		firing = true
		queue_redraw()
	elif _look_finger < 0:
		_look_finger = finger


func _release(finger: int) -> void:
	if finger == _stick_finger:
		_stick_finger = -1
		stick = Vector2.ZERO
		queue_redraw()
	if finger == _look_finger:
		_look_finger = -1
	if finger == _fire_finger:
		_fire_finger = -1
		firing = false
		queue_redraw()


func _draw() -> void:
	var from := _stick_from if _stick_finger >= 0 else Vector2(170, size.y - 160)
	var strong := 1.0 if _stick_finger >= 0 else 0.55
	draw_circle(from, STICK, Color(0.10, 0.30, 0.55, 0.20 * strong), true, -1.0, true)
	draw_arc(from, STICK, 0, TAU, 48, Color(1, 1, 1, 0.75 * strong), 7.0, true)
	draw_circle(from + stick * STICK * 0.72, 42.0, Color(1, 1, 1, 0.92 * strong), true, -1.0, true)
	draw_arc(from + stick * STICK * 0.72, 42.0, 0, TAU, 32, Color(0.18, 0.44, 0.72, 0.6 * strong), 5.0, true)
	if not plain:
		var middle := throw_at()
		var small := 0.92 if firing else 1.0
		draw_circle(middle, THROW + 9.0, Color(0.10, 0.27, 0.48, 0.30) if not locked else Color(1.0, 0.55, 0.15, 0.75), true, -1.0, true)
		draw_arc(middle, THROW, 0, TAU, 40, Color(1, 1, 1, 0.25), 13.0, true)
		if load_ > 0.01:
			draw_arc(middle, THROW, -PI / 2.0, -PI / 2.0 + TAU * minf(load_, 1.0), 48, Color("#8fcbff") if filling else Color.WHITE, 13.0, true)
		draw_circle(middle, THROW - 10.0, Color(0.75, 0.89, 0.98, 0.66), true, -1.0, true)
		if picture:
			_put(picture, middle, 158.0 * small, Color(0.75, 0.82, 0.9) if filling else Color.WHITE)
	var middle := jump_at()
	var r := (JUMP + (34.0 + 5.0 * sin(_time * 6.0) if plain else 0.0)) * (1.0 - 0.12 * _jump_time)
	draw_circle(middle, r + 8.0, Color(0.10, 0.27, 0.48, 0.30) if not plain else Color(1.0, 0.72, 0.18, 0.7), true, -1.0, true)
	draw_circle(middle, r, Color(0.36, 0.80, 0.45, 0.85), true, -1.0, true)
	draw_arc(middle, r, 0, TAU, 40, Color.WHITE, 7.0, true)
	# a thick arrow: up to jump, down to leave the whale
	var side := -1.0 if not plain else 1.0
	var arrow := PackedVector2Array()
	for p: Vector2 in [Vector2(0, 0.55), Vector2(0.48, 0.05), Vector2(0.2, 0.05), Vector2(0.2, -0.45), Vector2(-0.2, -0.45), Vector2(-0.2, 0.05), Vector2(-0.48, 0.05)]:
		arrow.append(middle + Vector2(p.x, p.y * side) * r)
	draw_colored_polygon(arrow, Color.WHITE)
	if not plain:
		_draw_slide()
	if shout and not plain:
		_put(shout, shout_at(), SHOUT * 2.0, Color(1, 1, 1, 0.9))
	if offer:
		_draw_swap()
	if ride > 0:
		_draw_ride()


## On the belly; the ring fills up while the penguin rests.
func _draw_slide() -> void:
	var at := slide_at()
	var r := SLIDE * (1.0 - 0.12 * _slide_time)
	var ready_ := rest <= 0.0
	draw_circle(at, r + 8.0, Color(0.10, 0.27, 0.48, 0.30), true, -1.0, true)
	draw_circle(at, r, Color(0.20, 0.62, 0.95, 0.88) if ready_ else Color(0.42, 0.56, 0.70, 0.7), true, -1.0, true)
	draw_arc(at, r, 0, TAU, 40, Color(1, 1, 1, 1.0 if ready_ else 0.3), 7.0, true)
	if not ready_:
		draw_arc(at, r, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - rest), 40, Color.WHITE, 7.0, true)
	_put(_belly, at, r * 1.75, Color(1, 1, 1, 1.0 if ready_ else 0.6))


## The sledge: hop on; when one sits on it small, with an arrow down: hop off.
func _draw_ride() -> void:
	var at := ride_at()
	var on := ride == 1
	var r := RIDE * ((1.0 + 0.06 * sin(_time * 7.0)) if on else 0.8)
	draw_circle(at, r + 9.0, Color("#ffd23c") if on else Color(0.10, 0.27, 0.48, 0.4), true, -1.0, true)
	draw_circle(at, r, Color.WHITE, true, -1.0, true)
	draw_circle(at, r - 6.0, Color("#8fd3f7"), true, -1.0, true)
	_put(_sledge, at, r * 1.8, Color.WHITE)
	if on:
		return
	var tip := at + Vector2(-r * 0.86, r * 0.42)
	draw_circle(tip, 30.0, Color.WHITE, true, -1.0, true)
	draw_circle(tip, 26.0, Color("#ff7a5c"), true, -1.0, true)
	var arrow := PackedVector2Array()
	for p: Vector2 in [Vector2(0, 0.62), Vector2(0.56, 0.02), Vector2(0.22, 0.02), Vector2(0.22, -0.52), Vector2(-0.22, -0.52), Vector2(-0.22, 0.02), Vector2(-0.56, 0.02)]:
		arrow.append(tip + p * 26.0)
	draw_colored_polygon(arrow, Color.WHITE)


## What lies on the snow, big; what is in the hand, small; and two arrows: one for the other.
func _draw_swap() -> void:
	var at := swap_at()
	var r := SWAP * (0.6 + 0.4 * _offered) * (1.0 + 0.05 * sin(_time * 7.0))
	draw_circle(at, r + 9.0, Color("#ffd23c"), true, -1.0, true)
	draw_circle(at, r, Color.WHITE, true, -1.0, true)
	draw_circle(at, r - 6.0, offer_color, true, -1.0, true)
	_put(offer, at, r * 1.75, Color.WHITE)
	var small := at + Vector2(-SWAP * 1.05, SWAP * 0.72)
	draw_circle(small, 37.0, Color.WHITE, true, -1.0, true)
	draw_circle(small, 32.0, mine_color, true, -1.0, true)
	if mine:
		_put(mine, small, 56.0, Color.WHITE)
	var middle := at + Vector2(-SWAP * 0.92, -SWAP * 0.42)
	draw_circle(middle, 27.0, Color(0.10, 0.27, 0.48), true, -1.0, true)
	draw_circle(middle, 24.0, Color(0.30, 0.76, 0.42), true, -1.0, true)
	for k in 2:
		var turn := PI * k - 0.35
		draw_arc(middle, 13.0, turn, turn + PI * 0.72, 12, Color.WHITE, 5.0, true)
		var tip := middle + Vector2.from_angle(turn + PI * 0.72) * 13.0
		var way := Vector2.from_angle(turn + PI * 0.72 + PI / 2.0)
		draw_colored_polygon(PackedVector2Array([tip + way * 10.0, tip + way.orthogonal() * 8.0, tip - way.orthogonal() * 8.0]), Color.WHITE)


func _put(what: Texture2D, middle: Vector2, wide: float, color: Color) -> void:
	var box := what.get_size() * wide / maxf(what.get_size().x, what.get_size().y)
	draw_texture_rect(what, Rect2(middle - box / 2.0, box), false, color)
