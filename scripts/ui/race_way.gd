class_name RaceWay
extends Control
## The way to the finish as a strip of ice with the heads of all racers on it.

var heads: Array[Texture2D] = []
var _at := PackedFloat32Array([0, 0, 0, 0, 0, 0])


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func show_race(race: RaceRound) -> void:
	for who in race.racers:
		_at[who.index] = clampf(inverse_lerp(RaceTrack.GRID, RaceTrack.FINISH, who.s), 0.0, 1.0)
	queue_redraw()


func _draw() -> void:
	var y := size.y * 0.58
	var from := 30.0
	var to := size.x - 40.0
	draw_line(Vector2(from, y), Vector2(to, y), Color("#26486b"), 26.0)
	draw_circle(Vector2(from, y), 13.0, Color("#26486b"))
	draw_circle(Vector2(to, y), 13.0, Color("#26486b"))
	draw_line(Vector2(from, y), Vector2(to, y), Color("#d8f2fd"), 14.0)
	draw_circle(Vector2(from, y), 7.0, Color("#d8f2fd"))
	for i in 8:  # the chequered flag
		draw_rect(Rect2(to + i % 2 * 11.0 - 4.0, y - 24.0 + i / 2 * 11.0, 11, 11), Color("#26486b") if (i + i / 2) % 2 else Color.WHITE)
	for i in range(heads.size() - 1, -1, -1):  # the player on top
		var big := 66.0 if i == 0 else 44.0
		var middle := Vector2(lerpf(from, to, _at[i]), y - (4.0 if i == 0 else 0.0))
		draw_circle(middle, big * 0.52, Color("#ff9a2e") if i == 0 else Color("#26486b"))
		draw_circle(middle, big * 0.45, Color("#e8f7fe"))
		draw_texture_rect(heads[i], Rect2(middle - Vector2.ONE * big * 0.42, Vector2.ONE * big * 0.84), false)
