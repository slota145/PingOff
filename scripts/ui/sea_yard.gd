class_name SeaYard
extends Screen
## The shipyard (docs/references/sea_new_shipyard.jpg): the ship floats in its dock and turns under the finger. On the right side five pages with pictures:
## better sails, guns and hulls for all ships, and what this ship wears (a tap = try it, bought things are put on at once).

signal changed

const ROOM := Vector2(1600, 900)
## The middle of the water in the picture of the hall.
const DOCK := Vector2(800, 655)
const PANEL := 486.0
const CARD := Vector2(134, 112)
const PAGES: Dictionary[String, String] = {"parts": "sea_yard", "sail": "sea_part_sail", "figure": "sea_figure_dragon", "flag": "sea_flag_star", "paint": "sea_paint"}
const SIGNS: Dictionary[String, String] = {"sail": "sea_part_sail", "guns": "sea_part_guns", "hull": "sea_part_hull"}

static var page := "parts"

var ship := "boat"
var captain := "kaniek"
## Kind -> what is only tried now.
var tried: Dictionary = {}
var _room: TextureRect
var _stage: SubViewportContainer
var _dock: Node3D
var _model: Node3D
var _water: MeshInstance3D
var _sail_looks: Array = []
var _camera: Camera3D
var _coins: CoinBar
var _title: Label
var _buy: Button
var _box: VBoxContainer
var _tabs: HBoxContainer
var _body: Control
var _turn := 0.7
var _held := -1
var _time := 0.0
var _hop := 0.0


func _ready() -> void:
	name = "Yard"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_room = TextureRect.new()
	_room.texture = load("res://assets/ui/sea_dock.jpg")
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
	Hud.outlined(_title, 50)
	_title.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_title.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_title.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_title.offset_bottom = -4
	left.add_child(_title)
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
	_buy.offset_bottom = -72
	_buy.pressed.connect(_on_buy)
	_buy.hide()
	left.add_child(_buy)
	if Catalog.SHIPS.keys().filter(Save.has_ship).size() > 1:
		for way: int in [-1, 1]:
			var arrow := Hud.button_of("button_back", 100)
			arrow.name = "Next" if way > 0 else "Last"
			arrow.pivot_offset = Vector2(50, 50)
			arrow.scale.x = -way
			arrow.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT if way > 0 else Control.PRESET_BOTTOM_LEFT)
			arrow.position += Vector2(-110 if way > 0 else 0, -104)
			arrow.pressed.connect(_other_ship.bind(way))
			left.add_child(arrow)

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
	_tabs = HBoxContainer.new()
	_tabs.name = "Tabs"
	_tabs.add_theme_constant_override("separation", 3)
	_box.add_child(_tabs)
	resized.connect(_lay_out)
	_lay_out()
	_show_ship()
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
	air.environment.ambient_light_energy = 0.56
	view.add_child(air)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.9, 0.5, 0)
	sun.light_color = Color("#fff1d8")
	sun.light_energy = 0.78
	view.add_child(sun)
	_camera = Camera3D.new()
	_camera.fov = 32.0
	_camera.near = 1.0
	_camera.far = 6.0
	view.add_child(_camera)
	# water of the dock over the part of the hull which lies under it
	var water := MeshInstance3D.new()
	var sheet := PlaneMesh.new()
	sheet.size = Vector2.ONE
	var wet := StandardMaterial3D.new()
	wet.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	wet.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var fade := GradientTexture2D.new()
	fade.fill = GradientTexture2D.FILL_RADIAL
	fade.fill_from = Vector2(0.5, 0.5)
	fade.fill_to = Vector2(0.5, 0.0)
	var ramp := Gradient.new()
	ramp.set_color(0, Color("#1f8f9e", 1.0))
	ramp.set_color(1, Color("#2a9aa6", 0.0))
	ramp.add_point(0.66, Color("#22919d", 0.9))
	fade.gradient = ramp
	wet.albedo_texture = fade
	sheet.material = wet
	water.mesh = sheet
	water.name = "Water"
	_water = water
	view.add_child(water)
	_dock = Node3D.new()
	view.add_child(_dock)


