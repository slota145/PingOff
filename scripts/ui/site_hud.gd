class_name SiteHud
extends CanvasLayer
## The screen of the building site: coins, the machine, four orders of the penguins (or how much of the town is flat), the thumbs, the plan for a new house, the card at the end.

signal back_pressed
signal machine_chosen(kind: String)
signal driver_chosen(species: String)
signal order_pressed(which: String)
signal next_pressed
signal drop_pressed
## A thing from the bag / everything away / back to the tool of the machine.
signal toy_chosen(kind: String)
signal tidy_pressed(decor: bool)
## A house from the bag. On the plan: a finger goes down (first) or moves; here it shall stand / rather not.
signal house_chosen(id: String)
signal plan_touched(at: Vector2, first: bool)
signal plan_yes
signal plan_no
signal stop_pressed
signal night_pressed

const ORDER_ART: Dictionary[String, String] = {"knock": "site_house", "build": "site_hook", "pool": "site_pool", "find": "site_find"}

var pad: SitePad
var aim: SiteAim
var bar: CoinBar
var _root: Control
var _area: Control
var _garage: Button
var _bag: TextureButton
var _stop: TextureButton
var _night: TextureButton
## Something to tidy up?
var has_toys := false
var has_decor := false
var _orders: Dictionary[String, Order] = {}
var _row: HBoxContainer
var _plan: Control
var _plan_yes: TextureButton
## Where the house of the plan is on the screen.
var plan_at := Vector2.ZERO
var _town: Flat
var _hand: Control
var _next: TextureButton
var _window: Screen
var _pointer: Control
var _way := Vector2.INF
var _time := 0.0
var _drop: Button
var _kind := ""
var _driver := ""
var _combo: Label
var _combo_pop: Tween


## A picture with a ring that fills.
class Order:
	extends Control
	signal pressed
	var art: Texture2D
	var part := 0.0
	var text := ""
	var done := false
	var tick: Texture2D = load("res://assets/ui/trail_done.png")
	var _shown := 0.0
	var _pop := 0.0

	func _init(art_: Texture2D) -> void:
		art = art_
		custom_minimum_size = Vector2(98, 104)
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _gui_input(event: InputEvent) -> void:
		var click := event as InputEventMouseButton
		if click and click.pressed:
			accept_event()
			pop()
			pressed.emit()

	func pop() -> void:
		_pop = 1.0

	func _process(delta: float) -> void:
		var before := _shown
		_shown = move_toward(_shown, part, delta * 0.8)
		if _pop > 0.0 or _shown != before:
			_pop = maxf(0.0, _pop - delta * 3.0)
			queue_redraw()

	func _draw() -> void:
		var at := Vector2(49, 49)
		var r := 46.0 * (1.0 + 0.2 * sin(_pop * PI))
		draw_texture_rect(art, Rect2(at - Vector2.ONE * r, Vector2.ONE * r * 2.0), false, Color(1, 1, 1) if not done else Color(0.85, 1.0, 0.88))
		draw_arc(at, r * 0.93, 0, TAU, 40, Color(0.1, 0.3, 0.5, 0.35), 8.0, true)
		if _shown > 0.01:
			draw_arc(at, r * 0.93, -PI / 2.0, -PI / 2.0 + TAU * _shown, 40, Color("#4fd35c"), 8.0, true)
		if done:
			draw_texture_rect(tick, Rect2(Vector2(50, 50), Vector2(52, 52)), false)
		elif text != "":
			var font: Font = load("res://ui/fonts/baloo2_800.ttf")
			draw_string_outline(font, Vector2(38, 98), text, HORIZONTAL_ALIGNMENT_CENTER, 64, 32, 12, Color("#1b4470"))
			draw_string(font, Vector2(38, 98), text, HORIZONTAL_ALIGNMENT_CENTER, 64, 32, Color.WHITE)


