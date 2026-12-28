class_name FloeHud
extends CanvasLayer
## The screen of "the last one on the floe": choosing oneself and a friend, the thumbs and what one needs to know, the card at the end.

signal back_pressed
signal go_pressed
## Another penguin from the list, for oneself (0) or as a friend.
signal chosen(which: int, species: String)
## Two or three in a team.
signal pals_chosen(count: int)
signal again_pressed
## 0 easy, 1 middling, 2 hard.
signal level_chosen(hard: int)
## last, team, solo or boss.
signal mode_chosen(mode: String)
## The arena for a short match.
signal map_chosen(map: String)
## From the wardrobe: glider, gun, smoke, dance or shout.
signal look_chosen(slot: String, id: String)
signal trail_pressed

const MODES: Array[String] = ["last", "team", "solo", "boss"]

const FACES: Array[String] = ["penguin_chick", "penguin_kaniek", "flock_walrus"]

var pad: FloePad
var status: FloeStatus
var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
## The plates with the names, and where they are.
var _names: Array[Button] = []
var _places: Array[float] = []
var _picks: Array[Control] = []
## The two tiles at the bottom: {button, face, word, marks}.
var _mode := {}
var _level := {}
var _playing := "last"
## The king: no medal for a second place, he just fell asleep.
var sleeps := false
var _go: Button
var _glider: TextureRect
var _can_buy: Control
var _now: Array[String] = []
var _pals: Dictionary[int, Button] = {}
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


## At the top the snowy trail with its tasks, in the middle the penguins with their names (a tap: another one), at the bottom what one plays,
## how hard, and off it goes. Everything else is behind one of these buttons.
func _make_choice() -> void:
	_choose = Control.new()
	_choose.set_anchors_preset(Control.PRESET_FULL_RECT)
	_choose.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_choose)
	for i in 3:
		_make_pick(i)
	_make_pals()
	_make_glider()
	_make_trail()
	var row := HBoxContainer.new()
	row.name = "Bottom"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 18)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_choose.add_child(row)
	_make_mode(row)
	_make_level(row)
	var go := Button.new()
	_go = go
	go.name = "Go"
	go.icon = load("res://assets/icons/play.svg")
	go.theme_type_variation = "BigButton"
	go.add_theme_font_size_override("font_size", 50)
	go.add_theme_constant_override("icon_max_width", 52)
	go.custom_minimum_size = Vector2(390, 124)
	go.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	go.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	go.pressed.connect(go_pressed.emit)
	_choose.add_child(go)
	_show_mode(Save.floe.mode)
	_show_level(Save.floe.hard)


## The penguin itself and the plate with its name under it open the list.
func _make_pick(i: int) -> void:
	var pick := Control.new()
	pick.name = ["Me", "Friend", "Friend2"][i]
	pick.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_choose.add_child(pick)
	pick.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_picks.append(pick)
	var many := Save.penguins.size() > 1
	var body := Button.new()
	body.name = "Body"
	body.flat = true
	body.focus_mode = Control.FOCUS_NONE
	for state: String in ["normal", "hover", "pressed", "focus"]:
		body.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	body.size = Vector2(230, 290)
	body.position = Vector2(-115, -180)
	body.visible = many
	body.pressed.connect(open_list.bind(i))
	pick.add_child(body)
	var plate := Button.new()
	plate.name = "List"
	plate.focus_mode = Control.FOCUS_NONE
	plate.add_theme_constant_override("icon_max_width", 46)
	plate.add_theme_constant_override("h_separation", 8)
	for state: String in ["normal", "hover", "pressed"]:
		plate.add_theme_stylebox_override(state, Ice.wide("plate", Color.WHITE if state != "pressed" else Color(0.86, 0.88, 0.92), 24.0))
	if many:
		plate.icon = load(Hud.ART % "button_album")
		plate.pressed.connect(open_list.bind(i))
	else:
		plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pick.add_child(plate)
	_names.append(plate)


