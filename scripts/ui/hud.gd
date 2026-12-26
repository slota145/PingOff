class_name Hud
extends CanvasLayer
## The game screen from docs/references/ui_game.jpg: coins, settings, four tools. Pictures instead of words.

signal tool_chosen(tool: String)
signal back_pressed

const TOOLS: Array[String] = ["hand", "sponge", "brush", "fish"]
const ART := "res://assets/ui/%s.png"

var _root: Control
var _coins: Label
var _coin_bar: TextureRect
var _coming := 0
var _back: TextureButton
var _tools: Dictionary[String, TextureButton] = {}
var _name_box: PanelContainer
var _name: Label
var _love: Label
var _progress: ProgressBar
var _cursor: TextureRect
var _window: Screen


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)

	_coin_bar = TextureRect.new()
	_coin_bar.texture = load(ART % "coin_bar")
	_coin_bar.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_coin_bar.size = Vector2(290, 117)
	_coin_bar.pivot_offset = Vector2(56, 58)
	_coin_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(_coin_bar)
	_coins = Label.new()
	_coins.position = Vector2(116, 27)
	_coins.size = Vector2(150, 68)
	_coins.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_coins.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_outlined(_coins, 44)
	_coin_bar.add_child(_coins)

	var gear := _button("button_gear", 104)
	gear.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	gear.position = Vector2(-104, 0)
	gear.pressed.connect(_open_options)
	area.add_child(gear)
	_back = _button("button_home", 104)
	_back.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_back.position = Vector2(0, -90)
	_back.pressed.connect(back_pressed.emit)
	area.add_child(_back)

	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 24)
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	area.add_child(row)
	for tool in TOOLS:
		var button := _button("button_" + tool, 128)
		button.pressed.connect(tool_chosen.emit.bind(tool))
		row.add_child(button)
		_tools[tool] = button

	_name_box = PanelContainer.new()
	_name_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_name_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_name_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_name_box.custom_minimum_size.x = 380
	var tight := (_name_box.get_theme_stylebox("panel") as StyleBoxFlat).duplicate() as StyleBoxFlat
	tight.content_margin_top = 4.0
	tight.content_margin_bottom = 16.0
	_name_box.add_theme_stylebox_override("panel", tight)
	area.add_child(_name_box)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 0)
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_name_box.add_child(column)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 14)
	column.add_child(line)
	_name = Label.new()
	_name.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	_name.add_theme_font_size_override("font_size", 32)
	line.add_child(_name)
	var heart := TextureRect.new()
	heart.texture = load("res://assets/icons/heart.svg")
	heart.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	heart.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	heart.custom_minimum_size = Vector2(34, 34)
	line.add_child(heart)
	_love = Label.new()
	_love.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	_love.add_theme_font_size_override("font_size", 32)
	line.add_child(_love)
	_progress = ProgressBar.new()
	_progress.max_value = 1.0
	_progress.show_percentage = false
	_progress.custom_minimum_size.y = 22
	_progress.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(_progress)

	_cursor = TextureRect.new()
	_cursor.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_cursor.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_cursor.size = Vector2(130, 130)
	_cursor.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cursor.hide()
	_root.add_child(_cursor)
	_refresh_coins()


func _button(art: String, width: float) -> TextureButton:
	var button := TextureButton.new()
	button.texture_normal = load(ART % art)
	button.ignore_texture_size = true
	button.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	button.custom_minimum_size = Vector2(width, width * 1.08)
	button.size = button.custom_minimum_size
	button.pivot_offset = button.size / 2.0
	button.button_down.connect(func() -> void: button.scale = Vector2(0.9, 0.9))
	button.button_up.connect(func() -> void:
		create_tween().tween_property(button, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
	return button


static func _outlined(label: Label, size: int) -> void:
	label.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", Color.WHITE)
	label.add_theme_color_override("font_outline_color", Color("#26486b"))
	label.add_theme_constant_override("outline_size", 14)


## The close-up of a penguin (its name and hearts), or the whole enclosure for null.
func set_care(who: Resident) -> void:
	_name_box.visible = who != null
	_back.texture_normal = load(ART % ("button_back" if who else "button_home"))
	if who:
		_name.text = "NAME_" + who.species.to_upper()
		refresh_love(who)
	else:
		show_tool("")
		hide_tool()


func refresh_love(who: Resident) -> void:
	_love.text = str(Save.love.get(who.species, 0))


func show_tool(tool: String) -> void:
	for other in _tools:
		_tools[other].modulate = Color.WHITE if tool in ["", other] else Color(1, 1, 1, 0.55)
	if tool != "":
		_cursor.texture = load(ART % ("tool_" + tool))


func set_progress(value: float) -> void:
	_progress.value = lerpf(_progress.value, value, 0.25)


func move_tool(at: Vector2, ghost := false) -> void:
	_cursor.show()
	_cursor.modulate.a = 0.6 if ghost else 1.0
	_cursor.position = at - _cursor.size * Vector2(0.5, 0.5)


func hide_tool() -> void:
	_cursor.hide()


## Coins jump out and fly into the counter one by one; the number grows as they arrive.
func coins_from(at: Vector2, count: int) -> void:
	_coming += count
	var goal := _coin_bar.global_position + Vector2(56, 58)
	for i in count:
		var coin := TextureRect.new()
		coin.texture = load(ART % "coin")
		coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		coin.size = Vector2(64, 64)
		coin.pivot_offset = coin.size / 2.0
		coin.mouse_filter = Control.MOUSE_FILTER_IGNORE
		coin.position = at - coin.size / 2.0
		coin.scale = Vector2.ZERO
		_root.add_child(coin)
		var spread := at + Vector2.from_angle(randf() * TAU) * randf_range(70, 170) - coin.size / 2.0
		var fly := create_tween()
		fly.tween_property(coin, "scale", Vector2.ONE, 0.15).set_delay(i * 0.03)
		fly.parallel().tween_property(coin, "position", spread, 0.4).set_delay(i * 0.03).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		fly.tween_property(coin, "position", goal - coin.size / 2.0, 0.45).set_delay(i * 0.07).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		fly.tween_callback(func() -> void:
			coin.queue_free()
			_coming -= 1
			_refresh_coins()
			Sounds.play(self, "coin", -10.0, 1.0 + 0.04 * i)
			_coin_bar.scale = Vector2(1.10, 1.10)
			create_tween().tween_property(_coin_bar, "scale", Vector2.ONE, 0.15))


func _refresh_coins() -> void:
	_coins.text = str(Save.coins - _coming)


func _open_options() -> void:
	_window = (load(Game.OPTIONS) as PackedScene).instantiate()
	_root.add_child(_window)


## Closes the settings if they are open.
func close_window() -> bool:
	if not is_instance_valid(_window) or _window.is_queued_for_deletion():
		return false
	_window.go_back()
	return true
