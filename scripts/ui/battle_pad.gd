class_name BattlePad
extends Control
## The thumbs: anywhere on the left half is a stick, on the right a big throw button and a star. A tap throws at the nearest enemy, a drag
## aims. Fingers are followed one by one (screen touches), a mouse works as one finger.

## way = where the finger points (length 0..1, zero = a tap: choose for me).
signal released(star: bool, way: Vector2)

const STICK := 92.0
const THROW := 104.0
const STAR := 74.0
## A finger moved less than this has only tapped.
const TAP := 0.24

var stick := Vector2.ZERO
var aim := Vector2.ZERO
var aiming := false
var aims_star := false
## Shown on the buttons.
var ammo := 3.0:
	set(value):
		if absf(value - _drawn_ammo) > 0.02 or value == floorf(value) and value != ammo:
			_drawn_ammo = value
			queue_redraw()
		ammo = value
var star := 0.0
var time := 0.0
var _drawn_ammo := 3.0
var _stick_finger := -1
var _stick_from := Vector2.ZERO
var _stick_at := Vector2.ZERO
var _aim_finger := -1
var _aim_from := Vector2.ZERO
var _aim_at := Vector2.ZERO
var _kick := 0.0
var _shine := 0.0
var _picture: Texture2D
var _power: Texture2D
var _throw: Texture2D = load("res://assets/ui/battle_button_throw.png")
var _star: Texture2D = load("res://assets/ui/battle_button_star.png")


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)


## The medals of this penguin on both buttons.
func set_style(picture: Texture2D, power: Texture2D) -> void:
	_picture = picture
	_power = power
	queue_redraw()


func throw_at() -> Vector2:
	return size - Vector2(150, 142)


func star_at() -> Vector2:
	return size - Vector2(352, 104)


func _process(delta: float) -> void:
	time += delta
	_kick = maxf(0.0, _kick - delta * 6.0)
	if star >= 1.0 or _kick > 0.0 or _shine > 0.0:
		_shine = maxf(0.0, _shine - delta)
		queue_redraw()


func set_star(value: float) -> void:
	if value != star:
		if value >= 1.0:
			_shine = 0.5
			Sounds.play(self, "star_ready", -9.0)
		star = value
		queue_redraw()


## No snowball ready: the button shakes its head.
func refuse() -> void:
	_kick = 1.0
	Sounds.play(self, "star_wait", -19.0, 1.4)


func let_go() -> void:
	_stick_finger = -1
	_aim_finger = -1
	stick = Vector2.ZERO
	aim = Vector2.ZERO
	aiming = false
	queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		let_go()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var touch := event as InputEventScreenTouch
	if touch:
		var at := get_global_transform_with_canvas().affine_inverse() * touch.position
		if touch.pressed:
			_press(touch.index, at)
		else:
			_release(touch.index, touch.canceled)
		return
	var drag := event as InputEventScreenDrag
	if drag:
		var at := get_global_transform_with_canvas().affine_inverse() * drag.position
		if drag.index == _stick_finger:
			_stick_at = at
			var way := (at - _stick_from) / STICK
			if way.length() > 1.0:  # the stick goes along with the thumb
				_stick_from = at - way.normalized() * STICK
				way = way.normalized()
			stick = way if way.length() > 0.14 else Vector2.ZERO
			queue_redraw()
		elif drag.index == _aim_finger:
			_aim_at = at
			aim = ((at - _aim_from) / (THROW * 1.05)).limit_length()
			if aim.length() < TAP:
				aim = Vector2.ZERO
			queue_redraw()


func _press(finger: int, at: Vector2) -> void:
	if at.y < size.y * 0.2 and at.x > size.x * 0.8:
		return  # the home button
	if at.x < size.x * 0.46:
		if _stick_finger < 0 and at.y > size.y * 0.16:
			_stick_finger = finger
			_stick_from = at.clamp(Vector2(STICK, STICK), size - Vector2(STICK, STICK))
			_stick_at = at
			stick = Vector2.ZERO
			queue_redraw()
	elif _aim_finger < 0:
		aims_star = at.distance_to(star_at()) < STAR * 1.35 and at.distance_to(star_at()) < at.distance_to(throw_at())
		if not aims_star and at.distance_to(throw_at()) > THROW * 2.6:
			return
		if aims_star and star < 1.0:
			_shine = 0.3
			Sounds.play(self, "star_wait", -12.0)
			return
		_aim_finger = finger
		_aim_from = at
		_aim_at = at
		aim = Vector2.ZERO
		aiming = true
		queue_redraw()