## How much of the town is flat: a house, a long bar and so many percent.
class Flat:
	extends Control
	signal pressed
	var part := 0.0
	var _shown := 0.0
	var _pop := 0.0
	var _said := 0
	var _house: Texture2D = load("res://assets/ui/site_house.png")

	func _init() -> void:
		custom_minimum_size = Vector2(470, 104)
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _gui_input(event: InputEvent) -> void:
		var click := event as InputEventMouseButton
		if click and click.pressed:
			accept_event()
			_pop = 1.0
			pressed.emit()

	func percent() -> int:
		return floori(_shown * 100.0 + 0.001)

	func _process(delta: float) -> void:
		var before := _shown
		_shown = move_toward(_shown, part, delta * maxf(0.05, absf(part - _shown) * 5.0))
		if percent() / 10 > _said:  # every ten
			_said = percent() / 10
			_pop = 1.0
		if _pop > 0.0 or _shown != before:
			_pop = maxf(0.0, _pop - delta * 3.0)
			queue_redraw()

	func _draw() -> void:
		var big := 1.0 + 0.16 * sin(_pop * PI)
		var bar := Rect2(70, 26, 394, 48)
		var back := StyleBoxFlat.new()
		back.bg_color = Color("#17406d")
		back.set_corner_radius_all(24)
		back.set_border_width_all(5)
		back.border_color = Color.WHITE
		draw_style_box(back, bar)
		if _shown > 0.005:
			var fill := StyleBoxFlat.new()
			fill.bg_color = Color("#ffb02e").lerp(Color("#4fd35c"), _shown)
			fill.set_corner_radius_all(18)
			var inner := bar.grow(-7)
			inner.size.x = maxf(34.0, inner.size.x * _shown)
			draw_style_box(fill, inner)
		draw_texture_rect(_house, Rect2(Vector2(49, 49) - Vector2.ONE * 49 * big, Vector2.ONE * 98 * big), false)
		var font: Font = load("res://ui/fonts/baloo2_800.ttf")
		var tall := int(40 * big)
		draw_string_outline(font, Vector2(98, 65), "%d%%" % percent(), HORIZONTAL_ALIGNMENT_CENTER, 340, tall, 12, Color("#1b4470"))
		draw_string(font, Vector2(98, 65), "%d%%" % percent(), HORIZONTAL_ALIGNMENT_CENTER, 340, tall, Color.WHITE)


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	aim = SiteAim.new()
	_root.add_child(aim)
	_pointer = Control.new()
	_pointer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pointer.draw.connect(func() -> void:
		_pointer.draw_colored_polygon(PackedVector2Array([Vector2(46, 0), Vector2(-26, -36), Vector2(-10, 0), Vector2(-26, 36)]), Color("#b86a00"))
		_pointer.draw_colored_polygon(PackedVector2Array([Vector2(38, 0), Vector2(-18, -28), Vector2(-4, 0), Vector2(-18, 28)]), Color("#ffc21f")))
	_pointer.hide()
	_root.add_child(_pointer)
	_combo = Label.new()
	Hud.outlined(_combo, 92)
	_combo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_combo.hide()
	_root.add_child(_combo)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	pad = SitePad.new()
	_area.add_child(pad)
	bar = CoinBar.new()
	_area.add_child(bar)
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)
	_night = Hud.button_of("site_night", 92)
	_night.name = "Night"
	_night.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_night.position = Vector2(-98, 122)
	_night.pressed.connect(night_pressed.emit)
	_area.add_child(_night)
	_garage = Button.new()
	_garage.name = "Garage"
	_garage.position = Vector2(0, 124)
	_garage.size = Vector2(148, 132)
	_garage.focus_mode = Control.FOCUS_NONE
	Ice.card(_garage, Color("#ffe48a"), Color("#ffb03a"))
	_garage.pressed.connect(open_garage)
	_area.add_child(_garage)
	_bag = Hud.button_of("site_barrel", 124)
	_bag.name = "Bag"
	_bag.position = Vector2(12, 268)
	_bag.pressed.connect(open_bag.bind(""))
	_area.add_child(_bag)
	_stop = Hud.button_of("button_no", 92)
	_stop.name = "Stop"
	_stop.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_stop.position = Vector2(-92, -392)
	_stop.hide()
	_stop.pressed.connect(stop_pressed.emit)
	_area.add_child(_stop)
	_row = HBoxContainer.new()
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_row.add_theme_constant_override("separation", 14)
	_area.add_child(_row)
	for which in SiteGame.ORDERS:
		var one := Order.new(load(Hud.ART % ORDER_ART[which]))
		one.name = which
		one.pressed.connect(order_pressed.emit.bind(which))
		_row.add_child(one)
		_orders[which] = one
	_town = Flat.new()
	_town.name = "Town"
	_town.hide()
	_town.pressed.connect(order_pressed.emit.bind("knock"))
	_row.add_child(_town)
	_next = Hud.button_of("site_next", 150)
	_next.name = "Next"
	_next.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_next.position += Vector2(-150, -110)
	_next.hide()
	_next.pressed.connect(next_pressed.emit)
	_area.add_child(_next)
	_drop = Button.new()  # while the crane works the whole screen lets go
	_drop.name = "Drop"
	_drop.flat = true
	_drop.focus_mode = Control.FOCUS_NONE
	for state: String in ["normal", "hover", "pressed", "focus"]:
		_drop.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	_drop.set_anchors_preset(Control.PRESET_FULL_RECT)
	_drop.hide()
	_drop.button_down.connect(drop_pressed.emit)
	_root.add_child(_drop)
	var hand := Hud.picture_of(load(Hud.ART % "tool_hand"), 150)
	hand.name = "Hand"
	hand.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	hand.position += Vector2(-75, -190)
	hand.pivot_offset = Vector2(60, 30)
	_drop.add_child(hand)
	_hand = hand
	_make_plan()


