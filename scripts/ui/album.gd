class_name Album
extends Screen
## All penguins of the game: the player's own, and the shadows of those still waiting in eggs. Tapping a penguin
## sends it to sleep in the igloo or calls it back to the bay. The other pages: things from eggs and from the daily treasures.

signal changed

const COLUMNS := 7

## "penguins", "things" or "finds".
var page := "penguins"
var _grid: GridContainer
var _count: Label
var _scroll: ScrollContainer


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
	top.add_theme_constant_override("separation", 24)
	box.add_child(top)
	var back := Button.new()
	back.text = "BACK"
	back.icon = load("res://assets/icons/back.svg")
	back.pressed.connect(go_back)
	top.add_child(back)
	var tabs := make_tabs({"penguins": "ALBUM_PENGUINS", "things": "ALBUM_THINGS", "finds": "ALBUM_FINDS"}, page, func(chosen: String) -> void:
		page = chosen
		_scroll.scroll_vertical = 0
		_fill())
	tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	top.add_child(tabs)
	var count := Label.new()
	_count = count
	count.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	count.add_theme_font_size_override("font_size", 46)
	top.add_child(count)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 12)
	_grid.add_theme_constant_override("v_separation", 12)
	var scroll := ScrollContainer.new()  # two rows and a bit of the third, so that it is clear that there are more
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	scroll.custom_minimum_size = Vector2(COLUMNS * 160 - 12, 540)
	scroll.scroll_deadzone = 16
	scroll.add_child(_grid)
	_scroll = scroll
	box.add_child(scroll)
	_fill()


func _fill() -> void:
	for card in _grid.get_children():
		card.queue_free()
		_grid.remove_child(card)
	if page == "things":
		_count.text = "%d / %d" % [Save.things.size(), Catalog.THINGS.size()]
		for id in Catalog.THINGS:
			_grid.add_child(_find_card(id, "thing", id in Save.things, Catalog.COLORS[Catalog.THINGS[id].rarity]))
		return
	if page == "finds":
		_count.text = "%d / %d" % [Save.finds.size(), Catalog.FINDS.size()]
		for thing in Catalog.FINDS:
			_grid.add_child(_find_card(thing, "find", thing in Save.finds, Color("#ffb52e")))
		return
	_count.text = "%d / %d" % [Save.penguins.size(), Catalog.RARITY.size()]
	for species: String in Catalog.RARITY:
		_grid.add_child(_card(species))


func _card(species: String) -> Button:
	var owned := species in Save.penguins
	var outside := species in Save.out
	var rarity := Catalog.RARITY[species]
	var card := Button.new()
	card.name = species
	card.custom_minimum_size = Vector2(148, 232)
	card.mouse_filter = Control.MOUSE_FILTER_PASS  # a finger may scroll over the cards
	var look := StyleBoxFlat.new()
	look.bg_color = Color("#d9f1fc") if owned and outside else Color("#b9cfe3") if owned else Color("#c9d6e2")
	look.set_corner_radius_all(24)
	look.set_border_width_all(6)
	look.border_color = Catalog.COLORS[rarity]
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		card.add_theme_stylebox_override(state, look)
	var picture := Hud.picture_of(load(Hud.ART % ("penguin_" + species)), 100)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 10
	picture.offset_right = -10
	picture.offset_top = 12
	picture.offset_bottom = -72
	if not owned:
		picture.modulate = Color(0.10, 0.18, 0.32, 0.75)
	elif not outside:
		picture.modulate = Color(0.62, 0.72, 0.92)
	card.add_child(picture)
	var title := Label.new()
	title.text = "NAME_" + species.to_upper() if owned else "?"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	title.add_theme_font_size_override("font_size", 27)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -78
	title.offset_bottom = -38
	card.add_child(title)
	var stars := HBoxContainer.new()
	stars.alignment = BoxContainer.ALIGNMENT_CENTER
	stars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stars.add_theme_constant_override("separation", 0)
	stars.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	stars.offset_top = -40
	stars.offset_bottom = -12
	for i in rarity + 1:
		stars.add_child(Hud.picture_of(load("res://assets/icons/star.svg"), 26))
	card.add_child(stars)
	if owned:
		var snow := VBoxContainer.new()
		snow.mouse_filter = Control.MOUSE_FILTER_IGNORE
		snow.add_theme_constant_override("separation", -2)
		snow.position = Vector2(9, 11)
		for i in Catalog.SNOW.size():
			var flake := Hud.picture_of(load("res://assets/icons/snowflake.svg"), 30)
			flake.modulate = Color.WHITE if i < Save.snow(species) else Hud.SNOW_OFF
			snow.add_child(flake)
		card.add_child(snow)
	if owned and not outside:
		var sleep := Label.new()
		sleep.text = "Zzz"
		Hud.outlined(sleep, 34)
		sleep.position = Vector2(78, 4)
		sleep.rotation = 0.15
		card.add_child(sleep)
	card.pressed.connect(_on_card.bind(species))
	return card


func _find_card(thing: String, sort: String, owned: bool, color: Color) -> Button:
	var card := Button.new()
	card.name = thing
	card.custom_minimum_size = Vector2(148, 232)
	card.pivot_offset = card.custom_minimum_size / 2.0
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	var look := StyleBoxFlat.new()
	look.bg_color = Color("#fff3d6") if owned else Color("#c9d6e2")
	look.set_corner_radius_all(24)
	look.set_border_width_all(6)
	look.border_color = color if owned else Color("#9fb4c8")
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		card.add_theme_stylebox_override(state, look)
	var picture := Hud.picture_of(load(Hud.ART % (sort + "_" + thing)), 100)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 8
	picture.offset_right = -8
	picture.offset_top = 14
	picture.offset_bottom = -58
	if not owned:
		picture.modulate = Color(0.10, 0.18, 0.32, 0.75)
	card.add_child(picture)
	var title := Label.new()
	title.text = (sort + "_" + thing).to_upper() if owned else "?"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	title.add_theme_font_size_override("font_size", 27)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -56
	title.offset_bottom = -14
	card.add_child(title)
	card.pressed.connect(func() -> void:
		if owned:
			Sounds.play(self, "power", -12.0, randf_range(0.9, 1.2))
			card.scale = Vector2(1.12, 1.12)
			card.create_tween().tween_property(card, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
	return card


func _on_card(species: String) -> void:
	if not species in Save.penguins:
		return
	Save.toggle(species)
	Sounds.play(self, "quack_1", -6.0, Catalog.PITCH[species])
	changed.emit()
	_fill.call_deferred()


func go_back() -> void:
	queue_free()
