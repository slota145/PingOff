class_name FloeHud
extends CanvasLayer
## The screen of "the last one on the floe": choosing oneself and a friend, the thumbs and what one needs to know, the card at the end.

signal back_pressed
signal go_pressed
## Another penguin from the list, for oneself or as the friend.
signal chosen(friend: bool, species: String)
signal again_pressed
## 0 easy, 1 middling, 2 hard.
signal level_chosen(hard: int)
## last, team, solo or boss.
signal mode_chosen(mode: String)
## The arena for a short match.
signal map_chosen(map: String)
## From the shop with gliders.
signal glider_chosen(id: String)

const MODES: Array[String] = ["last", "team", "solo", "boss"]

const FACES: Array[String] = ["penguin_chick", "penguin_kaniek", "flock_walrus"]

var pad: FloePad
var status: FloeStatus
var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _names: Array[Label] = []
var _picks: Array[Control] = []
var _levels: Array[Button] = []
var _modes: Array[Button] = []
var _alone := false
## The king: no medal for a second place, he just fell asleep.
var sleeps := false
var _go: Button
var _glider: TextureRect
var _can_buy: Control
var _now: Array[String] = ["", ""]
var _window: Screen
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
	status = FloeStatus.new()
	status.hide()
	_area.add_child(status)
	pad = FloePad.new()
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
	_hint = Hud.picture_of(load(Hud.ART % "tool_hand"), 130)
	_hint.size = Vector2(130, 130)
	_hint.hide()
	_root.add_child(_hint)


func _make_choice() -> void:
	_choose = Control.new()
	_choose.set_anchors_preset(Control.PRESET_FULL_RECT)
	_choose.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_choose)
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var name_ := Label.new()
		Hud.outlined(name_, 52)
		name_.add_theme_constant_override("outline_size", 18)
		name_.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		name_.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		name_.size = Vector2(420, 70)
		name_.position = Vector2(side * 230 - 210, -262)
		_choose.add_child(name_)
		_names.append(name_)
		var pick := PenguinPicker.opener(_choose, Vector2(side * 230, -20), Vector2(side * 230 - 12, 160), open_list.bind(i == 1), Vector2(340, 300))
		pick.name = "Friend" if i == 1 else "Me"
		_picks.append(pick)
	_make_levels()
	_make_modes()
	_make_glider()
	var go := Button.new()
	_go = go
	go.name = "Go"
	go.text = "FLOE_GO" if Save.floe.mode == "last" else "FLOE_PLAY"
	go.icon = load("res://assets/icons/play.svg")
	go.theme_type_variation = "BigButton"
	go.add_theme_font_size_override("font_size", 46)
	go.add_theme_constant_override("icon_max_width", 48)
	go.custom_minimum_size = Vector2(290, 112)
	go.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	go.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	go.pressed.connect(go_pressed.emit)
	_choose.add_child(go)


## Three faces: a chick, Kaniek and a walrus; the harder, the more coins.
func _make_levels() -> void:
	var row := VBoxContainer.new()
	row.name = "Levels"
	row.add_theme_constant_override("separation", 10)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_choose.add_child(row)
	for i in 3:
		var one := Button.new()
		one.name = "Level%d" % i
		one.custom_minimum_size = Vector2(172, 148)
		one.focus_mode = Control.FOCUS_NONE
		row.add_child(one)
		var box := VBoxContainer.new()
		box.set_anchors_preset(Control.PRESET_FULL_RECT)
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.alignment = BoxContainer.ALIGNMENT_CENTER
		box.add_theme_constant_override("separation", 0)
		one.add_child(box)
		var face := Hud.picture_of(load(Hud.ART % FACES[i]), 66)
		face.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		box.add_child(face)
		var word := Ice.label("FLOE_HARD_%d" % i, 27)
		word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		box.add_child(word)
		var coins := HBoxContainer.new()
		coins.mouse_filter = Control.MOUSE_FILTER_IGNORE
		coins.alignment = BoxContainer.ALIGNMENT_CENTER
		coins.add_theme_constant_override("separation", 2)
		box.add_child(coins)
		for k in i + 1:
			coins.add_child(Hud.picture_of(CoinBar.COIN, 26))
		one.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			level_chosen.emit(i)
			_show_level(i))
		_levels.append(one)
	_show_level(Save.floe.hard)


