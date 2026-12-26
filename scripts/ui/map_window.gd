class_name MapWindow
extends Screen
## The map of the big island: a picture for every place. A tap flies there; the next one to buy shows its price, the others are secrets.

signal place_chosen(id: String)
## Tapped the next place: it is bought in the shop.
signal shop_wanted

const CARD := Vector2(156, 150)


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(0.1, 0.25, 0.45, 0.45)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(safe)
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	panel.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var sea := (panel.get_theme_stylebox("panel") as StyleBoxFlat).duplicate() as StyleBoxFlat
	sea.bg_color = Color("#5cc4dc")
	panel.add_theme_stylebox_override("panel", sea)
	safe.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	panel.add_child(box)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 24)
	box.add_child(top)
	var back := Button.new()
	back.text = "BACK"
	back.icon = load("res://assets/icons/back.svg")
	back.pressed.connect(go_back)
	top.add_child(back)
	var title := Label.new()
	title.text = "MAP"
	Hud.outlined(title, 46)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	top.add_child(title)
	var count := Label.new()
	count.text = "%d / %d" % [Save.bay, Catalog.BAY_PRICE.size()]
	Hud.outlined(count, 42)
	top.add_child(count)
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
	card.clip_contents = true
	var look := StyleBoxFlat.new()
	look.bg_color = Color("#d9f1fc") if owned else Color("#8fd3e6")
	look.set_corner_radius_all(24)
	look.set_border_width_all(5)
	look.border_color = Color.WHITE if owned else Color("#ff9a2e") if next else Color("#74bfd6")
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		card.add_theme_stylebox_override(state, look)
	var picture := "bay_%d" % clampi(Save.bay, 1, 2) if id == "bay" else id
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
		var title := Label.new()
		title.text = "SHOP_TAB_BAY" if id == "bay" else "PLACE_" + id.to_upper()
		title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		title.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
		title.add_theme_font_size_override("font_size", 24)
		foot = title
	elif next:
		foot = Shop._sum(Catalog.BAY_PRICE[Save.bay], 34, 28)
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
