class_name PenguinPicker
extends Screen
## The list of the player's penguins, the same in every game: big faces with names, a tap chooses one. BattleAlbum adds its medals.

signal chosen(species: String)

const COLUMNS := 8
const CARD := Vector2(132, 164)

## The one chosen now: it is marked and the list begins there.
var now := ""
## Height of the list: three rows, a part of the last one shows that there is more.
var high := 456.0
var _grid: GridContainer


## Two ways into the list for a screen with a penguin in the middle: the penguin itself and a button beside it. from_middle = where the penguin
## stands, button_at = where the button is (both from the middle of the screen). Returns a node to show or hide both.
static func opener(parent: Control, from_middle: Vector2, button_at: Vector2, open: Callable, tap := Vector2(250, 330)) -> Control:
	var both := Control.new()
	both.name = "Pick"
	both.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(both)
	both.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	var body := Button.new()
	body.name = "Body"
	body.flat = true
	body.focus_mode = Control.FOCUS_NONE
	for state: String in ["normal", "hover", "pressed", "focus"]:
		body.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	body.size = tap
	body.position = from_middle - tap / 2.0
	body.pressed.connect(open)
	both.add_child(body)
	var button := Hud.button_of("button_album", 132)
	button.name = "List"
	button.size = Vector2.ONE * 132
	button.pivot_offset = button.size / 2.0
	button.position = button_at - button.size / 2.0
	button.pressed.connect(open)
	both.add_child(button)
	var breath := button.create_tween().set_loops()  # look here!
	breath.tween_property(button, "scale", Vector2.ONE * 1.08, 0.7).set_trans(Tween.TRANS_SINE)
	breath.tween_property(button, "scale", Vector2.ONE, 0.7).set_trans(Tween.TRANS_SINE)
	return both


func _ready() -> void:
	var box := make_window("", 10)
	_head(box)
	_grid = GridContainer.new()
	_grid.name = "Grid"
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 10)
	_grid.add_theme_constant_override("v_separation", 10)
	var scroll := ScrollContainer.new()
	scroll.name = "Scroll"
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	var order := _order()
	scroll.custom_minimum_size = Vector2(COLUMNS * (CARD.x + 10) - 10, minf(high, ceilf(order.size() / float(COLUMNS)) * (CARD.y + 10) - 10))
	scroll.scroll_deadzone = 16
	scroll.add_child(_grid)
	box.add_child(scroll)
	for species in order:
		_grid.add_child(_card(species))
	await get_tree().process_frame
	await get_tree().process_frame
	if is_inside_tree() and _grid.has_node(now):
		var card := _grid.get_node(now) as Control
		scroll.scroll_vertical = int(card.position.y - (scroll.size.y - card.size.y) / 2.0)


## Something over the list.
func _head(_box: VBoxContainer) -> void:
	pass


## The player's own, as in the album: every one always in the same place.
func _order() -> Array[String]:
	var out: Array[String] = []
	for species: String in Catalog.RARITY:
		if species in Save.penguins:
			out.append(species)
	return out


## Marks on the card of an own penguin.
func _decorate(_on: Button, _species: String) -> void:
	pass


func _card(species: String) -> Button:
	var owned := species in Save.penguins
	var card := Button.new()
	card.name = species
	card.custom_minimum_size = CARD
	card.mouse_filter = Control.MOUSE_FILTER_PASS  # a finger may scroll over the cards
	card.disabled = not owned
	Ice.card(card, Color("#ffe48a") if species == now else Ice.PAPER if owned else Color("#c9d6e2"), Catalog.COLORS[Catalog.RARITY[species]] if owned else Color.TRANSPARENT)
	var picture := Hud.picture_of(load(Hud.ART % ("penguin_" + species)), 90)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 8
	picture.offset_right = -8
	picture.offset_top = 8
	picture.offset_bottom = -40
	card.add_child(picture)
	if not owned:
		picture.modulate = Color(0.10, 0.18, 0.32, 0.75)
		return card
	var title := Ice.label("NAME_" + species.to_upper(), 23)
	if tr(title.text).length() > 8:  # long names fit too
		title.add_theme_font_size_override("font_size", 18)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -40
	title.offset_bottom = -10
	card.add_child(title)
	_decorate(card, species)
	card.pressed.connect(func() -> void:
		chosen.emit(species)
		go_back())
	return card


func go_back() -> void:
	queue_free()
