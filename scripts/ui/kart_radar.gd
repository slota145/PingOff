class_name KartRadar
extends Control
## The arena from above, turned so that the player always drives upwards: blue and red heads, presents as small stars.

var _game: KartMelee
var heads: Array[Texture2D] = []


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func show_battle(game: KartMelee) -> void:
	_game = game
	queue_redraw()


func _draw() -> void:
	if _game == null:
		return
	var middle := size / 2.0
	var big := size.x / 2.0
	draw_circle(middle, big, Color("#26486b", 0.85), true, -1.0, true)
	draw_circle(middle, big - 5.0, Color("#dff2fd", 0.85), true, -1.0, true)
	draw_circle(middle + _spot(Vector2.ZERO), 0.13 * big, Color("#26486b", 0.4), true, -1.0, true)
	for i in _game.arena.boxes.size():
		if _game.there(i):
			var at := middle + _spot(_game.arena.boxes[i])
			draw_rect(Rect2(at - Vector2(3.5, 3.5), Vector2(7, 7)), Color("#ffb01f"))
	for i in range(_game.fighters.size() - 1, -1, -1):
		var who := _game.fighters[i]
		var at := middle + _spot(who.at)
		var r := 17.0 if i == 0 else 12.0
		draw_circle(at, r, Color("#ff9a2e") if i == 0 else KartFighterActor.BLUE if _game.friends(who, _game.me) else KartFighterActor.RED, true, -1.0, true)
		draw_texture_rect(heads[i], Rect2(at - Vector2.ONE * r * 0.85, Vector2.ONE * r * 1.7), false)


func _spot(at: Vector2) -> Vector2:
	var to := at / _game.arena.radius * (size.x / 2.0 - 16.0)
	# forward (sin, cos) becomes up, the right hand stays right
	var nose := KartArena.way(_game.me.turn)
	return Vector2(-to.x * nose.y + to.y * nose.x, -(to.x * nose.x + to.y * nose.y))