func _show_level(hard: int) -> void:
	for i in 3:
		_levels[i].modulate = Color.WHITE if i == hard else Color(0.90, 0.94, 0.98, 0.92)
		_levels[i].theme_type_variation = "OrangeButton" if i == hard else ""


## Four round pictures on the right: the island, teams, everyone alone, all against the snowman king.
func _make_modes() -> void:
	var row := VBoxContainer.new()
	row.name = "Modes"
	row.add_theme_constant_override("separation", 4)
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	row.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	row.grow_vertical = Control.GROW_DIRECTION_BOTH
	row.offset_top = 2
	row.offset_bottom = 2
	_choose.add_child(row)
	for id in MODES:
		var one := Button.new()
		one.name = "Mode" + id.capitalize()
		one.custom_minimum_size = Vector2(184, 112)
		one.focus_mode = Control.FOCUS_NONE
		row.add_child(one)
		var box := VBoxContainer.new()
		box.set_anchors_preset(Control.PRESET_FULL_RECT)
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.alignment = BoxContainer.ALIGNMENT_CENTER
		box.add_theme_constant_override("separation", -4)
		one.add_child(box)
		var face := Hud.picture_of(load("res://assets/ui/floe_mode_%s.png" % id), 62)
		face.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		box.add_child(face)
		var word := Ice.label("FLOE_MODE_" + id.to_upper(), 24)
		word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		box.add_child(word)
		one.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			mode_chosen.emit(id)
			_show_mode(id))
		_modes.append(one)
	_show_mode(Save.floe.mode)


func _show_mode(mode: String) -> void:
	for i in MODES.size():
		_modes[i].theme_type_variation = "OrangeButton" if MODES[i] == mode else ""
	_alone = mode == "solo"
	if _go:
		_go.text = "FLOE_GO" if mode == "last" else "FLOE_PLAY"
	_fit_friend()


## Alone there is no friend to choose.
func _fit_friend() -> void:
	_names[1].visible = not _alone
	_picks[1].visible = not _alone and Save.penguins.size() > 1


## Big pictures of the three small arenas; one touch and off it goes.
func open_maps() -> void:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		return
	var window := FloeMaps.new()
	window.chosen.connect(map_chosen.emit)
	_window = window
	_root.add_child(window)


## What one glides down with, next to one's own penguin: opens the shop. A coin on it: there is enough for a new one.
func _make_glider() -> void:
	var button := Button.new()
	button.name = "Glider"
	button.focus_mode = Control.FOCUS_NONE
	button.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	button.size = Vector2(132, 132)
	button.position = Vector2(-160, 94)
	Ice.card(button)
	_glider = Hud.picture_of(null, 100)
	_glider.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_glider.offset_left = 15
	_glider.offset_right = -15
	_glider.offset_top = 15
	_glider.offset_bottom = -15
	button.add_child(_glider)
	_can_buy = Hud.picture_of(CoinBar.COIN, 50)
	_can_buy.size = Vector2(50, 50)
	_can_buy.position = Vector2(98, -14)
	_can_buy.pivot_offset = Vector2(25, 25)
	button.add_child(_can_buy)
	var breath := _can_buy.create_tween().set_loops()
	breath.tween_property(_can_buy, "scale", Vector2.ONE * 1.2, 0.5).set_trans(Tween.TRANS_SINE)
	breath.tween_property(_can_buy, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_SINE)
	button.pressed.connect(open_gliders)
	_choose.add_child(button)
	_show_glider()


