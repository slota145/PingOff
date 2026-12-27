class_name FootballHud
extends CanvasLayer
## The screen of the football: the team and the stadium before the match, goals, clock and thumbs in it, the card at the end.

signal back_pressed
signal go_pressed
## Another penguin from the list for this place in the team.
signal chosen(number: int, species: String)
signal field_chosen(id: String)
signal again_pressed

const TEAM: Array[Color] = [Color("#2f8bff"), Color("#ff4b40")]

var pad: FootballPad
var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _names: Array[Label] = []
var _picks: Array[Control] = []
var _now: Array[String] = ["", "", ""]
var _window: Screen
var _cards: Dictionary[String, Button] = {}
var _go: Button
var _price: PanelContainer
var _cup: HBoxContainer
var _run: Control
var _goals: Array[Label] = []
var _clock: Label
var _seconds := -1
var _hint: TextureRect
var _hinting := ""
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
	pad = FootballPad.new()
	pad.hide()
	_area.add_child(pad)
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


func _make_choice() -> void:
	_choose = Control.new()
	_choose.set_anchors_preset(Control.PRESET_FULL_RECT)
	_choose.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_choose)
	for i in 3:
		var x: float = [0.0, -384.0, 384.0][i]
		var name_ := Label.new()
		Hud.outlined(name_, 44)
		name_.add_theme_constant_override("outline_size", 16)
		name_.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		name_.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		name_.size = Vector2(300, 60)
		name_.position = Vector2(x - 150, -218)
		_choose.add_child(name_)
		_names.append(name_)
		var pick := PenguinPicker.opener(_choose, Vector2(x, -40), Vector2(x + 128, 86), open_list.bind(i), Vector2(250, 290))
		pick.name = "Pick%d" % i
		(pick.get_node("List") as Control).scale = Vector2.ONE * 0.8
		_picks.append(pick)
	_cup = HBoxContainer.new()  # wins towards the next cup
	_cup.name = "Cup"
	_cup.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cup.add_theme_constant_override("separation", 8)
	_cup.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_cup.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_choose.add_child(_cup)
	var row := HBoxContainer.new()
	row.name = "Fields"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 12)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_choose.add_child(row)
	for id: String in Catalog.FOOTBALL_FIELDS:
		var card := Button.new()
		card.name = id
		card.custom_minimum_size = Vector2(170, 124)
		card.pressed.connect(field_chosen.emit.bind(id))
		row.add_child(card)
		_cards[id] = card
	_go = Button.new()
	_go.name = "Go"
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
	var plate := PanelContainer.new()
	plate.name = "Score"
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var look := StyleBoxFlat.new()
	look.bg_color = Color(0.09, 0.22, 0.42, 0.72)
	look.set_corner_radius_all(34)
	look.content_margin_left = 10.0
	look.content_margin_right = 10.0
	look.content_margin_top = 6.0
	look.content_margin_bottom = 6.0
	plate.add_theme_stylebox_override("panel", look)
	plate.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	plate.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_run.add_child(plate)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_theme_constant_override("separation", 14)
	plate.add_child(line)
	for team in 2:
		var box := PanelContainer.new()
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var fill := StyleBoxFlat.new()
		fill.bg_color = TEAM[team]
		fill.set_corner_radius_all(26)
		fill.content_margin_left = 24.0
		fill.content_margin_right = 24.0
		box.add_theme_stylebox_override("panel", fill)
		var count := Label.new()
		count.text = "0"
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		count.custom_minimum_size = Vector2(44, 0)
		Hud.outlined(count, 58)
		box.add_child(count)
		_goals.append(count)
		if team == 1:
			_clock = Label.new()
			_clock.custom_minimum_size = Vector2(118, 0)
			_clock.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			_clock.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			Hud.outlined(_clock, 46)
			line.add_child(_clock)
		line.add_child(box)


# --- choosing ---

func open_list(number: int) -> void:
	if is_instance_valid(_window):
		return
	var list := PenguinPicker.new()
	list.now = _now[number]
	list.chosen.connect(func(species: String) -> void: chosen.emit(number, species))
	_window = list
	_root.add_child(list)


## The phone's back button closes the list first.
func close_window() -> bool:
	if not is_instance_valid(_window) or _window.is_queued_for_deletion():
		return false
	_window.go_back()
	return true


func show_choice(team: Array[String], field: String) -> void:
	_now = team.duplicate()
	for i in 3:
		_names[i].text = "NAME_" + team[i].to_upper()
		_picks[i].visible = Save.penguins.size() > 1
	for old in _cup.get_children():
		_cup.remove_child(old)
		old.queue_free()
	for i in Catalog.FOOTBALL_CUP:
		var ball := Hud.picture_of(load("res://assets/ui/football_super.png"), 74)
		ball.modulate = Color.WHITE if i < int(Save.football.cup) else Color(0.10, 0.20, 0.36, 0.5)
		_cup.add_child(ball)
	_cup.add_child(Hud.picture_of(load("res://assets/ui/football_cup.png"), 92))
	for id in _cards:
		_show_card_of(id, id == field)
	var open := Save.football_open(field)
	if is_instance_valid(_price):
		_price.queue_free()
	_go.text = "FOOTBALL_GO" if open else ""
	_go.icon = load("res://assets/icons/play.svg") if open else null
	if not open:
		_price = Ice.price(Catalog.FOOTBALL_FIELDS[field], Save.coins >= Catalog.FOOTBALL_FIELDS[field], 50)
		_price.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		_price.grow_horizontal = Control.GROW_DIRECTION_BOTH
		_price.grow_vertical = Control.GROW_DIRECTION_BOTH
		_go.add_child(_price)


