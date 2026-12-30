class_name GamesWindow
extends Screen
## The list of mini games (docs/references/ui_games.jpg): a big picture for every game of Catalog.GAMES, under it how far the player has got.
## Games that are not there yet are frozen.

signal chosen(id: String)

const GAP := 22.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var back := Hud.picture_of(load("res://assets/ui/games_back.jpg"), 0)
	back.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	back.mouse_filter = Control.MOUSE_FILTER_STOP  # nothing behind it is touched
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)
	var scroll := ScrollContainer.new()  # for the day when there are more games than fit
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	scroll.scroll_deadzone = 16
	scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scroll.offset_top = 104
	area.add_child(scroll)
	var row := HBoxContainer.new()
	row.name = "Row"
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	row.add_theme_constant_override("separation", int(GAP))
	scroll.add_child(row)
	for id in Catalog.GAMES:
		row.add_child(_game(id))
	var close := Hud.button_of("button_return", 112)
	close.name = "Close"
	close.pressed.connect(go_back)
	area.add_child(close)
	Save.see_games()


func _game(id: String) -> VBoxContainer:
	var open := Catalog.game_open(id)
	var column := VBoxContainer.new()
	column.name = id
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	column.mouse_filter = Control.MOUSE_FILTER_PASS
	column.add_theme_constant_override("separation", 14)
	var card := Button.new()
	card.name = "Card"
	card.custom_minimum_size = Vector2(278, 410)
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	var look := Ice.card(card, Ice.SKY, Color.TRANSPARENT, false, false, 1.0)
	look.picture = load("res://assets/ui/game_%s.jpg" % id)
	(card.get_theme_stylebox("pressed") as IceBox).picture = look.picture
	column.add_child(card)
	if not open and not Catalog.GAMES[id].frozen:  # the picture shows a game that can be played: cover it with ice
		for state: String in ["normal", "pressed"]:
			var ice := card.get_theme_stylebox(state) as IceBox
			ice.frost = true
			ice.picture_tint = Color(0.62, 0.72, 0.82)
		var lock := Hud.picture_of(load("res://assets/ui/lock.png"), 150)
		lock.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		lock.offset_top = 120
		lock.offset_bottom = -110
		card.add_child(lock)
	var plate := PanelContainer.new()
	plate.name = "Plate"
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	plate.custom_minimum_size = Vector2(226, 84)
	plate.add_theme_stylebox_override("panel", Ice.wide("plate", Color.WHITE, 22.0))
	column.add_child(plate)
	if open:
		var line := HBoxContainer.new()
		line.alignment = BoxContainer.ALIGNMENT_CENTER
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		plate.add_child(line)
		var mark: String = Hud.ART % Catalog.GAMES[id].mark
		if ResourceLoader.exists(mark):
			line.add_child(Hud.picture_of(load(mark), 50))
		line.add_child(Ice.label(str(Save.game_score(id)) + str(Catalog.GAMES[id].unit), 36))
	else:
		plate.modulate = Color(0.86, 0.90, 0.95, 0.8)
	card.pressed.connect(func() -> void:
		if open and id == "site":  # to build, or to flatten a town
			var modes := SiteModes.new()
			modes.chosen.connect(func(mode: String) -> void:
				Save.site.mode = mode
				chosen.emit(id))
			add_child(modes)
		elif open:
			chosen.emit(id)
		else:
			Ice.shake(card, "egg_crack", 1.4))
	return column


func go_back() -> void:
	queue_free()
