class_name HouseShop
extends Screen
## The furniture shop: a tab with a picture for every room, one for walls and one for floors. Only pieces that are ready are here.

signal picked(what: String)

const TABS: Dictionary[String, String] = {"living": "sofa", "kitchen": "fridge", "bathroom": "bath", "playroom": "teddy"}

static var _last := ""

var house: House
var page := "living"
var _tabs: HBoxContainer
var _scroll: ScrollContainer
var _grid: GridContainer
var _coins: HBoxContainer


static func picture(id: String) -> Texture2D:
	var file := "res://assets/ui/house_%s.png" % id
	return load(file if ResourceLoader.exists(file) else "res://assets/ui/house_box.png")


static func dress(card: Button, color: Color, edge: Color) -> void:
	var look := StyleBoxFlat.new()
	look.bg_color = color
	look.set_corner_radius_all(26)
	look.set_border_width_all(6)
	look.border_color = edge
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		card.add_theme_stylebox_override(state, look)


## Things on a page: ids of furniture, or patterns ("wall_fish").
static func things(page_: String) -> Array[String]:
	var out: Array[String] = []
	if page_ == "wall" or page_ == "floor":
		for pattern: String in (Catalog.WALLS if page_ == "wall" else Catalog.FLOORS):
			out.append(page_ + "_" + pattern)
		return out
	for id in Catalog.furniture():
		if Catalog.FURNITURE[id].room == page_:
			out.append(id)
	return out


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
	safe.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	panel.add_child(box)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 16)
	box.add_child(top)
	var back := Button.new()
	back.text = "BACK"
	back.icon = load("res://assets/icons/back.svg")
	back.pressed.connect(go_back)
	top.add_child(back)
	_tabs = HBoxContainer.new()
	_tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	_tabs.add_theme_constant_override("separation", 10)
	top.add_child(_tabs)
	_coins = Shop._sum(Save.coins, 54, 46)
	top.add_child(_coins)
	_scroll = ScrollContainer.new()
	_scroll.custom_minimum_size = Vector2(1130, 520)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.scroll_deadzone = 16
	box.add_child(_scroll)
	_grid = GridContainer.new()
	_grid.columns = 5
	_grid.mouse_filter = Control.MOUSE_FILTER_PASS
	_grid.add_theme_constant_override("h_separation", 12)
	_grid.add_theme_constant_override("v_separation", 12)
	_scroll.add_child(_grid)
	page = _last if _last in ["wall", "floor"] else house.room
	if things(page).is_empty():
		page = "living"
	_fill()


func turn_to(to: String) -> void:
	page = to
	_last = to
	Sounds.play(self, "click", -8.0)
	_scroll.scroll_vertical = 0
	_fill()


func _fill() -> void:
	for old: Node in _tabs.get_children() + _grid.get_children():
		old.get_parent().remove_child(old)
		old.queue_free()
	for tab: String in TABS.keys() + ["wall", "floor"]:
		if things(tab).is_empty():
			continue
		var button := Button.new()
		button.name = tab
		button.custom_minimum_size = Vector2(108, 86)
		button.clip_contents = true
		dress(button, Color("#ff9a2e") if tab == page else Color("#d9f1fc"), Color("#ff9a2e") if tab == page else Color("#8fb4d0"))
		button.add_child(_art(tab + "_" + ("fish" if tab == "wall" else "checker") if tab in ["wall", "floor"] else TABS[tab] if Catalog.furniture().has(TABS[tab]) else things(tab)[0], 8))
		button.pressed.connect(turn_to.bind(tab))
		_tabs.add_child(button)
	for what in things(page):
		_grid.add_child(_card(what))


## The picture of a piece, or a sample of a pattern.
func _art(what: String, edge: float, low := 0.0) -> Control:
	if Catalog.FURNITURE.has(what):
		var art := Hud.picture_of(picture(what), 60)
		art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(edge))
		art.offset_bottom -= low
		return art
	var sample := TextureRect.new()
	sample.texture = load("res://assets/house/%s.jpg" % what)
	sample.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sample.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	sample.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sample.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(edge) + 4)
	sample.offset_bottom -= low
	return sample


func _card(what: String) -> Button:
	var piece := Catalog.FURNITURE.has(what)
	var owned := Save.furniture.has(what) if piece else what in Save.patterns
	var price: int = Catalog.FURNITURE[what].price if piece else Catalog.PATTERN_PRICE
	var affordable := not owned and Save.coins >= price
	var card := Button.new()
	card.name = what
	card.custom_minimum_size = Vector2(214, 200)
	card.pivot_offset = card.custom_minimum_size / 2.0
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	dress(card, Color("#d9f1fc"), Color("#ff9a2e") if affordable else Color("#4fc36a") if owned else Color("#8fb4d0"))
	card.add_child(_art(what, 12, 40.0))
	if owned:
		var look := Save.look_of(house.room)
		var here: bool = piece and Save.furniture[what].room == house.room or not piece and look[page] == what.get_slice("_", 1)
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 48)
		tick.position = Vector2(83, 146)
		tick.modulate.a = 1.0 if here else 0.55
		card.add_child(tick)
	else:
		var tag := PanelContainer.new()
		tag.name = "Price"
		tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var paper := StyleBoxFlat.new()
		paper.bg_color = Color("#ffb347") if affordable else Color("#eef4f9")
		paper.set_corner_radius_all(22)
		paper.content_margin_left = 12.0
		paper.content_margin_right = 16.0
		paper.content_margin_top = 0.0
		paper.content_margin_bottom = 0.0
		tag.add_theme_stylebox_override("panel", paper)
		tag.add_child(Shop._sum(price, 38, 32))
		card.add_child(tag)
		tag.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
		tag.grow_horizontal = Control.GROW_DIRECTION_BOTH
		tag.grow_vertical = Control.GROW_DIRECTION_BEGIN
		tag.offset_top = -10
		tag.offset_bottom = -10
	card.pressed.connect(_on_card.bind(what, owned or affordable, card))
	return card


func _on_card(what: String, able: bool, card: Button) -> void:
	if not able:
		house.hud.shake(card)
		house.hud.shake(_coins)
		return
	queue_free()
	picked.emit(what)


func go_back() -> void:
	queue_free()
