class_name MapWindow
extends Screen
## The map of the big island: a picture for every place. A tap flies there; the next one to buy shows its price, the others are secrets.

signal place_chosen(id: String)
## Tapped the next place: it is bought in the shop.
signal shop_wanted

const CARD := Vector2(154, 156)


func _ready() -> void:
	var box := make_window("MAP", 10)
	(panel.get_theme_stylebox("panel") as IceBox).fill = Color("#5cc4dc")
	var count := Ice.label("%d / %d" % [Save.bay, Catalog.BAY_PRICE.size()], 38)
	Hud.outlined(count, 38)
	count.position = Vector2(14, -26)
	over.add_child(count)
	var board := Control.new()
	board.name = "Board"
	board.custom_minimum_size = Vector2(CARD.x * 7 + 6 * 10, CARD.y * 3 + 2 * 12)
	box.add_child(board)
	for id: String in Catalog.PLACES:
		var at: Vector2i = Catalog.PLACES[id] + Vector2i(3, 1)
		_put(board, id, Vector2(at) * (CARD + Vector2(10, 12)), CARD)
	_put(board, "bay", Vector2(2, 1) * (CARD + Vector2(10, 12)), Vector2(CARD.x * 3 + 20, CARD.y))


func _put(board: Control, id: String, at: Vector2, size_: Vector2) -> void:
	var number := 0 if id == "bay" else Catalog.PLACES.keys().find(id) + 3
	var owned := number <= Save.bay
	var next := number == maxi(3, Save.bay + 1)
	var card := Button.new()
	card.name = id
	card.position = at
	card.size = size_
	card.pivot_offset = size_ / 2.0
	var look := Ice.card(card, Ice.SKY if owned else Ice.PAPER if next else Color("#8fd3e6"), Color.TRANSPARENT, next and Save.coins >= Save.bay_price(), false, 0.45)
	look.snow = owned or next  # the secrets stay quiet
	var picture := "map_bay" if id == "bay" else id
	var art := Hud.picture_of(load(Shop.PICTURE % picture), 60)
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 6
	art.offset_right = -6
	art.offset_top = 6
	art.offset_bottom = -44 if owned or next else -6
	if not owned:
		art.modulate = Color(0.10, 0.30, 0.45, 0.45)
	card.add_child(art)
	var foot: Control
	if owned:
		foot = Ice.label("SHOP_TAB_BAY" if id == "bay" else "PLACE_" + id.to_upper(), 23)
		if tr((foot as Label).text).length() > 8:
			foot.add_theme_font_size_override("font_size", 20)
	elif next:
		foot = Ice.sum(Catalog.BAY_PRICE[Save.bay], 34, 28)
	if foot:
		foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		foot.position = Vector2(4, size_.y - 48)
		foot.size = Vector2(size_.x - 8, 40)
		card.add_child(foot)
	card.pressed.connect(func() -> void:
		if owned:
			queue_free()
			place_chosen.emit(id)
		elif next:
			queue_free()
			shop_wanted.emit()
		else:
			Sounds.play(self, "click", -10.0, 0.7))
	board.add_child(card)


func go_back() -> void:
	queue_free()