func show_machine(kind: String, driver: String) -> void:
	_kind = kind
	_driver = driver
	for old in _garage.get_children():
		old.queue_free()
	var picture := Hud.picture_of(load(Hud.ART % ("site_car_" + kind)), 110)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 8
	picture.offset_right = -8
	picture.offset_top = 6
	picture.offset_bottom = -12
	_garage.add_child(picture)
	putting("")


## The button puts things from the bag now ("" = it works as the machine again).
func putting(kind: String) -> void:
	_stop.visible = kind != ""
	button("site_" + str({"firetruck": "drop"}.get(_kind, _kind)) if kind == "" else "site_place" if kind.begins_with("t_") else "site_put_" + kind)


func button(art: String) -> void:
	pad.picture = load(Hud.ART % art)


func set_order(which: String, have: float, need: float) -> void:
	var one := _orders[which]
	one.part = have / need
	var done := have >= need
	if done and not one.done:
		one.pop()
	one.done = done
	one.text = "" if need == 1.0 else "%d/%d" % [int(have), int(need)]
	one.queue_redraw()


## The town mode has one goal instead of four orders.
func set_town() -> void:
	for one: Order in _orders.values():
		one.hide()
	_town.show()


func show_flat(part: float) -> void:
	_town.part = part


func _make_plan() -> void:
	_plan = Control.new()
	_plan.name = "Plan"
	_plan.set_anchors_preset(Control.PRESET_FULL_RECT)
	_plan.hide()
	_plan.gui_input.connect(func(event: InputEvent) -> void:
		var click := event as InputEventMouseButton
		if click and click.pressed and click.button_index == MOUSE_BUTTON_LEFT:
			plan_touched.emit(click.position, true)
		var move := event as InputEventMouseMotion
		if move and move.button_mask & MOUSE_BUTTON_MASK_LEFT:
			plan_touched.emit(move.position, false))
	_plan.draw.connect(_draw_plan)
	_root.add_child(_plan)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_plan.add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)
	_plan_yes = Hud.button_of("button_yes", 190)
	_plan_yes.name = "Yes"
	_plan_yes.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_plan_yes.position = Vector2(-200, -200)
	_plan_yes.pressed.connect(plan_yes.emit)
	area.add_child(_plan_yes)
	var no := Hud.button_of("button_no", 130)
	no.name = "No"
	no.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	no.position = Vector2(10, -140)
	no.pressed.connect(plan_no.emit)
	area.add_child(no)


## Four arrows round the house: it can be pulled.
func _draw_plan() -> void:
	for i in 4:
		var way := Vector2.UP.rotated(i * PI / 2.0)
		var tip := plan_at + way * (Vector2(118, 96)[i % 2 ^ 1] + 7.0 * sin(_time * 5.0))
		for grow: float in [6.0, 0.0]:
			_plan.draw_colored_polygon(PackedVector2Array([tip + way * grow * 1.6, tip - way * (26 + grow) + way.orthogonal() * (24 + grow * 1.5), tip - way * (26 + grow) - way.orthogonal() * (24 + grow * 1.5)]), Color("#1b4470") if grow > 0.0 else Color.WHITE)


## The plan: nothing but the house, yes and no.
func set_planning(on: bool) -> void:
	_plan.visible = on
	_area.visible = not on
	_pointer.hide()
	aim.what = SiteAim.NONE
	aim.queue_redraw()


func show_plan(at: Vector2, good: bool) -> void:
	plan_at = at
	_plan_yes.modulate = Color.WHITE if good else Color(0.6, 0.66, 0.74, 0.6)
	_plan.queue_redraw()


func show_next(on: bool) -> void:
	if on != _next.visible:
		_next.visible = on
		if on:
			var breath := _next.create_tween().set_loops()
			breath.tween_property(_next, "scale", Vector2.ONE * 1.1, 0.6).set_trans(Tween.TRANS_SINE)
			breath.tween_property(_next, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_SINE)


## An arrow at the edge of the screen towards something out of sight.
func point(from: Vector2, to: Vector2) -> void:
	_pointer.visible = to != Vector2.INF
	if _pointer.visible:
		var way := (to - from).normalized()
		_pointer.position = from + way * (130.0 + 10.0 * sin(_time * 8.0))
		_pointer.rotation = way.angle()


