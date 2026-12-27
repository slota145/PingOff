class_name FactoryHud
extends CanvasLayer
## The screen of the factory: orders on top, things to build at the bottom, stars, and the windows with recipes. Few words, many pictures.

signal back_pressed
signal tool_chosen(tool: String)
signal ring_pressed(what: String)
signal order_pressed(place: int)
signal range_pressed
signal grow_pressed
signal help_pressed
signal recipe_chosen(what: String)
signal invention_chosen(what: String)
signal grow_agreed
## A machine on the list of what is needed: [what it makes, the kind, how far it is].
signal step_pressed(step: Dictionary)

const CARD := Vector2(106, 118)

var marks: FactoryMarks
## The wing over the cards.
var wing: FactoryMarks
var tool := ""
var _root: Control
var _area: Control
var _bar: CoinBar
var _build: Control
var _shooting: Control
var _list: HBoxContainer
var _scroll: ScrollContainer
var _cards: Dictionary[String, Button] = {}
var _orders: HBoxContainer
var _order_cards: Array[Button] = []
var _stars: Label
var _star_box: Control
var _next: Label
var _ring: Control
var _window: Screen
var _word: Label
var _target: TextureButton
var _grow: TextureButton
var _grow_badge: TextureRect
var _target_badge: TextureRect
var _bulb: TextureButton
var _shelf: HBoxContainer
var _plan: PanelContainer
var _plan_rows: VBoxContainer
var _plan_now := ""
## The picture on the list that calls: the next step.
var _plan_next: Control
var _info: PanelContainer
var _pulse := ""
var _time := 0.0


func _ready() -> void:
	_root = _layer(self)
	marks = FactoryMarks.new()
	_root.add_child(marks)
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	_build = _layer(_area)
	_shooting = _layer(_area)
	_shooting.hide()
	_make_ring()
	_bar = CoinBar.new()
	_area.add_child(_bar)
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)
	_make_orders()
	_make_stars()
	_make_row()
	_make_plan()
	_target = _medal("factory_target", Vector2(0, -92), range_pressed)
	_target_badge = Ice.badge(_target)
	_grow = _medal("factory_hall", Vector2(0, 14), grow_pressed)
	_grow_badge = Ice.badge(_grow)
	_bulb = _medal("factory_bulb", Vector2(0, 120), help_pressed)
	wing = FactoryMarks.new()
	_root.add_child(wing)
	_shelf = HBoxContainer.new()
	_shelf.name = "Shelf"
	_shelf.add_theme_constant_override("separation", 8)
	_shooting.add_child(_shelf)
	_shelf.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_shelf.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_shelf.grow_vertical = Control.GROW_DIRECTION_BEGIN


func _layer(parent: Node) -> Control:
	var layer := Control.new()
	layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(layer)
	layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return layer


func _medal(art: String, at: Vector2, what: Signal) -> TextureButton:
	var button := Hud.button_of(art, 98)
	button.name = art.trim_prefix("factory_").capitalize()
	button.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	button.position = at + Vector2(0, -78)
	button.pressed.connect(what.emit)
	_build.add_child(button)
	return button


func _process(delta: float) -> void:
	_time += delta
	for kind in _cards:
		var card := _cards[kind]
		card.scale = Vector2.ONE * (1.0 + 0.07 * absf(sin(_time * 4.0))) if kind == _pulse else Vector2.ONE
	if is_instance_valid(_plan_next):
		_plan_next.pivot_offset = _plan_next.size / 2.0
		_plan_next.scale = Vector2.ONE * (1.0 + 0.10 * absf(sin(_time * 4.0)))


# --- pictures ---

## Of a thing that lies on belts.
static func picture(what: String) -> Texture2D:
	return _art("good_" + what)


## Of something that can be built.
static func machine(kind: String) -> Texture2D:
	return _art(kind)


