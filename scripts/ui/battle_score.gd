class_name BattleScore
extends Control
## The top of the screen during a round: how many fish both teams hold (a bar of ten from each side) and the time.

const FISH := preload("res://assets/ui/battle_fish.png")
const COLORS: Array[Color] = [Color("#2f8fff"), Color("#ff8420")]
const WIDE := 640.0

var fish: Array[int] = [0, 0]
var seconds := 0
## Next fish wins.
var golden := false
var _pop: Array[float] = [0.0, 0.0]
var _font: Font = load("res://ui/fonts/baloo2_800.ttf")
var _time := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(WIDE, 92)


func show_state(blue: int, orange: int, left: int) -> void:
	if fish[0] == blue and fish[1] == orange and seconds == left:
		return
	for team in 2:
		var now := blue if team == 0 else orange
		if now > fish[team]:
			_pop[team] = 1.0
		fish[team] = now
	seconds = left
	queue_redraw()


## The middle of the counter of a team on the screen.
func place(team: int) -> Vector2:
	return get_global_transform_with_canvas() * Vector2(48 if team == 0 else WIDE - 48, 44)


func _process(delta: float) -> void:
	_time += delta
	for team in 2:
		if _pop[team] > 0.0:
			_pop[team] = maxf(0.0, _pop[team] - delta * 3.5)
			queue_redraw()
	if golden or fish[0] >= 8 or fish[1] >= 8:
		queue_redraw()


func _draw() -> void:
	for team in 2:
		var way := 1.0 if team == 0 else -1.0
		var at := Vector2(48 if team == 0 else WIDE - 48, 44)
		var from := at.x + way * 44.0
		for i in BattleRound.GOAL:
			var middle := Vector2(from + way * (12.0 + i * 16.5), 44)
			draw_circle(middle, 9.0, Color(0.09, 0.24, 0.44, 0.7), true, -1.0, true)
			if i < fish[team]:
				draw_circle(middle, 7.0, COLORS[team].lightened(0.25 if fish[team] >= 8 and sin(_time * 9.0) > 0.0 else 0.0), true, -1.0, true)
		var beat := 1.0 + 0.3 * _pop[team]
		draw_circle(at, 45.0 * beat, Color.WHITE, true, -1.0, true)
		draw_circle(at, 40.0 * beat, COLORS[team], true, -1.0, true)
		draw_texture_rect(FISH, Rect2(at + Vector2(-20, -38), Vector2(40, 31)), false)
		_text(str(fish[team]), at + Vector2(0, 32), 42, Color.WHITE)
	var box := Rect2(WIDE / 2.0 - 52, 14, 104, 56)
	draw_style_box(_plate(), box)
	if golden:
		var big := 1.0 + 0.12 * sin(_time * 8.0)
		draw_texture_rect(FISH, Rect2(box.get_center() - Vector2(32, 25) * big, Vector2(64, 50) * big), false, Color(1.0, 0.92, 0.35))
	else:
		_text(str(seconds), Vector2(WIDE / 2.0, 58), 46, Color.WHITE if seconds > 10 else Color("#ffd23c"))

var _back: StyleBoxFlat


func _plate() -> StyleBoxFlat:
	if _back == null:
		_back = StyleBoxFlat.new()
		_back.bg_color = Color(0.09, 0.24, 0.44, 0.75)
		_back.set_corner_radius_all(26)
	return _back


func _text(text: String, at: Vector2, tall: int, color: Color) -> void:
	var wide := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x
	draw_string_outline(_font, at - Vector2(wide / 2.0, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, 10, Color("#26486b"))
	draw_string(_font, at - Vector2(wide / 2.0, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, color)