## The dock of the picture comes under the ship, however wide the screen is.
func _lay_out() -> void:
	var middle := (size.x - PANEL) / 2.0
	var k := maxf(size.x / ROOM.x, size.y / ROOM.y) * 1.08
	_room.size = ROOM * k
	_room.position = Vector2(clampf(middle - DOCK.x * k, size.x - ROOM.x * k, 0.0), clampf(size.y * 0.76 - DOCK.y * k, size.y - ROOM.y * k, 0.0))
	var dock := _room.position + DOCK * k
	var wide := minf(size.x - PANEL + 90.0, size.y * 1.25)
	_stage.size = Vector2(wide, size.y)
	_stage.position = Vector2(dock.x - wide / 2.0, dock.y - size.y * 0.77)


func _look() -> Dictionary:
	var out: Dictionary = (Save.sea.wear.get(ship, {}) as Dictionary).duplicate()
	for kind: String in tried:
		out[kind] = tried[kind]
	return out


## The model is made one long wherever it goes: all ships fill the dock.
func _show_ship() -> void:
	if is_instance_valid(_model):
		_model.queue_free()
	_model = SeaKit.model("ship_" + ship)
	var written := SeaKit.written("ships", ship)
	for snow: Node3D in _model.find_children("Snow*", "Node3D", true, false):
		snow.hide()
	var made := SeaLook.dress(_model, written, _look())
	_sail_looks = made.cloth + made.flag
	for sail: MeshInstance3D in _model.find_children("Sail*", "MeshInstance3D", true, false):
		if sail.material_override == null:
			var cloth := ShaderMaterial.new()
			cloth.shader = load("res://assets/shaders/sea_sail.gdshader")
			sail.material_override = cloth
			_sail_looks.append(cloth)
	for cloth: ShaderMaterial in _sail_looks:  # no sun in here
		cloth.set_shader_parameter("shine", 0.02)
	_dock.add_child(_model)
	var tall := maxf(float(written.get("height", 9.0)), float(SeaShip.OWN[ship].long) * 0.62)
	var k := minf(1.0 / float(SeaShip.OWN[ship].long), 0.84 / tall)
	_model.scale = Vector3.ONE * k
	_water.scale = Vector3(float(written.get("beam", 6.0)) * k * 2.4, 1.0, float(SeaShip.OWN[ship].long) * k * 1.45)
	var who := Slide._penguin(captain)
	var shape: Dictionary = Penguin.SHAPES[captain]
	who.scale = Vector3.ONE * clampf(SeaShipActor.TALL / (float(shape.head_z) + float(shape.head)), 0.72, 1.45)
	_model.add_child(who)
	var helm: Array = written.get("spots", {}).get("helm", [0.0, 1.0, 0.0, 0.0])
	who.position = Vector3(helm[0], helm[1], helm[2])
	who.trick("wave")
	_camera.position = Vector3(0, 0.62, 2.35)
	_camera.look_at_from_position(_camera.position, Vector3(0, 0.26, 0))
	_title.text = "SHIP_" + ship.to_upper()


func _other_ship(way: int) -> void:
	var mine: Array = Catalog.SHIPS.keys().filter(Save.has_ship)
	var next: String = mine[posmod(mine.find(ship) + way, mine.size())]
	if next == ship:
		return
	ship = next
	tried.clear()
	_hop = 1.0
	_show_ship()
	_fill()
	_show_price()
	Sounds.play(self, "sea_sail", -8.0)


func _process(delta: float) -> void:
	_time += delta
	if _held < 0:
		_turn += delta * 0.35
	_hop = maxf(0.0, _hop - delta * 2.4)
	_dock.rotation = Vector3(0.02 * sin(_time * 1.1), _turn, 0.02 * sin(_time * 1.4))
	_dock.position.y = 0.006 * sin(_time * 1.3) + 0.09 * sin(_hop * PI)
	_water.rotation.y = _turn
	for one: ShaderMaterial in _sail_looks:
		one.set_shader_parameter("time", _time)


## A finger beside the buttons turns the ship.
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		_held = 0 if (event as InputEventMouseButton).pressed else -1
	elif event is InputEventMouseMotion and _held >= 0:
		_turn += (event as InputEventMouseMotion).relative.x * 0.011


