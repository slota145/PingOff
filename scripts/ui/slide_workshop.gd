class_name SlideWorkshop
extends Screen
## The workshop next to the start of the belly slide (docs/references/slide_workshop.jpg): the penguin turns on the turntable with what it slides on.
## On the right side two pages: things to slide on (a tap = try it, bought ones are taken at once) and parts that get better level by level.

signal changed

const ROOM := Vector2(1600, 900)
## The middle of the turntable in the picture of the room.
const TABLE := Vector2(800, 712)
const PANEL := 486.0
const SIGNS: Dictionary[String, String] = {"speed": "res://assets/ui/slide_belly.png", "heart": "res://assets/icons/heart.svg", "start": "res://assets/ui/shop_turbo.png", "coin": "res://assets/ui/coin.png", "luck": "res://assets/ui/slide_gift.png"}
const CARD := Vector2(134, 124)

static var page := "gear"

var species := "kaniek"
## What stands on the turntable, perhaps only tried.
var tried := ""
var _room: TextureRect
var _stage: SubViewportContainer
var _table: Node3D
var _runner: Penguin
var _gear: SlideGear
var _coins: CoinBar
var _title: Label
var _good: Label
var _buy: Button
var _box: VBoxContainer
var _body: Control
var _turn := 0.6
var _held := -1
var _time := 0.0
var _hop := 0.0


func _ready() -> void:
	name = "Workshop"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_room = TextureRect.new()
	_room.texture = load("res://assets/ui/slide_room.jpg")
	_room.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_room.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_room)
	_make_stage()
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)
	_coins = CoinBar.new()
	area.add_child(_coins)
	var left := Control.new()
	left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	left.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	left.offset_right = -PANEL
	area.add_child(left)
	_title = Label.new()
	Hud.outlined(_title, 54)
	_title.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_title.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_title.position.y = 122
	left.add_child(_title)
	_good = Label.new()
	Hud.outlined(_good, 34)
	_good.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_good.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_good.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_good.offset_bottom = -6
	left.add_child(_good)
	_buy = Button.new()
	_buy.name = "Buy"
	_buy.theme_type_variation = "BigButton"
	_buy.icon = CoinBar.COIN
	_buy.add_theme_constant_override("icon_max_width", 58)
	_buy.add_theme_font_size_override("font_size", 48)
	_buy.custom_minimum_size = Vector2(270, 100)
	_buy.pivot_offset = Vector2(135, 50)
	_buy.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_buy.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_buy.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_buy.offset_bottom = -58
	_buy.pressed.connect(_on_buy)
	left.add_child(_buy)

	panel = PanelContainer.new()
	panel.name = "Window"
	var look := IceBox.make("window", 0.5)
	look.content_margin_left = 30.0
	look.content_margin_right = 30.0
	look.content_margin_top = 42.0
	look.content_margin_bottom = 24.0
	panel.add_theme_stylebox_override("panel", look)
	panel.custom_minimum_size.x = PANEL
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	area.add_child(panel)
	_box = VBoxContainer.new()
	_box.add_theme_constant_override("separation", 10)
	panel.add_child(_box)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 6)
	_box.add_child(head)
	var tabs := make_tabs({"gear": "SLIDE_TAB_GEAR", "parts": "SLIDE_TAB_PARTS"}, page, func(chosen: String) -> void:
		page = chosen
		_try(Save.slide.gear)
		_fill())
	tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(tabs)
	var close := Hud.button_of("button_yes", 92)
	close.name = "Close"
	close.pressed.connect(go_back)
	head.add_child(close)
	resized.connect(_lay_out)
	_lay_out()
	_try(Save.slide.gear)
	_fill()


func _make_stage() -> void:
	_stage = SubViewportContainer.new()
	_stage.stretch = true
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_stage)
	var view := SubViewport.new()
	view.own_world_3d = true
	view.transparent_bg = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_stage.add_child(view)
	var air := WorldEnvironment.new()
	air.environment = Environment.new()
	air.environment.background_mode = Environment.BG_CLEAR_COLOR
	air.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.environment.ambient_light_color = Color("#ffe9d2")
	air.environment.ambient_light_energy = 0.62
	view.add_child(air)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.55, 0)
	sun.light_color = Color("#fff1d8")
	sun.light_energy = 0.85
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 34.0
	view.add_child(camera)
	camera.position = Vector3(0, 2.9, 6.6)
	camera.look_at_from_position(camera.position, Vector3(0, 0.75, 0))
	var spot := MeshInstance3D.new()
	spot.mesh = SlideTrack._shadow_mesh(1.35)
	spot.position.y = 0.01
	view.add_child(spot)
	_table = Node3D.new()
	view.add_child(_table)
	_gear = SlideGear.new()
	_table.add_child(_gear)
	_runner = Slide._penguin(species)
	_table.add_child(_runner)


