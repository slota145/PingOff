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
	var box := make_window()
	_tabs = HBoxContainer.new()
	_tabs.add_theme_constant_override("separation", 8)
	_coins = Ice.sum(Save.coins, 54, 46)
	box.add_child(make_head(_tabs, _coins))
	_scroll = ScrollContainer.new()
	_scroll.custom_minimum_size = Vector2(1118, 474)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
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
		button.custom_minimum_size = Vector2(112, 92)
		Ice.card(button, Color("#ffd9a0") if tab == page else Ice.PAPER, Ice.ORANGE if tab == page else Color.TRANSPARENT, tab == page, false, 0.42)
		button.add_child(_art(tab + "_" + ("fish" if tab == "wall" else "checker") if tab in ["wall", "floor"] else TABS[tab] if Catalog.furniture().has(TABS[tab]) else things(tab)[0], 14))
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
	card.custom_minimum_size = Vector2(214, 186)
	card.pivot_offset = card.custom_minimum_size / 2.0
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	Ice.card(card, Ice.SKY if owned else Ice.PAPER, Ice.GREEN if owned else Color.TRANSPARENT)
	card.add_child(_art(what, 20, 36.0))
	if owned:
		var look := Save.look_of(house.room)
		var here: bool = piece and Save.furniture[what].room == house.room or not piece and look[page] == what.get_slice("_", 1)
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 48)
		tick.position = Vector2(83, 128)
		tick.modulate.a = 1.0 if here else 0.55
		card.add_child(tick)
	else:
		var tag := Ice.price(price, affordable)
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
		Ice.shake(card)
		Ice.shake(_coins)
		return
	queue_free()
	picked.emit(what)


func go_back() -> void:
	queue_free()
