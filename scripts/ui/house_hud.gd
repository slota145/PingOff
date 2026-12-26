class_name HouseHud
extends CanvasLayer
## The screen inside the igloo: coins, the way back to the bay, arrows to the other rooms, the shop, and everything for furnishing. Pictures instead of words.

signal back_pressed
## -1 left, 1 right.
signal room_pressed(side: int)

const ART := "res://assets/ui/%s.png"
const STRIP := 138.0

var house: House
var _root: Control
var _area: Control
var _coin_bar: CoinBar
var _back: TextureButton
var _arrows: Array[TextureButton] = []
var _shop: TextureButton
var _furnish: TextureButton
## Furnishing: ready, the box with pieces, and the buttons at the chosen piece.
var _done: TextureButton
var _strip: PanelContainer
var _row: HBoxContainer
var _box: TextureRect
var _turn: TextureButton
var _away: TextureButton
## Trying: yes with the price, or no.
var _offer: HBoxContainer
var _price: Label
## A room not bought yet.
var _lock: Button
var _lock_price: Label
var _name: Label
var _flash: ColorRect
var _window: Screen
var _pull := ""
var _pull_from := Vector2.ZERO
var _pulled := false


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_flash = ColorRect.new()
	_flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_flash.color = Color(1, 1, 1, 0)
	_root.add_child(_flash)
	_make_strip()
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	_coin_bar = CoinBar.new()
	_area.add_child(_coin_bar)
	_back = _button("button_bay", 138, Control.PRESET_TOP_LEFT, Vector2(0, 128), back_pressed.emit)
	for side: int in [-1, 1]:
		var arrow := _button("button_back", 112, Control.PRESET_CENTER_LEFT if side < 0 else Control.PRESET_CENTER_RIGHT,
			Vector2(36 if side < 0 else -148, 40), func() -> void: room_pressed.emit(side))
		arrow.flip_h = side > 0
		_arrows.append(arrow)
	_shop = _button("button_shop", 138, Control.PRESET_TOP_RIGHT, Vector2(-138, 0), _open_shop)
	_furnish = _button("button_furnish", 138, Control.PRESET_TOP_RIGHT, Vector2(-138, 156), func() -> void: house.furnish.start())
	_done = _button("button_yes", 138, Control.PRESET_TOP_RIGHT, Vector2(-138, 156), func() -> void:
		Sounds.play(self, "success", -8.0)
		house.furnish.stop())
	_turn = _button("button_turn", 96, Control.PRESET_TOP_LEFT, Vector2.ZERO, func() -> void: house.furnish.turn(), _root)
	_away = _button("button_box", 96, Control.PRESET_TOP_LEFT, Vector2.ZERO, func() -> void: house.furnish.put_away(), _root)
	_make_offer()
	_make_lock()
	_name = Label.new()
	Hud.outlined(_name, 76)
	_name.add_theme_constant_override("outline_size", 24)
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_name.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_name.modulate.a = 0.0
	_area.add_child(_name)


func setup(home: House) -> void:
	house = home
	refresh()


func _button(art: String, width: float, corner: Control.LayoutPreset, at: Vector2, pressed: Callable, to: Control = null) -> TextureButton:
	var button := Hud.button_of(art, width)
	button.set_anchors_and_offsets_preset(corner)
	button.position = at
	button.pressed.connect(func() -> void:
		if not house.changing:
			pressed.call())
	(to if to else _area).add_child(button)
	return button


func _make_strip() -> void:
	_strip = PanelContainer.new()
	var look := StyleBoxFlat.new()
	look.bg_color = Color(0.92, 0.97, 1.0, 0.92)
	look.border_color = Color("#8fc4e6")
	look.border_width_top = 7
	look.corner_radius_top_left = 34
	look.corner_radius_top_right = 34
	look.content_margin_left = 24.0
	look.content_margin_right = 24.0
	look.content_margin_top = 14.0
	look.content_margin_bottom = 8.0
	_strip.add_theme_stylebox_override("panel", look)
	_strip.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_strip.offset_top = -STRIP
	_root.add_child(_strip)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 18)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_strip.add_child(line)
	_box = Hud.picture_of(load(ART % "house_box"), 112)
	_box.pivot_offset = Vector2(56, 100)
	line.add_child(_box)
	var scroll := ScrollContainer.new()
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	scroll.scroll_deadzone = 16
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(scroll)
	_row = HBoxContainer.new()
	_row.mouse_filter = Control.MOUSE_FILTER_PASS
	_row.add_theme_constant_override("separation", 14)
	scroll.add_child(_row)