## The turntable of the picture comes under the penguin, however wide the screen is.
func _lay_out() -> void:
	var middle := (size.x - PANEL) / 2.0
	var k := maxf(size.x / ROOM.x, size.y / ROOM.y) * 1.12
	_room.size = ROOM * k
	_room.position = Vector2(clampf(middle - TABLE.x * k, size.x - ROOM.x * k, 0.0), clampf(size.y * 0.74 - TABLE.y * k, size.y - ROOM.y * k, 0.0))
	var table := _room.position + TABLE * k
	var wide := minf(size.y * 0.86, 640.0)
	_stage.size = Vector2(wide, wide)
	_stage.position = Vector2(table.x - wide / 2.0, table.y - wide * 0.69)


func _process(delta: float) -> void:
	_time += delta
	if _held < 0:
		_turn += delta * 0.55
	_table.rotation.y = _turn
	_hop = maxf(0.0, _hop - delta * 2.4)
	_table.position.y = 0.45 * sin(_hop * PI)
	_runner.stance = _gear.stance() if _gear.has_gear() else "stand"
	if _gear.has_gear():
		_gear.step(delta, _runner, 0.0, true)
	else:
		_gear.hide()
		_runner.transform = Transform3D.IDENTITY


## A finger beside the buttons turns the table.
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		_held = 0 if (event as InputEventMouseButton).pressed else -1
	elif event is InputEventMouseMotion and _held >= 0:
		_turn += (event as InputEventMouseMotion).relative.x * 0.011


func _try(id: String) -> void:
	tried = id
	_gear.wear(id, species)
	_hop = 1.0
	_title.text = "GEAR_" + id.to_upper()
	_good.text = "GEAR_%s_IS" % id.to_upper()
	_show_price()


func _show_price() -> void:
	var price: int = Catalog.SLIDE_GEAR[tried]
	_buy.visible = not Save.has_gear(tried)
	_buy.text = str(price)
	_buy.modulate = Color.WHITE if Save.coins >= price else Color(0.72, 0.78, 0.86)
	if _buy.visible:
		_buy.scale = Vector2.ONE * 0.7
		_buy.create_tween().tween_property(_buy, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _fill() -> void:
	if is_instance_valid(_body):
		_box.remove_child(_body)
		_body.queue_free()
	if page == "gear":
		var grid := GridContainer.new()
		grid.columns = 3
		grid.add_theme_constant_override("h_separation", 8)
		grid.add_theme_constant_override("v_separation", 8)
		for id: String in Catalog.SLIDE_GEAR:
			grid.add_child(_gear_card(id))
		_body = grid
	else:
		var rows := VBoxContainer.new()
		rows.add_theme_constant_override("separation", 7)
		for what: String in Catalog.SLIDE_PARTS:
			rows.add_child(_part_card(what))
		_body = rows
	_body.name = "Body"
	_box.add_child(_body)


func _gear_card(id: String) -> Button:
	var card := Button.new()
	card.name = id
	card.custom_minimum_size = CARD
	card.pivot_offset = CARD / 2.0
	var owned: bool = Save.has_gear(id)
	var taken: bool = Save.slide.gear == id
	Ice.card(card, Ice.SKY if owned else Ice.PAPER, Ice.GREEN if taken else Color("#ffb02e") if id == tried else Color.TRANSPARENT, false, false, 0.4)
	var art := Hud.picture_of(load("res://assets/ui/gear_%s.png" % id if id != "belly" else SIGNS.speed), 80)
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 12
	art.offset_right = -12
	art.offset_top = 14 if owned else 32
	art.offset_bottom = -12
	card.add_child(art)
	if taken:
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 40)
		tick.position = Vector2(CARD.x - 44, 2)
		card.add_child(tick)
	elif not owned:
		_tag(card, Catalog.SLIDE_GEAR[id])
	card.pressed.connect(_on_gear.bind(id))
	return card


## Only the rocket of the wide picture.
static func rocket() -> Texture2D:
	var part := AtlasTexture.new()
	part.atlas = load(SIGNS.start)
	part.region = Rect2(155, 45, 240, 260)
	return part


