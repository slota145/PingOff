class_name SlideHud
extends CanvasLayer
## The screen of the belly slide: who slides, coins, hearts, metres, and the card at the end.

signal back_pressed
signal go_pressed
## The great start (bought in the workshop).
signal rocket_pressed
## Another penguin from the list.
signal chosen(species: String)
signal again_pressed
## Something new from the shop: the track has to be laid again.
signal powers_bought
## Another thing to slide on, or a better part.
signal gear_changed

var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _name: Label
var _pick: Control
var _now := ""
var _window: Screen
var _way: Label
var _row: HBoxContainer
var _hearts: Array[TextureRect] = []
var _hint: TextureRect
var _coins := 0
var _powers: Dictionary[String, PowerRing] = {}
var _shop: Shop
var _rocket: Button
var _dial: SpeedDial
var _wind: KartWind
var _dash: PowerRing
var _dash_word: Label
var _curtain: Control
var _time := 0.0


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_wind = KartWind.new()
	_root.add_child(_wind)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	_bar = CoinBar.new()
	_area.add_child(_bar)
	var home := Hud.button_of("button_home", 104)
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)

	_choose = Control.new()
	_choose.set_anchors_preset(Control.PRESET_FULL_RECT)
	_choose.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_choose)
	_name = Label.new()
	Hud.outlined(_name, 72)
	_name.add_theme_constant_override("outline_size", 22)
	_name.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_name.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_choose.add_child(_name)
	_pick = PenguinPicker.opener(_choose, Vector2(0, 30), Vector2(250, 40), open_list)
	var go := _big_button("SLIDE_GO", "res://assets/icons/play.svg")
	go.pressed.connect(go_pressed.emit)
	var starts := HBoxContainer.new()
	starts.name = "Starts"
	starts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	starts.add_theme_constant_override("separation", 22)
	starts.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	starts.grow_horizontal = Control.GROW_DIRECTION_BOTH
	starts.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_choose.add_child(starts)
	starts.add_child(go)
	_rocket = _big_button("", "res://assets/icons/play.svg")
	_rocket.name = "Rocket"
	_rocket.icon = SlideWorkshop.rocket()
	_rocket.add_theme_constant_override("icon_max_width", 76)
	_rocket.pressed.connect(_on_rocket)
	starts.add_child(_rocket)
	show_rocket()
	gear_changed.connect(show_rocket)

	var shop := Hud.button_of("button_powers", 150)
	shop.name = "Powers"
	shop.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	shop.position = Vector2(0, -150)
	shop.pressed.connect(open_shop)
	_choose.add_child(shop)
	var work := Hud.button_of("slide_workshop", 150)
	work.name = "Work"
	work.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	work.position = Vector2(-150, -150)
	work.pressed.connect(open_workshop)
	_choose.add_child(work)
	var rings := HBoxContainer.new()
	rings.position = Vector2(0, 128)
	rings.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rings.add_theme_constant_override("separation", 10)
	_area.add_child(rings)
	for what: String in Catalog.POWERS:
		_powers[what] = PowerRing.new()
		_powers[what].picture = load("res://assets/ui/shop_%s.png" % what)
		_powers[what].hide()
		rings.add_child(_powers[what])

	_dash = PowerRing.new()
	_dash.picture = SlideWorkshop.rocket()
	_dash.hide()
	rings.add_child(_dash)
	_dash_word = Label.new()
	Hud.outlined(_dash_word, 30)
	_dash_word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_dash_word.size = Vector2(PowerRing.SIZE, 40)
	_dash_word.position.y = PowerRing.SIZE - 22.0
	_dash.add_child(_dash_word)
	_dial = SpeedDial.new()
	_dial.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_dial.position = Vector2(-SpeedDial.SIZE, -SpeedDial.SIZE)
	_dial.hide()
	_area.add_child(_dial)

	_row = HBoxContainer.new()
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_row.add_theme_constant_override("separation", 10)
	_row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_row.hide()
	_area.add_child(_row)
	for i in 3 + int(Catalog.SLIDE_PARTS.heart.gives[-1]):
		var heart := Hud.picture_of(load("res://assets/icons/heart.svg"), 68)
		heart.pivot_offset = Vector2(34, 34)
		_row.add_child(heart)
		_hearts.append(heart)
	_way = Label.new()
	Hud.outlined(_way, 56)
	_way.add_theme_constant_override("outline_size", 18)
	_way.custom_minimum_size.x = 210
	_way.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_row.add_child(_way)
	_hint = Hud.picture_of(load(Hud.ART % "tool_hand"), 130)
	_hint.size = Vector2(130, 130)
	_hint.hide()
	_root.add_child(_hint)