func _pages() -> Array[String]:
	var out: Array[String] = []
	for one: String in PAGES:
		if one == "parts" or SeaLook.fits(ship, one):
			out.append(one)
	return out


func _fill() -> void:
	var pages := _pages()
	if not page in pages:
		page = "parts"
	for old in _tabs.get_children():
		_tabs.remove_child(old)
		old.queue_free()
	for one in pages:
		var tab := Button.new()
		tab.name = one
		tab.custom_minimum_size = Vector2(66, 82)
		Ice.card(tab, Color("#ffe48a") if one == page else Ice.PAPER, Ice.ORANGE if one == page else Color.TRANSPARENT, false, false, 0.4)
		var art := Hud.picture_of(load("res://assets/ui/%s.png" % PAGES[one]), 56)
		art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 7)
		tab.add_child(art)
		tab.pressed.connect(open_page.bind(one))
		_tabs.add_child(tab)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tabs.add_child(gap)
	var close := Hud.button_of("button_yes", 82)
	close.name = "Close"
	close.pressed.connect(go_back)
	_tabs.add_child(close)
	if is_instance_valid(_body):
		_box.remove_child(_body)
		_body.queue_free()
	if page == "parts":
		var rows := VBoxContainer.new()
		rows.add_theme_constant_override("separation", 10)
		for what: String in Catalog.SEA_PARTS:
			rows.add_child(_part_card(what))
		_body = rows
	else:
		var grid := GridContainer.new()
		grid.columns = 3
		grid.add_theme_constant_override("h_separation", 8)
		grid.add_theme_constant_override("v_separation", 8)
		grid.add_child(_look_card(page, ""))
		for id: String in Catalog.SEA_LOOKS[page]:
			grid.add_child(_look_card(page, id))
		_body = grid
	_body.name = "Body"
	_box.add_child(_body)


func open_page(what: String) -> void:
	page = what
	if not tried.is_empty():
		tried.clear()
		_show_ship()
	Sounds.play(self, "click", -6.0)
	_fill()
	_show_price()


func _look_card(kind: String, id: String) -> Button:
	var card := Button.new()
	card.name = id if id != "" else "own"
	card.custom_minimum_size = CARD
	card.pivot_offset = CARD / 2.0
	var owned := Save.has_sea_look(kind, id)
	var worn: bool = str((Save.sea.wear.get(ship, {}) as Dictionary).get(kind, "")) == id
	Ice.card(card, Ice.SKY if owned else Ice.PAPER, Ice.GREEN if worn else Color("#ffb02e") if tried.get(kind, "-") == id else Color.TRANSPARENT, false, false, 0.4)
	var art: Control
	if id == "":  # as it was built
		art = Hud.picture_of(load("res://assets/ui/sea_ship_%s.png" % ship), 76)
	elif kind == "paint":
		art = _blot(SeaLook.PAINTS[id])
	else:
		art = Hud.picture_of(load("res://assets/ui/sea_%s_%s.png" % [kind, id]), 76)
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 10
	art.offset_right = -10
	art.offset_top = 9 if owned else 26
	art.offset_bottom = -9
	card.add_child(art)
	if worn:
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 38)
		tick.position = Vector2(CARD.x - 42, 2)
		card.add_child(tick)
	elif not owned:
		if int(Catalog.SEA_LOOKS[kind][id]) < 0:  # only the Kraken gives it away
			var from := Hud.picture_of(load("res://assets/ui/sea_kraken.png"), 46)
			from.position = Vector2(CARD.x - 50, 2)
			card.add_child(from)
		else:
			_tag(card, Catalog.SEA_LOOKS[kind][id])
	card.pressed.connect(_on_look.bind(kind, id))
	return card


## A splash of paint.
func _blot(color: Color) -> Control:
	var blot := Control.new()
	blot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	blot.draw.connect(func() -> void:
		var c := blot.size * 0.5
		var r := minf(blot.size.x, blot.size.y) * 0.36
		for layer: Array in [[1.12, color.darkened(0.35)], [1.0, color]]:
			blot.draw_circle(c, r * layer[0], layer[1], true, -1.0, true)
			for i in 7:
				var far := r * (1.0 + 0.16 * (i % 3))
				blot.draw_circle(c + Vector2.from_angle(TAU * i / 7.0 + 0.4) * far, r * (0.34 - 0.07 * (i % 2)) * layer[0], layer[1], true, -1.0, true)
		blot.draw_circle(c + Vector2(-r * 0.35, -r * 0.4), r * 0.2, Color(1, 1, 1, 0.55), true, -1.0, true))
	return blot


