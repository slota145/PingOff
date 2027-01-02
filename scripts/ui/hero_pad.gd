class_name HeroPad
extends Control
## The thumbs of the hero: a stick on the left; on the right a big button for getting about (held), one for the power, one down while in the air, and the suits one can
## change into. A finger dragged anywhere else on the right turns the view.

signal turned(by: Vector2)
signal move_pressed
signal power_pressed
## The thumb is up again; or it has been taken away by something else (a card, a film): then nothing happens.
signal power_released
signal power_dropped
signal hero_pressed(hero: String)
## Call the robot, or change its shape; and out of it.
signal robot_pressed
signal leave_pressed
## One of several robots.
signal robot_chosen(id: String)
## Every robot comes with a film, or only now and then.
signal films_pressed

const STICK := 92.0
const MOVE := 108.0
const POWER := 76.0
const DOWN := 60.0
const FACE := 50.0
const ROBOT := 64.0

var stick := Vector2.ZERO
var holding := false
var down := false
## The view has been moved by hand (seconds ago).
var idle := 99.0
var hero := "captain"
var open: Array[String] = []
## The robot one can call ("" = none yet), whether one sits in it, and as a vehicle.
var robot := ""
## All that are awake; with more than one the button unfolds their faces for a while.
var robots: Array[String] = []
var robots_open := 0.0
var inside := false
var machine := false
var films := false
## How much of the rest of the third button of the mech is still to come.
var rest_third := 0.0
## Seconds the button of the robot asks to be touched.
var ask_robot := 0.0
var _robot_hit := 0.0
## Many suits are folded away behind the one that is worn; a touch unfolds them for a while.
var unfolded := 0.0
## Is the hero in the air by itself: shows the arrow down.
var high := false
## The place on the screen one flies to (INF: none).
var spot := Vector2.INF
## How much of the rest of the power is still to come, 0..1, and whether it would hit something.
var rest := 0.0
var aimed := false
## How far the power is charged, whether it pours out now, and seconds the button asks to be held.
var charge := 0.0
var streaming := false
var ask_hold := false
## Seconds the big button asks to be touched.
var ask := 0.0
var _art: Dictionary[String, Texture2D] = {}
var _faces: Dictionary[String, Texture2D] = {}
var _stick_finger := -1
var _stick_from := Vector2.ZERO
var _look_finger := -1
var _move_finger := -1
var _down_finger := -1
var _power_finger := -1
var _press := 0.0
var _hit := 0.0
var _time := 0.0
var _arrow: Texture2D = load("res://assets/ui/hero_down.png")


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	for id in HeroBook.ORDER:
		_faces[id] = load("res://assets/ui/hero_face_%s.png" % id)


func move_at() -> Vector2:
	return size - Vector2(150, 150)


func power_at() -> Vector2:
	return size - Vector2(352, 104)


func down_at() -> Vector2:
	return size - Vector2(322, 266)


func robot_at() -> Vector2:
	return size - Vector2(150, 346)


func robot_face_at(k: int) -> Vector2:
	return robot_at() + Vector2(-142.0 * (robots.size() - k), -80)


func films_at() -> Vector2:
	return robot_face_at(0) + Vector2(-142, 0)


func unfold_robots() -> void:
	robots_open = 0.0 if robots_open > 0.0 else 6.0
	unfolded = 0.0


func folds() -> bool:
	return open.size() > 3


## More than five stand in two rows, the lower one leaves room for the button of the robot.
func face_at(k: int) -> Vector2:
	if open.size() > 5:
		var row := k / 5
		var last := mini(4, open.size() - 1 - row * 5)
		return Vector2(size.x - 62 - 228 * row - 114 * (last - k % 5), 182 + 112 * row)
	return Vector2(size.x - (62 if folds() else 172) - 114 * (open.size() - 1 - k), 182 if folds() else 54)


func fold_at() -> Vector2:
	return Vector2(size.x - 172, 54)


func _process(delta: float) -> void:
	_time += delta
	unfolded = maxf(0.0, unfolded - delta)
	robots_open = 0.0 if inside else maxf(0.0, robots_open - delta)
	idle = 0.0 if _look_finger >= 0 else idle + delta
	if _power_finger >= 0:
		_hit = maxf(_hit, 0.5)
	_press = move_toward(_press, 1.0 if holding else 0.0, delta * 9.0)
	_hit = maxf(0.0, _hit - delta * 5.0)
	_robot_hit = maxf(0.0, _robot_hit - delta * 4.0)
	queue_redraw()