static func _big_button(text: String, icon: String) -> Button:
	var button := Button.new()
	button.text = text
	button.icon = load(icon)
	button.theme_type_variation = "BigButton"
	button.add_theme_font_size_override("font_size", 46)
	button.add_theme_constant_override("icon_max_width", 48)
	button.custom_minimum_size = Vector2(300, 104)
	return button


func _process(delta: float) -> void:
	_time += delta
	if _hint.visible:
		var view := _root.size
		_hint.position = Vector2(view.x * (0.5 + 0.20 * sin(_time * 2.6)), view.y * 0.72) - _hint.size / 2.0


func show_runner(species: String, others: bool) -> void:
	_name.text = "NAME_" + species.to_upper()
	_now = species
	_pick.visible = others


## Not bought yet: grey, and it leads to the workshop, where it is.
func show_rocket() -> void:
	var far := Save.slide_part("start")
	_rocket.text = "%d m" % int(far) if far > 0.0 else ""
	_rocket.custom_minimum_size.x = 290 if far > 0.0 else 130
	_rocket.modulate = Color.WHITE if far > 0.0 else Color(0.62, 0.72, 0.86, 0.85)


func _on_rocket() -> void:
	if Save.slide_part("start") > 0.0:
		rocket_pressed.emit()
		return
	open_workshop()
	(_window as SlideWorkshop).show_part("start")


## metres a second
func set_speed(speed: float, hot: bool) -> void:
	_dial.speed = maxf(speed, 0.0) * 3.6 if _row.visible else 0.0
	_dial.hot = hot
	_wind.fast = 0.0 if not _row.visible else 1.0 if hot else clampf((speed - 20.0) / 28.0, 0.0, 0.85)


## left: 0..1 of the great start.
func show_dash(left: float, metres: int) -> void:
	_dash.visible = left > 0.0
	_dash.left = left
	_dash_word.text = "%d m" % metres


## The plate counts the coins of this ride from now on.
func set_running(hearts: int) -> void:
	for i in _hearts.size():
		_hearts[i].visible = i < hearts
	_choose.hide()
	_row.show()
	_dial.show()
	set_hearts(hearts)
	set_metres(0)
	_bar.amount = 0


func set_coins(count: int) -> void:
	_coins = count
	_bar.amount = count
	_bar.pop()


func set_metres(metres: int) -> void:
	_way.text = "%d m" % metres


