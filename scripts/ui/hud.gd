class_name Hud
extends CanvasLayer
## The game screen from docs/references/ui_game.jpg: coins, settings, four tools. Pictures instead of words.

signal tool_chosen(tool: String)
## The finger has pulled a fish out of its button; held = false: let go.
signal fish_dragged(at: Vector2, held: bool)
signal back_pressed
signal egg_pressed
signal wear_chosen(id: String)
signal number_pressed
signal herd_changed
signal house_pressed
## In the settings.
signal menu_pressed
## A mini game from the list.
signal game_chosen(id: String)
signal bay_bought
signal toy_bought(toy: String)
signal toy_chosen(toy: String)
## The arrows at the edges: -1 left, 1 right.
signal look_pressed(side: int)
signal treasure_pressed
## From the map: a place of the big island, or "bay".
signal place_chosen(id: String)

const TOOLS: Array[String] = ["hand", "sponge", "brush", "fish"]
const ART := "res://assets/ui/%s.png"

## A snow star not earned yet.
const SNOW_OFF := Color(0.45, 0.58, 0.72, 0.45)

var _root: Control
## Clothes of the player, shown instead of the tools in the close-up.
var _wardrobe: ScrollContainer
var _wear: TextureButton
var _dressing := ""
## The special trick of the penguin in the close-up.
var _number: TextureButton
var _coin_bar: CoinBar
var _back: TextureButton
var _tools: Dictionary[String, TextureButton] = {}
var _name_box: PanelContainer
var _name: Label
var _love: Label
var _progress: ProgressBar
var _cursor: TextureRect
var _window: Screen
var _row: HBoxContainer
var _gear: TextureButton
var _egg: TextureButton
var _price: PanelContainer
var _album: TextureButton
var _games: TextureButton
var _shop: TextureButton
var _daily: TextureButton
## The red dots: something new.
var _badge: TextureRect
var _album_badge: TextureRect
var _house_badge: TextureRect
var _games_badge: TextureRect
var _next_look := 0.0
var _map: TextureButton
var _arrows: Array[TextureButton] = []
var _calm := true
var _fish_from := Vector2.INF
var _fish_out := false
var _card: Control
var _flash: ColorRect
var _time := 0.0


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)

	_coin_bar = CoinBar.new()
	area.add_child(_coin_bar)

	var gear := button_of("button_gear", 104)
	gear.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	gear.position = Vector2(-104, 0)
	gear.pressed.connect(_open_options)
	area.add_child(gear)
	_gear = gear
	_album = button_of("button_album", 110)
	_album.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_album.position = Vector2(0, -92)
	_album.pressed.connect(_open_album)
	area.add_child(_album)
	_egg = button_of("button_egg", 216)
	_egg.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_egg.position = Vector2(-216, -250)
	_egg.pressed.connect(egg_pressed.emit)
	area.add_child(_egg)
	_games = button_of("button_games", 172)
	_games.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_games.position = Vector2(0, -182)
	_games.pressed.connect(_open_games)
	area.add_child(_games)
	_shop = button_of("button_shop", 130)
	_shop.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_shop.position = Vector2(-130, 124)
	_shop.pressed.connect(_open_shop)
	area.add_child(_shop)
	_daily = button_of("button_daily", 110)
	_daily.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_daily.position = Vector2(0, 28)
	_daily.pressed.connect(_open_daily)
	area.add_child(_daily)
	_map = button_of("button_map", 110)
	_map.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_map.position = Vector2(-110, 276)
	_map.pressed.connect(_open_map)
	area.add_child(_map)
	Save.task_done.connect(_on_task_done)
	for side: int in [-1, 1]:
		var arrow := button_of("button_back", 92)
		arrow.flip_h = side > 0
		arrow.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT if side < 0 else Control.PRESET_CENTER_RIGHT)
		arrow.position = Vector2(126 if side < 0 else -236, -28)
		arrow.pressed.connect(look_pressed.emit.bind(side))
		arrow.hide()
		area.add_child(arrow)
		_arrows.append(arrow)
	_back = button_of("button_igloo", 110)
	_back.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_back.position = Vector2(0, -212)
	_back.pressed.connect(func() -> void:
		if _calm:
			house_pressed.emit()
		else:
			back_pressed.emit())
	area.add_child(_back)
	_badge = Ice.badge(_daily)
	_album_badge = Ice.badge(_album)
	_house_badge = Ice.badge(_back)
	_games_badge = Ice.badge(_games)

	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 24)
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	area.add_child(row)
	_row = row
	for tool in TOOLS:
		var button := button_of("button_" + tool, 128)
		button.pressed.connect(tool_chosen.emit.bind(tool))
		row.add_child(button)
		_tools[tool] = button
	_tools["fish"].gui_input.connect(_on_fish_input)

	_wear = button_of("button_wear", 138)
	_wear.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_wear.position = Vector2(-138, -60)
	_wear.pressed.connect(func() -> void: open_wardrobe(not _wardrobe.visible))
	_wear.hide()
	area.add_child(_wear)
	_wardrobe = ScrollContainer.new()
	_wardrobe.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_wardrobe.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_wardrobe.scroll_deadzone = 16
	_wardrobe.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_wardrobe.offset_top = -150
	_wardrobe.hide()
	area.add_child(_wardrobe)
	_number = button_of("button_star", 138)
	_number.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_number.position = Vector2(0, -60)
	_number.pressed.connect(number_pressed.emit)
	area.add_child(_number)

	_name_box = PanelContainer.new()
	_name_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_name_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_name_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_name_box.custom_minimum_size.x = 380
	var tight := (_name_box.get_theme_stylebox("panel") as StyleBoxFlat).duplicate() as StyleBoxFlat
	tight.content_margin_top = 4.0
	tight.content_margin_bottom = 14.0
	_name_box.add_theme_stylebox_override("panel", tight)
	area.add_child(_name_box)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 0)
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_name_box.add_child(column)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 14)
	column.add_child(line)
	_name = Label.new()
	_name.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	_name.add_theme_font_size_override("font_size", 32)
	line.add_child(_name)
	var heart := TextureRect.new()
	heart.texture = load("res://assets/icons/heart.svg")
	heart.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	heart.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	heart.custom_minimum_size = Vector2(34, 34)
	line.add_child(heart)
	_love = Label.new()
	_love.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	_love.add_theme_font_size_override("font_size", 32)
	line.add_child(_love)
	_progress = ProgressBar.new()
	_progress.max_value = 1.0
	_progress.show_percentage = false
	_progress.custom_minimum_size.y = 34
	_progress.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(_progress)

	_cursor = TextureRect.new()
	_cursor.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_cursor.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_cursor.size = Vector2(130, 130)
	_cursor.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cursor.hide()
	_root.add_child(_cursor)
	_flash = ColorRect.new()
	_flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_flash.color = Color(1, 1, 1, 0)
	_root.add_child(_flash)
	_root.move_child(_flash, 0)


