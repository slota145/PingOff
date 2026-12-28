class_name RaceHud
extends CanvasLayer
## The screen of the belly race: who and where, the big place number, everybody's way to the finish, the button with the power, the card at the end.

signal back_pressed
signal go_pressed
## Another penguin from the list.
signal chosen(species: String)
signal track_chosen(id: String)
signal again_pressed
## by = part of the width of the screen.
signal steered(by: float)
signal power_pressed

const PLACE_COLORS: Array[Color] = [Color("#ffd23c"), Color("#dbe8f3"), Color("#f0a566"), Color.WHITE, Color.WHITE, Color.WHITE, Color.WHITE, Color.WHITE]

var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _name: Label
var _pick: Control
var _now := ""
var _window: Screen
var _cards: Dictionary[String, Button] = {}
var _go: Button
var _price: PanelContainer
var _run: Control
var _place: Label
var _way: RaceWay
var _button: RaceButton
var _hint: TextureRect
var _white: ColorRect
var _coins := 0
var _finger := -1
var _shown := 0
## The hand shows the button until the player has used it once.
var _teach := not bool(Save.race.seen)
var _waits := 0.0
var _pointed := false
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
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)
	_make_choice()
	_make_run()
	_hint = Hud.picture_of(load(Hud.ART % "tool_hand"), 130)
	_hint.size = Vector2(130, 130)
	_hint.hide()
	_root.add_child(_hint)
	_white = ColorRect.new()
	_white.color = Color.WHITE
	_white.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_white.set_anchors_preset(Control.PRESET_FULL_RECT)
	_white.hide()
	_root.add_child(_white)


func _make_choice() -> void:
	_choose = Control.new()
	_choose.set_anchors_preset(Control.PRESET_FULL_RECT)
	_choose.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_choose)
	_name = Label.new()
	Hud.outlined(_name, 68)
	_name.add_theme_constant_override("outline_size", 22)
	_name.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_name.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_choose.add_child(_name)
	_pick = PenguinPicker.opener(_choose, Vector2(0, 40), Vector2(220, 60), open_list)
	var row := HBoxContainer.new()
	row.name = "Tracks"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 12)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_choose.add_child(row)
	for id: String in _tracks_here():
		var card := Button.new()
		card.name = id
		card.custom_minimum_size = Vector2(158, 124)
		card.pressed.connect(track_chosen.emit.bind(id))
		row.add_child(card)
		_cards[id] = card
	_go = Button.new()
	_go.name = "Go"
	_go.text = "SLIDE_GO"
	_go.icon = load("res://assets/icons/play.svg")
	_go.theme_type_variation = "BigButton"
	_go.add_theme_font_size_override("font_size", 46)
	_go.add_theme_constant_override("icon_max_width", 48)
	_go.custom_minimum_size = Vector2(290, 112)
	_go.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_go.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_go.pressed.connect(go_pressed.emit)
	_choose.add_child(_go)


func _make_run() -> void:
	_run = Control.new()
	_run.set_anchors_preset(Control.PRESET_FULL_RECT)
	_run.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_run.hide()
	_area.add_child(_run)
	_place = Label.new()
	Hud.outlined(_place, 170)
	_place.add_theme_constant_override("outline_size", 34)
	_place.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_place.size = Vector2(190, 200)
	_place.position = Vector2(0, -190)
	_place.pivot_offset = _place.size / 2.0
	_place.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_run.add_child(_place)
	_way = RaceWay.new()
	_way.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_way.size = Vector2(560, 76)
	_way.position = Vector2(-280, 6)
	_run.add_child(_way)
	_button = RaceButton.new()
	_button.name = "Power"
	_button.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_button.size = Vector2.ONE * RaceButton.SIZE
	_button.position = -Vector2.ONE * (RaceButton.SIZE + 6.0)
	_run.add_child(_button)


# --- what another race (KartHud) has of its own ---

func _prices() -> Dictionary[String, int]:
	return Catalog.RACE_TRACKS


## Tracks with a card on the first screen.
func _tracks_here() -> Array:
	return _prices().keys()


func _is_open(id: String) -> bool:
	return Save.race_open(id)


func _best() -> Dictionary:
	return Save.race.best