func _make_offer() -> void:
	_offer = HBoxContainer.new()
	_offer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_offer.add_theme_constant_override("separation", 40)
	_offer.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_offer.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_offer.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_area.add_child(_offer)
	var no := Hud.button_of("button_no", 128)
	no.pressed.connect(func() -> void: house.furnish.refuse())
	_offer.add_child(no)
	var tag := PanelContainer.new()
	tag.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sum := Shop._sum(0, 60, 54)
	_price = sum.get_child(1)
	tag.add_child(sum)
	_offer.add_child(tag)
	var yes := Hud.button_of("button_yes", 148)
	yes.pressed.connect(func() -> void: house.furnish.buy())
	_offer.add_child(yes)


func _make_lock() -> void:
	_lock = Button.new()
	_lock.theme_type_variation = "BigButton"
	_lock.custom_minimum_size = Vector2(330, 126)
	_lock.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_lock.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_lock.grow_vertical = Control.GROW_DIRECTION_BOTH
	_lock.position += Vector2(0, 130)
	_lock.pressed.connect(func() -> void:
		if not house.changing:
			house.buy_room())
	_area.add_child(_lock)
	var line := Shop._sum(0, 72, 60)
	line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_lock_price = line.get_child(1)
	_lock_price.add_theme_color_override("font_color", Color.WHITE)
	_lock.add_child(line)
	var sign_ := Hud.picture_of(load("res://assets/icons/lock.svg"), 170)
	sign_.size = Vector2(170, 170)
	sign_.position = Vector2(80, -200)
	_lock.add_child(sign_)


## Shows what belongs to this moment: living, furnishing, trying something or a locked room.
func refresh() -> void:
	var open := house.is_open()
	var busy := house.furnish.active
	var trying := house.furnish.trying != ""
	_back.visible = not busy
	for arrow in _arrows:
		arrow.visible = not busy
	_shop.visible = open and not trying
	_furnish.visible = open and not busy
	_done.visible = busy and not trying
	_strip.visible = busy and not trying
	_offer.visible = trying
	_lock.visible = not open
	_lock_price.text = str(Catalog.ROOMS[house.room].price)
	show_piece(house.furnish.chosen)
	if busy:
		fill_strip()


# --- furnishing ---

## Pieces in the box: a tap puts one in the room, a finger pulls it out to where it goes.
func fill_strip() -> void:
	for old in _row.get_children():
		_row.remove_child(old)
		old.queue_free()
	for id in Save.pieces_in(""):
		if not ResourceLoader.exists("res://assets/models/house/%s.glb" % id):
			continue
		var card := Button.new()
		card.name = id
		card.custom_minimum_size = Vector2(124, 108)
		card.mouse_filter = Control.MOUSE_FILTER_PASS
		HouseShop.dress(card, Color("#ffffff"), Color("#ffb52e"))
		var art := Hud.picture_of(HouseShop.picture(id), 90)
		art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
		card.add_child(art)
		card.pressed.connect(func() -> void:
			if not _pulled and not house.furnish.take_out(id):
				no_room(id))
		card.button_down.connect(func() -> void:
			_pull = id
			_pull_from = _root.get_global_mouse_position()
			_pulled = false)
		_row.add_child(card)


