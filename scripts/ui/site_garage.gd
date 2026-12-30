class_name SiteGarage
extends Screen
## The machines: a card for every one, what is not bought yet has its price. A tap gets in (or buys and gets in).

signal chosen(kind: String)
signal driver_wanted

var now := ""
var driver := ""
var _bar: CoinBar


func _ready() -> void:
	var box := make_window("SITE_GARAGE", 8)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	box.add_child(row)
	var left := VBoxContainer.new()
	left.alignment = BoxContainer.ALIGNMENT_CENTER
	left.add_theme_constant_override("separation", 10)
	row.add_child(left)
	_bar = CoinBar.new()
	_bar.custom_minimum_size = Vector2(240, 97)
	left.add_child(_bar)
	var who := Button.new()
	who.name = "Driver"
	who.custom_minimum_size = Vector2(190, 236)
	who.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	who.focus_mode = Control.FOCUS_NONE
	Ice.card(who, Ice.PAPER, Color("#ffd24a"), true)
	var face := Hud.picture_of(load(Hud.ART % ("penguin_" + driver)), 150)
	face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	face.offset_left = 14
	face.offset_right = -14
	face.offset_top = 12
	face.offset_bottom = -56
	who.add_child(face)
	var name_ := Ice.label("NAME_" + driver.to_upper(), 27)
	name_.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	name_.offset_top = -54
	name_.offset_bottom = -14
	who.add_child(name_)
	who.pressed.connect(driver_wanted.emit)
	left.add_child(who)
	var grid := GridContainer.new()
	grid.name = "Grid"
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	row.add_child(grid)
	for kind: String in Catalog.SITE_MACHINES:
		grid.add_child(_card(kind))


func _card(kind: String) -> Button:
	var own := Save.has_machine(kind)
	var card := Button.new()
	card.name = kind
	card.custom_minimum_size = Vector2(176, 206)
	card.focus_mode = Control.FOCUS_NONE
	Ice.card(card, Color("#ffe48a") if kind == now else Ice.PAPER if own else Color("#d8e6f2"), Ice.GREEN if kind == now else Color.TRANSPARENT, kind == now)
	var picture := Hud.picture_of(load(Hud.ART % ("site_car_" + kind)), 130)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 6
	picture.offset_right = -6
	picture.offset_top = 4
	picture.offset_bottom = -48
	card.add_child(picture)
	if own:
		var title := Ice.label("SITE_CAR_" + kind.to_upper(), 23)
		title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		title.offset_top = -48
		title.offset_bottom = -12
		card.add_child(title)
	else:
		picture.modulate = Color(0.82, 0.88, 1.0)
		Ice.hang(Ice.price(Catalog.SITE_MACHINES[kind], Save.coins >= Catalog.SITE_MACHINES[kind], 30), card, 8.0)
	card.pressed.connect(func() -> void:
		if not Save.has_machine(kind) and not Save.buy_machine(kind):
			Ice.shake(card)
			_bar.shake()
			return
		if not own:
			Sounds.play(get_parent(), "chest", -8.0)
		chosen.emit(kind)
		go_back())
	return card


func go_back() -> void:
	queue_free()
