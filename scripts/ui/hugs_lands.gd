class_name HugsLands
extends Screen
## Six lands of the hug game on pictures (docs/references/hug_lands.jpg): a tap chooses one, or buys it. The crown counts the giants sent home from there.

signal chosen(land: String)

var _coins: CoinBar


func _ready() -> void:
	var box := make_window("HUGS_LANDS", 10)
	var grid := GridContainer.new()
	grid.name = "Grid"
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	box.add_child(grid)
	for land in HugsBook.LANDS:
		grid.add_child(_card(land))
	_coins = CoinBar.new()
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)
	area.add_child(_coins)


func _card(land: String) -> Button:
	var card := Button.new()
	card.name = land
	card.custom_minimum_size = Vector2(270, 230)
	var own: bool = land in Save.hugs.lands
	Ice.card(card, Color("#ffe48a") if land == Save.hugs.land else Ice.PAPER, Ice.GREEN if land == Save.hugs.land else Color.TRANSPARENT)
	var art := Hud.picture_of(load("res://assets/ui/hugs_land_%s.jpg" % land), 160)
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art.clip_contents = true
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 18
	art.offset_right = -18
	art.offset_top = 16
	art.offset_bottom = -54
	card.add_child(art)
	if not own:
		art.modulate = Color(0.75, 0.82, 0.92)
	var title := Ice.label("HUGS_LAND_" + land.to_upper(), 30)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -52
	title.offset_bottom = -14
	card.add_child(title)
	if not own:
		var price: int = Catalog.HUGS_LANDS[land]
		var tag := Ice.price(price, Save.coins >= price, 28)
		card.add_child(tag)
		tag.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		tag.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		tag.offset_left = -8
		tag.offset_right = -8
		tag.offset_top = 8
	elif int(Save.hugs.wins.get(land, 0)) > 0:
		var line := HBoxContainer.new()
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		line.position = Vector2(22, 18)
		line.add_child(Hud.picture_of(load(Hud.ART % "battle_crown"), 50))
		var many := Label.new()
		Hud.outlined(many, 36)
		many.text = str(int(Save.hugs.wins[land]))
		line.add_child(many)
		card.add_child(line)
	card.pressed.connect(func() -> void:
		if not land in Save.hugs.lands:
			if not Save.buy_hugs_land(land):
				Ice.shake(card)
				_coins.shake()
				return
			Sounds.play(self, "buy", -8.0)
		Save.hugs.land = land
		Save.save_game()
		chosen.emit(land)
		go_back())
	return card


func go_back() -> void:
	queue_free()
