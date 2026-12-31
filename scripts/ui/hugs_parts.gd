class_name HugsParts
extends Screen
## What gets better for ever in the hug game: six big medals with stars, a tap buys the next star.

var _grid: GridContainer
var _coins: CoinBar


func _ready() -> void:
	var box := make_window("HUGS_PARTS", 10)
	_grid = GridContainer.new()
	_grid.name = "Grid"
	_grid.columns = 3
	_grid.add_theme_constant_override("h_separation", 14)
	_grid.add_theme_constant_override("v_separation", 14)
	box.add_child(_grid)
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)
	_coins = CoinBar.new()
	area.add_child(_coins)
	_fill("")


func _fill(bought: String) -> void:
	for child in _grid.get_children():
		_grid.remove_child(child)
		child.queue_free()
	for what: String in Catalog.HUGS_PARTS:
		var card := _card(what)
		_grid.add_child(card)
		if what == bought:
			card.scale = Vector2.ONE * 1.15
			card.create_tween().tween_property(card, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _card(what: String) -> Button:
	var price := Save.hugs_price(what)
	var card := Button.new()
	card.name = what
	card.custom_minimum_size = Vector2(250, 238)
	card.pivot_offset = card.custom_minimum_size / 2.0
	Ice.card(card, Ice.SKY if price == 0 else Ice.PAPER, Ice.GREEN if price == 0 else Color.TRANSPARENT)
	var art := Hud.picture_of(load(Hud.ART % ("hugs_" + what)), 112)
	art.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	art.position = Vector2(69, 14)
	art.size = Vector2(112, 112)
	card.add_child(art)
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_theme_constant_override("separation", 0)
	column.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	column.grow_vertical = Control.GROW_DIRECTION_BEGIN
	column.offset_bottom = -14
	card.add_child(column)
	column.add_child(Ice.label("HUGS_" + what.to_upper(), 25))
	var stars := HBoxContainer.new()
	stars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stars.alignment = BoxContainer.ALIGNMENT_CENTER
	stars.add_theme_constant_override("separation", 0)
	column.add_child(stars)
	for i in Catalog.HUGS_PARTS[what].size():
		var star := Hud.picture_of(load("res://assets/icons/star.svg"), 28)
		if i >= int(Save.hugs.parts.get(what, 0)):
			star.modulate = Color(0.35, 0.50, 0.68, 0.35)
		stars.add_child(star)
	if price > 0:
		var tag := Ice.price(price, Save.coins >= price, 26)
		tag.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		column.add_child(tag)
	else:
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 42)
		column.add_child(tick)
	card.pressed.connect(func() -> void:
		if price == 0:
			Sounds.play(self, "success", -12.0)
		elif Save.buy_hugs_part(what):
			Sounds.play(self, "power_up", -8.0)
			_fill(what)
		else:
			Ice.shake(card)
			_coins.shake())
	return card


func go_back() -> void:
	queue_free()