func _release(finger: int, canceled: bool) -> void:
	if finger == _stick_finger:
		_stick_finger = -1
		stick = Vector2.ZERO
		queue_redraw()
	elif finger == _aim_finger:
		var way := aim
		_aim_finger = -1
		aiming = false
		aim = Vector2.ZERO
		queue_redraw()
		if not canceled:
			released.emit(aims_star, way)


func _draw() -> void:
	var from := _stick_from if _stick_finger >= 0 else Vector2(170, size.y - 160)
	var strong := 1.0 if _stick_finger >= 0 else 0.55
	draw_circle(from, STICK, Color(0.10, 0.30, 0.55, 0.20 * strong), true, -1.0, true)
	draw_arc(from, STICK, 0, TAU, 48, Color(1, 1, 1, 0.75 * strong), 7.0, true)
	draw_circle(from + stick * STICK * 0.72, 42.0, Color(1, 1, 1, 0.92 * strong), true, -1.0, true)
	draw_arc(from + stick * STICK * 0.72, 42.0, 0, TAU, 32, Color(0.18, 0.44, 0.72, 0.6 * strong), 5.0, true)
	# throwing: three pieces of the ring are three snowballs
	var middle := throw_at() + Vector2(sin(time * 60.0) * 7.0 * _kick, 0)
	var held := aiming and not aims_star
	draw_circle(middle, THROW + 9.0, Color(0.10, 0.27, 0.48, 0.30), true, -1.0, true)
	for i in 3:
		var full := clampf(_drawn_ammo - i, 0.0, 1.0)
		var a := -PI / 2.0 + i * TAU / 3.0 + 0.07
		draw_arc(middle, THROW, a, a + TAU / 3.0 - 0.14, 16, Color(1, 1, 1, 0.25), 13.0, true)
		if full > 0.02:
			draw_arc(middle, THROW, a, a + (TAU / 3.0 - 0.14) * full, 16, Color("#ffffff") if full >= 1.0 else Color("#8fcbff"), 13.0, true)
	draw_circle(middle, THROW - 10.0, Color(0.75, 0.89, 0.98, 0.62) if _drawn_ammo >= 1.0 else Color(0.58, 0.68, 0.78, 0.55), true, -1.0, true)
	var small := 0.92 if held else 1.0
	var shade := Color.WHITE if _drawn_ammo >= 1.0 else Color(0.75, 0.82, 0.9)
	_put(_picture if _picture else _throw, middle, (THROW - 12.0) * 2.0 * small if _picture else 128.0 * small, shade)
	if held:
		_knob(middle, THROW)
	# the star
	middle = star_at()
	var ready := star >= 1.0
	var beat := 1.0 + (0.06 * sin(time * 7.0) if ready else 0.0) + _shine * 0.4
	draw_circle(middle, (STAR + 8.0) * beat, Color(0.10, 0.27, 0.48, 0.28) if not ready else Color(1.0, 0.78, 0.15, 0.65), true, -1.0, true)
	draw_arc(middle, STAR, 0, TAU, 40, Color(1, 1, 1, 0.25), 11.0, true)
	if star > 0.01:
		draw_arc(middle, STAR, -PI / 2.0, -PI / 2.0 + TAU * minf(star, 1.0), 40, Color("#ffd23c"), 11.0, true)
	draw_circle(middle, STAR - 9.0, Color("#fff3c4") if ready else Color(0.66, 0.76, 0.85, 0.5), true, -1.0, true)
	_put(_power if _power else STAR_SIGN, middle, ((STAR - 10.0) * 2.0 if _power else 98.0) * beat, Color.WHITE if ready else Color(0.62, 0.70, 0.80, 0.8))
	if aiming and aims_star:
		_knob(middle, STAR)

const STAR_SIGN := preload("res://assets/ui/battle_star.png")


func _knob(middle: Vector2, wide: float) -> void:
	draw_circle(middle + aim * wide, 34.0, Color(1, 1, 1, 0.85), true, -1.0, true)
	draw_arc(middle + aim * wide, 34.0, 0, TAU, 28, Color("#ff8a2a"), 6.0, true)


func _put(picture: Texture2D, middle: Vector2, wide: float, color: Color) -> void:
	var box := picture.get_size() * wide / maxf(picture.get_size().x, picture.get_size().y)
	draw_texture_rect(picture, Rect2(middle - box / 2.0, box), false, color)