## The egg calls when the player can afford it.
func _process(delta: float) -> void:
	_time += delta
	if _egg.visible and not _egg.button_pressed:
		var ready := Save.coins >= Save.egg_price()
		_egg.rotation = sin(_time * 14.0) * 0.07 * maxf(0.0, sin(_time * 1.6) - 0.55) * 2.0 if ready else 0.0
		_egg.modulate = Color.WHITE if ready else Color(0.86, 0.90, 0.95)
	_next_look -= delta
	if _next_look <= 0.0:
		_next_look = 0.25
		_look_for_news()


func _look_for_news() -> void:
	var sound := _time > 1.0  # those that have been waiting already come without a word
	Ice.show_badge(_badge, Save.rewards() > 0, sound)
	Ice.show_badge(_album_badge, Save.album_news(), sound)
	Ice.show_badge(_house_badge, _calm and Save.house_news(), sound)
	Ice.show_badge(_games_badge, Save.games_news(), sound)


## What the egg costs: a coin and a number, or a present.
func _refresh_price() -> void:
	if _price:
		_price.queue_free()
	if Save.egg_price() > 0:
		_price = Ice.price(Save.egg_price(), Save.coins >= Save.egg_price(), 38)
	else:
		_price = PanelContainer.new()
		_price.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_price.add_child(picture_of(load("res://assets/icons/gift.svg"), 44))
	_egg.add_child(_price)
	_price.reset_size()
	_price.position = Vector2((_egg.size.x - _price.size.x) / 2.0, _egg.size.y - _price.size.y * 0.86)


static func picture_of(texture: Texture2D, size: float) -> TextureRect:
	var picture := TextureRect.new()
	picture.texture = texture
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.custom_minimum_size = Vector2(size, size)
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return picture