static func _art(name_: String) -> Texture2D:
	var file := "res://assets/ui/factory_%s.png" % name_
	return load(file) if ResourceLoader.exists(file) else load("res://assets/ui/factory_gear.png")


## Pictures lie loose on a card and take no touches.
func _on_card(card: Control, art: Texture2D, side: float, at: Vector2) -> TextureRect:
	var node := Hud.picture_of(art, side)
	node.size = Vector2.ONE * side
	node.position = at
	card.add_child(node)
	return node


# --- stars ---

func _make_stars() -> void:
	_star_box = Control.new()
	_star_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_star_box.position = Vector2(300, 22)
	_star_box.pivot_offset = Vector2(34, 34)
	_build.add_child(_star_box)
	_on_card(_star_box, load("res://assets/icons/star.svg"), 68, Vector2.ZERO)
	_stars = Label.new()
	_stars.position = Vector2(72, -2)
	_stars.size = Vector2(150, 68)
	_stars.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(_stars, 46)
	_star_box.add_child(_stars)


func show_stars(stars: int) -> void:
	if _stars.text != str(stars) and _stars.text != "":
		_star_box.scale = Vector2.ONE * 1.35
		_star_box.create_tween().tween_property(_star_box, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_stars.text = str(stars)


# --- orders ---

func _make_orders() -> void:
	_orders = HBoxContainer.new()
	_orders.name = "Orders"
	_orders.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_orders.add_theme_constant_override("separation", 12)
	_build.add_child(_orders)
	_orders.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_orders.grow_horizontal = Control.GROW_DIRECTION_BOTH
	for i in FactoryBook.PLACES:
		var card := Button.new()
		card.name = "Order%d" % i
		card.focus_mode = Control.FOCUS_NONE
		card.custom_minimum_size = Vector2(196, 104)
		card.pressed.connect(order_pressed.emit.bind(i))
		card.hide()
		_orders.add_child(card)
		_order_cards.append(card)


## on = this is the one the list and the wing are about.
func show_order(i: int, order: Dictionary, on := false) -> void:
	var card := _order_cards[i]
	_clear(card)
	card.visible = not order.is_empty()
	if order.is_empty():
		return
	Ice.card(card, Color("#ffe48a") if on else Ice.PAPER, Ice.ORANGE if on else Color.TRANSPARENT)
	_on_card(card, picture(order.what), 84, Vector2(12, 8))
	var label := Ice.label("%d/%d" % [order.have, order.need], 38)
	label.add_theme_color_override("font_color", Ice.INK)
	label.position = Vector2(94, 4)
	label.size = Vector2(92, 58)
	card.add_child(label)
	var coins := Ice.sum(order.coins, 32, 26)
	coins.position = Vector2(94, 54)
	coins.size = Vector2(92, 40)
	(coins.get_child(1) as Label).add_theme_color_override("font_color", Ice.INK)
	card.add_child(coins)


func order_place(i: int) -> Vector2:
	return _order_cards[i].get_global_rect().get_center() if _order_cards[i].visible else _root.size * Vector2(0.5, 0.12)


func pop_order(i: int) -> void:
	var card := _order_cards[i]
	card.pivot_offset = card.size / 2.0
	card.scale = Vector2.ONE * 1.15
	card.create_tween().tween_property(card, "scale", Vector2.ONE, 0.25)


func _clear(what: Control) -> void:
	for child in what.get_children():
		what.remove_child(child)
		child.queue_free()


# --- what is needed ---

func _make_plan() -> void:
	_plan = PanelContainer.new()
	_plan.name = "Plan"
	var paper := StyleBoxFlat.new()
	paper.bg_color = Color(1.0, 0.98, 0.93, 0.94)
	paper.border_color = Color("#6fb7e0")
	paper.set_border_width_all(4)
	paper.set_corner_radius_all(26)
	paper.set_content_margin_all(12)
	_plan.add_theme_stylebox_override("panel", paper)
	_build.add_child(_plan)
	_plan.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_plan.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_plan.offset_top = 116
	_plan.offset_bottom = 116
	_plan_rows = VBoxContainer.new()
	_plan_rows.add_theme_constant_override("separation", 6)
	_plan.add_child(_plan_rows)


## All the machines for one order, with a tick on those that work already (FactoryWorks.plan). next = the kind that comes now, "" = none.
func show_plan(rows: Array[Dictionary], next: String) -> void:
	var now := str(rows) + next
	if now == _plan_now:
		return
	_plan_now = now
	_plan_next = null
	_clear(_plan_rows)
	_plan.visible = not rows.is_empty()
	for row in rows:
		var line := HBoxContainer.new()
		line.alignment = BoxContainer.ALIGNMENT_END
		line.add_theme_constant_override("separation", 4)
		_plan_rows.add_child(line)
		for step: Dictionary in row.steps:
			var button := Button.new()
			button.name = step.kind
			button.focus_mode = Control.FOCUS_NONE
			button.custom_minimum_size = Vector2(76, 76)
			var state: int = step.state
			var look := StyleBoxFlat.new()
			look.bg_color = [Color("#dfe6ec"), Color("#ffe9b0"), Color("#c9f2c4")][state]
			look.border_color = [Color("#9fb2c2"), Ice.ORANGE, Color("#4fb54a")][state]
			look.set_border_width_all(4)
			look.set_corner_radius_all(18)
			for style: String in ["normal", "hover", "pressed", "hover_pressed"]:
				button.add_theme_stylebox_override(style, look)
			_on_card(button, machine(step.kind), 62, Vector2(7, 7)).modulate = Color.WHITE if state > 0 else Color(0.75, 0.80, 0.88, 0.75)
			var sign_ := FactorySign.new()
			sign_.what = ["plus", "link", "tick"][state]
			sign_.position = Vector2(60, 14)
			button.add_child(sign_)
			button.pressed.connect(step_pressed.emit.bind(step))
			line.add_child(button)
			if _plan_next == null and state < 2 and step.kind == next:
				_plan_next = button
			line.add_child(_small_arrow())
		var last: Dictionary = (row.steps as Array)[-1]
		var good := Hud.picture_of(picture(last.what), 58)
		good.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		line.add_child(good)
		if int(row.count) > 1:
			var times := Ice.label("×%d" % row.count, 24)
			times.add_theme_color_override("font_color", Ice.INK)
			times.position = Vector2(26, 28)
			good.add_child(times)


func _small_arrow() -> Label:
	var arrow := _arrow()
	arrow.add_theme_font_size_override("font_size", 28)
	return arrow


# --- what can be built ---

func _make_row() -> void:
	var line := HBoxContainer.new()
	line.name = "Row"
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_theme_constant_override("separation", 10)
	_build.add_child(line)
	line.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	line.offset_top = -CARD.y - 6
	_scroll = ScrollContainer.new()
	_scroll.name = "Scroll"
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_scroll.scroll_deadzone = 16
	_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(_scroll)
	_list = HBoxContainer.new()
	_list.add_theme_constant_override("separation", 8)
	_scroll.add_child(_list)
	var bin := Hud.button_of("factory_trash", 112)
	bin.name = "Trash"
	bin.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bin.pressed.connect(func() -> void: choose_tool("" if tool == "trash" else "trash"))
	line.add_child(bin)


func fill_row(stars: int) -> void:
	_clear(_list)
	_cards.clear()
	var locked := false
	for kind in FactoryBook.KINDS:
		var need: int = FactoryBook.KINDS[kind].stars
		if need > 900 or locked:
			continue
		var card := Button.new()
		card.name = kind
		card.focus_mode = Control.FOCUS_NONE
		card.custom_minimum_size = CARD
		card.pivot_offset = CARD / 2.0
		card.mouse_filter = Control.MOUSE_FILTER_PASS
		_list.add_child(card)
		if stars < need:  # only the very next one shows, asleep
			locked = true
			Ice.card(card, Ice.ASLEEP, Color.TRANSPARENT, false, true)
			_on_card(card, machine(kind), 70, Vector2(18, 10)).modulate = Color(0.25, 0.35, 0.5, 0.55)
			_on_card(card, load("res://assets/icons/star.svg"), 38, Vector2(16, 74))
			var label := Ice.label(str(need), 28)
			label.position = Vector2(52, 72)
			label.size = Vector2(44, 40)
			label.add_theme_color_override("font_color", Ice.INK)
			card.add_child(label)
			card.pressed.connect(func() -> void: Ice.shake(card))
			continue
		_cards[kind] = card
		_on_card(card, machine(kind), 78, Vector2(6, 6))
		if FactoryBook.KINDS[kind].has("gives"):  # what comes out of it
			_on_card(card, picture(FactoryBook.KINDS[kind].gives), 40, Vector2(62, 4))
		if int(FactoryBook.KINDS[kind].price) > 0:
			var tag := Ice.price(FactoryBook.KINDS[kind].price, true, 22)
			tag.position = Vector2(20, 80)
			card.add_child(tag)
		card.pressed.connect(func() -> void: choose_tool("" if tool == kind else kind))
	_paint_row()


func _paint_row() -> void:
	for kind in _cards:
		Ice.card(_cards[kind], Color("#ffe48a") if kind == tool else Ice.PAPER, Ice.ORANGE if kind == tool else Color.TRANSPARENT)
	var bin := _build.get_node("Row/Trash") as TextureButton
	bin.modulate = Color.WHITE if tool == "trash" else Color(0.92, 0.95, 1.0)
	bin.scale = Vector2.ONE * (1.12 if tool == "trash" else 1.0)


func choose_tool(what: String) -> void:
	tool = what
	Sounds.play(self, "click", -10.0, 1.2)
	_paint_row()
	_show_info()
	tool_chosen.emit(tool)


## Over the cards: what goes into the chosen machine and what comes out.
func _show_info() -> void:
	if is_instance_valid(_info):
		_info.queue_free()
	_info = null
	if tool == "" or tool == "trash" or tool == "lab":
		return
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 8)
	if FactoryBook.KINDS[tool].has("gives"):
		var gives: String = FactoryBook.KINDS[tool].gives
		for part: String in FactoryBook.RECIPES[gives]:
			line.add_child(Hud.picture_of(picture(part), 64))
			line.add_child(_small_arrow())
		line.add_child(Hud.picture_of(machine(tool), 84))
		line.add_child(_small_arrow())
		line.add_child(Hud.picture_of(picture(gives), 64))
	elif tool in ["belt", "arm", "arm_long"]:
		line.add_child(Hud.picture_of(machine("ore" if tool == "belt" else "press"), 74))
		line.add_child(_small_arrow())
		line.add_child(Hud.picture_of(machine(tool), 74))
		line.add_child(_small_arrow())
		line.add_child(Hud.picture_of(machine("press" if tool == "belt" else "belt"), 74))
	elif tool == "fork":
		line.add_child(Hud.picture_of(machine("belt"), 64))
		line.add_child(_small_arrow())
		line.add_child(Hud.picture_of(machine("fork"), 84))
		var ways := VBoxContainer.new()
		ways.add_theme_constant_override("separation", -8)
		for text: String in ["↗", "→", "↘"]:
			var arrow := _small_arrow()
			arrow.text = text
			ways.add_child(arrow)
		line.add_child(ways)
	elif tool == "tunnel":
		line.add_child(Hud.picture_of(machine("tunnel"), 120))
	else:
		line.free()
		return
	_info = PanelContainer.new()
	_info.name = "Info"
	_info.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_info.add_theme_stylebox_override("panel", _plan.get_theme_stylebox("panel"))
	_info.add_child(line)
	for child in line.get_children():
		(child as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build.add_child(_info)
	_info.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_info.position.x = 116.0  # beside the bulb
	_info.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_info.offset_bottom = -CARD.y - 16
	_info.offset_top = _info.offset_bottom


## This card calls: build me! Returns its middle on the screen (INF = it is not there).
func pulse(kind: String) -> Vector2:
	if _pulse != kind and _cards.has(kind):
		_scroll.ensure_control_visible(_cards[kind])
	_pulse = kind
	return _cards[kind].get_global_rect().get_center() + Vector2(0, -10) if _cards.has(kind) else Vector2.INF


func too_poor() -> void:
	_bar.shake()
	Sounds.play(self, "quack_2", -8.0, 0.8)


# --- the ring round a thing ---

func _make_ring() -> void:
	_ring = Control.new()
	_ring.name = "Ring"
	_ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ring.hide()
	_build.add_child(_ring)
	for what: String in ["rotate", "gear", "trash"]:
		var button := Hud.button_of("factory_" + what, 92)
		button.name = what
		button.pressed.connect(ring_pressed.emit.bind(what))
		_ring.add_child(button)


## what = which buttons; at = the middle of the thing on the screen.
func show_ring(what: Array[String], at: Vector2) -> void:
	if not _ring.visible:
		_ring.scale = Vector2.ONE * 0.5
		_ring.create_tween().tween_property(_ring, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_ring.show()
	var i := 0
	for button: TextureButton in _ring.get_children():
		button.visible = str(button.name) in what
		if button.visible:
			button.position = Vector2((i - (what.size() - 1) / 2.0) * 104.0 - 46.0, -150.0)
			i += 1
	move_ring(at)


func move_ring(at: Vector2) -> void:
	_ring.position = (at - _area.global_position).clamp(Vector2(170, 260), Vector2(_area.size.x - 170, _area.size.y - 80))


func hide_ring() -> void:
	_ring.hide()


# --- which half of the game ---

func show_build(on: bool) -> void:
	_build.visible = on
	_shooting.visible = not on
	marks.visible = on
	wing.visible = on


func set_badges(grow: bool, target: bool, can_grow: bool, can_shoot: bool) -> void:
	_grow.visible = can_grow
	_target.visible = can_shoot
	Ice.show_badge(_grow_badge, grow, true)
	Ice.show_badge(_target_badge, target, true)


func fill_shelf(all: Array[String], now: String) -> void:
	_clear(_shelf)
	for what in all:
		var card := Button.new()
		card.name = what
		card.focus_mode = Control.FOCUS_NONE
		card.custom_minimum_size = Vector2(112, 112)
		Ice.card(card, Color("#ffe48a") if what == now else Ice.PAPER, Ice.ORANGE if what == now else Color.TRANSPARENT)
		_on_card(card, picture(what), 92, Vector2(10, 8))
		card.pressed.connect(invention_chosen.emit.bind(what))
		_shelf.add_child(card)


# --- windows ---

func window_open() -> bool:
	return is_instance_valid(_window) and not _window.is_queued_for_deletion()


func close_window() -> bool:
	if not window_open():
		return false
	_window.go_back()
	return true


func _open(title: String) -> VBoxContainer:
	if window_open():
		_window.queue_free()
	_window = FactoryWindow.new()
	_root.add_child(_window)
	return _window.make_window(title)


## How this thing is made: from the first machine to the ready thing, all in pictures.
func open_recipe(what: String) -> void:
	var box := _open("FACTORY_HOW")
	var parts: Dictionary = FactoryBook.RECIPES[what]
	if FactoryBook.INVENTIONS.has(what):
		for part: String in parts:
			box.add_child(_chain(part, parts[part]))
		box.add_child(_chain_end(what))
	else:
		box.add_child(_chain(what, 1))


## source machine > its good > machine > good
func _chain(what: String, count: int) -> HBoxContainer:
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 10)
	var steps: Array[String] = [what]
	while not (FactoryBook.RECIPES[steps[0]] as Dictionary).is_empty():
		steps.push_front((FactoryBook.RECIPES[steps[0]] as Dictionary).keys()[0])
	for step in steps:
		if step != steps[0]:
			line.add_child(_arrow())
		line.add_child(_plate(machine(FactoryBook.maker_of(step)), 104, Color("#d5ecfa")))
		line.add_child(_arrow())
		line.add_child(_plate(picture(step), 88, Ice.PAPER))
	if count > 1:
		var times := Ice.label("× %d" % count, 44)
		times.add_theme_color_override("font_color", Ice.INK)
		line.add_child(times)
	return line


func _chain_end(what: String) -> HBoxContainer:
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 10)
	var first := true
	for part: String in FactoryBook.RECIPES[what]:
		if not first:
			var plus := Ice.label("+", 44)
			plus.add_theme_color_override("font_color", Ice.INK)
			line.add_child(plus)
		first = false
		line.add_child(_plate(picture(part), 72, Ice.PAPER))
	line.add_child(_arrow())
	line.add_child(_plate(machine("lab"), 104, Color("#d5ecfa")))
	line.add_child(_arrow())
	line.add_child(_plate(picture(what), 128, Color("#ffe48a")))
	return line


