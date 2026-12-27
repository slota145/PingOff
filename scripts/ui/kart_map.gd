class_name KartMap
extends Control
## The track from above with the heads of all racers.

var heads: Array[Texture2D] = []
var _line := PackedVector2Array()
var _at := PackedVector2Array()
var _scale := 1.0
var _from := Vector2.ZERO


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func show_track(track: KartTrack) -> void:
	_line.clear()
	var box := Rect2()
	for i in 90:
		var at := track.at(i * track.long / 90.0, 0.0)
		var flat := Vector2(at.x, at.z)
		box = Rect2(flat, Vector2.ZERO) if i == 0 else box.expand(flat)
		_line.append(flat)
	var room := size - Vector2(44, 44)
	_scale = minf(room.x / box.size.x, room.y / box.size.y)
	_from = size / 2.0 - box.get_center() * _scale
	for i in _line.size():
		_line[i] = _line[i] * _scale + _from
	_line.append(_line[0])


func show_race(race: KartRound) -> void:
	_at.resize(race.racers.size())
	for who in race.racers:
		var at := race.track.at(who.s, who.u)
		_at[who.index] = Vector2(at.x, at.z) * _scale + _from
	queue_redraw()


func _draw() -> void:
	if _line.is_empty():
		return
	draw_polyline(_line, Color("#26486b", 0.9), 20.0, true)
	draw_polyline(_line, Color("#e4f5fd"), 11.0, true)
	draw_circle(_line[0], 9.0, Color("#ff5f6d"), true, -1.0, true)
	for i in range(mini(_at.size(), heads.size()) - 1, -1, -1):
		var big := 48.0 if i == 0 else 32.0
		draw_circle(_at[i], big * 0.54, Color("#ff9a2e") if i == 0 else Color("#26486b"), true, -1.0, true)
		draw_circle(_at[i], big * 0.45, Color("#e8f7fe"), true, -1.0, true)
		draw_texture_rect(heads[i], Rect2(_at[i] - Vector2.ONE * big * 0.42, Vector2.ONE * big * 0.84), false)