func _show_glider() -> void:
	_glider.texture = load(Hud.ART % Save.floe.glider)
	_can_buy.visible = Catalog.GLIDERS.keys().any(func(id: String) -> bool: return not Save.has_glider(id) and Save.coins >= Catalog.GLIDERS[id])


func open_gliders() -> void:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		return
	Sounds.play(self, "click", -8.0)
	var window := FloeGliders.new()
	window.chosen.connect(func(id: String) -> void:
		_show_glider()
		glider_chosen.emit(id))
	_window = window
	_root.add_child(window)


func open_list(friend: bool) -> void:
	if is_instance_valid(_window):
		return
	var list := PenguinPicker.new()
	list.now = _now[int(friend)]
	list.chosen.connect(func(species: String) -> void: chosen.emit(friend, species))
	_window = list
	_root.add_child(list)


## The phone's back button closes the list first.
func close_window() -> bool:
	if not is_instance_valid(_window) or _window.is_queued_for_deletion():
		return false
	_window.go_back()
	return true


func show_choice(me: String, friend: String) -> void:
	_now = [me, friend]
	for pick in _picks:
		pick.visible = Save.penguins.size() > 1
	_names[0].text = "NAME_" + me.to_upper()
	_names[1].text = "NAME_" + friend.to_upper()
	_fit_friend()


func names_shown(on: bool) -> void:
	_names[0].self_modulate.a = 1.0 if on else 0.0
	_names[1].self_modulate.a = 1.0 if on else 0.0


func set_running(game: FloeRound, camera: Camera3D) -> void:
	_choose.hide()
	_bar.hide()
	status.set_up(game, camera)
	status.show()
	pad.plain = not game is FloeMatch
	pad.show()


## The hand shows what to do: jump, stick, throw or nothing.
func hint(what: String) -> void:
	_hinting = what
	_hint.visible = what != ""


func _process(delta: float) -> void:
	_time += delta
	if _hint.visible:
		var at := pad.jump_at()
		match _hinting:
			"stick":
				at = Vector2(170, pad.size.y - 160) + Vector2.from_angle(_time * 3.0) * 60.0
			"throw":
				at = pad.throw_at()
			"swap":
				at = pad.swap_at()
		_hint.position = pad.get_global_transform_with_canvas() * at + Vector2(-20, 8 + (26.0 * absf(sin(_time * 4.5)) if _hinting != "stick" else 0.0))


func shout(text: String, color: Color, big := false) -> void:
	var word := Label.new()
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(word, 130 if big else 72)
	word.add_theme_constant_override("outline_size", 36 if big else 22)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(1200, 220)
	word.pivot_offset = word.size / 2.0
	word.position = _root.size * Vector2(0.5, 0.27) - word.size / 2.0
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(0.9)
	pop.tween_property(word, "modulate:a", 0.0, 0.25)
	pop.tween_callback(word.queue_free)


## points: of both teams, one's own first (or nothing).
func show_card(place: int, result: Dictionary, points: Array[int], from: Vector2) -> void:
	pad.hide()
	status.hide()
	hint("")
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
	line.add_theme_constant_override("separation", 22)
	paper.add_child(line)
	if place == 1:
		line.add_child(Hud.picture_of(load("res://assets/ui/floe_crown.png"), 104))
	elif sleeps:
		line.add_child(Hud.picture_of(load("res://assets/ui/floe_mode_boss.png"), 104))
	elif points.is_empty():
		var medal := RaceMedal.new()
		medal.place = place
		medal.custom_minimum_size = Vector2(104, 104)
		medal.size = medal.custom_minimum_size
		line.add_child(medal)
	for i in points.size():
		var number := Ice.label(str(points[i]), 82)
		number.name = "Points%d" % i
		number.add_theme_color_override("font_color", FloeScenery.TEAMS[i].darkened(0.12))
		line.add_child(number)
		if i == 0:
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
