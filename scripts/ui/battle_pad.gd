class_name BattlePad
extends Control
## The thumbs: anywhere on the left half is a stick, on the right a big throw button and a star. A tap throws at the nearest enemy, a drag
## aims. Fingers are followed one by one (screen touches), a mouse works as one finger.

## way = where the finger points (length 0..1, zero = a tap: choose for me).
signal released(star: bool, way: Vector2)
## The green button.
signal gadget_pressed

const STICK := 92.0
const THROW := 104.0
const STAR := 74.0
const GADGET := 62.0
const GREEN := Color("#4fd35c")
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
## How full the gadget is; star shows since the last golden one (BattleFighter.GOLD of them: the next one is golden).
var gadget := 0.0
var golden := 0:
	set(value):
		if value != golden:
			golden = value
			queue_redraw()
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
var _tool: Texture2D
var _tool_kick := 0.0
var _tool_shine := 0.0
var _throw: Texture2D = load("res://assets/ui/battle_button_throw.png")
var _star: Texture2D = load("res://assets/ui/battle_button_star.png")


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)


## The medals of this penguin on both buttons.
func set_style(picture: Texture2D, power: Texture2D, tool: Texture2D) -> void:
	_tool = tool
	_picture = picture
	_power = power
	queue_redraw()


func throw_at() -> Vector2:
	return size - Vector2(150, 142)


func star_at() -> Vector2:
	return size - Vector2(352, 104)


func gadget_at() -> Vector2:
	return size - Vector2(122, 346)


func _process(delta: float) -> void:
	time += delta
	_kick = maxf(0.0, _kick - delta * 6.0)
	_tool_kick = maxf(0.0, _tool_kick - delta * 5.0)
	_tool_shine = maxf(0.0, _tool_shine - delta)
	if star >= 1.0 or gadget >= 1.0 or _kick > 0.0 or _shine > 0.0 or _tool_kick > 0.0:
		_shine = maxf(0.0, _shine - delta)
		queue_redraw()


func set_star(value: float) -> void:
	if value != star:
		if value >= 1.0:
			_shine = 0.5
			Sounds.play(self, "golden_ready" if golden >= BattleFighter.GOLD else "star_ready", -7.0 if golden >= BattleFighter.GOLD else -9.0)
		star = value
		queue_redraw()


func set_gadget(value: float) -> void:
	if value >= 1.0 and gadget < 1.0:
		_tool_shine = 0.5
		Sounds.play(self, "gadget_ready", -13.0)
	if absf(value - gadget) > 0.004 or value >= 1.0 and gadget < 1.0:
		gadget = value
		queue_redraw()