## Only the crane with its part, nothing else.
func set_building(on: bool) -> void:
	_area.visible = not on
	_drop.visible = on
	_hand.visible = on
	_pointer.hide()


func _process(delta: float) -> void:
	_time += delta
	if _drop.visible:
		_hand.scale = Vector2.ONE * (1.0 + 0.10 * sin(_time * 6.0))


func fly(at: Vector2, count: int) -> void:
	bar.coins_from(_root, at.clamp(Vector2(60, 60), _root.size - Vector2(60, 60)), count)


func text(what: String, at: Vector2, color := Color("#ffe066"), size := 64) -> void:
	var label := Label.new()
	Hud.outlined(label, size)
	label.text = what
	label.add_theme_color_override("font_color", color)
	_root.add_child(label)
	label.reset_size()
	label.position = at - label.size / 2.0
	label.pivot_offset = label.size / 2.0
	label.scale = Vector2.ZERO
	var tween := label.create_tween()
	tween.tween_property(label, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_property(label, "position:y", label.position.y - 80.0, 0.8)
	tween.parallel().tween_property(label, "modulate:a", 0.0, 0.8).set_ease(Tween.EASE_IN)
	tween.tween_callback(label.queue_free)


## So many blocks in one go, bigger and redder all the time; 0 = over.
func show_combo(count: int) -> void:
	if count < 5:
		if count == 0 and _combo.visible:
			_stop_pop()
			_combo_pop = _combo.create_tween()
			_combo_pop.tween_property(_combo, "modulate:a", 0.0, 0.35)
			_combo_pop.tween_callback(_combo.hide)
		return
	_stop_pop()
	_combo.text = "x%d" % count
	_combo.modulate = Color.WHITE
	_combo.show()
	_combo.add_theme_color_override("font_color", Color("#ffe066").lerp(Color("#ff5a3c"), clampf(count / 60.0, 0.0, 1.0)))
	_combo.reset_size()
	_combo.pivot_offset = _combo.size / 2.0
	_combo.position = Vector2(_root.size.x * 0.5, _root.size.y * 0.27) - _combo.size / 2.0
	var big := 1.0 + minf(count / 60.0, 0.6)
	_combo.scale = Vector2.ONE * big * 1.3
	_combo_pop = _combo.create_tween()
	_combo_pop.tween_property(_combo, "scale", Vector2.ONE * big, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _stop_pop() -> void:
	if _combo_pop and _combo_pop.is_valid():
		_combo_pop.kill()


func _open(window: Screen) -> void:
	close_window()
	pad.let_go()
	pad.hide()
	_window = window
	window.tree_exited.connect(func() -> void:
		if is_instance_valid(pad) and (not is_instance_valid(_window) or _window == window or _window.is_queued_for_deletion()):
			pad.show())
	_root.add_child(window)


func is_open() -> bool:
	return is_instance_valid(_window) and not _window.is_queued_for_deletion()


func open_garage() -> void:
	Sounds.play(self, "click", -8.0)
	var garage := SiteGarage.new()
	garage.now = _kind
	garage.driver = _driver
	garage.chosen.connect(machine_chosen.emit)
	garage.driver_wanted.connect(open_list)
	_open(garage)


func open_bag(page := "") -> void:
	Sounds.play(self, "click", -8.0)
	var bag := SiteBag.new()
	if page != "":
		bag.page = page
	bag.only_toys = _town.visible
	bag.full = {"toy": has_toys, "decor": has_decor}
	bag.chosen.connect(func(what: String) -> void:
		if what.begins_with("t_") or SitePlans.HOUSES.has(what):
			house_chosen.emit(what)
		else:
			toy_chosen.emit(what))
	bag.tidied.connect(func(what: String) -> void: tidy_pressed.emit(what == "decor"))
	_open(bag)


func open_list() -> void:
	Sounds.play(self, "click", -8.0)
	var list := PenguinPicker.new()
	list.now = _driver
	list.chosen.connect(driver_chosen.emit)
	_open(list)


## The site is done: what has been earned, the bones so far, and on to the next one.
func show_card(coins: int, bones: int, houses: Array[String] = [], again := false) -> void:
	var card := SiteCard.new()
	card.again = again
	card.houses = houses
	card.coins = coins
	card.bones = bones
	card.next.connect(next_pressed.emit)
	_open(card)


func close_window() -> bool:
	if not is_open():
		return false
	_window.go_back()
	return true


## The button shows what comes when it is pressed.
func show_night(night: bool) -> void:
	_night.texture_normal = load(Hud.ART % ("site_day" if night else "site_night"))