func let_go() -> void:
	_stick_finger = -1
	_look_finger = -1
	_move_finger = -1
	_down_finger = -1
	stick = Vector2.ZERO
	holding = false
	down = false
	if _power_finger >= 0:
		_power_finger = -1
		power_dropped.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		let_go()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var touch := event as InputEventScreenTouch
	if touch:
		if touch.pressed:
			_touch(touch.index, get_global_transform_with_canvas().affine_inverse() * touch.position)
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
		stick = way if way.length() > 0.14 else Vector2.ZERO
	elif drag.index == _look_finger or drag.index == _move_finger or drag.index == _power_finger:
		idle = 0.0
		turned.emit(drag.relative / maxf(1.0, get_viewport_rect().size.y))


func _touch(finger: int, at: Vector2) -> void:
	if inside:  # only the face of the hero: out of the robot
		if at.distance_to(fold_at()) < FACE * 1.35:
			leave_pressed.emit()
			return
	elif folds() and at.distance_to(fold_at()) < FACE * 1.3:
		unfolded = 0.0 if unfolded > 0.0 else 5.0
		robots_open = 0.0
		return
	if robots_open > 0.0:
		if at.distance_to(films_at()) < ROBOT * 1.15:
			robots_open = 6.0
			films_pressed.emit()
			return
		for k in robots.size():
			if at.distance_to(robot_face_at(k)) < ROBOT * 1.15:
				robots_open = 0.0
				robot_chosen.emit(robots[k])
				return
	if not inside and open.size() > 1 and (unfolded > 0.0 or not folds()):
		for k in open.size():
			if at.distance_to(face_at(k)) < FACE * 1.2:
				unfolded = 0.0
				hero_pressed.emit(open[k])
				return
	if at.y < size.y * 0.16 and at.x > size.x * 0.86:
		return  # the home button
	if at.x < size.x * 0.44:
		if _stick_finger < 0 and at.y > size.y * 0.16:
			_stick_finger = finger
			_stick_from = at.clamp(Vector2(STICK, STICK), size - Vector2(STICK, STICK))
			stick = Vector2.ZERO
	elif high and at.distance_to(down_at()) < DOWN * 1.25:
		_down_finger = finger
		down = true
	elif robot != "" and at.distance_to(robot_at()) < ROBOT * 1.2:
		_robot_hit = 1.0
		ask_robot = 0.0
		robot_pressed.emit()
		if _look_finger < 0:
			_look_finger = finger
	elif at.distance_to(power_at()) < POWER * 1.3 and _power_finger < 0:
		_hit = 1.0
		_power_finger = finger  # dragged it turns the view as well
		power_pressed.emit()
	elif at.distance_to(move_at()) < MOVE * 1.4 and _move_finger < 0:
		_move_finger = finger
		holding = true
		ask = 0.0
		move_pressed.emit()
	elif _look_finger < 0:
		_look_finger = finger


func _release(finger: int) -> void:
	if finger == _stick_finger:
		_stick_finger = -1
		stick = Vector2.ZERO
	if finger == _look_finger:
		_look_finger = -1
	if finger == _move_finger:
		_move_finger = -1
		holding = false
	if finger == _power_finger:
		_power_finger = -1
		_hit = maxf(_hit, 0.6)
		power_released.emit()
	if finger == _down_finger:
		_down_finger = -1
		down = false