func _card_picture(id: String) -> String:
	return "res://assets/ui/race_track_%s.jpg" % id


# --- choosing ---

func open_list() -> void:
	if is_instance_valid(_window):
		return
	var list := PenguinPicker.new()
	list.now = _now
	list.chosen.connect(chosen.emit)
	_window = list
	_root.add_child(list)


## The phone's back button closes the list first.
func close_window() -> bool:
	if not is_instance_valid(_window) or _window.is_queued_for_deletion():
		return false
	_window.go_back()
	return true


func show_choice(species: String, track: String, others: bool) -> void:
	_name.text = "NAME_" + species.to_upper()
	_now = species
	_pick.visible = others
	for id in _cards:
		_show_card_of(id, id == track)
	var open := _is_open(track)
	if is_instance_valid(_price):
		_price.queue_free()
	_go.text = "SLIDE_GO" if open else ""
	_go.icon = load("res://assets/icons/play.svg") if open else null
	if not open:
		_price = Ice.price(_prices()[track], Save.coins >= _prices()[track], 50)
		_price.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		_price.grow_horizontal = Control.GROW_DIRECTION_BOTH
		_price.grow_vertical = Control.GROW_DIRECTION_BOTH
		_go.add_child(_price)


func _show_card_of(id: String, chosen: bool) -> void:
	var card := _cards[id]
	for old in card.get_children():
		card.remove_child(old)
		old.queue_free()
	var look := Ice.card(card, Ice.SKY, Ice.ORANGE if chosen else Color.TRANSPARENT, chosen, false, 0.5)
	var file := _card_picture(id)
	if ResourceLoader.exists(file):
		look.picture = load(file)
		(card.get_theme_stylebox("pressed") as IceBox).picture = look.picture
	if not _is_open(id):
		var lock := Hud.picture_of(load("res://assets/ui/lock.png"), 66)
		lock.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		lock.position = -Vector2(33, 33)
		card.add_child(lock)
	elif _best().has(id):
		var best := RaceMedal.new()
		best.place = _best()[id]
		best.position = Vector2(112, 78)
		card.add_child(best)


func too_poor() -> void:
	Ice.shake(_go)
	_bar.shake()


# --- racing ---

func set_running(actors: Array[RaceActor]) -> void:
	_choose.hide()
	_run.show()
	_bar.amount = 0
	_way.hide()
	_way.heads.clear()
	for actor in actors:
		_way.heads.append(load("res://assets/ui/penguin_%s.png" % actor.who.species))
	_place.text = ""


## After the lamps, which hang at the same place.
func show_way() -> void:
	_way.show()


func set_coins(count: int) -> void:
	_coins = count
	_bar.amount = count
	_bar.pop()


func hold_bank() -> void:
	_bar.amount = _coins


func show_race(race: RaceRound) -> void:
	_way.show_race(race)
	_button.show_power(race.me)
	_waits = race.me.held if race.me.power != "" else 0.0
	if race.me.place != _shown:
		_shown = race.me.place
		_place.text = "%d." % _shown
		_place.add_theme_color_override("font_color", PLACE_COLORS[_shown - 1])