## Opens the page of the parts and shows where one is.
func show_part(what: String) -> void:
	page = "parts"
	_fill()
	var card: Control = _body.get_node(what)
	var hop := card.create_tween()
	for i in 2:
		hop.tween_property(card, "scale", Vector2.ONE * 1.06, 0.16).set_trans(Tween.TRANS_SINE)
		hop.tween_property(card, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_SINE)


## What a part gives now, in a few signs.
static func gives(what: String) -> String:
	var much := Save.slide_part(what)
	match what:
		"start":
			return "%d m" % int(much) if much > 0.0 else ""
		"speed":
			return "%d km/h" % roundi((SlideTrack.speed_at(9999.0) + much) * 3.6)
	return ""


func _part_card(what: String) -> Button:
	var card := Button.new()
	card.name = what
	card.custom_minimum_size = Vector2(PANEL - 60, 100)
	card.pivot_offset = card.custom_minimum_size / 2.0
	var price := Save.slide_part_price(what)
	Ice.card(card, Ice.SKY if price == 0 else Ice.PAPER, Ice.GREEN if price == 0 else Color.TRANSPARENT, false, false, 0.4)
	var sign_: Texture2D = load(SIGNS[what])
	if what == "start":
		sign_ = rocket()
	var art := Hud.picture_of(sign_, 78)
	art.position = Vector2(14, 12)
	art.size = Vector2(78, 78)
	card.add_child(art)
	var text := Ice.label("SLIDE_PART_" + what.to_upper(), 27)
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	text.position = Vector2(104, 14)
	card.add_child(text)
	var lights := HBoxContainer.new()
	lights.name = "Lights"
	lights.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lights.add_theme_constant_override("separation", 2)
	lights.position = Vector2(102, 52)
	for i in (Catalog.SLIDE_PARTS[what].prices as Array).size():
		var light := Hud.picture_of(load("res://assets/icons/star.svg"), 34)
		light.pivot_offset = Vector2(17, 17)
		if i >= int(Save.slide.parts.get(what, 0)):
			light.modulate = Color(0.35, 0.50, 0.68, 0.35)
		lights.add_child(light)
	card.add_child(lights)
	var now := Ice.label(gives(what), 24)
	now.name = "Now"
	now.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	now.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	now.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	now.offset_right = -24.0 if price > 0 else -76.0
	now.offset_bottom = -13
	if price == 0:  # five stars reach far: beside the name
		now.vertical_alignment = VERTICAL_ALIGNMENT_TOP
		now.offset_top = 16
	card.add_child(now)
	if price > 0:
		_tag(card, price, 26)
	else:
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 50)
		tick.position = Vector2(PANEL - 60 - 66, 24)
		card.add_child(tick)
	card.pressed.connect(_on_part.bind(what))
	return card


func _tag(card: Control, price: int, font := 22) -> void:
	var tag := Ice.price(price, Save.coins >= price, font)
	card.add_child(tag)
	tag.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	tag.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	tag.offset_left = -4
	tag.offset_right = -4
	tag.offset_top = 2
	tag.offset_bottom = 2


func _on_gear(id: String) -> void:
	_try(id)
	_runner.quack()
	if Save.has_gear(id):
		Save.take_gear(id)
		changed.emit()
		Sounds.play(self, "sledge_motor" if id == "bob" else "splash" if id == "tub" else "jump", -9.0)
	else:
		Sounds.play(self, "poof", -8.0)
	_fill()


func _on_buy() -> void:
	if not Save.buy_gear(tried):
		Ice.shake(_buy)
		Ice.shake(_coins)
		return
	Sounds.play(self, "buy", -3.0)
	Sounds.play(self, "success", -6.0)
	_runner.eyes = "happy"
	_runner.quack()
	_hop = 1.0
	_buy.hide()
	changed.emit()
	_fill()


## The star lights up and the next one has a price.
func _on_part(what: String) -> void:
	var card: Control = _body.get_node(what)
	if Save.slide_part_price(what) == 0:
		return
	if not Save.buy_slide_part(what):
		Ice.shake(card)
		Ice.shake(_coins)
		return
	Sounds.play(self, "kart_wrench", -5.0)
	Sounds.play(self, "power_up", -6.0)
	_runner.eyes = "happy"
	_hop = 1.0
	changed.emit()
	_fill()
	_show_price()
	var light: Control = _body.get_node(what).get_node("Lights").get_child(int(Save.slide.parts[what]) - 1)
	light.scale = Vector2.ONE * 3.0
	light.create_tween().tween_property(light, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func go_back() -> void:
	queue_free()
