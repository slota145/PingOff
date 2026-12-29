class_name BattleScore
extends Control
## The top of the screen during a round: how many fish both teams hold (a bar of ten from each side) and the time.

const FISH := preload("res://assets/ui/battle_fish.png")
const SNOWMAN := preload("res://assets/ui/battle_snowman.png")
const CROWN := preload("res://assets/ui/battle_crown.png")
const COLORS: Array[Color] = [Color("#2f8fff"), Color("#ff8420"), Color("#f03c3c")]
const FLAKE := preload("res://assets/icons/snowflake.svg")
const WIDE := 640.0

var fish: Array[int] = [0, 0]
var seconds := 0
## Next fish wins.
var golden := false
## The points that win; hunt = snowmen are counted (the player's team against the best of the others), not fish.
var goal := BattleRound.GOAL
var hunt := false
## The last penguin game: only how many are left, and at first the seconds until the storm comes.
var royal := false
var face: Texture2D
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
	if golden or hunt and not royal or fish[0] >= goal - 2 or fish[1] >= goal - 2:
		queue_redraw()


func show_royal(left: int, wait: int) -> void:
	if fish[0] == left and seconds == maxi(wait, 0):
		return
	if fish[0] != left:
		_pop[0] = 1.0
	fish[0] = left
	seconds = maxi(wait, 0)
	queue_redraw()


func _draw_royal() -> void:
	var wide := 176.0
	draw_style_box(_plate(), Rect2(WIDE / 2.0 - wide / 2.0, 6, wide, 74))
	var beat := 1.0 + 0.35 * _pop[0]
	if face:
		draw_texture_rect(face, Rect2(Vector2(WIDE / 2.0 - 40, 43) - Vector2(38, 38) * beat, Vector2(76, 76) * beat), false)
	_text(str(fish[0]), Vector2(WIDE / 2.0 + 38, 64), int(60 * beat), Color.WHITE)
	if seconds > 0:
		var at := Vector2(WIDE / 2.0 + 150, 43)
		draw_circle(at, 38, Color(0.35, 0.62, 0.92, 0.85), true, -1.0, true)
		draw_texture_rect(FLAKE, Rect2(at - Vector2(36, 36), Vector2(72, 72)), false, Color(1, 1, 1, 0.35))
		_text(str(seconds), at + Vector2(0, 15), 42, Color.WHITE)


func _draw() -> void:
	if royal:
		_draw_royal()
		return
	var gap := 165.0 / goal
	for team in 2:
		var color := COLORS[2 if hunt and team == 1 else team]
		var way := 1.0 if team == 0 else -1.0
		var at := Vector2(48 if team == 0 else WIDE - 48, 44)
		var from := at.x + way * 44.0
		for i in goal:
			var middle := Vector2(from + way * (12.0 + i * gap), 44)
			draw_circle(middle, minf(9.0, gap * 0.55), Color(0.09, 0.24, 0.44, 0.7), true, -1.0, true)
			if i < fish[team]:
				draw_circle(middle, minf(7.0, gap * 0.43), color.lightened(0.25 if fish[team] >= goal - 2 and sin(_time * 9.0) > 0.0 else 0.0), true, -1.0, true)
		var beat := 1.0 + 0.3 * _pop[team]
		draw_circle(at, 45.0 * beat, Color.WHITE, true, -1.0, true)
		draw_circle(at, 40.0 * beat, color, true, -1.0, true)
		if hunt:
			draw_texture_rect(SNOWMAN, Rect2(at + Vector2(-19, -42), Vector2(38, 38)), false)
			if fish[team] > fish[1 - team]:  # the best team has the crown
				draw_texture_rect(CROWN, Rect2(at + Vector2(-60 if team == 0 else 12, -52 + 2.0 * sin(_time * 5.0)), Vector2(48, 40)), false)
		else:
			draw_texture_rect(FISH, Rect2(at + Vector2(-20, -38), Vector2(40, 31)), false)
		_text(str(fish[team]), at + Vector2(0, 32), 42, Color.WHITE)
	var box := Rect2(WIDE / 2.0 - 52, 14, 104, 56)
	draw_style_box(_plate(), box)
	if golden:
		var big := 1.0 + 0.12 * sin(_time * 8.0)
		draw_texture_rect(SNOWMAN if hunt else FISH, Rect2(box.get_center() - Vector2(32, 32 if hunt else 25) * big, Vector2(64, 64 if hunt else 50) * big), false, Color(1.0, 0.92, 0.35))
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