func place_changed(better: bool) -> void:
	_place.scale = Vector2.ONE * (1.45 if better else 0.7)
	_place.create_tween().tween_property(_place, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func got(_what: String) -> void:
	_button.pop()


func refuse() -> void:
	_button.shake()


## Snow blows over the whole screen.
func storm() -> void:
	_white.color = Color(0.92, 0.97, 1.0, 0.0)
	_white.show()
	var blow := _white.create_tween()
	blow.tween_property(_white, "color:a", 0.42, 0.25)
	blow.tween_property(_white, "color:a", 0.0, 1.4)
	blow.tween_callback(_white.hide)


## Behind the finish there is nothing to press any more.
func over() -> void:
	_button.hide()
	hint(false)
	_teach = false


## A short flash hides that everybody has moved to the podium.
func white() -> void:
	_run.hide()
	_white.color = Color.WHITE
	_white.show()
	var fade := _white.create_tween()
	fade.tween_property(_white, "color:a", 0.0, 0.5)
	fade.tween_callback(_white.hide)


func hint(on: bool) -> void:
	_hint.visible = on


func _process(delta: float) -> void:
	_time += delta
	var press := _teach and _waits > 0.7 and _run.visible
	if press:
		_hint.show()
		_hint.position = _button.get_global_transform_with_canvas().origin + _button.size * 0.5 + Vector2(-20, 0) + Vector2(0, 26) * absf(sin(_time * 4.5))
	elif _hint.visible and _pointed:
		_hint.hide()
	_pointed = press
	if _hint.visible and not press:
		var view := _root.size
		_hint.position = Vector2(view.x * (0.5 + 0.18 * sin(_time * 2.6)), view.y * 0.72) - _hint.size / 2.0


## One finger steers wherever it is, another one may press the button at the same time.
func _input(event: InputEvent) -> void:
	if not _run.is_visible_in_tree():
		return
	var touch := event as InputEventScreenTouch
	if touch:
		if not touch.pressed:
			if touch.index == _finger:
				_finger = -1
			return
		var at := _button.get_global_transform_with_canvas().affine_inverse() * touch.position
		if _button.visible and at.distance_to(_button.size / 2.0) < RaceButton.SIZE * 0.68:
			_button.press()
			_teach = _teach and _waits <= 0.0
			power_pressed.emit()
		elif _finger < 0:
			_finger = touch.index
		return
	var drag := event as InputEventScreenDrag
	if drag and drag.index == _finger:
		steered.emit(drag.relative.x / get_viewport().get_visible_rect().size.x)
		_hint.hide()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_finger = -1


func shout(text: String, color: Color, big := false) -> void:
	var word := Label.new()
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(word, 150 if big else 88)
	word.add_theme_constant_override("outline_size", 40 if big else 24)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(1000, 220)
	word.pivot_offset = word.size / 2.0
	word.position = _root.size * Vector2(0.5, 0.33) - word.size / 2.0
	word.rotation = randf_range(-0.10, 0.10)
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(0.6)
	pop.tween_property(word, "modulate:a", 0.0, 0.25)
	pop.tween_callback(word.queue_free)


# --- the end ---

func show_card(place: int, result: Dictionary, from: Vector2) -> void:
	var paper := PanelContainer.new()
	paper.name = "Result"
	paper.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var look := IceBox.make("window", 0.5)
	look.content_margin_left = 44.0
	look.content_margin_right = 52.0
	look.content_margin_top = 26.0
	look.content_margin_bottom = 20.0
	paper.add_theme_stylebox_override("panel", look)
	paper.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	paper.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_area.add_child(paper)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_theme_constant_override("separation", 22)
	paper.add_child(line)
	var medal := RaceMedal.new()
	medal.place = place
	medal.custom_minimum_size = Vector2(104, 104)
	medal.size = medal.custom_minimum_size
	line.add_child(medal)
	line.add_child(Hud.picture_of(CoinBar.COIN, 72))
	line.add_child(Ice.label("+%d" % int(result.get("coins", 0)), 66))
	paper.scale = Vector2.ONE * 0.4
	paper.resized.connect(func() -> void: paper.pivot_offset = paper.size / 2.0)
	paper.create_tween().tween_property(paper, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if result.get("best", false) and place <= 3:
		var sticker := Label.new()
		sticker.text = "SLIDE_RECORD"
		Hud.outlined(sticker, 60)
		sticker.add_theme_color_override("font_color", Color("#ffe14d"))
		sticker.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
		sticker.position += Vector2(200, 96)
		sticker.rotation = 0.14
		_area.add_child(sticker)
	var again := Button.new()
	again.name = "Again"
	again.text = "SLIDE_AGAIN"
	again.icon = load("res://assets/icons/play.svg")
	again.theme_type_variation = "BigButton"
	again.add_theme_font_size_override("font_size", 46)
	again.add_theme_constant_override("icon_max_width", 48)
	again.custom_minimum_size = Vector2(300, 104)
	again.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	again.grow_horizontal = Control.GROW_DIRECTION_BOTH
	again.grow_vertical = Control.GROW_DIRECTION_BEGIN
	again.pressed.connect(again_pressed.emit)
	_area.add_child(again)
	_bar.amount = -1
	_bar.coins_from(_root, from, int(result.get("coins", 0)))