func _draw() -> void:
	if spot != Vector2.INF:
		draw_arc(spot, 17.0, 0, TAU, 32, Color(0.10, 0.27, 0.48, 0.35), 8.0, true)
		draw_arc(spot, 17.0, 0, TAU, 32, Color(1, 1, 1, 0.85), 4.0, true)
		draw_circle(spot, 3.5, Color(1, 1, 1, 0.85), true, -1.0, true)
	var from := _stick_from if _stick_finger >= 0 else Vector2(170, size.y - 160)
	var strong := 1.0 if _stick_finger >= 0 else 0.55
	draw_circle(from, STICK, Color(0.10, 0.30, 0.55, 0.20 * strong), true, -1.0, true)
	draw_arc(from, STICK, 0, TAU, 48, Color(1, 1, 1, 0.75 * strong), 7.0, true)
	draw_circle(from + stick * STICK * 0.72, 42.0, Color(1, 1, 1, 0.92 * strong), true, -1.0, true)
	draw_arc(from + stick * STICK * 0.72, 42.0, 0, TAU, 32, Color(0.18, 0.44, 0.72, 0.6 * strong), 5.0, true)
	var book: Dictionary = HeroBook.HEROES[hero]
	var color: Color = book.color
	var move: String = book.move
	var strike: String = book.power
	if inside and robot != "":
		var kind: Dictionary = HeroBook.ROBOTS[robot]
		color = kind.color
		move = kind.machine_move if machine else kind.beast_move
		strike = kind.machine_power if machine else kind.beast_power
	var middle := move_at()
	if ask > 0.0:  # touch me!
		var t := fposmod(_time * 1.1, 1.0)
		draw_arc(middle, MOVE + 6.0 + 44.0 * t, 0, TAU, 48, Color(1, 0.9, 0.3, 1.0 - t), 12.0, true)
	var r := MOVE * (1.0 - 0.07 * _press)
	draw_circle(middle, r + 10.0, Color(0.10, 0.27, 0.48, 0.30), true, -1.0, true)
	draw_circle(middle, r, color if _press < 0.5 else color.lightened(0.25), true, -1.0, true)
	draw_arc(middle, r, 0, TAU, 48, Color.WHITE, 8.0, true)
	_put("res://assets/ui/%s.png" % move, middle, r * 1.78, Color.WHITE)
	middle = power_at()
	r = POWER * (1.0 - 0.12 * _hit + 0.16 * charge)
	if charge >= 1.0:
		r *= 1.0 + 0.03 * sin(_time * 30.0)
	if ask_hold and _power_finger < 0 and not inside:  # hold me!
		var t := fposmod(_time * 0.7, 1.0)
		draw_arc(middle, POWER + 20.0, -PI / 2.0, -PI / 2.0 + TAU * minf(1.0, t * 1.25), 48, Color(1, 0.9, 0.3, 0.95 * (1.0 - smoothstep(0.85, 1.0, t))), 12.0, true)
	draw_circle(middle, r + 9.0, Color("#ffd23c") if aimed and rest <= 0.0 else Color(0.10, 0.27, 0.48, 0.30), true, -1.0, true)
	_put("res://assets/ui/%s.png" % strike, middle, r * 2.1, Color.WHITE if rest <= 0.0 else Color(0.72, 0.80, 0.9))
	if rest > 0.0:
		draw_arc(middle, r, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - rest), 40, Color.WHITE, 9.0, true)
	if charge > 0.0:  # full: it only waits for the thumb to go up
		var bright := Color("#ffd23c") if charge < 1.0 else Color("#ffd23c").lerp(Color.WHITE, 0.5 + 0.5 * sin(_time * 22.0))
		draw_arc(middle, r + 17.0, 0, TAU, 56, Color(0.10, 0.27, 0.48, 0.45), 20.0, true)
		draw_arc(middle, r + 17.0, -PI / 2.0, -PI / 2.0 + TAU * charge, 56, bright, 15.0, true)
	elif streaming:
		for k in 3:
			var a := _time * 6.0 + TAU * k / 3.0
			draw_arc(middle, r + 16.0, a, a + 1.3, 18, Color("#ffd23c"), 13.0, true)
	if robot != "":
		middle = robot_at()
		if ask_robot > 0.0:
			var t := fposmod(_time * 1.1, 1.0)
			draw_arc(middle, ROBOT + 6.0 + 40.0 * t, 0, TAU, 48, Color(1, 0.9, 0.3, 1.0 - t), 12.0, true)
		r = ROBOT * (1.0 - 0.14 * _robot_hit)
		draw_circle(middle, r + 8.0, Color("#ffd23c"), true, -1.0, true)
		_put("res://assets/ui/%s.png" % ((HeroBook.ROBOTS[robot].get("third", "robot_shift") as String) if inside else HeroBook.ROBOTS[robot].beast as String), middle, r * 2.1, Color.WHITE if not inside or rest_third <= 0.0 else Color(0.72, 0.80, 0.9))
		if inside and rest_third > 0.0:
			draw_arc(middle, r, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - rest_third), 40, Color.WHITE, 9.0, true)
	if robots_open > 0.0:
		_clapper(films_at())
		for k in robots.size():
			middle = robot_face_at(k)
			r = ROBOT + 2.0 * sin(_time * 5.0 + k)
			draw_circle(middle, r + 8.0, Color("#ffd23c") if robots[k] == robot else Color.WHITE, true, -1.0, true)
			_put("res://assets/ui/%s.png" % (HeroBook.ROBOTS[robots[k]].beast as String), middle, r * 2.1, Color.WHITE)
	if high:
		middle = down_at()
		r = DOWN * (0.9 if down else 1.0)
		draw_circle(middle, r + 7.0, Color(0.10, 0.27, 0.48, 0.30), true, -1.0, true)
		draw_texture_rect(_arrow, Rect2(middle - Vector2.ONE * r * 1.06, Vector2.ONE * r * 2.12), false)
	if inside:
		_face_out()
		return
	if folds():
		var t := 0.5 + 0.5 * sin(_time * 4.0)
		draw_circle(fold_at(), FACE + 7.0, Color("#ffd23c"), true, -1.0, true)
		draw_circle(fold_at(), FACE, (HeroBook.HEROES[hero].color as Color).lightened(0.35), true, -1.0, true)
		draw_texture_rect(_faces[hero], Rect2(fold_at() - Vector2.ONE * FACE, Vector2.ONE * FACE * 2.0), false)
		var tip := fold_at() + Vector2(0, FACE + 20.0 + (3.0 * t if unfolded <= 0.0 else -8.0))
		var s := 11.0 if unfolded <= 0.0 else -11.0
		draw_colored_polygon(PackedVector2Array([tip + Vector2(-17, -s), tip + Vector2(17, -s), tip + Vector2(0, s)]), Color("#ffd23c"))
	if open.size() > 1 and (unfolded > 0.0 or not folds()):
		for k in open.size():
			var at := face_at(k)
			var mine := open[k] == hero
			var wide := FACE * (1.0 if mine else 0.88)
			draw_circle(at, wide + 7.0, Color("#ffd23c") if mine else Color(0.10, 0.27, 0.48, 0.35), true, -1.0, true)
			draw_circle(at, wide, (HeroBook.HEROES[open[k]].color as Color).lightened(0.35), true, -1.0, true)
			draw_texture_rect(_faces[open[k]], Rect2(at - Vector2.ONE * wide, Vector2.ONE * wide * 2.0), false, Color.WHITE if mine else Color(0.92, 0.95, 1.0))