func _arrow() -> Label:
	var arrow := Ice.label("→", 46)
	arrow.add_theme_color_override("font_color", Ice.ORANGE)
	return arrow


func _plate(art: Texture2D, side: float, color: Color) -> PanelContainer:
	var plate := PanelContainer.new()
	plate.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var paper := StyleBoxFlat.new()
	paper.bg_color = color
	paper.border_color = Color("#9cc3df")
	paper.set_border_width_all(3)
	paper.set_corner_radius_all(22)
	paper.set_content_margin_all(6)
	plate.add_theme_stylebox_override("panel", paper)
	plate.add_child(Hud.picture_of(art, side))
	return plate


## Which invention this machine makes.
## asked = what customers are waiting for.
func open_choice(all: Array[String], now: String, asked: Array[String] = []) -> void:
	var box := _open("FACTORY_WHAT")
	var grid := GridContainer.new()
	grid.name = "Choice"
	grid.columns = mini(4, maxi(all.size(), 1))
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	box.add_child(grid)
	for what in all:
		var card := Button.new()
		card.name = what
		card.focus_mode = Control.FOCUS_NONE
		card.custom_minimum_size = Vector2(210, 206)
		Ice.card(card, Color("#ffe48a") if what == now else Ice.PAPER, Ice.ORANGE if what == now else Color.TRANSPARENT)
		_on_card(card, picture(what), 132, Vector2(39, 8))
		var parts: Array[String] = []
		for part: String in FactoryBook.RECIPES[what]:
			for k: int in FactoryBook.RECIPES[what][part]:
				parts.append(part)
		for i in parts.size():
			_on_card(card, picture(parts[i]), 46, Vector2(105 + (i - parts.size() / 2.0) * 46, 146))
		if what in asked:
			var sign_ := FactorySign.new()
			sign_.what = "wanted"
			sign_.position = Vector2(182, 26)
			card.add_child(sign_)
		card.pressed.connect(func() -> void:
			recipe_chosen.emit(what)
			close_window())
		grid.add_child(card)


