class_name FlockHud
extends CanvasLayer
## The screen of the penguin crowd: who leads, how many there are, coins, the way through four lands, the card at the end.

signal back_pressed
signal go_pressed
signal chosen(species: String)
signal again_pressed

const LAND := {"ice": Color("#8fdcf7"), "candy": Color("#ffa3cb"), "beach": Color("#ffd98a"), "night": Color("#9a8cf5")}

var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _name: Label
var _pick: Control
var _now := ""
var _window: Screen
var _count: HBoxContainer
var _number: Label
var _way: Control
var _flag: Texture2D = preload("res://assets/ui/flock_flag.png")
var _marker: TextureRect
var _hint: TextureRect
var _powers: Dictionary[String, PowerRing] = {}
var _tickle: PowerRing
var _coins := 0
var _part := 0.0
var _lands: Array[String] = []
var _shown := -1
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
	_pick = PenguinPicker.opener(_choose, Vector2(0, 30), Vector2(250, 40), open_list)
	var go := SlideHud._big_button("FLOCK_GO", "res://assets/icons/play.svg")
	go.name = "Go"
	go.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	go.grow_horizontal = Control.GROW_DIRECTION_BOTH
	go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	go.pressed.connect(go_pressed.emit)
	_choose.add_child(go)
	if int(Save.flock.best) > 0:  # the biggest crowd so far
		var best := HBoxContainer.new()
		best.mouse_filter = Control.MOUSE_FILTER_IGNORE
		best.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
		best.grow_vertical = Control.GROW_DIRECTION_BEGIN
		best.add_child(Hud.picture_of(load(Hud.ART % "flock_three"), 110))
		var many := Label.new()
		Hud.outlined(many, 64)
		many.text = str(int(Save.flock.best))
		best.add_child(many)
		_choose.add_child(best)

	var rings := HBoxContainer.new()
	rings.position = Vector2(0, 128)
	rings.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rings.add_theme_constant_override("separation", 10)
	_area.add_child(rings)
	for what: String in ["magnet", "shield"]:
		_powers[what] = PowerRing.new()
		_powers[what].picture = load(Hud.ART % ("flock_" + what))
		_powers[what].hide()
		rings.add_child(_powers[what])

	_way = Control.new()
	_way.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_way.offset_left = -250
	_way.offset_right = 270
	_way.offset_bottom = 60
	_way.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_way.draw.connect(_draw_way)
	_way.hide()
	_area.add_child(_way)
	_marker = Hud.picture_of(load(Hud.ART % "flock_one"), 64)
	_marker.size = Vector2(64, 64)
	_way.add_child(_marker)

	_count = HBoxContainer.new()
	_count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_count.hide()
	_root.add_child(_count)
	_number = Label.new()
	Hud.outlined(_number, 76)
	_number.add_theme_constant_override("outline_size", 24)
	_count.add_child(_number)

	_tickle = PowerRing.new()
	_tickle.picture = load(Hud.ART % "flock_walrus")
	_tickle.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_tickle.position += Vector2(-54, 0)
	_tickle.hide()
	_area.add_child(_tickle)
	_hint = Hud.picture_of(load(Hud.ART % "tool_hand"), 130)
	_hint.size = Vector2(130, 130)
	_hint.pivot_offset = Vector2(40, 20)
	_hint.hide()
	_root.add_child(_hint)


func _process(delta: float) -> void:
	_time += delta
	if not _hint.visible:
		return
	var view := _root.size
	if _tickle.visible:
		_hint.position = view * Vector2(0.62, 0.56)
		_hint.scale = Vector2.ONE * (1.0 - 0.22 * absf(sin(_time * 6.0)))
	else:
		_hint.scale = Vector2.ONE
		_hint.position = Vector2(view.x * (0.5 + 0.20 * sin(_time * 2.6)), view.y * 0.74) - _hint.size / 2.0


## The way: four coloured pieces, the penguin on it, the finish flag at its end.
func _draw_way() -> void:
	var wide := _way.size.x - 70.0
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.10, 0.27, 0.48, 0.75)
	box.set_corner_radius_all(18)
	_way.draw_style_box(box, Rect2(0, 14, _way.size.x - 34.0, 36))
	for i in _lands.size():
		var piece := StyleBoxFlat.new()
		piece.bg_color = LAND[_lands[i]]
		piece.set_corner_radius_all(3)
		if i == 0:
			piece.corner_radius_top_left = 12
			piece.corner_radius_bottom_left = 12
		var from := 7.0 + wide * i / _lands.size()
		_way.draw_style_box(piece, Rect2(from, 21, wide / _lands.size() - 4.0, 22))
	_way.draw_texture_rect(_flag, Rect2(_way.size.x - 72.0, -4, 72, 72), false)


func set_lands(lands: Array[String], _finale: String) -> void:
	_lands = lands
	_way.queue_redraw()


func set_way(part: float) -> void:
	_part = part
	_marker.position = Vector2(7.0 + (_way.size.x - 70.0) * part - 32.0, 0)


func show_runner(species: String, others: bool) -> void:
	_name.text = "NAME_" + species.to_upper()
	_now = species
	_pick.visible = others


func set_running() -> void:
	_choose.hide()
	_way.show()
	_count.show()
	_bar.amount = 0