## The board one claps before a film; yellow = on.
func _clapper(at: Vector2) -> void:
	draw_circle(at, ROBOT + 8.0, Color("#ffd23c") if films else Color.WHITE, true, -1.0, true)
	draw_circle(at, ROBOT, Color("#dff1ff") if films else Color("#b9c6d6"), true, -1.0, true)
	var ink := Color("#3c4660")
	draw_rect(Rect2(at + Vector2(-38, -8), Vector2(76, 42)), ink)
	draw_colored_polygon(PackedVector2Array([at + Vector2(-13, 2), at + Vector2(17, 13), at + Vector2(-13, 25)]), Color("#ffd23c") if films else Color.WHITE)
	var open_ := 0.34 + 0.12 * sin(_time * 5.0) if films else 0.1
	draw_set_transform(at + Vector2(-38, -10), -open_)
	draw_rect(Rect2(0, -16, 76, 16), ink)
	for k in 4:
		var x := 6.0 + 18.0 * k
		draw_colored_polygon(PackedVector2Array([Vector2(x, -1), Vector2(x + 9, -1), Vector2(x + 15, -15), Vector2(x + 6, -15)]), Color.WHITE)
	draw_set_transform(Vector2.ZERO)


## The hero with an arrow that jumps out.
func _face_out() -> void:
	var at := fold_at()
	draw_circle(at, FACE + 7.0, Color("#ffd23c"), true, -1.0, true)
	draw_circle(at, FACE, (HeroBook.HEROES[hero].color as Color).lightened(0.35), true, -1.0, true)
	draw_texture_rect(_faces[hero], Rect2(at - Vector2.ONE * FACE, Vector2.ONE * FACE * 2.0), false)
	var tip := at + Vector2(0, FACE + 22.0 + 4.0 * sin(_time * 4.0))
	draw_colored_polygon(PackedVector2Array([tip + Vector2(-19, 12), tip + Vector2(0, -13), tip + Vector2(19, 12)]), Color("#ffd23c"))


func _put(file: String, middle: Vector2, wide: float, color: Color) -> void:
	if not _art.has(file):
		_art[file] = load(file)
	draw_texture_rect(_art[file], Rect2(middle - Vector2.ONE * wide / 2.0, Vector2.ONE * wide), false, color)
