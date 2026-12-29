class_name KartShopHud
extends CanvasLayer
## The screen of the kart's workshop: on the left what kind of thing, below all of that kind, a finger on the kart turns it.

signal back_pressed
signal tapped(kind: String, id: String)
signal bought
signal car_chosen(id: String)
signal kind_changed
## by = pixels to the right.
signal turned(by: float)
signal let_go

const SIGNS: Dictionary[String, String] = {"wheel": "kart_wheel_donut", "paint": "", "sticker": "kart_sticker_star", "tail": "kart_tail_wing", "smoke": ""}

static var kind := "wheel"

var _root: Control
var _area: Control
var _bar: CoinBar
var _tabs: VBoxContainer
var _grid: GridContainer
var _shelf: PanelContainer
var _buy: Button
var _car: Button
var _window: Screen
var _finger := -1
var _tried := ["", ""]


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	_bar = CoinBar.new()
	_area.add_child(_bar)
	var back := Hud.button_of("button_yes", 104)
	back.name = "Home"
	back.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	back.position = Vector2(-104, 0)
	back.pressed.connect(back_pressed.emit)
	_area.add_child(back)
	_tabs = VBoxContainer.new()
	_tabs.name = "Tabs"
	_tabs.add_theme_constant_override("separation", 8)
	_tabs.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_tabs.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_area.add_child(_tabs)
	for one in KartLook.KINDS:
		var tab := Button.new()
		tab.name = one
		tab.custom_minimum_size = Vector2(116, 100)
		tab.pressed.connect(show_kind.bind(one))
		_tabs.add_child(tab)
	_shelf = PanelContainer.new()
	_shelf.name = "Shelf"
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color("#26486b", 0.55)
	plate.set_corner_radius_all(26)
	plate.set_content_margin_all(10)
	_shelf.add_theme_stylebox_override("panel", plate)
	_shelf.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_shelf.offset_left = 128
	_shelf.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_area.add_child(_shelf)
	_grid = GridContainer.new()
	_grid.name = "Grid"
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	_shelf.add_child(_grid)
	_car = Button.new()
	_car.name = "Garage"
	_car.custom_minimum_size = Vector2(150, 124)
	_car.size = _car.custom_minimum_size
	_car.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_car.position = Vector2(-150, 122)
	_car.pressed.connect(open_garage)
	_area.add_child(_car)
	_buy = Button.new()
	_buy.name = "Buy"
	_buy.theme_type_variation = "BigButton"
	_buy.custom_minimum_size = Vector2(270, 104)
	_buy.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_buy.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_buy.position = Vector2(-270, -312)
	_buy.pivot_offset = Vector2(135, 52)
	_buy.icon = CoinBar.COIN
	_buy.add_theme_constant_override("icon_max_width", 62)
	_buy.add_theme_font_size_override("font_size", 50)
	_buy.pressed.connect(bought.emit)
	_buy.hide()
	_area.add_child(_buy)
	_show_car()


func _show_car() -> void:
	for old in _car.get_children():
		_car.remove_child(old)
		old.queue_free()
	Ice.card(_car, Ice.PAPER, Color.TRANSPARENT)
	var picture := Hud.picture_of(load(Hud.ART % ("kart_car_" + str(Save.kart.car))), 110)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 10)
	_car.add_child(picture)


func open_garage() -> void:
	if is_instance_valid(_window):
		return
	kind_changed.emit()
	var list := KartGarage.new()
	list.now = Save.kart.car
	list.chosen.connect(func(id: String) -> void:
		car_chosen.emit(id)
		_show_car())
	_window = list
	_root.add_child(list)


func close_window() -> bool:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		_window.go_back()
		return true
	return false


func show_kind(which: String) -> void:
	kind = which
	kind_changed.emit()
	_fill()