## A wide tile at the bottom: a picture, a word, and under it a row of little marks: so many there are to choose from.
func _tile(row: Control, id: String, picture: Texture2D, press: Callable) -> Dictionary:
	var one := Button.new()
	one.name = id
	one.custom_minimum_size = Vector2(326, 124)
	one.focus_mode = Control.FOCUS_NONE
	row.add_child(one)
	var line := HBoxContainer.new()
	line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	line.offset_left = 20
	line.offset_right = -20
	line.offset_top = 16
	line.offset_bottom = -8
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_theme_constant_override("separation", 10)
	one.add_child(line)
	var face := Hud.picture_of(picture, 88)
	face.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	line.add_child(face)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 0)
	line.add_child(box)
	var word := Ice.label("", 33)
	box.add_child(word)
	var marks := HBoxContainer.new()
	marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	marks.alignment = BoxContainer.ALIGNMENT_CENTER
	marks.add_theme_constant_override("separation", 6)
	box.add_child(marks)
	one.pressed.connect(press)
	return {"button": one, "face": face, "word": word, "marks": marks}


## What one plays; a tap opens the four big pictures.
func _make_mode(row: Control) -> void:
	_mode = _tile(row, "Mode", null, open_modes)
	for id in MODES:
		var dot := Panel.new()
		dot.custom_minimum_size = Vector2(16, 16)
		dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		(_mode.marks as Control).add_child(dot)


func _show_mode(mode: String) -> void:
	(_mode.face as TextureRect).texture = load("res://assets/ui/floe_mode_%s.png" % mode)
	(_mode.word as Label).text = "FLOE_MODE_" + mode.to_upper()
	for i in MODES.size():
		var look := StyleBoxFlat.new()
		look.bg_color = Ice.ORANGE if MODES[i] == mode else Color(1, 1, 1, 0.85)
		look.set_corner_radius_all(8)
		((_mode.marks as Control).get_child(i) as Panel).add_theme_stylebox_override("panel", look)
	_playing = mode
	_go.text = "FLOE_GO" if mode == "last" else "FLOE_PLAY"
	_fit()