func set_finale(kind: String) -> void:
	_way.hide()
	_hint.hide()
	for what in _powers:
		_powers[what].hide()
	_count.hide()
	_tickle.visible = kind == "walrus"


## 0..1 how ticklish the walrus is; asking: the hand shows where to tap.
func show_tickle(part: float, asking: bool) -> void:
	_tickle.left = part
	_tickle.visible = asking
	_hint.visible = asking


## At a gate it fades: two numbers one on another would read as a third one.
func set_count(count: int, at: Vector2, at_gate := false) -> void:
	_count.modulate.a = move_toward(_count.modulate.a, 0.0 if at_gate else 1.0, get_process_delta_time() * 8.0)
	_count.position = at - Vector2(_count.size.x / 2.0, _count.size.y)
	if count == _shown:
		return
	var more := count > _shown
	_shown = count
	_number.text = str(count)
	_number.pivot_offset = _number.size / 2.0
	_number.scale = Vector2.ONE * (1.35 if more else 0.75)
	_number.create_tween().tween_property(_number, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func set_coins(count: int) -> void:
	_coins = count
	_bar.amount = count
	_bar.pop()


func hold_bank() -> void:
	_bar.amount = _coins


func show_power(what: String, left: float) -> void:
	_powers[what].visible = left > 0.0
	_powers[what].left = left


func hint(on: bool) -> void:
	_hint.visible = on


## The medal of the crowd jumps when a new land begins.
func land(_which: int) -> void:
	_marker.pivot_offset = Vector2(32, 32)
	_marker.scale = Vector2.ONE * 1.9
	_marker.create_tween().tween_property(_marker, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## A number that flies up.
func fly(text: String, at: Vector2, color: Color, big := false) -> void:
	var word := Label.new()
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(word, 100 if big else 60)
	word.add_theme_constant_override("outline_size", 28 if big else 18)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(400, 140)
	word.pivot_offset = word.size / 2.0
	word.position = at - word.size / 2.0
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_property(word, "position:y", word.position.y - 90.0, 0.6)
	pop.parallel().tween_property(word, "modulate:a", 0.0, 0.3).set_delay(0.3)
	pop.tween_callback(word.queue_free)


## A star where the finger tickled.
func poke(at: Vector2) -> void:
	var star := Hud.picture_of(load("res://assets/icons/star.svg"), 90)
	star.size = Vector2(90, 90)
	star.pivot_offset = Vector2(45, 45)
	star.position = at - Vector2(45, 45)
	_root.add_child(star)
	var pop := star.create_tween()
	pop.tween_property(star, "scale", Vector2.ONE * 1.6, 0.25)
	pop.parallel().tween_property(star, "modulate:a", 0.0, 0.25)
	pop.tween_callback(star.queue_free)


func open_list() -> void:
	if is_instance_valid(_window):
		return
	var list := PenguinPicker.new()
	list.now = _now
	list.chosen.connect(chosen.emit)
	_window = list
	_root.add_child(list)


func close_window() -> bool:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		_window.go_back()
		return true
	return false


## step 1..6 of the prize = one to three stars.
func show_card(count: int, coins: int, step: int, record: bool, from: Vector2) -> void:
	_tickle.hide()
	_hint.hide()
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
	top.add_theme_constant_override("separation", -8)
	paper.add_child(top)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	top.add_child(row)
	for i in 3:
		var star := Hud.picture_of(load("res://assets/icons/star.svg"), 84)
		star.pivot_offset = Vector2(42, 42)
		row.add_child(star)
		if i >= (step + 1) / 2:
			star.modulate = Color(0.45, 0.62, 0.80, 0.55)
			continue
		star.scale = Vector2.ZERO
		var pop := star.create_tween()
		pop.tween_property(star, "scale", Vector2.ONE, 0.35).set_delay(0.2 + i * 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pop.parallel().tween_callback(func() -> void: Sounds.play(self, "success", -10.0, 0.9 + 0.15 * i)).set_delay(0.2 + i * 0.3)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 14)
	top.add_child(line)
	line.add_child(Hud.picture_of(load(Hud.ART % "flock_three"), 84))
	line.add_child(Ice.label(str(count), 60))
	var gap := Control.new()
	gap.custom_minimum_size.x = 24
	line.add_child(gap)
	line.add_child(Hud.picture_of(CoinBar.COIN, 64))
	line.add_child(Ice.label("+%d" % coins, 60))
	if record:
		var sticker := Label.new()
		sticker.text = "SLIDE_RECORD"
		Hud.outlined(sticker, 64)
		sticker.add_theme_color_override("font_color", Color("#ffe14d"))
		sticker.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
		sticker.position += Vector2(270, 40)
		sticker.rotation = 0.16
		_area.add_child(sticker)
	var again := SlideHud._big_button("SLIDE_AGAIN", "res://assets/icons/play.svg")
	again.name = "Again"
	again.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	again.grow_horizontal = Control.GROW_DIRECTION_BOTH
	again.grow_vertical = Control.GROW_DIRECTION_BEGIN
	again.pressed.connect(again_pressed.emit)
	_area.add_child(again)
	_bar.amount = -1
	_bar.coins_from(_root, from, coins)