## A finger that began on a card of the box and goes up takes the piece along.
func _input(event: InputEvent) -> void:
	if _pull == "" or house == null:
		return
	var click := event as InputEventMouseButton
	var move := event as InputEventMouseMotion
	if click and click.button_index == MOUSE_BUTTON_LEFT and not click.pressed:
		_pull = ""
		if _pulled:
			house.furnish.drop(click.position)
	elif move and _pulled:
		house.furnish.drag(move.position)
	elif move and _pull_from.y - move.position.y > 34.0 and _pull_from.y - move.position.y > absf(move.position.x - _pull_from.x) * 0.7:
		_pulled = true
		house.furnish.pull_out(_pull, move.position)


func no_room(id: String) -> void:
	var card := _row.get_node_or_null(NodePath(id)) as Control
	shake(card if card else _box)


func over_box(at: Vector2) -> bool:
	return _strip.visible and at.y > _strip.get_global_rect().position.y + 12.0


func show_box_open(open: bool) -> void:
	_box.scale = Vector2.ONE * (1.22 if open else 1.0)


## The buttons at the chosen piece.
func show_piece(id: String) -> void:
	var on := id != "" and house.furnish.active
	_turn.visible = on and HousePlan.layer(id) != "wall"
	_away.visible = on and house.furnish.trying == ""


## The two buttons stand on both sides above the piece, always on the screen.
func follow_piece(at: Vector2) -> void:
	var size := _root.size
	var low := size.y - STRIP - 118.0
	var y := clampf(at.y - 96.0, 12.0, low)
	var x := clampf(at.x, 130.0, size.x - 290.0)
	_away.position = Vector2(x - 112.0, y)
	_turn.position = Vector2(x + 16.0, y)


## yes / no with the price; "" = nothing is being tried.
func show_offer(what: String) -> void:
	if what != "":
		_price.text = str(Catalog.FURNITURE[what].price if Catalog.FURNITURE.has(what) else Catalog.PATTERN_PRICE)
		_offer.reset_size()
	refresh()


# --- the rest ---

func too_poor() -> void:
	Sounds.play(self, "quack_2", -8.0, 0.8)
	_coin_bar.shake()


func shake(what: Control) -> void:
	Sounds.play(self, "quack_2", -10.0, 0.8)
	what.pivot_offset = what.size / 2.0
	var tween := what.create_tween()
	for angle: float in [0.08, -0.08, 0.05, -0.05, 0.0]:
		tween.tween_property(what, "rotation", angle, 0.07)


## The name of the room for a moment.
func show_name() -> void:
	_name.text = "ROOM_" + house.room.to_upper()
	_name.modulate.a = 0.0
	var show_ := _name.create_tween()
	show_.tween_property(_name, "modulate:a", 1.0, 0.2)
	show_.tween_interval(1.3)
	show_.tween_property(_name, "modulate:a", 0.0, 0.5)


func flash_in(time: float) -> void:
	_flash.color = Color(1, 1, 1, 0)
	_flash.create_tween().tween_property(_flash, "color:a", 1.0, time)


func flash(color: Color, time := 0.5) -> void:
	_flash.color = color
	_flash.create_tween().tween_property(_flash, "color:a", 0.0, time)


func _open_shop() -> void:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		return
	var shop := HouseShop.new()
	shop.house = house
	shop.picked.connect(_on_picked)
	_window = shop
	_root.add_child(_window)


## A card of the shop: something new is tried, something owned is shown where it is.
func _on_picked(what: String) -> void:
	if not Catalog.FURNITURE.has(what):
		if what in Save.patterns:
			house.furnish.wear_pattern(what)
		else:
			house.furnish.attempt(what)
		return
	if not Save.furniture.has(what):
		house.furnish.attempt(what)
	elif Save.furniture[what].room == "":
		house.furnish.start()
		if not house.furnish.take_out(what):
			no_room(what)
	elif Save.furniture[what].room != house.room:
		house.go_to(Save.furniture[what].room)
	elif house.pieces.has(what):
		if house.furnish.active:
			house.furnish.choose(what)
		else:
			house.pieces[what].press()
			house.pieces[what].play()


## Closes the shop if it is open.
func close_window() -> bool:
	if not is_instance_valid(_window) or _window.is_queued_for_deletion():
		return false
	_window.go_back()
	return true
