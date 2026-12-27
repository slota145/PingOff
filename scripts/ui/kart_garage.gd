class_name KartGarage
extends Screen
## All karts as cards: a tap takes one, a closed one is bought first.

signal chosen(id: String)

const CARD := Vector2(196, 190)

var now := ""
var _grid: GridContainer
var _bar: CoinBar


func _ready() -> void:
	var box := make_window("", 10)
	_grid = GridContainer.new()
	_grid.name = "Grid"
	_grid.columns = 6
	_grid.add_theme_constant_override("h_separation", 12)
	_grid.add_theme_constant_override("v_separation", 12)
	box.add_child(_grid)
	_bar = CoinBar.new()
	_bar.position = Vector2(20, 16)
	add_child(_bar)
	_fill()


func _fill() -> void:
	for old in _grid.get_children():
		_grid.remove_child(old)
		old.queue_free()
	for id: String in Catalog.KARTS:
		_grid.add_child(_card(id))


func _card(id: String) -> Button:
	var mine := Save.has_kart(id)
	var card := Button.new()
	card.name = id
	card.custom_minimum_size = CARD
	Ice.card(card, Color("#ffe48a") if id == now else Ice.PAPER, Ice.ORANGE if id == now else Color.TRANSPARENT)
	var file := Hud.ART % ("kart_car_" + id)
	if ResourceLoader.exists(file):
		var picture := Hud.picture_of(load(file), 120)
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		picture.offset_left = 10
		picture.offset_right = -10
		picture.offset_top = 8
		picture.offset_bottom = -48
		card.add_child(picture)
	if mine:
		var title := Ice.label("KART_" + id.to_upper(), 26)
		title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		title.offset_top = -48
		title.offset_bottom = -12
		card.add_child(title)
	else:
		var price := Ice.price(Catalog.KARTS[id], Save.coins >= Catalog.KARTS[id], 30)
		price.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
		price.grow_horizontal = Control.GROW_DIRECTION_BOTH
		price.grow_vertical = Control.GROW_DIRECTION_BEGIN
		price.position.y -= 8
		card.add_child(price)
	card.pressed.connect(_tap.bind(id, card))
	return card


func _tap(id: String, card: Button) -> void:
	if not Save.has_kart(id):
		if not Save.buy_kart(id):
			Ice.shake(card)
			_bar.shake()
			return
		Sounds.play(self, "success", -4.0)
		now = id
		chosen.emit(id)
		_fill()  # stays open: look what I have got!
		var new_ := _grid.get_node(id) as Control
		new_.pivot_offset = CARD / 2.0
		new_.scale = Vector2.ONE * 0.7
		new_.create_tween().tween_property(new_, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		return
	chosen.emit(id)
	go_back()


func go_back() -> void:
	queue_free()
