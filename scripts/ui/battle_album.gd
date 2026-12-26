class_name BattleAlbum
extends Screen
## All penguins for the snowball battle: a tap chooses one. A new one shines, medals show with whom rounds have been won,
## shadows still wait in eggs.

signal chosen(species: String)

const COLUMNS := 8
const CARD := Vector2(132, 150)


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
	box.add_child(top)
	var back := Button.new()
	back.text = "BACK"
	back.icon = load("res://assets/icons/back.svg")
	back.pressed.connect(go_back)
	top.add_child(back)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(gap)
	top.add_child(Hud.picture_of(load("res://assets/ui/throw_ball.png"), 64))
	var count := Label.new()
	count.text = "%d / %d" % [Save.battle_tried(), Catalog.THROWS.size()]
	Hud.outlined(count, 44)
	top.add_child(count)
	var grid := GridContainer.new()
	grid.name = "Grid"
	grid.columns = COLUMNS
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	scroll.custom_minimum_size = Vector2(COLUMNS * (CARD.x + 10) - 10, 530)
	scroll.scroll_deadzone = 16
	scroll.add_child(grid)
	box.add_child(scroll)
	var order := Battle.order()
	for species: String in Catalog.RARITY:
		if not species in order:
			order.append(species)
	for species in order:
		grid.add_child(_card(species))


func _card(species: String) -> Button:
	var owned := species in Save.penguins
	var card := Button.new()
	card.name = species
	card.custom_minimum_size = CARD
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	card.disabled = not owned
	var look := StyleBoxFlat.new()
	look.bg_color = Color("#d9f1fc") if owned else Color("#c9d6e2")
	look.set_corner_radius_all(22)
	look.set_border_width_all(5)
	look.border_color = Catalog.COLORS[Catalog.RARITY[species]] if owned else Color("#b4c4d4")
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		card.add_theme_stylebox_override(state, look)
	var picture := Hud.picture_of(load(Hud.ART % ("penguin_" + species)), 90)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 8
	picture.offset_right = -8
	picture.offset_top = 8
	picture.offset_bottom = -22
	card.add_child(picture)
	if not owned:
		picture.modulate = Color(0.10, 0.18, 0.32, 0.75)
		return card
	card.pressed.connect(func() -> void:
		chosen.emit(species)
		go_back())
	var one := Save.battle_of(species)
	var style := Hud.picture_of(BattleHud.picture_of_style(species), 46)
	style.position = Vector2(6, CARD.y - 52)
	card.add_child(style)
	var flakes := HBoxContainer.new()
	flakes.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flakes.add_theme_constant_override("separation", -4)
	flakes.position = Vector2(52, CARD.y - 28)
	for i in int(one[2]) - 1:
		flakes.add_child(Hud.picture_of(load("res://assets/icons/snowflake.svg"), 21))
	card.add_child(flakes)
	if int(one[0]) == 0:
		var fresh := BattleHud.Fresh.new()
		fresh.position = Vector2(CARD.x - 28, 28)
		fresh.scale = Vector2.ONE * 0.62
		card.add_child(fresh)
	else:
		var medal := BattleHud.Medal.new()
		medal.show_medal(Save.battle_medal(species), int(one[1]))
		medal.position = Vector2(CARD.x - 24, 32)
		medal.scale = Vector2.ONE * 0.68
		card.add_child(medal)
	return card


func go_back() -> void:
	queue_free()