## The gadget is of no use now.
func refuse_gadget() -> void:
	_tool_kick = 1.0
	Sounds.play(self, "star_wait", -17.0, 1.3)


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
	elif at.distance_to(gadget_at()) < GADGET * 1.5 and at.distance_to(gadget_at()) < at.distance_to(throw_at()) - 40.0:
		if gadget < 1.0:
			refuse_gadget()
		else:
			gadget_pressed.emit()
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
	_draw_gadget()
	# the star; every third one is golden
	middle = star_at()
	var ready := star >= 1.0
	var gold := golden >= BattleFighter.GOLD
	if gold:  # rays turn behind it
		for i in 12:
			var a := i * TAU / 12.0 + time * (0.9 if ready else 0.25)
			var far := STAR + (42.0 + 7.0 * sin(time * 5.0 + i) if ready else 16.0)
			var one := Vector2.from_angle(a)
			draw_colored_polygon(PackedVector2Array([middle + one.rotated(-0.11) * (STAR - 6.0), middle + one * far, middle + one.rotated(0.11) * (STAR - 6.0)]),
				Color.from_hsv(fmod(i / 12.0 + time * 0.3, 1.0), 0.70, 1.0, 1.0) if ready else Color(1.0, 0.82, 0.25, 0.55))
	for i in BattleFighter.GOLD + 1:  # how many until then
		var at := middle + Vector2.from_angle(-PI / 2.0 + (i - 1) * 0.42) * (STAR + 27.0)
		if gold and ready:
			break
		_small_star(at, 15.0 if i == BattleFighter.GOLD else 11.0, i < golden, i == BattleFighter.GOLD)
	var beat := 1.0 + (0.06 * sin(time * 7.0) if ready else 0.0) + _shine * 0.4
	draw_circle(middle, (STAR + 8.0) * beat, Color(0.10, 0.27, 0.48, 0.28) if not ready else Color(1.0, 0.78, 0.15, 0.65), true, -1.0, true)
	draw_arc(middle, STAR, 0, TAU, 40, Color(1, 1, 1, 0.25), 11.0, true)
	if star > 0.01:
		draw_arc(middle, STAR, -PI / 2.0, -PI / 2.0 + TAU * minf(star, 1.0), 40, Color("#ffd23c"), 11.0, true)
	draw_circle(middle, STAR - 9.0, (Color("#ffd640") if gold else Color("#fff3c4")) if ready else Color(0.66, 0.76, 0.85, 0.5), true, -1.0, true)
	_put(_power if _power else STAR_SIGN, middle, ((STAR - 10.0) * 2.0 if _power else 98.0) * beat, Color.WHITE if ready else Color(0.62, 0.70, 0.80, 0.8))
	if aiming and aims_star:
		_knob(middle, STAR)


func _small_star(at: Vector2, wide: float, full: bool, last: bool) -> void:
	var points := PackedVector2Array()
	for k in 10:
		points.append(at + Vector2.from_angle(-PI / 2.0 + k * PI / 5.0) * wide * (1.0 if k % 2 == 0 else 0.48))
	draw_colored_polygon(points, Color("#ffd23c") if full or last and golden >= BattleFighter.GOLD else Color(0.08, 0.24, 0.46, 0.6))
	points.append(points[0])
	draw_polyline(points, Color("#ffc21f") if last else Color(1, 1, 1, 0.85), 3.0, true)


## Green, fills up by itself, hops when it is ready.
func _draw_gadget() -> void:
	var ready := gadget >= 1.0
	var middle := gadget_at() + Vector2(sin(time * 60.0) * 7.0 * _tool_kick, 0)
	var beat := 1.0 + (0.05 * sin(time * 6.0) if ready else 0.0) + _tool_shine * 0.4
	draw_circle(middle, (GADGET + 8.0) * beat, Color(0.42, 0.93, 0.45, 0.6) if ready else Color(0.10, 0.27, 0.48, 0.28), true, -1.0, true)
	draw_arc(middle, GADGET, 0, TAU, 36, Color(1, 1, 1, 0.25), 10.0, true)
	if gadget > 0.01:
		draw_arc(middle, GADGET, -PI / 2.0, -PI / 2.0 + TAU * minf(gadget, 1.0), 36, GREEN, 10.0, true)
	draw_circle(middle, GADGET - 8.0, Color("#e2ffdc") if ready else Color(0.66, 0.76, 0.85, 0.5), true, -1.0, true)
	if _tool:
		_put(_tool, middle, (GADGET - 8.0) * 2.0 * beat, Color.WHITE if ready else Color(0.62, 0.70, 0.80, 0.8))


const STAR_SIGN := preload("res://assets/ui/battle_star.png")


func _knob(middle: Vector2, wide: float) -> void:
	draw_circle(middle + aim * wide, 34.0, Color(1, 1, 1, 0.85), true, -1.0, true)
	draw_arc(middle + aim * wide, 34.0, 0, TAU, 28, Color("#ff8a2a"), 6.0, true)


func _put(picture: Texture2D, middle: Vector2, wide: float, color: Color) -> void:
	var box := picture.get_size() * wide / maxf(picture.get_size().x, picture.get_size().y)
	draw_texture_rect(picture, Rect2(middle - box / 2.0, box), false, color)