func _show_card_of(id: String, now: bool) -> void:
	var card := _cards[id]
	for old in card.get_children():
		card.remove_child(old)
		old.queue_free()
	var look := Ice.card(card, Ice.SKY, Ice.ORANGE if now else Color.TRANSPARENT, now, false, 0.5)
	look.picture = load("res://assets/ui/football_field_%s.jpg" % id)
	(card.get_theme_stylebox("pressed") as IceBox).picture = look.picture
	if not Save.football_open(id):
		var lock := Hud.picture_of(load("res://assets/ui/lock.png"), 66)
		lock.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		lock.position = -Vector2(33, 33)
		card.add_child(lock)


func too_poor() -> void:
	Ice.shake(_go)
	_bar.shake()


# --- the match ---

func set_running() -> void:
	_choose.hide()
	_bar.hide()
	_run.show()
	pad.show()


## Only the score stays: somebody celebrates or charges a super shot.
func calm(on: bool) -> void:
	pad.visible = not on
	if on:
		hint("")


func show_match(game: FootballRound) -> void:
	for team in 2:
		if _goals[team].text != str(game.goals[team]):
			_goals[team].text = str(game.goals[team])
			var box := _goals[team].get_parent() as Control
			box.pivot_offset = box.size / 2.0
			box.create_tween().tween_property(box, "scale", Vector2.ONE, 0.6).from(Vector2.ONE * 1.8).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var seconds := ceili(game.left)
	if seconds != _seconds:
		_seconds = seconds
		_clock.text = "%d:%02d" % [seconds / 60, seconds % 60]
		_clock.add_theme_color_override("font_color", Color("#ffd84d") if seconds <= 10 else Color.WHITE)


## The hand shows what to do: stick, big or small button, or nothing.
func hint(what: String) -> void:
	_hinting = what
	_hint.visible = what != ""


func _process(delta: float) -> void:
	_time += delta
	if _hint.visible:
		var at := pad.big_at()
		match _hinting:
			"stick":
				at = Vector2(170, pad.size.y - 160) + Vector2.from_angle(_time * 3.0) * 60.0
			"small":
				at = pad.small_at()
		_hint.position = pad.get_global_transform_with_canvas() * at + Vector2(-20, 8 + (26.0 * absf(sin(_time * 4.5)) if _hinting != "stick" else 0.0))


func shout(text: String, color: Color, big := false, long := 0.9) -> void:
	var word := Label.new()
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(word, 170 if big else 76)
	word.add_theme_constant_override("outline_size", 44 if big else 24)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(1200, 260)
	word.pivot_offset = word.size / 2.0
	word.position = _root.size * Vector2(0.5, 0.29) - word.size / 2.0
	word.rotation = randf_range(-0.05, 0.05)
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(long)
	pop.tween_property(word, "modulate:a", 0.0, 0.25)
	pop.tween_callback(word.queue_free)


## What was in a gift pops up where it was opened.
func picked(what: String, at: Vector2) -> void:
	var mark := Hud.picture_of(load("res://assets/ui/football_%s.png" % what), 150)
	mark.size = Vector2(150, 150)
	mark.pivot_offset = mark.size / 2.0
	mark.position = at - mark.size / 2.0
	mark.scale = Vector2.ONE * 0.2
	_root.add_child(mark)
	var pop := mark.create_tween()
	pop.tween_property(mark, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.parallel().tween_property(mark, "position:y", mark.position.y - 70.0, 0.8).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	pop.tween_property(mark, "modulate:a", 0.0, 0.25)
	pop.tween_callback(mark.queue_free)


# --- the end ---

func show_card(goals: Array[int], result: Dictionary, from: Vector2) -> void:
	calm(true)
	_run.hide()
	_bar.show()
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
	line.add_theme_constant_override("separation", 20)
	paper.add_child(line)
	if result.get("cup", false):
		line.add_child(Hud.picture_of(load("res://assets/ui/football_cup.png"), 104))
	for team in 2:
		var count := Ice.label(str(goals[team]), 76)
		count.add_theme_color_override("font_color", TEAM[team])
		line.add_child(count)
		if team == 0:
			line.add_child(Ice.label(":", 66))
	line.add_child(Hud.picture_of(CoinBar.COIN, 72))
	line.add_child(Ice.label("+%d" % int(result.get("coins", 0)), 66))
	paper.scale = Vector2.ONE * 0.4
	paper.resized.connect(func() -> void: paper.pivot_offset = paper.size / 2.0)
	paper.create_tween().tween_property(paper, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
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
