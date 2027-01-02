class_name CoinBar
extends TextureRect
## The plate with the coins in the corner of the screen. Coins fly into it one by one.

const COIN := preload("res://assets/ui/coin.png")

## What the plate counts: coins of the whole game, unless somebody shows another number.
var amount := -1:
	set(value):
		amount = value
		_refresh()
var _number: Label
var _coming := 0


func _ready() -> void:
	texture = load("res://assets/ui/coin_bar.png")
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	size = Vector2(290, 117)
	pivot_offset = Vector2(56, 58)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_number = Label.new()
	_number.position = Vector2(116, 27)
	_number.size = Vector2(150, 68)
	_number.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_number.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(_number, 44)
	add_child(_number)
	Save.coins_changed.connect(_refresh.unbind(1))
	_refresh()


func _refresh() -> void:
	if _number:
		_number.text = str((amount if amount >= 0 else Save.coins) - _coming)


func pop() -> void:
	scale = Vector2(1.10, 1.10)
	create_tween().tween_property(self, "scale", Vector2.ONE, 0.15)


## Too few coins: the plate shakes its head.
func shake() -> void:
	var tween := create_tween()
	for angle: float in [0.07, -0.07, 0.05, -0.05, 0.0]:
		tween.tween_property(self, "rotation", angle, 0.08)


## Coins jump out of a point of the screen and fly here; the number grows as they arrive.
## So many are still on their way.
func coming() -> int:
	return _coming


## most = so many coins fly, each of them may stand for several.
func coins_from(layer: Control, at: Vector2, count: int, most := 30) -> void:
	_coming += count
	_refresh()
	var pieces := mini(count, most)  # a treasure: every coin stands for a few
	var goal := global_position + Vector2(56, 58)
	for i in pieces:
		var worth := count * (i + 1) / pieces - count * i / pieces
		var coin := TextureRect.new()
		coin.texture = COIN
		coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		coin.size = Vector2(64, 64)
		coin.pivot_offset = coin.size / 2.0
		coin.mouse_filter = Control.MOUSE_FILTER_IGNORE
		coin.position = at - coin.size / 2.0
		coin.scale = Vector2.ZERO
		layer.add_child(coin)
		var spread := at + Vector2.from_angle(randf() * TAU) * randf_range(70, 170) - coin.size / 2.0
		var fly := create_tween()
		fly.tween_property(coin, "scale", Vector2.ONE, 0.15).set_delay(i * 0.03)
		fly.parallel().tween_property(coin, "position", spread, 0.4).set_delay(i * 0.03).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		fly.tween_property(coin, "position", goal - coin.size / 2.0, 0.45).set_delay(i * 0.07).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		fly.tween_callback(func() -> void:
			coin.queue_free()
			_coming -= worth
			_refresh()
			Sounds.play(self, "coin", -10.0, 1.0 + 0.04 * i)
			pop())
