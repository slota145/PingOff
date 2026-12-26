class_name Screen
extends Control
## Base of every menu screen: the Android back button and Escape call go_back().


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


## Big tabs {page: text}; the chosen one is orange.
static func make_tabs(pages: Dictionary[String, String], now: String, turn: Callable) -> HBoxContainer:
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 10)
	var group := ButtonGroup.new()
	for page in pages:
		var tab := Button.new()
		tab.name = page
		tab.toggle_mode = true
		tab.button_group = group
		tab.button_pressed = page == now
		tab.text = pages[page]
		var chosen := StyleBoxFlat.new()
		chosen.bg_color = Color("#ff9a2e")
		chosen.set_corner_radius_all(28)
		chosen.content_margin_left = 26.0
		chosen.content_margin_right = 26.0
		for state: String in ["pressed", "hover_pressed"]:
			tab.add_theme_stylebox_override(state, chosen)
			tab.add_theme_color_override("font_%s_color" % state, Color.WHITE)
		tab.pressed.connect(turn.bind(page))
		tabs.add_child(tab)
	return tabs