## A round button with a picture; it gives way under the finger.
static func button_of(art: String, width: float) -> TextureButton:
	var button := TextureButton.new()
	button.texture_normal = load(ART % art)
	button.ignore_texture_size = true
	button.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	button.custom_minimum_size = Vector2(width, width * 1.08)
	button.size = button.custom_minimum_size
	button.pivot_offset = button.size / 2.0
	button.button_down.connect(func() -> void: button.scale = Vector2(0.9, 0.9))
	button.button_up.connect(func() -> void:
		button.create_tween().tween_property(button, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
	return button


static func outlined(label: Label, size: int) -> void:
	label.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", Color.WHITE)
	label.add_theme_color_override("font_outline_color", Color("#26486b"))
	label.add_theme_constant_override("outline_size", 14)


## The close-up of a penguin (its name and hearts), or the whole enclosure for null.
func set_care(who: Resident) -> void:
	_name_box.visible = who != null
	_egg.visible = who == null
	_album.visible = who == null
	_games.visible = who == null
	_shop.visible = who == null
	_daily.visible = who == null
	_map.visible = who == null
	_number.visible = who != null
	_calm = who == null
	_dressing = who.species if who else ""
	_wear.visible = who != null and Save.things.any(func(id: String) -> bool: return Catalog.THINGS[id].kind == "wear")
	open_wardrobe(false)
	_refresh_price()
	_back.texture_normal = load(ART % ("button_back" if who else "button_igloo"))
	if who:
		_name.text = "NAME_" + who.species.to_upper()
		refresh_love(who)
	else:
		show_tool("")
		hide_tool()


## The clothes slide in instead of the tools (or out again).
func open_wardrobe(open: bool) -> void:
	_wardrobe.visible = open
	_row.visible = not open
	_wear.modulate = Color("#ffe9a8") if open else Color.WHITE
	if open:
		hide_tool()
		_fill_wardrobe()


func _fill_wardrobe() -> void:
	for old in _wardrobe.get_children():
		_wardrobe.remove_child(old)
		old.queue_free()
	var row := HBoxContainer.new()
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	row.add_theme_constant_override("separation", 14)
	_wardrobe.add_child(row)
	for id in Save.owned("wear"):
		if not Wear.fits(_dressing, id):
			continue
		var on := id in Save.worn(_dressing)
		var card := Button.new()
		card.name = id
		card.custom_minimum_size = Vector2(140, 142)
		card.mouse_filter = Control.MOUSE_FILTER_PASS
		Ice.card(card, Color("#ffeec2") if on else Ice.PAPER, Ice.ORANGE if on else Color.TRANSPARENT, on)
		var picture := picture_of(load(ART % ("thing_" + id)), 100)
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 22)
		card.add_child(picture)
		if on:
			var tick := picture_of(load("res://assets/icons/check.svg"), 44)
			tick.position = Vector2(92, 10)
			card.add_child(tick)
		card.pressed.connect(func() -> void:
			wear_chosen.emit(id)
			var place := _wardrobe.scroll_horizontal
			_fill_wardrobe.call_deferred()
			_wardrobe.set_deferred.call_deferred("scroll_horizontal", place))
		row.add_child(card)


func refresh_love(who: Resident) -> void:
	_love.text = str(Save.love.get(who.species, 0))


func show_tool(tool: String) -> void:
	for other in _tools:
		_tools[other].modulate = Color.WHITE if tool in ["", other] else Color(1, 1, 1, 0.55)
	if tool != "":
		_cursor.texture = load(ART % ("tool_" + tool))


## A drag that starts on the fish button.
func _on_fish_input(event: InputEvent) -> void:
	var button := _tools["fish"]
	var mouse := event as InputEventMouse
	if mouse == null:
		return
	var at := button.get_global_transform_with_canvas() * mouse.position
	var click := event as InputEventMouseButton
	if click and click.button_index == MOUSE_BUTTON_LEFT:
		if click.pressed:
			_fish_from = at
		else:
			if _fish_out:
				fish_dragged.emit(at, false)
			_fish_from = Vector2.INF
			_fish_out = false
	elif event is InputEventMouseMotion and _fish_from != Vector2.INF:
		_fish_out = _fish_out or at.distance_to(_fish_from) > 24.0
		if _fish_out:
			fish_dragged.emit(at, true)


## A tool under the finger, without choosing it.
func carry(tool: String, at: Vector2) -> void:
	_cursor.texture = load(ART % ("tool_" + tool))
	move_tool(at)


## The middle of the button of a tool.
func tool_place(tool: String) -> Vector2:
	return _tools[tool].get_global_transform_with_canvas() * (_tools[tool].size / 2.0)


func set_progress(value: float) -> void:
	_progress.value = lerpf(_progress.value, value, 0.25)


func move_tool(at: Vector2, ghost := false) -> void:
	_cursor.show()
	_cursor.modulate.a = 0.6 if ghost else 1.0
	_cursor.position = at - _cursor.size * Vector2(0.5, 0.5)


func hide_tool() -> void:
	_cursor.hide()


## During the egg show there is nothing on the screen but the show.
func set_show(on: bool) -> void:
	for part: Control in [_row, _gear, _back, _egg, _album, _games, _shop, _daily, _map]:
		part.visible = not on
	_wear.hide()
	_wardrobe.hide()
	_number.hide()
	_calm = not on
	if not on:
		hide_tool()
		_refresh_price()
		if is_instance_valid(_card):
			_card.queue_free()


## Where there is more of the bay to see.
func show_arrows(left: bool, right: bool) -> void:
	_arrows[0].visible = left and _calm
	_arrows[1].visible = right and _calm


## Too few coins for an egg: the counter shakes its head.
func too_poor() -> void:
	Sounds.play(self, "quack_2", -8.0, 0.8)
	_coin_bar.shake()


## All white, and it stays so: another scene comes.
func flash_in(time: float) -> void:
	_flash.color = Color(1, 1, 1, 0)
	_flash.create_tween().tween_property(_flash, "color:a", 1.0, time)


func flash(color: Color, time := 0.5) -> void:
	_flash.color = color
	create_tween().tween_property(_flash, "color:a", 0.0, time)


## The card of the penguin from the egg.
func show_card(species: String, rarity: int, fresh: bool, done: Callable) -> void:
	_make_card("NAME_" + species.to_upper(), Catalog.COLORS[rarity].lerp(Color.WHITE, 0.35), rarity + 1, fresh, done)


## A friend found again: the way to its snow stars. Big flakes are the stars, dots the friends still missing in between.
func show_snow(again: int, up: bool) -> void:
	var strip := PanelContainer.new()
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip.add_theme_stylebox_override("panel", _name_box.get_theme_stylebox("panel"))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	strip.add_child(row)
	for i in range(1, Catalog.SNOW[-1] + 1):
		var big := i in Catalog.SNOW
		var size := 72.0 if big else 30.0
		var mark := picture_of(load("res://assets/icons/%s.svg" % ("snowflake" if big else "flake")), size)
		mark.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mark.pivot_offset = Vector2(size, size) / 2.0
		mark.modulate = SNOW_OFF if i > again else Color.WHITE if big else Color("#58b8f0")
		row.add_child(mark)
		if i == again:
			mark.scale = Vector2.ZERO
			var pop := create_tween()
			pop.tween_interval(0.7)
			pop.tween_callback(func() -> void: Sounds.play(self, "coin", -6.0, 1.5))
			pop.tween_property(mark, "scale", Vector2.ONE * 1.5, 0.25)
			pop.tween_property(mark, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_card.add_child(strip)
	strip.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	strip.grow_horizontal = Control.GROW_DIRECTION_END  # next to the button: nothing hides the feet and the little one
	strip.grow_vertical = Control.GROW_DIRECTION_BEGIN
	strip.offset_left = 176
	strip.offset_bottom = -22
	if up:
		_sticker("SNOW_%d" % Catalog.snow(again))


## The card of a thing from an egg.
func show_thing(id: String, done: Callable) -> void:
	var rarity: int = Catalog.THINGS[id].rarity
	_make_card("THING_" + id.to_upper(), Catalog.COLORS[rarity].lerp(Color.WHITE, 0.35), rarity + 1, true, done, "FIND_NEW")


## The card of a thing from the treasure.
func show_find(thing: String, fresh: bool, done: Callable) -> void:
	_make_card("FIND_" + thing.to_upper(), Color("#ffe08a"), 0, fresh, done, "FIND_NEW")


## A task of the day is ready: a strip slides in from the top.
func _on_task_done(kind: String) -> void:
	var strip := PanelContainer.new()
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip.add_theme_stylebox_override("panel", _name_box.get_theme_stylebox("panel"))
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 16)
	strip.add_child(line)
	line.add_child(picture_of(DailyWindow.picture(kind), 64))
	var text := Label.new()
	text.text = "TASK_READY"
	text.add_theme_font_override("font", load("res://ui/fonts/baloo2_800.ttf"))
	text.add_theme_font_size_override("font_size", 36)
	line.add_child(text)
	line.add_child(picture_of(load("res://assets/icons/check.svg"), 52))
	_root.add_child(strip)
	strip.reset_size()
	strip.position = Vector2((_root.size.x - strip.size.x) / 2.0, -140)
	Sounds.play(self, "success", -7.0, 1.2)
	var go := create_tween()
	go.tween_property(strip, "position:y", 128.0, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	go.tween_interval(1.9)
	go.tween_property(strip, "position:y", -160.0, 0.3)
	go.tween_callback(strip.queue_free)


## Stars, a name and one big button.
func _make_card(name_: String, color: Color, star_count: int, fresh: bool, done: Callable, news := "EGG_NEW") -> void:
	_card = Control.new()
	_card.set_anchors_preset(Control.PRESET_FULL_RECT)
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_card)
	var top := VBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_theme_constant_override("separation", -14)
	top.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	top.grow_horizontal = Control.GROW_DIRECTION_BOTH
	top.position.y = 14
	_card.add_child(top)
	var stars := HBoxContainer.new()
	stars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stars.alignment = BoxContainer.ALIGNMENT_CENTER
	top.add_child(stars)
	for i in star_count:
		var star := picture_of(load("res://assets/icons/star.svg"), 64)
		star.pivot_offset = Vector2(32, 32)
		star.scale = Vector2.ZERO
		stars.add_child(star)
		var pop := create_tween()
		pop.tween_property(star, "scale", Vector2.ONE, 0.35).set_delay(0.2 + i * 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pop.parallel().tween_callback(func() -> void: Sounds.play(self, "coin", -10.0, 1.0 + 0.12 * i)).set_delay(0.2 + i * 0.22)
	var title := Label.new()
	title.text = name_
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	outlined(title, 92)
	title.add_theme_constant_override("outline_size", 26)
	title.add_theme_color_override("font_color", color)
	top.add_child(title)
	if fresh:
		_sticker(news)
	var button := Button.new()
	button.text = "EGG_HURRAY"
	button.add_theme_font_size_override("font_size", 46)
	button.theme_type_variation = "BigButton"
	button.custom_minimum_size = Vector2(300, 104)
	button.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	button.grow_horizontal = Control.GROW_DIRECTION_BOTH
	button.grow_vertical = Control.GROW_DIRECTION_BEGIN
	button.offset_bottom = -24
	button.pressed.connect(done)
	_card.add_child(button)


## Yellow letters at the side of the card.
func _sticker(text: String) -> void:
	var sticker := Label.new()
	sticker.text = text
	outlined(sticker, 54)
	sticker.add_theme_color_override("font_color", Color("#ffe14d"))
	sticker.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	sticker.position += Vector2(210, -110)
	sticker.rotation = 0.2
	_card.add_child(sticker)


func coins_from(at: Vector2, count: int) -> void:
	_coin_bar.coins_from(_root, at, count)


func _open_options() -> void:
	var options: OptionsScreen = (load(Game.OPTIONS) as PackedScene).instantiate()
	options.menu = true
	options.menu_pressed.connect(menu_pressed.emit)
	_window = options
	_root.add_child(_window)


func _open_games() -> void:
	var games := GamesWindow.new()
	games.chosen.connect(game_chosen.emit)
	_window = games
	_root.add_child(_window)


func _open_album() -> void:
	var album := Album.new()
	album.changed.connect(herd_changed.emit)
	_window = album
	_root.add_child(_window)


func _open_shop() -> void:
	var shop := Shop.new()
	shop.bay_bought.connect(bay_bought.emit)
	shop.toy_bought.connect(toy_bought.emit)
	shop.toy_chosen.connect(toy_chosen.emit)
	_window = shop
	_root.add_child(_window)


func _open_map() -> void:
	var window := MapWindow.new()
	window.place_chosen.connect(place_chosen.emit)
	window.shop_wanted.connect(_open_shop)
	_window = window
	_root.add_child(_window)


func _open_daily() -> void:
	Save.new_day()
	var window := DailyWindow.new()
	window.taken.connect(coins_from)
	window.treasure_pressed.connect(treasure_pressed.emit)
	_window = window
	_root.add_child(_window)


## Closes the settings, the album or the shop if they are open.
func close_window() -> bool:
	if not is_instance_valid(_window) or _window.is_queued_for_deletion():
		return false
	_window.go_back()
	return true
