class_name FloeCloset
extends Screen
## What one flies, how the launchers look, what flies behind the snowballs, how one dances on the podium and what one shouts. Gliders can be bought, the
## rest (and four gliders) wait on the snowy trail: these have its picture on them.

signal chosen(slot: String, id: String)
signal trail_pressed

const PAGES: Dictionary[String, String] = {"glider": "task_glide", "gun": "gun_candy", "smoke": "smoke_rainbow", "dance": "dance_star", "shout": "shout_laugh"}
## The ordinary ones, before anything is found.
const PLAIN: Dictionary[String, String] = {"gun": "floe_sling", "smoke": "floe_sling", "dance": "penguin_kaniek"}

static var page := "glider"

var _grid: GridContainer
var _bar: CoinBar


func _ready() -> void:
	var box := make_window("FLOE_CLOSET", 14)
	var words: Dictionary[String, String] = {}
	for id in PAGES:
		words[id] = "CLOSET_" + id.to_upper()
	var tabs := Screen.make_tabs(words, page, func(id: String) -> void:
		page = id
		_fill())
	tabs.name = "Tabs"
	tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	for tab: Button in tabs.get_children():
		tab.icon = load(Hud.ART % PAGES[tab.name])
		tab.add_theme_constant_override("icon_max_width", 46)
		tab.add_theme_font_size_override("font_size", 25)
	box.add_child(tabs)
	_grid = GridContainer.new()
	_grid.name = "Grid"
	_grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_grid.size_flags_vertical = Control.SIZE_EXPAND | Control.SIZE_SHRINK_CENTER
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	box.custom_minimum_size = Vector2(1090, 440)
	box.add_child(_grid)
	_bar = CoinBar.new()
	_bar.position = Vector2(20, 16)
	add_child(_bar)
	_fill()


static func things(slot: String) -> Array[String]:
	var all: Array[String] = []
	if slot == "glider":
		all.assign(Catalog.GLIDERS.keys())
		return all
	if PLAIN.has(slot):
		all.append("")
	for id in Save.trail_things():
		if id.begins_with(slot + "_"):
			all.append(id)
	return all


static func has(slot: String, id: String) -> bool:
	return Save.has_glider(id) if slot == "glider" else id == "" or id in Save.floe.won


func _fill() -> void:
	for old in _grid.get_children():
		_grid.remove_child(old)
		old.queue_free()
	var all := things(page)
	_grid.columns = 5 if all.size() <= 10 else 8 if all.size() <= 16 else 10
	for id in all:
		_grid.add_child(_card(id))


func _card(id: String) -> Button:
	var mine := has(page, id)
	var now: bool = Save.floe[page] == id
	var card := Button.new()
	card.name = id if id else "plain"
	card.custom_minimum_size = Vector2({5: 196, 8: 128, 10: 102}[_grid.columns], 172)
	Ice.card(card, Color("#ffe48a") if now else Ice.PAPER if mine else Ice.SKY, Ice.ORANGE if now else Color.TRANSPARENT)
	var picture := Hud.picture_of(load(Hud.ART % (id if id else PLAIN[page])), {5: 130, 8: 100, 10: 76}[_grid.columns])
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 13 if _grid.columns < 10 else 10
	picture.offset_right = -13 if _grid.columns < 10 else -10
	picture.offset_top = 13
	picture.offset_bottom = -13 if mine else -58
	card.add_child(picture)
	if not mine:
		var tag: Control
		if page == "glider" and Catalog.GLIDERS[id] > 0:
			tag = Ice.price(Catalog.GLIDERS[id], Save.coins >= Catalog.GLIDERS[id], 26 if _grid.columns < 10 else 20)
		else:
			picture.modulate = Color(0.75, 0.84, 0.95, 0.75)
			tag = Hud.picture_of(load(Hud.ART % "trail_path"), 62)
			tag.name = "FromTrail"
		if tag is PanelContainer and _grid.columns == 10:
			var paper := tag.get_theme_stylebox("panel") as StyleBoxFlat
			paper.content_margin_left = 6.0
			paper.content_margin_right = 7.0
		Ice.hang(tag, card, 9.0)
	card.pressed.connect(_tap.bind(id, card))
	return card


func _tap(id: String, card: Button) -> void:
	if not has(page, id):
		if page != "glider" or Catalog.GLIDERS[id] < 0:
			trail_pressed.emit()  # look where it waits
			return
		if not Save.buy_glider(id):
			Ice.shake(card)
			_bar.shake()
			return
		Sounds.play(self, "success", -4.0)
	else:
		Save.wear_look(page, id)
	chosen.emit(page, id)
	go_back()


func go_back() -> void:
	queue_free()