func _part_card(what: String) -> Button:
	var card := Button.new()
	card.name = what
	card.custom_minimum_size = Vector2(PANEL - 60, 148)
	card.pivot_offset = card.custom_minimum_size / 2.0
	var price := Save.sea_part_price(what)
	Ice.card(card, Ice.SKY if price == 0 else Ice.PAPER, Ice.GREEN if price == 0 else Color.TRANSPARENT, false, false, 0.4)
	var art := Hud.picture_of(load("res://assets/ui/%s.png" % SIGNS[what]), 116)
	art.position = Vector2(12, 15)
	art.size = Vector2(116, 116)
	card.add_child(art)
	var text := Ice.label("SEA_PART_" + what.to_upper(), 32)
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	text.position = Vector2(142, 30)
	card.add_child(text)
	var lights := HBoxContainer.new()
	lights.name = "Lights"
	lights.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lights.add_theme_constant_override("separation", 3)
	lights.position = Vector2(140, 84)
	for i in (Catalog.SEA_PARTS[what].prices as Array).size():
		var light := Hud.picture_of(load("res://assets/icons/star.svg"), 42)
		light.pivot_offset = Vector2(21, 21)
		if i >= int(Save.sea.parts.get(what, 0)):
			light.modulate = Color(0.35, 0.50, 0.68, 0.35)
		lights.add_child(light)
	card.add_child(lights)
	if price > 0:
		_tag(card, price, 28)
	else:
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 52)
		tick.position = Vector2(PANEL - 60 - 62, 12)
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


func _on_look(kind: String, id: String) -> void:
	tried.clear()
	_hop = 1.0
	if Save.has_sea_look(kind, id):
		Save.wear_sea_look(ship, kind, id)
		changed.emit()
		Sounds.play(self, _sound(kind), -6.0)
	else:
		tried[kind] = id
		Sounds.play(self, "poof", -8.0)
	_show_ship()
	_fill()
	_show_price()


static func _sound(kind: String) -> String:
	return "sea_sail" if kind in ["sail", "flag"] else "splash" if kind == "paint" else "kart_wrench"


func _show_price() -> void:
	_buy.visible = not tried.is_empty()
	if not _buy.visible:
		return
	var kind: String = tried.keys()[0]
	var price: int = Catalog.SEA_LOOKS[kind][tried[kind]]
	if price < 0:
		_buy.hide()
		return
	_buy.text = str(price)
	_buy.modulate = Color.WHITE if Save.coins >= price else Color(0.72, 0.78, 0.86)
	_buy.scale = Vector2.ONE * 0.7
	_buy.create_tween().tween_property(_buy, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_buy() -> void:
	if tried.is_empty():
		return
	var kind: String = tried.keys()[0]
	if not Save.buy_sea_look(ship, kind, tried[kind]):
		Ice.shake(_buy)
		Ice.shake(_coins)
		return
	tried.clear()
	Sounds.play(self, "buy", -3.0)
	Sounds.play(self, _sound(kind), -4.0)
	Sounds.play(self, "sea_hooray", -8.0)
	_hop = 1.0
	_buy.hide()
	changed.emit()
	_fill()


## The star lights up and the next one has a price.
func _on_part(what: String) -> void:
	var card: Control = _body.get_node(what)
	if Save.sea_part_price(what) == 0:
		return
	if not Save.buy_sea_part(what):
		Ice.shake(card)
		Ice.shake(_coins)
		return
	Sounds.play(self, "kart_wrench", -5.0)
	Sounds.play(self, "power_up", -6.0)
	_hop = 1.0
	changed.emit()
	_fill()
	var light: Control = _body.get_node(what).get_node("Lights").get_child(int(Save.sea.parts[what]) - 1)
	light.scale = Vector2.ONE * 3.0
	light.create_tween().tween_property(light, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func go_back() -> void:
	queue_free()
