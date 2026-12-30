class_name SiteBag
extends Screen
## The bag of the building site: toys, houses, old houses to knock down and little things for the town, a page each, all of them free. One more card on a page takes everything of its kind away.

signal chosen(what: String)
signal tidied(page: String)

const PAGES: Dictionary[String, Array] = {"toy": ["site_barrel", "SITE_BAG"], "house": ["site_house_new", "SITE_HOUSES"], "decor": ["site_tree_new", "SITE_DECOR"], "old": ["site_house", "SITE_OLD"]}

## The page that was open last time.
static var last := "toy"

var page := last
## In a town that is to be flattened: only toys.
var only_toys := false
## Is there anything to tidy up on a page?
var full: Dictionary = {}
var _grid: GridContainer
var _tabs: Dictionary[String, TextureButton] = {}
var _title: Label


func _ready() -> void:
	var box := make_window("SITE_BAG", 8)
	_title = over.find_child("Ribbon", true, false).get_child(0)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	box.add_child(row)
	if only_toys:
		page = "toy"
	else:
		var tabs := VBoxContainer.new()
		tabs.alignment = BoxContainer.ALIGNMENT_CENTER
		tabs.add_theme_constant_override("separation", 16)
		row.add_child(tabs)
		for id in PAGES:
			var tab := Hud.button_of(PAGES[id][0], 122)
			tab.name = "Tab_" + id
			tab.pressed.connect(func() -> void:
				Sounds.play(self, "click", -10.0)
				_show(id))
			tabs.add_child(tab)
			_tabs[id] = tab
	_grid = GridContainer.new()
	_grid.name = "Grid"
	_grid.columns = 6
	_grid.custom_minimum_size = Vector2(6 * 158 + 5 * 10, 3 * 172 + 2 * 10)
	_grid.add_theme_constant_override("h_separation", 10)
	_grid.add_theme_constant_override("v_separation", 10)
	row.add_child(_grid)
	_show(page)


func _show(id: String) -> void:
	page = id
	if not only_toys:
		last = id
	_title.text = PAGES[id][1]
	for one in _tabs:
		_tabs[one].modulate = Color.WHITE if one == id else Color(0.72, 0.80, 0.92, 0.85)
		_tabs[one].scale = Vector2.ONE * (1.0 if one == id else 0.84)
		_tabs[one].pivot_offset = Vector2(61, 61)
	for old in _grid.get_children():
		_grid.remove_child(old)
		old.queue_free()
	var some: Array = SitePlans.TOWN if id == "house" else SitePlans.HOUSES.keys() if id == "old" else SiteToys.KINDS.keys().filter(func(kind: String) -> bool: return SiteToys.is_decor(kind) == (id == "decor"))
	if full.get(id, false):
		some = some + ["tidy"]
	var tall := 172.0 if some.size() > 12 else 206.0
	if some.size() > 18:  # one row more
		tall = 126.0
	for what: String in some:
		var house := id in ["house", "old"]
		var card := _card("tool_brush", "SITE_TIDY", Color("#ffd9d2"), tall) if what == "tidy" else _card("site_" + what if house else "site_f_" + what, "SITE_" + ("OLD_" if id == "old" else "") + what.to_upper() if house else "SITE_F_" + what.to_upper(), Ice.PAPER, tall)
		card.name = what
		card.pressed.connect(func() -> void:
			if what == "tidy":
				tidied.emit(page)
			else:
				chosen.emit(what)
			go_back())
		_grid.add_child(card)


func _card(art: String, text: String, fill: Color, tall: float) -> Button:
	var card := Button.new()
	card.custom_minimum_size = Vector2(158, tall)
	card.focus_mode = Control.FOCUS_NONE
	Ice.card(card, fill)
	var picture := Hud.picture_of(load(Hud.ART % art), 100)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 10
	picture.offset_right = -10
	picture.offset_top = 9
	picture.offset_bottom = -44
	card.add_child(picture)
	var title := Ice.label(text, 23)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -45
	title.offset_bottom = -11
	card.add_child(title)
	return card


func go_back() -> void:
	queue_free()