## A chick, Kaniek or a walrus; every tap is the next one. The harder, the more coins.
func _make_level(row: Control) -> void:
	_level = _tile(row, "Level", null, func() -> void:
		var hard := posmod(int(Save.floe.hard) + 1, 3)
		Sounds.play(self, "click", -8.0, [0.9, 1.0, 1.15][hard])
		level_chosen.emit(hard)
		_show_level(hard)
		var face: Control = _level.face
		face.pivot_offset = face.size / 2.0
		face.scale = Vector2.ONE * 0.6
		face.create_tween().tween_property(face, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
	for i in 3:
		(_level.marks as Control).add_child(Hud.picture_of(CoinBar.COIN, 34))


func _show_level(hard: int) -> void:
	(_level.face as TextureRect).texture = load(Hud.ART % FACES[hard])
	(_level.word as Label).text = "FLOE_HARD_%d" % hard
	for i in 3:
		((_level.marks as Control).get_child(i) as Control).modulate = Color.WHITE if i <= hard else Color(0.35, 0.5, 0.68, 0.35)


## On the island a third penguin may come along: its shadow with a plus stands there; and it may go home again.
func _make_pals() -> void:
	for count: int in FloeRound.TEAMS:
		var one := Button.new()
		one.name = "Pals%d" % count
		one.focus_mode = Control.FOCUS_NONE
		_choose.add_child(one)
		one.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		var picture := Hud.picture_of(load("res://assets/ui/floe_%s.png" % ("less" if count == 2 else "more")), 0)
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		one.add_child(picture)
		for state: String in ["normal", "hover", "pressed", "focus"]:
			one.add_theme_stylebox_override(state, StyleBoxEmpty.new())
		one.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			pals_chosen.emit(count))
		_pals[count] = one


## Everybody of the team has a plate under the feet. Alone there is no friend.
func _fit() -> void:
	var count := _now.size()
	var wide := 250.0 if count == 3 else 310.0
	for i in 3:
		_picks[i].visible = i < count
		if i >= count:
			continue
		_picks[i].offset_left = _places[i]
		_picks[i].offset_right = _places[i]
		_names[i].text = "NAME_" + _now[i].to_upper()
		_names[i].add_theme_font_size_override("font_size", 28 if count == 3 else 36)
		_names[i].add_theme_constant_override("icon_max_width", 36 if count == 3 else 46)
		_names[i].size = Vector2(wide, 78)
		_names[i].position = Vector2(-wide / 2.0, 118)
	var island := _playing == "last"
	_pals[3].visible = island and count == 2
	_pals[2].visible = island and count == 3
	if count > 1:
		_put(_pals[3], Vector2(_places[1] + 268.0, 0), Vector2(150, 200))
		_put(_pals[2], Vector2(_places[-1] + 166.0, 157), Vector2(70, 70))


func _put(what: Control, middle: Vector2, big: Vector2) -> void:
	what.offset_left = middle.x - big.x / 2.0
	what.offset_right = middle.x + big.x / 2.0
	what.offset_top = middle.y - big.y / 2.0
	what.offset_bottom = middle.y + big.y / 2.0


## The four ways to play, one big picture each.
func open_modes() -> void:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		return
	Sounds.play(self, "click", -8.0)
	var window := FloeModes.new()
	window.now = _playing
	window.chosen.connect(func(mode: String) -> void:
		mode_chosen.emit(mode)
		_show_mode(mode))
	_window = window
	_root.add_child(window)


## Big pictures of the three small arenas; one touch and off it goes.
func open_maps() -> void:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		return
	var window := FloeMaps.new()
	window.chosen.connect(map_chosen.emit)
	_window = window
	_root.add_child(window)


## The wardrobe on the left, with a picture of what one wears now. A coin on it: there is enough for a new one.
func _make_glider() -> void:
	var button := Button.new()
	button.name = "Glider"
	button.focus_mode = Control.FOCUS_NONE
	button.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	button.size = Vector2(156, 176)
	button.position.y -= 88.0 + 20.0
	Ice.card(button)
	_glider = Hud.picture_of(null, 100)
	_glider.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_glider.offset_left = 18
	_glider.offset_right = -18
	_glider.offset_top = 18
	_glider.offset_bottom = -50
	button.add_child(_glider)
	_caption(button, "FLOE_CLOSET")
	_can_buy = Hud.picture_of(CoinBar.COIN, 50)
	_can_buy.size = Vector2(50, 50)
	_can_buy.position = Vector2(120, -14)
	_can_buy.pivot_offset = Vector2(25, 25)
	button.add_child(_can_buy)
	var breath := _can_buy.create_tween().set_loops()
	breath.tween_property(_can_buy, "scale", Vector2.ONE * 1.2, 0.5).set_trans(Tween.TRANS_SINE)
	breath.tween_property(_can_buy, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_SINE)
	button.pressed.connect(open_closet)
	_choose.add_child(button)
	_show_glider()


## A word at the bottom of a card.
func _caption(card: Control, text: String) -> void:
	var word := Ice.label(text, 28)
	word.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	word.offset_top = -52
	word.offset_bottom = -12
	card.add_child(word)


func _show_glider() -> void:
	_glider.texture = load(Hud.ART % (Save.floe.gun if Save.floe.gun else Save.floe.glider))
	_can_buy.visible = Catalog.GLIDERS.keys().any(func(id: String) -> bool: return Catalog.GLIDERS[id] > 0 and not Save.has_glider(id) and Save.coins >= Catalog.GLIDERS[id])


## The three tasks and the way to the snowy trail; new footprints wait there: a badge.
func _make_trail() -> void:
	var row := HBoxContainer.new()
	row.name = "TrailRow"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 18)
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_choose.add_child(row)
	var button := Button.new()
	button.name = "Trail"
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size = Vector2(156, 134)
	button.size = button.custom_minimum_size
	Ice.card(button, Ice.SKY)
	var picture := Hud.picture_of(load(Hud.ART % "trail_path"), 0)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side: String in ["left", "top"]:
		picture.set("offset_" + side, 8)
	for side: String in ["right", "bottom"]:
		picture.set("offset_" + side, -8)
	picture.offset_top = 14
	picture.offset_bottom = -46
	button.add_child(picture)
	_caption(button, "FLOE_TRAIL")
	button.pressed.connect(trail_pressed.emit)
	row.add_child(button)
	Ice.show_badge(Ice.badge(button), Save.floe.seen < Save.floe.steps, false)
	row.add_child(FloeTasks.new())


func open_closet() -> void:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		return
	Sounds.play(self, "click", -8.0)
	var window := FloeCloset.new()
	window.chosen.connect(func(slot: String, id: String) -> void:
		_show_glider()
		look_chosen.emit(slot, id))
	window.trail_pressed.connect(trail_pressed.emit)
	_window = window
	_root.add_child(window)