## A bigger hall: what it costs and how many stars it needs.
func open_grow(hall: int, stars: int, coins: int) -> void:
	var box := _open("FACTORY_GROW")
	var next: Dictionary = FactoryBook.HALLS[hall + 1]
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 26)
	box.add_child(line)
	for which: int in [hall, hall + 1]:
		var side := 11.0 if hall < 2 else 9.0
		var plan := Control.new()
		var tiles: Vector2i = FactoryBook.HALLS[which].size
		plan.custom_minimum_size = Vector2(tiles) * side
		plan.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		plan.draw.connect(func() -> void:
			plan.draw_rect(Rect2(Vector2(-8, -8), Vector2(tiles) * side + Vector2(16, 16)), Color("#a8642f"))
			for x in tiles.x:
				for y in tiles.y:
					plan.draw_rect(Rect2(Vector2(x, y) * side, Vector2.ONE * side), Color("#fdf3dc") if (x + y) % 2 else Color("#a9d3e6")))
		line.add_child(plan)
		if which == hall:
			line.add_child(_arrow())
	var go := Button.new()
	go.name = "Go"
	go.theme_type_variation = "BigButton"
	go.focus_mode = Control.FOCUS_NONE
	go.custom_minimum_size = Vector2(320, 104)
	go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	box.add_child(go)
	var tag: Control
	if stars < int(next.stars):
		tag = HBoxContainer.new()
		tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tag.add_child(Hud.picture_of(load("res://assets/icons/star.svg"), 60))
		tag.add_child(Ice.label("%d/%d" % [stars, next.stars], 42))
		go.disabled = true
	else:
		tag = Ice.price(next.price, coins >= int(next.price), 46)
	go.add_child(tag)
	tag.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	tag.grow_horizontal = Control.GROW_DIRECTION_BOTH
	tag.grow_vertical = Control.GROW_DIRECTION_BOTH
	go.pressed.connect(func() -> void:
		if Save.coins < int(next.price):
			Ice.shake(go)
			too_poor()
			return
		close_window()
		grow_agreed.emit())


