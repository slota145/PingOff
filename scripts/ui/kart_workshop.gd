class_name KartWorkshop
extends Screen
## The workshop: four parts that make every kart better, each with five steps, paid with golden screws.

signal changed

const CARD := Vector2(226, 366)

var _row: HBoxContainer
var _plate: Control
var _trade: Button


func _ready() -> void:
	var box := make_window("", 10)
	_row = HBoxContainer.new()
	_row.name = "Row"
	_row.add_theme_constant_override("separation", 14)
	box.add_child(_row)
	_trade = Button.new()
	_trade.name = "Trade"
	_trade.custom_minimum_size = Vector2(380, 92)
	_trade.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_trade.theme_type_variation = "BigButton"
	_trade.pressed.connect(_sell)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 10)
	line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_trade.add_child(line)
	for one: Array in [["kart_screw", KartCareer.TRADE.x], ["", 0], ["coin", KartCareer.TRADE.y]]:
		if one[0] == "":
			line.add_child(Hud.picture_of(load("res://assets/icons/play.svg"), 40))
			continue
		var word := Label.new()
		Hud.outlined(word, 46)
		word.text = str(one[1])
		line.add_child(word)
		line.add_child(Hud.picture_of(load(Hud.ART % one[0]), 62))
	box.add_child(_trade)
	_plate = KartCareerMap.screw_box()
	_plate.position = Vector2(24, 24)
	add_child(_plate)
	for part in KartCareer.PARTS:
		var card := Button.new()
		card.name = part
		card.custom_minimum_size = CARD
		card.focus_mode = Control.FOCUS_NONE
		card.pressed.connect(_tap.bind(part))
		_row.add_child(card)
	_fill()


func _fill() -> void:
	(_plate.get_node("Number") as Label).text = str(int(Save.kart.career.screws))
	_trade.visible = KartCareer.PARTS.all(func(part: String) -> bool: return Save.part_price(part) < 0)
	_trade.modulate = Color.WHITE if int(Save.kart.career.screws) >= KartCareer.TRADE.x else Color(0.72, 0.78, 0.86)
	for part in KartCareer.PARTS:
		var card: Button = _row.get_node(part)
		for old in card.get_children():
			card.remove_child(old)
			old.queue_free()
		var price := Save.part_price(part)
		var can := price > 0 and price <= int(Save.kart.career.screws)
		Ice.card(card, Color("#ffe48a") if price < 0 else Ice.PAPER, Ice.GREEN if can else Color.TRANSPARENT)
		var picture := Hud.picture_of(load(Hud.ART % ("kart_" + part)), 150)
		picture.name = "Picture"
		picture.size = Vector2(150, 150)
		picture.pivot_offset = Vector2(75, 75)
		picture.position = Vector2((CARD.x - 150.0) / 2.0, 14)
		card.add_child(picture)
		var title := Ice.label("KART_PART_" + part.to_upper(), 32)
		title.position = Vector2(0, 168)
		title.size = Vector2(CARD.x, 40)
		card.add_child(title)
		var dots := KartDots.new()
		dots.name = "Dots"
		dots.full = Save.kart.career.parts[part]
		dots.position = Vector2((CARD.x - dots.size.x) / 2.0, 216)
		card.add_child(dots)
		if price > 0:
			var tag := Ice.price(price, can, 44, load(Hud.ART % "kart_screw"))
			Ice.hang(tag, card, 26.0)
		else:
			var tick := Hud.picture_of(load(Hud.ART % "trail_done"), 76)
			tick.size = Vector2(76, 76)
			tick.position = Vector2((CARD.x - 76.0) / 2.0, 264)
			card.add_child(tick)


func _sell() -> void:
	if not Save.sell_screws():
		Ice.shake(_trade)
		return
	Sounds.play(self, "success", -7.0)
	Buzz.go(40, 0.4)
	_fill()
	changed.emit()


func _tap(part: String) -> void:
	var card: Button = _row.get_node(part)
	if not Save.buy_part(part):
		Ice.shake(card)
		return
	Sounds.play(self, "kart_upgrade", -4.0)
	Buzz.go(60, 0.6)
	_fill()
	changed.emit()
	var picture: Control = card.get_node("Picture")
	var turn := picture.create_tween()
	for angle: float in [0.18, -0.18, 0.14, -0.14, 0.0]:  # the spanner turns
		turn.tween_property(picture, "rotation", angle, 0.11)
	turn.tween_property(picture, "scale", Vector2.ONE * 1.25, 0.12)
	turn.tween_property(picture, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var dots: KartDots = card.get_node("Dots")
	dots.create_tween().tween_method(func(t: float) -> void: dots.pop = t, 1.0, 0.0, 0.7)


func go_back() -> void:
	queue_free()
