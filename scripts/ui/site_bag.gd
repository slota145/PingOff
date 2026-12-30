class_name SiteBag
extends Screen
## The bag of things to put on the building site: a card for each, all of them free. One more card takes everything away again.

signal chosen(kind: String)
signal tidied

## Is there anything to tidy up?
var full := false


func _ready() -> void:
	var box := make_window("SITE_BAG", 8)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	box.add_child(row)
	var grid := GridContainer.new()
	grid.name = "Grid"
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	row.add_child(grid)
	for kind: String in SiteToys.KINDS:
		var card := _card("site_f_" + kind, "SITE_F_" + kind.to_upper(), Ice.PAPER)
		card.name = kind
		card.pressed.connect(func() -> void:
			chosen.emit(kind)
			go_back())
		grid.add_child(card)
	if full:
		var card := _card("tool_brush", "SITE_TIDY", Color("#ffd9d2"))
		card.name = "Tidy"
		card.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		card.pressed.connect(func() -> void:
			tidied.emit()
			go_back())
		row.add_child(card)


func _card(art: String, text: String, fill: Color) -> Button:
	var card := Button.new()
	card.custom_minimum_size = Vector2(180, 206)
	card.focus_mode = Control.FOCUS_NONE
	Ice.card(card, fill)
	var picture := Hud.picture_of(load(Hud.ART % art), 130)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 10
	picture.offset_right = -10
	picture.offset_top = 10
	picture.offset_bottom = -50
	card.add_child(picture)
	var title := Ice.label(text, 25)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -50
	title.offset_bottom = -12
	card.add_child(title)
	return card


func go_back() -> void:
	queue_free()