## New things can be built: a window with their pictures.
func open_news(all: Array[String]) -> void:
	var box := _open("FACTORY_NEW")
	Sounds.play(self, "invented", -4.0)
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 20)
	box.add_child(line)
	for what in all:
		var plate := _plate(picture(what) if FactoryBook.INVENTIONS.has(what) else machine(what), 230, Color("#ffe48a") if FactoryBook.INVENTIONS.has(what) else Color("#d5ecfa"))
		line.add_child(plate)
		if not FactoryBook.INVENTIONS.has(what) and FactoryBook.KINDS[what].has("gives"):
			line.add_child(_arrow())
			line.add_child(_plate(picture(FactoryBook.KINDS[what].gives), 130, Ice.PAPER))
	var go := Button.new()
	go.name = "Go"
	go.text = "FACTORY_OK"
	go.theme_type_variation = "BigButton"
	go.focus_mode = Control.FOCUS_NONE
	go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	go.custom_minimum_size = Vector2(260, 100)
	go.pressed.connect(close_window)
	box.add_child(go)


func coins_from(at: Vector2, count: int) -> void:
	_bar.coins_from(_root, at, count)


## A star flies from a point of the screen to the others.
func star_from(at: Vector2) -> void:
	var star := Hud.picture_of(load("res://assets/icons/star.svg"), 110)
	star.size = Vector2(110, 110)
	star.pivot_offset = star.size / 2.0
	star.position = at - star.size / 2.0
	star.scale = Vector2.ZERO
	_root.add_child(star)
	var goal := _star_box.global_position + Vector2(34, 34) - star.size / 2.0
	var fly := star.create_tween()
	fly.tween_property(star, "scale", Vector2.ONE * 1.3, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	fly.tween_property(star, "position", goal, 0.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fly.parallel().tween_property(star, "scale", Vector2.ONE * 0.6, 0.6)
	fly.tween_callback(star.queue_free)


func shout(text: String, color: Color, stay := 0.7) -> void:
	if is_instance_valid(_word):
		_word.hide()
	var word := Label.new()
	_word = word
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(word, 84)
	word.add_theme_constant_override("outline_size", 24)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(1200, 180)
	word.pivot_offset = word.size / 2.0
	word.position = _root.size * Vector2(0.5, 0.34) - word.size / 2.0
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(stay)
	pop.tween_property(word, "modulate:a", 0.0, 0.25)
	pop.tween_callback(word.queue_free)