func set_hearts(count: int) -> void:
	for i in _hearts.size():
		var full := i < count
		var color := Color.WHITE if full else Color(0.25, 0.38, 0.55, 0.45)
		if _hearts[i].modulate == color:
			continue
		_hearts[i].modulate = color
		_hearts[i].scale = Vector2.ONE * 1.7
		create_tween().tween_property(_hearts[i], "scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func open_list() -> void:
	if is_instance_valid(_window):
		return
	var list := PenguinPicker.new()
	list.now = _now
	list.chosen.connect(chosen.emit)
	_window = list
	_root.add_child(list)


func open_workshop() -> void:
	if is_instance_valid(_window):
		return
	var work := SlideWorkshop.new()
	work.species = _now
	var before := Save.slide.duplicate(true)
	work.changed.connect(gear_changed.emit)
	work.tree_exited.connect(func() -> void:  # more powers and more great coins: the track has to be laid again
		if is_inside_tree() and (Save.slide.parts.get("luck") != before.parts.get("luck") or Save.slide.parts.get("coin") != before.parts.get("coin")):
			powers_bought.emit())
	_window = work
	_root.add_child(work)


func open_shop() -> void:
	_shop = Shop.new()
	_shop.page = "slide"
	var before := Save.powers.duplicate()
	_shop.tree_exited.connect(func() -> void:
		if Save.powers != before and is_inside_tree():
			powers_bought.emit())
	_root.add_child(_shop)


## The phone's back button closes the shop or the list first.
func close_window() -> bool:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		_window.go_back()
		return true
	if not is_instance_valid(_shop):
		return false
	_shop.go_back()
	return true


## left: how much of a power is still there, 0..1.
func show_power(what: String, left: float) -> void:
	_powers[what].visible = left > 0.0
	_powers[what].left = left


## Bubbles rise over the whole screen; when they cover it, done is called and they fly away.
func curtain(done: Callable) -> void:
	_curtain = Control.new()
	_curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_curtain.size = _root.size
	_root.add_child(_curtain)
	_root.move_child(_curtain, 0)  # under the buttons and numbers
	var water := Panel.new()
	var look := StyleBoxFlat.new()
	look.bg_color = Color("#4cc0ef")
	water.add_theme_stylebox_override("panel", look)
	water.mouse_filter = Control.MOUSE_FILTER_IGNORE
	water.size = _root.size
	_curtain.add_child(water)
	for i in 34:
		var bubble := Panel.new()
		var round_ := StyleBoxFlat.new()
		var wide := randf_range(60.0, 260.0)
		round_.bg_color = Color(["#e4f9ff", "#a9e6fb", "#7fd6f7"][i % 3])
		round_.set_corner_radius_all(int(wide / 2.0))
		bubble.add_theme_stylebox_override("panel", round_)
		bubble.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bubble.size = Vector2(wide, wide)
		bubble.position = Vector2((i + randf()) / 34.0 * _root.size.x, randf_range(-0.12, 0.12) * _root.size.y + (0.0 if i % 2 else _root.size.y)) - bubble.size / 2.0
		_curtain.add_child(bubble)
	var cloth := _curtain
	cloth.position.y = _root.size.y * 1.25
	var rise := create_tween()
	rise.tween_property(cloth, "position:y", 0.0, 0.22).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	rise.tween_callback(done)
	rise.tween_interval(0.06)
	rise.tween_property(cloth, "position:y", -_root.size.y * 1.3, 0.34).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	rise.tween_callback(cloth.queue_free)


## A hand shows how to steer until the player tries.
func hint(on: bool) -> void:
	_hint.visible = on


## The ride is saved already, but the plate still shows only its coins until the card.
func hold_bank() -> void:
	_bar.amount = _coins


var _words: Dictionary[bool, Variant] = {}  # the last big one and the last small one


## A comic word over the penguin.
func shout(text: String, color: Color, big := false) -> void:
	var word := Label.new()
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(word, 150 if big else 84)
	word.add_theme_constant_override("outline_size", 40 if big else 24)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(900, 220)
	word.pivot_offset = word.size / 2.0
	# one word at a time: a new one takes the place of the one before
	var before: Variant = _words.get(big)
	if is_instance_valid(before):
		(before as Control).hide()
	_words[big] = word
	word.position = _root.size * Vector2(0.5, 0.28 if big else 0.36) - word.size / 2.0
	word.rotation = randf_range(-0.12, 0.12)
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(0.45)
	pop.tween_property(word, "modulate:a", 0.0, 0.25)
	pop.parallel().tween_property(word, "position:y", word.position.y - 60.0, 0.25)
	pop.tween_callback(word.queue_free)


func show_card(coins: int, stars: int, metres: int, record: bool, from: Vector2) -> void:
	_row.hide()
	_dial.hide()
	_dash.hide()
	for what in _powers:
		_powers[what].hide()
	var paper := PanelContainer.new()
	paper.name = "Result"
	paper.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var look := IceBox.make("window", 0.5)
	look.content_margin_left = 48.0
	look.content_margin_right = 48.0
	look.content_margin_top = 36.0
	look.content_margin_bottom = 18.0
	paper.add_theme_stylebox_override("panel", look)
	paper.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	paper.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_area.add_child(paper)
	var top := VBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_theme_constant_override("separation", -14)
	paper.add_child(top)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	top.add_child(row)
	for i in 3:
		var star := Hud.picture_of(load("res://assets/icons/star.svg"), 84)
		star.pivot_offset = Vector2(42, 42)
		row.add_child(star)
		if i >= stars:
			star.modulate = Color(0.45, 0.62, 0.80, 0.55)
			continue
		star.scale = Vector2.ZERO
		var pop := create_tween()
		pop.tween_property(star, "scale", Vector2.ONE, 0.35).set_delay(0.2 + i * 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pop.parallel().tween_callback(func() -> void: Sounds.play(self, "success", -10.0, 0.9 + 0.15 * i)).set_delay(0.2 + i * 0.3)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 14)
	top.add_child(line)
	line.add_child(Ice.label("%d m" % metres, 60))
	var gap := Control.new()
	gap.custom_minimum_size.x = 24
	line.add_child(gap)
	line.add_child(Hud.picture_of(CoinBar.COIN, 64))
	line.add_child(Ice.label("+%d" % coins, 60))
	var fast := HBoxContainer.new()
	fast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fast.alignment = BoxContainer.ALIGNMENT_CENTER
	fast.add_theme_constant_override("separation", 10)
	fast.add_child(Hud.picture_of(SlideWorkshop.rocket(), 46))
	fast.add_child(Ice.label("%d km/h" % _dial.top, 38))
	top.add_child(fast)
	if record:
		var sticker := Label.new()
		sticker.text = "SLIDE_RECORD"
		Hud.outlined(sticker, 64)
		sticker.add_theme_color_override("font_color", Color("#ffe14d"))
		sticker.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		sticker.position += Vector2(190, -70)
		sticker.rotation = 0.16
		_area.add_child(sticker)
	var again := _big_button("SLIDE_AGAIN", "res://assets/icons/play.svg")
	again.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	again.grow_horizontal = Control.GROW_DIRECTION_BOTH
	again.grow_vertical = Control.GROW_DIRECTION_BEGIN
	again.pressed.connect(again_pressed.emit)
	_area.add_child(again)
	_bar.amount = -1
	_bar.coins_from(_root, from, coins)
