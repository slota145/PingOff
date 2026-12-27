class_name FloeGliders
extends Screen
## The shop with gliders: a tap takes one, a closed one is bought first and is shown flying at once.

signal chosen(id: String)

const CARD := Vector2(176, 212)

var _grid: GridContainer
var _bar: CoinBar


func _ready() -> void:
	var box := make_window("FLOE_GLIDERS", 6)
	_grid = GridContainer.new()
	_grid.name = "Grid"
	_grid.columns = 6
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 10)
	box.add_child(_grid)
	_bar = CoinBar.new()
	_bar.position = Vector2(20, 16)
	add_child(_bar)
	_fill()


func _fill() -> void:
	for old in _grid.get_children():
		_grid.remove_child(old)
		old.queue_free()
	for id: String in Catalog.GLIDERS:
		_grid.add_child(_card(id))


func _card(id: String) -> Button:
	var mine := Save.has_glider(id)
	var now: bool = Save.floe.glider == id
	var card := Button.new()
	card.name = id
	card.custom_minimum_size = CARD
	Ice.card(card, Color("#ffe48a") if now else Ice.PAPER, Ice.ORANGE if now else Color.TRANSPARENT)
	var picture := Hud.picture_of(load(Hud.ART % id), 130)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 14
	picture.offset_right = -14
	picture.offset_top = 14
	picture.offset_bottom = -54 if mine else -80
	card.add_child(picture)
	if mine:
		var title := Ice.label(name_of(id), 24)
		title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		title.offset_top = -50
		title.offset_bottom = -14
		card.add_child(title)
	else:
		var price := Ice.price(Catalog.GLIDERS[id], Save.coins >= Catalog.GLIDERS[id], 30)
		price.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
		price.grow_horizontal = Control.GROW_DIRECTION_BOTH
		price.grow_vertical = Control.GROW_DIRECTION_BEGIN
		price.position.y -= 10
		card.add_child(price)
	card.pressed.connect(_tap.bind(id, card))
	return card


static func name_of(id: String) -> String:
	return "GLIDER_" + id.trim_prefix("glider_").to_upper()


func _tap(id: String, card: Button) -> void:
	if not Save.has_glider(id):
		if not Save.buy_glider(id):
			Ice.shake(card)
			_bar.shake()
			return
		Sounds.play(self, "success", -4.0)
	else:
		Save.use_glider(id)
		Sounds.play(self, "click", -8.0)
	chosen.emit(id)
	go_back()


func go_back() -> void:
	queue_free()
