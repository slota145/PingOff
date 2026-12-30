class_name Shop
extends Screen
## The shop: a bigger bay and toys, and on the other page powers for the belly slide. Big pictures and prices; a green tick = the player has it, a padlock = the bay is too small.

signal bay_bought
signal toy_bought(toy: String)
## Tapped something the player already has.
signal toy_chosen(toy: String)

## The size of a card with a power.
const SMALL := Vector2(192, 236)
const PICTURE := "res://assets/ui/shop_%s.png"

## "bay" or "slide".
var page := "bay"
var _grid: GridContainer
var _coins: HBoxContainer
var _bay_card: Button


func _ready() -> void:
	var box := make_window()
	var tabs := make_tabs({"bay": "SHOP_TAB_BAY", "slide": "SHOP_TAB_SLIDE"}, page, func(chosen: String) -> void:
		page = chosen
		_fill())
	_coins = Ice.sum(Save.coins, 54, 46)
	box.add_child(make_head(tabs, _coins))
	_grid = GridContainer.new()
	_grid.columns = 3
	_grid.add_theme_constant_override("h_separation", 14)
	_grid.add_theme_constant_override("v_separation", 14)
	box.add_child(_grid)
	_fill()


func _fill() -> void:
	for card in _grid.get_children():
		_grid.remove_child(card)
		card.queue_free()
	_coins.get_child(1).set("text", str(Save.coins))
	_grid.columns = 5 if page == "slide" else 3
	if page == "slide":
		for what: String in Catalog.POWERS:
			_grid.add_child(_power_card(what))
		return
	var next := Catalog.step_name(mini(Save.bay + 1, Catalog.BAY_PRICE.size()))
	_bay_card = _card("bay", ("SHOP_" if Save.bay < 2 else "PLACE_") + next.to_upper(), next, Save.bay_price(), Save.bay_price() == 0, false)
	_grid.add_child(_bay_card)
	for toy: String in Catalog.TOYS:
		_grid.add_child(_card(toy, "SHOP_" + toy.to_upper(), toy, Catalog.TOYS[toy].price, toy in Save.toys, Catalog.TOYS[toy].bay > Save.bay))


## A power and five lights: how strong it is already.
func _power_card(what: String) -> Button:
	var level: int = Save.powers.get(what, 0)
	var price := Save.power_price(what)
	var card := _card(what, "SHOP_" + what.to_upper(), what, price, price == 0, false)
	card.custom_minimum_size = SMALL
	card.pivot_offset = SMALL / 2.0
	var lights := HBoxContainer.new()
	lights.name = "Lights"
	lights.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lights.alignment = BoxContainer.ALIGNMENT_CENTER
	lights.add_theme_constant_override("separation", 1)
	lights.position = Vector2(4, SMALL.y - 46)
	lights.size = Vector2(SMALL.x - 8, 34)
	for i in (Catalog.POWERS[what].prices as Array).size():
		var light := Hud.picture_of(load("res://assets/icons/star.svg"), 34)
		if i >= level:
			light.modulate = Color(0.35, 0.50, 0.68, 0.35)
		lights.add_child(light)
	card.add_child(lights)
	for child in card.get_children():
		if child is Label:
			(child as Label).position = Vector2(4, SMALL.y - 88)
			(child as Label).size = Vector2(SMALL.x - 8, 42)
			(child as Label).add_theme_font_size_override("font_size", 26)
		elif child is TextureRect and (child as TextureRect).anchor_right == 1.0:
			(child as TextureRect).offset_top = 34
			(child as TextureRect).offset_bottom = -84
		elif child is TextureRect:
			(child as TextureRect).position = Vector2(SMALL.x - 62, 6)
	return card


func _card(what: String, title: String, picture: String, price: int, owned: bool, locked: bool) -> Button:
	var card := Button.new()
	card.name = what
	card.custom_minimum_size = Vector2(326, 232)
	card.pivot_offset = card.custom_minimum_size / 2.0
	var affordable := not owned and not locked and Save.coins >= price
	Ice.card(card, Ice.SKY if owned else Ice.PAPER, Ice.GREEN if owned else Color.TRANSPARENT, false, locked)
	var art := Hud.picture_of(load(PICTURE % picture), 100)
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 10
	art.offset_right = -10
	art.offset_top = 14
	art.offset_bottom = -62
	if locked:
		art.modulate = Color(0.55, 0.65, 0.80, 0.8)
	card.add_child(art)
	var name_tag := Ice.label(title, 30)
	card.add_child(name_tag)
	name_tag.position = Vector2(8, 170)
	name_tag.size = Vector2(310, 50)
	if owned or locked:
		var sign_ := Hud.picture_of(load("res://assets/icons/check.svg" if owned else "res://assets/ui/lock.png"), 58 if owned else 84)
		sign_.position = Vector2(252, 18) if owned else Vector2(121, 46)
		card.add_child(sign_)
	else:
		var tag := Ice.price(price, affordable)
		card.add_child(tag)
		tag.grow_horizontal = Control.GROW_DIRECTION_BEGIN  # in the corner
		tag.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		tag.offset_left = -8
		tag.offset_right = -8
		tag.offset_top = 8
		tag.offset_bottom = 8
	card.pressed.connect(_on_card.bind(what, owned, locked, card))
	return card


func _on_card(what: String, owned: bool, locked: bool, card: Button) -> void:
	if Catalog.POWERS.has(what):
		if not owned:
			_buy_power(what, card)
		return
	if owned:
		if what != "bay":
			queue_free()
			toy_chosen.emit(what)
		return
	if locked:  # first this one!
		Ice.shake(card)
		Ice.shake(_bay_card)
		return
	if not (Save.buy_bay() if what == "bay" else Save.buy_toy(what)):
		Ice.shake(card)
		Ice.shake(_coins)
		return
	Sounds.play(get_tree().current_scene, "buy", -3.0)
	queue_free()
	if what == "bay":
		bay_bought.emit()
	else:
		toy_bought.emit(what)


## The shop stays open: the star lights up and the next one has a price.
func _buy_power(what: String, card: Button) -> void:
	if not Save.buy_power(what):
		Ice.shake(card)
		Ice.shake(_coins)
		return
	Sounds.play(get_tree().current_scene, "buy", -3.0)
	Sounds.play(get_tree().current_scene, "power", -6.0)
	_fill()
	var light: Control = _grid.get_node(what).get_node("Lights").get_child(Save.powers[what] - 1)
	light.pivot_offset = Vector2(17, 17)
	light.scale = Vector2.ONE * 3.0
	create_tween().tween_property(light, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func go_back() -> void:
	queue_free()
