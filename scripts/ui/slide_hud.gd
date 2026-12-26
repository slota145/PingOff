class_name SlideHud
extends CanvasLayer
## The screen of the belly slide: who slides, coins, hearts, metres, and the card at the end.

signal back_pressed
signal go_pressed
signal other_pressed(step: int)
signal again_pressed

var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _name: Label
var _arrows: Array[TextureButton] = []
var _way: Label
var _row: HBoxContainer
var _hearts: Array[TextureRect] = []
var _hint: TextureRect
var _coins := 0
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
	for step: int in [-1, 1]:
		var arrow := Hud.button_of("button_back", 140)
		arrow.flip_h = step > 0
		arrow.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		arrow.position += Vector2(step * 330, 20) - arrow.size / 2.0
		arrow.pressed.connect(other_pressed.emit.bind(step))
		_choose.add_child(arrow)
		_arrows.append(arrow)
	var go := _big_button("SLIDE_GO", "res://assets/icons/play.svg")
	go.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	go.grow_horizontal = Control.GROW_DIRECTION_BOTH
	go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	go.pressed.connect(go_pressed.emit)
	_choose.add_child(go)

	_row = HBoxContainer.new()
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_row.add_theme_constant_override("separation", 10)
	_row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_row.hide()
	_area.add_child(_row)
	for i in 3:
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
	for arrow in _arrows:
		arrow.visible = others


## The plate counts the coins of this ride from now on.
func set_running(hearts: int) -> void:
	_choose.hide()
	_row.show()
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


## A hand shows how to steer until the player tries.
func hint(on: bool) -> void:
	_hint.visible = on


## The ride is saved already, but the plate still shows only its coins until the card.
func hold_bank() -> void:
	_bar.amount = _coins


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
	word.position = _root.size * Vector2(0.5, 0.33) - word.size / 2.0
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
	var top := VBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_theme_constant_override("separation", -10)
	top.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	top.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_area.add_child(top)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	top.add_child(row)
	for i in 3:
		var star := Hud.picture_of(load("res://assets/icons/star.svg"), 96)
		star.pivot_offset = Vector2(48, 48)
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
	var far := Label.new()
	far.text = "%d m" % metres
	Hud.outlined(far, 88)
	far.add_theme_constant_override("outline_size", 24)
	line.add_child(far)
	var gap := Control.new()
	gap.custom_minimum_size.x = 24
	line.add_child(gap)
	line.add_child(Hud.picture_of(CoinBar.COIN, 84))
	var number := Label.new()
	number.text = "+%d" % coins
	Hud.outlined(number, 88)
	number.add_theme_constant_override("outline_size", 24)
	line.add_child(number)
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