func open_list(which: int) -> void:
	if is_instance_valid(_window):
		return
	var list := PenguinPicker.new()
	list.now = _now[which]
	list.chosen.connect(func(species: String) -> void: chosen.emit(which, species))
	_window = list
	_root.add_child(list)


## The phone's back button closes the list first.
func close_window() -> bool:
	if not is_instance_valid(_window) or _window.is_queued_for_deletion():
		return false
	_window.go_back()
	return true


## places: where everybody stands, from the middle of the screen.
func show_choice(team: Array[String], places: Array[float]) -> void:
	_now = team
	_places = places
	_fit()


## Not while the penguin shows something and the camera steps back.
func names_shown(on: bool) -> void:
	for one: Control in _names + _pals.values():
		one.modulate.a = 1.0 if on else 0.0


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
			"ride":
				at = pad.ride_at()
			"slide":
				at = pad.slide_at()
		_hint.position = pad.get_global_transform_with_canvas() * at + Vector2(-20, 8 + (26.0 * absf(sin(_time * 4.5)) if _hinting != "stick" else 0.0))


func task(one: Dictionary) -> void:
	if not one.is_empty():
		FloeTasks.pop(_area, one)


var _word: Label


func shout(text: String, color: Color, big := false) -> void:
	if is_instance_valid(_word):  # one after another, not one over another
		_word.queue_free()
	var word := Label.new()
	_word = null if big else word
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
	var rows := VBoxContainer.new()
	rows.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rows.add_theme_constant_override("separation", 2)
	paper.add_child(rows)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 22)
	rows.add_child(line)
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
	var steps := HBoxContainer.new()
	steps.name = "Steps"
	steps.mouse_filter = Control.MOUSE_FILTER_IGNORE
	steps.alignment = BoxContainer.ALIGNMENT_CENTER
	steps.add_theme_constant_override("separation", 6)
	rows.add_child(steps)
	for id: String in result.get("tasks", []):  # what has been done, and a step for each
		steps.add_child(Hud.picture_of(FloeTasks.art(id), 58))
	for i in int(result.get("steps", 0)):
		var foot := Hud.picture_of(load(Hud.ART % "trail_foot"), 62)
		steps.add_child(foot)
		foot.pivot_offset = Vector2(31, 31)
		foot.scale = Vector2.ZERO
		var come := foot.create_tween()
		come.tween_interval(0.5 + 0.22 * i)
		come.tween_callback(func() -> void: Sounds.play(foot, "bubble_pop", -8.0, 1.0 + 0.1 * i))
		come.tween_property(foot, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	paper.scale = Vector2.ONE * 0.4
	paper.resized.connect(func() -> void: paper.pivot_offset = paper.size / 2.0)
	paper.create_tween().tween_property(paper, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var way := HBoxContainer.new()
	way.name = "Ways"
	way.mouse_filter = Control.MOUSE_FILTER_IGNORE
	way.add_theme_constant_override("separation", 40)
	way.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	way.grow_horizontal = Control.GROW_DIRECTION_BOTH
	way.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_area.add_child(way)
	var trail := Button.new()
	trail.name = "Trail"
	trail.text = "TRAIL_GO"
	trail.icon = load(Hud.ART % "trail_foot")
	trail.theme_type_variation = "BigButton"
	trail.add_theme_font_size_override("font_size", 46)
	trail.add_theme_constant_override("icon_max_width", 76)
	trail.custom_minimum_size = Vector2(330, 116)
	trail.pressed.connect(trail_pressed.emit)
	way.add_child(trail)
	var breath := trail.create_tween().set_loops()
	breath.tween_callback(func() -> void: trail.pivot_offset = trail.size / 2.0)
	breath.tween_property(trail, "scale", Vector2.ONE * 1.06, 0.5).set_trans(Tween.TRANS_SINE)
	breath.tween_property(trail, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_SINE)
	var again := Button.new()
	again.name = "Again"
	again.text = "SLIDE_AGAIN"
	again.icon = load("res://assets/icons/play.svg")
	again.add_theme_font_size_override("font_size", 38)
	again.add_theme_constant_override("icon_max_width", 40)
	again.custom_minimum_size = Vector2(270, 104)
	again.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	again.pressed.connect(again_pressed.emit)
	way.add_child(again)
	_bar.amount = -1
	_bar.coins_from(_root, from, int(result.get("coins", 0)))
