class_name RaceButton
extends Control
## The big round button of the race: empty, pictures running round like a wheel of fortune, or a power that waits for the thumb.

const SIZE := 214.0
const ALL: Array[String] = ["rocket", "snowball", "bubble", "magnet", "slime", "ball", "storm", "wings"]

var _pictures: Dictionary[String, Texture2D] = {}
var _power := ""
var _rolling := 0.0
var _left := 0.0
var _time := 0.0
var _size := 1.0
var _tilt := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	for what in ALL:
		var file := "res://assets/ui/race_%s.png" % what
		if ResourceLoader.exists(file):
			_pictures[what] = load(file)


func show_power(who: Racer) -> void:
	_power = who.power
	_rolling = who.rolling
	_left = 0.0
	for what: String in ["rocket", "bubble", "magnet", "wings"]:
		_left = maxf(_left, float(who.get(what)) / RaceRound.SECONDS[what])


func pop() -> void:
	_size = 1.35


func press() -> void:
	_size = 0.86


func shake() -> void:
	_tilt = 1.0


func _process(delta: float) -> void:
	_time += delta
	_size = lerpf(_size, 1.0, 1.0 - exp(-9.0 * delta))
	_tilt = maxf(0.0, _tilt - delta * 4.0)
	queue_redraw()


func _draw() -> void:
	var middle := size / 2.0
	var ready_ := _power != ""
	var big := _size * (1.0 + (0.045 * sin(_time * 6.0) if ready_ else 0.0))
	var r := SIZE * 0.44 * big
	draw_set_transform(middle, 0.18 * sin(_tilt * 22.0) * _tilt)
	if ready_:
		draw_circle(Vector2.ZERO, r * 1.13, Color(1.0, 0.72, 0.18, 0.55 + 0.35 * sin(_time * 6.0)))
	draw_circle(Vector2.ZERO, r * 1.03, Color("#26486b", 0.9 if ready_ or _rolling > 0.0 else 0.35))
	var what := _power
	if _rolling > 0.0:
		what = ALL[int(_time * 14.0) % ALL.size()]
	if what == "":
		draw_circle(Vector2.ZERO, r * 0.95, Color(0.86, 0.95, 1.0, 0.35))
	elif _pictures.has(what):
		draw_texture_rect(_pictures[what], Rect2(-Vector2.ONE * r, Vector2.ONE * r * 2.0), false)
	else:
		draw_circle(Vector2.ZERO, r * 0.95, Color.from_hsv(ALL.find(what) / 8.0, 0.5, 1.0))
	if _left > 0.0:
		draw_arc(Vector2.ZERO, r * 1.08, -PI / 2.0, -PI / 2.0 + TAU * _left, 48, Color("#ff9a2e"), 12.0)
	draw_set_transform(Vector2.ZERO)