## tried: kind and id of what is only tried on ("" = nothing).
func refresh(tried: Array) -> void:
	_tried = tried
	_fill()
	var price: int = Catalog.KART_LOOKS[tried[0]][tried[1]] if tried[0] != "" else 0
	_buy.visible = price > 0
	if price > 0:
		_buy.text = str(price)
		_buy.modulate = Color.WHITE if Save.coins >= price else Color(0.72, 0.78, 0.86)
		_buy.scale = Vector2.ONE * 0.7
		_buy.create_tween().tween_property(_buy, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func too_poor() -> void:
	Ice.shake(_buy)
	_bar.shake()


func _fill() -> void:
	for tab: Button in _tabs.get_children():
		for old in tab.get_children():
			tab.remove_child(old)
			old.queue_free()
		var on := String(tab.name) == kind
		_plate(tab, on, true)
		_picture(tab, tab.name, {"paint": "rainbow", "smoke": "hearts"}.get(String(tab.name), ""), Rect2(18, 10, 80, 80))
	for old in _grid.get_children():
		_grid.remove_child(old)
		old.queue_free()
	var ids: Array = [""] + Catalog.KART_LOOKS[kind].keys()
	var rows := 1 if ids.size() <= 9 else 2
	_grid.columns = ceili(ids.size() / float(rows))
	var look := Save.kart_look(Save.kart.car)
	var now: String = _tried[1] if _tried[0] == kind else look.get(kind, "")
	for id: String in ids:
		_grid.add_child(_card(id, rows, id == now))


func _plate(button: Button, now: bool, mine: bool) -> void:
	for state in Ice.STATES:
		var plate := StyleBoxFlat.new()
		plate.bg_color = Color("#ffe48a") if now else Ice.PAPER if mine else Ice.SKY
		plate.set_corner_radius_all(20)
		plate.set_border_width_all(6)
		plate.border_color = Ice.ORANGE if now else Color("#8fc3e6") if mine else Color("#a9cde6")
		if state == "pressed":
			plate.bg_color = plate.bg_color.darkened(0.12)
		button.add_theme_stylebox_override(state, plate)


func _card(id: String, rows: int, now: bool) -> Button:
	var mine := Save.has_look(kind, id)
	var card := Button.new()
	card.name = id if id else "plain"
	card.custom_minimum_size = Vector2(0, 142 if rows == 1 else 82)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_plate(card, now, mine)
	var holder := Control.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	card.add_child(holder)
	var tight := _grid.columns > 7
	var big := (88.0 if not mine else 108.0) if rows == 1 else 46.0 if tight else 56.0
	var box := Control.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(box)
	_picture(box, kind, id, Rect2(0, 0, big, big))
	var tag: Control = null
	if not mine and Catalog.KART_LOOKS[kind][id] < 0:  # only the golden cup brings it
		tag = Hud.picture_of(load(Hud.ART % "kart_cup_gold"), 46 if rows == 1 else 40)
		holder.add_child(tag)
	elif not mine:
		tag = Ice.price(Catalog.KART_LOOKS[kind][id], Save.coins >= Catalog.KART_LOOKS[kind][id], 24 if rows == 1 else 16 if tight else 21)
		holder.add_child(tag)
	holder.resized.connect(func() -> void:
		var room := holder.size
		if tag == null:
			box.position = (room - Vector2(big, big)) / 2.0
		elif rows == 1:
			box.position = Vector2((room.x - big) / 2.0, 6)
			tag.position = Vector2((room.x - tag.get_combined_minimum_size().x) / 2.0, room.y - tag.get_combined_minimum_size().y - 5)
		else:
			box.position = Vector2(5 if tight else 14, (room.y - big) / 2.0)
			tag.position = Vector2(room.x - tag.get_combined_minimum_size().x - (3 if tight else 12), (room.y - tag.get_combined_minimum_size().y) / 2.0))
	card.pressed.connect(tapped.emit.bind(kind, id))
	return card


## The picture of a thing; a splash of paint; the crossed circle for "as it was".
func _picture(to: Control, what: String, id: String, where: Rect2) -> void:
	var art := ""
	if what == "paint" and id != "":
		var drop := KartPaintDrop.new()
		drop.paint = id
		drop.position = where.position
		drop.size = where.size
		to.add_child(drop)
		return
	if what == "smoke" and id != "":
		var puff := KartPuff.new()
		puff.smoke = id
		puff.position = where.position
		puff.size = where.size
		to.add_child(puff)
		return
	if to is Button:
		art = SIGNS[what]
	elif id != "":
		art = ("kart_" + what + "_") + id
	if art == "":
		var none := KartPaintDrop.new()
		none.position = where.position
		none.size = where.size
		to.add_child(none)
		return
	var picture := Hud.picture_of(KartLook.season_picture() if art == "kart_sticker_season" else load(Hud.ART % art), where.size.x)
	picture.position = where.position
	picture.size = where.size
	to.add_child(picture)


## A finger on the free part of the screen turns the kart.
func _unhandled_input(event: InputEvent) -> void:
	if is_instance_valid(_window):
		return
	if event is InputEventScreenTouch:
		if event.pressed and _finger < 0:
			_finger = event.index
		elif not event.pressed and event.index == _finger:
			_finger = -1
			let_go.emit()
	elif event is InputEventScreenDrag and event.index == _finger:
		turned.emit(event.relative.x)
