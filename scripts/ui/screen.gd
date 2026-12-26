class_name Screen
extends Control
## Base of every menu screen: the Android back button and Escape call go_back(). Also makes the icy window all of them live in.

## The frame of the window, and a layer over it for the ribbon, the cross and whatever hangs on the frame.
var panel: PanelContainer
var over: Control


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()


## Overridden by screens: close an open panel or return to the previous screen.
func go_back() -> void:
	pass


## A frame of ice with snow and icicles in the middle of the screen, a red cross in its corner and a ribbon with the title (if there is one).
## Returns the column for what is inside.
func make_window(title := "", separation := 12) -> VBoxContainer:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(0.1, 0.25, 0.45, 0.45)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(safe)
	panel = PanelContainer.new()
	panel.name = "Window"
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	panel.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var look := IceBox.make("window", 0.62)
	look.content_margin_left = 42.0
	look.content_margin_right = 42.0
	look.content_margin_top = 58.0
	look.content_margin_bottom = 36.0
	panel.add_theme_stylebox_override("panel", look)
	safe.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", separation)
	panel.add_child(box)
	over = Control.new()
	over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(over)
	if title != "":
		var ribbon := PanelContainer.new()
		ribbon.name = "Ribbon"
		ribbon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var band := IceBox.make("ribbon")
		band.content_margin_left = 96.0
		band.content_margin_right = 96.0
		band.content_margin_top = 5.0
		band.content_margin_bottom = 40.0
		ribbon.add_theme_stylebox_override("panel", band)
		var text := Ice.label(title, 40)
		Hud.outlined(text, 40)
		text.custom_minimum_size.x = 150
		ribbon.add_child(text)
		over.add_child(ribbon)
		ribbon.set_anchors_preset(Control.PRESET_CENTER_TOP)
		ribbon.grow_horizontal = Control.GROW_DIRECTION_BOTH
		ribbon.offset_top = -66
		var room := Control.new()
		room.custom_minimum_size.y = 34.0 - separation
		box.add_child(room)
	var close := Hud.button_of("close", 96)
	close.name = "Close"
	close.pressed.connect(go_back)
	over.add_child(close)
	close.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	close.offset_left = -26
	close.offset_right = 70
	close.offset_top = -70
	close.offset_bottom = 34
	return box


## The first line of a window: tabs in the middle, something on the right side (it leaves room for the cross).
static func make_head(tabs: Control, right: Control) -> HBoxContainer:
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 20)
	tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(tabs)
	head.add_child(right)
	var gap := Control.new()
	gap.custom_minimum_size.x = 22
	head.add_child(gap)
	return head


## Big buttons in a row, one of them is chosen: pages (id: text) and a function called with the chosen one.
static func make_tabs(pages: Dictionary[String, String], now: String, turn: Callable) -> HBoxContainer:
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 8)
	var group := ButtonGroup.new()
	for page in pages:
		var tab := Button.new()
		tab.name = page
		tab.toggle_mode = true
		tab.button_group = group
		tab.button_pressed = page == now
		tab.text = pages[page]
		tab.custom_minimum_size.y = 78
		tab.add_theme_color_override("font_outline_color", Color("#b34a08"))
		for state: String in ["pressed", "hover_pressed"]:
			tab.add_theme_stylebox_override(state, Ice.wide("orange"))
			tab.add_theme_color_override("font_%s_color" % state, Color.WHITE)
		var shown := func(on: bool) -> void: tab.add_theme_constant_override("outline_size", 12 if on else 0)
		shown.call(page == now)
		tab.toggled.connect(shown)
		tab.pressed.connect(turn.bind(page))
		tabs.add_child(tab)
	return tabs
