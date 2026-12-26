class_name Shop
extends Screen
## The shop: a bigger bay and toys. Big pictures and prices; a green tick = the player has it, a padlock = the bay is too small.

signal bay_bought
signal toy_bought(toy: String)
## Tapped something the player already has.
signal toy_chosen(toy: String)

const PICTURE := "res://assets/ui/shop_%s.png"

var _grid: GridContainer
var _coins: HBoxContainer
var _bay_card: Button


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
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(gap)
	_coins = _sum(Save.coins, 54, 46)
	top.add_child(_coins)
	_grid = GridContainer.new()
	_grid.columns = 3
	_grid.add_theme_constant_override("h_separation", 14)
	_grid.add_theme_constant_override("v_separation", 14)
	box.add_child(_grid)
	_bay_card = _card("bay", "SHOP_BAY_%d" % mini(Save.bay + 1, 2), "bay_%d" % mini(Save.bay + 1, 2), Save.bay_price(), Save.bay_price() == 0, false)
	_grid.add_child(_bay_card)
	for toy: String in Catalog.TOYS:
		_grid.add_child(_card(toy, "SHOP_" + toy.to_upper(), toy, Catalog.TOYS[toy].price, toy in Save.toys, Catalog.TOYS[toy].bay > Save.bay))


## A coin and a number.
static func _sum(count: int, size: float, font: int) -> HBoxContainer:
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 8)
	line.add_child(Hud.picture_of(CoinBar.COIN, size))
	var number := Label.new()
	number.text = str(count)
	number.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	number.add_theme_font_size_override("font_size", font)
	line.add_child(number)
	return line


func _card(what: String, title: String, picture: String, price: int, owned: bool, locked: bool) -> Button:
	var card := Button.new()
	card.name = what
	card.custom_minimum_size = Vector2(326, 232)
	card.pivot_offset = card.custom_minimum_size / 2.0
	card.clip_contents = true
	var affordable := not owned and not locked and Save.coins >= price
	var look := StyleBoxFlat.new()
	look.bg_color = Color("#d9f1fc") if not locked else Color("#c3d2e0")
	look.set_corner_radius_all(26)
	look.set_border_width_all(6)
	look.border_color = Color("#ff9a2e") if affordable else Color("#4fc36a") if owned else Color("#8fb4d0")
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		card.add_theme_stylebox_override(state, look)
	var art := Hud.picture_of(load(PICTURE % picture), 100)
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 10
	art.offset_right = -10
	art.offset_top = 14
	art.offset_bottom = -62
	if locked:
		art.modulate = Color(0.55, 0.65, 0.80, 0.8)
	card.add_child(art)
	var name_tag := Label.new()
	name_tag.text = title
	name_tag.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	name_tag.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	name_tag.add_theme_font_size_override("font_size", 30)
	card.add_child(name_tag)
	name_tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_tag.position = Vector2(8, 170)
	name_tag.size = Vector2(310, 50)
	if owned or locked:
		var sign_ := Hud.picture_of(load("res://assets/icons/%s.svg" % ("check" if owned else "lock")), 58)
		sign_.position = Vector2(256, 12)
		card.add_child(sign_)
	else:
		var tag := PanelContainer.new()
		tag.name = "Price"
		tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var paper := StyleBoxFlat.new()
		paper.bg_color = Color("#ffb347") if affordable else Color("#eef4f9")
		paper.set_corner_radius_all(24)
		paper.content_margin_top = 0.0
		paper.content_margin_bottom = 0.0
		paper.content_margin_left = 12.0
		paper.content_margin_right = 16.0
		tag.add_theme_stylebox_override("panel", paper)
		tag.add_child(_sum(price, 36, 30))
		card.add_child(tag)
		tag.grow_horizontal = Control.GROW_DIRECTION_BEGIN  # as small as its contents, in the corner
		tag.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		tag.offset_left = -10
		tag.offset_right = -10
		tag.offset_top = 10
		tag.offset_bottom = 10
	card.pressed.connect(_on_card.bind(what, owned, locked, card))
	return card


func _on_card(what: String, owned: bool, locked: bool, card: Button) -> void:
	if owned:
		if what != "bay":
			queue_free()
			toy_chosen.emit(what)
		return
	if locked:  # first this one!
		_shake(card)
		_shake(_bay_card)
		return
	if not (Save.buy_bay() if what == "bay" else Save.buy_toy(what)):
		_shake(card)
		_shake(_coins)
		return
	Sounds.play(get_tree().current_scene, "buy", -3.0)
	queue_free()
	if what == "bay":
		bay_bought.emit()
	else:
		toy_bought.emit(what)


func _shake(what: Control) -> void:
	Sounds.play(self, "quack_2", -10.0, 0.8)
	what.pivot_offset = what.size / 2.0
	var tween := create_tween()
	for angle: float in [0.05, -0.05, 0.035, -0.035, 0.0]:
		tween.tween_property(what, "rotation", angle, 0.07)


func go_back() -> void:
	queue_free()
