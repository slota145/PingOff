class_name BattleSeason
extends Screen
## The season road of the snowball battle: the land painted by the author, sixteen stops with their rewards, the player's penguin walking from one to the next, the
## chest on the big place at the end. A ready stop shines and is taken by a tap. Every season lies in another land, always along the same line.

## Something was taken or put on.
signal changed

const SHEET := Vector2(1600, 900)
const PICTURE := "res://assets/ui/battle_season_%s.jpg"
const ART := "res://assets/ui/battle_%s.png"
## The middle of the road, on all four pictures, from the edge up to the big place.
const LINE: Array[Vector2] = [Vector2(70, 842), Vector2(150, 795), Vector2(250, 745), Vector2(350, 718), Vector2(470, 706), Vector2(600, 712), Vector2(705, 704), Vector2(785, 672), Vector2(824, 622),
	Vector2(792, 572), Vector2(700, 545), Vector2(590, 526), Vector2(480, 505), Vector2(402, 462), Vector2(396, 412), Vector2(450, 380), Vector2(560, 372), Vector2(655, 392), Vector2(755, 427), Vector2(865, 452),
	Vector2(985, 460), Vector2(1085, 442), Vector2(1155, 396), Vector2(1300, 262)]
const PLACE := Vector2(1300, 262)
## So much of the line lies between the start and the last stop before the chest.
const START := 120.0
const LAST := 2115.0
const STOP := 92.0

## Where the penguin stood when the road was open last: [season, steps].
static var stood: Array[int] = []

var species := "kaniek"
var _sheet: Control
var _pawn: Control
var _curve := Curve2D.new()
var _bar: CoinBar
var _closet: Button
var _window: Screen
var _chest: Button
var _glow: Control
var _time := 0.0
var _walking := false
var _backed := -1


static func picture_of(gives: Dictionary) -> Texture2D:
	if gives.has("egg"):
		return load("res://assets/ui/button_egg.png")
	if gives.has("look"):
		return load("res://assets/ui/%s.png" % Catalog.BATTLE_LOOKS[gives.look])
	if gives.has("frame"):
		return load(ART % ("frame_" + gives.frame))
	if gives.has("arena"):
		return load(ART % ("arena_%d" % gives.arena))
	if gives.has("chest"):
		return load(ART % "season_chest")
	return CoinBar.COIN


## The face of a penguin in its frame ("" = only the face).
static func portrait(who: String, frame: String, big: float) -> Control:
	var out := Control.new()
	out.custom_minimum_size = Vector2(big, big)
	out.size = out.custom_minimum_size
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var side := big * (0.56 if frame != "" else 0.86)
	if frame != "":
		var back := ColorRect.new()
		back.color = Color("#bfe6ff")
		back.size = Vector2.ONE * big * 0.52
		back.position = Vector2.ONE * big * 0.24
		back.mouse_filter = Control.MOUSE_FILTER_IGNORE
		out.add_child(back)
	var face := Hud.picture_of(load(Hud.ART % ("penguin_" + who)), side)
	face.size = Vector2(side, side)
	face.position = Vector2.ONE * (big - side) / 2.0
	out.add_child(face)
	if frame != "":
		var over_ := Hud.picture_of(load(ART % ("frame_" + frame)), big)
		over_.size = Vector2(big, big)
		out.add_child(over_)
	return out


func _ready() -> void:
	name = "Season"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	get_viewport().disable_3d = true  # the map covers everything: the phone may rest
	for i in LINE.size():
		var way := (LINE[mini(i + 1, LINE.size() - 1)] - LINE[maxi(i - 1, 0)]) / 6.0
		_curve.add_point(LINE[i], -way, way)
	_sheet = Control.new()
	_sheet.name = "Sheet"
	_sheet.size = SHEET
	_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_sheet)
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)
	_bar = CoinBar.new()
	area.add_child(_bar)
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(go_back)
	area.add_child(home)
	_put_medals(area)
	_closet = Button.new()
	_closet.name = "Closet"
	_closet.focus_mode = Control.FOCUS_NONE
	_closet.size = Vector2(190, 190)
	Ice.card(_closet, Ice.PAPER, Color.TRANSPARENT)
	_closet.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_closet.position = Vector2(-190, -190)
	_closet.size = Vector2(190, 190)
	_closet.pressed.connect(open_closet)
	area.add_child(_closet)
	resized.connect(_fit)
	_fit()
	_build()


func _exit_tree() -> void:
	get_viewport().disable_3d = false


func _fit() -> void:
	var big := maxf(size.x / SHEET.x, size.y / SHEET.y)
	_sheet.scale = Vector2.ONE * big
	_sheet.position = (size - SHEET * big) * Vector2(0.5, 0.68)  # rather the sky than the road


## The medals of finished seasons, one for each land; how many times is written on it.
func _put_medals(area: Control) -> void:
	var old := area.get_node_or_null("Medals")
	if old:
		area.remove_child(old)
		old.queue_free()
	var row := HBoxContainer.new()
	row.name = "Medals"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 2)
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	area.add_child(row)
	for land in Catalog.BATTLE_LANDS:
		var many := Save.season_medals(land)
		var medal := Hud.picture_of(load(ART % ("medal_" + land)), 88)
		medal.name = land
		if many == 0:  # a shadow: here belongs something
			medal.modulate = Color(0.12, 0.2, 0.36, 0.35)
		elif many > 1:
			var count := Label.new()
			count.text = "×%d" % many
			Hud.outlined(count, 32)
			count.position = Vector2(46, 48)
			medal.add_child(count)
		row.add_child(medal)


# --- the land ---

func _build() -> void:
	for old in _sheet.get_children():
		_sheet.remove_child(old)
		old.queue_free()
	var picture := TextureRect.new()
	picture.texture = load(PICTURE % Catalog.battle_land(Save.battle.season))
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.size = SHEET
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sheet.add_child(picture)
	_glow = Control.new()
	_glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_glow.draw.connect(_draw_glow)
	_sheet.add_child(_glow)
	for stop in Catalog.BATTLE_STOPS.size() - 1:
		_put_stop(stop)
	_put_chest()
	var from: int = stood[1] if stood.size() == 2 and stood[0] == int(Save.battle.season) else int(Save.battle.steps)
	stood = [int(Save.battle.season), int(Save.battle.steps)]
	_pawn = Control.new()
	_pawn.name = "Pawn"
	_pawn.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sheet.add_child(_pawn)
	var shade := Hud.picture_of(load("res://assets/ui/penguin_%s.png" % species), 108)
	shade.size = Vector2(108, 108)
	shade.position = Vector2(-54, -100)
	_pawn.add_child(shade)
	_place_pawn(_along(from))
	if from < int(Save.battle.steps):
		_walk(from, Save.battle.steps)
	_refresh()


static func spot(stop: int) -> float:
	return lerpf(START, LAST, stop / float(Catalog.BATTLE_STOPS.size() - 2))


## Where on the line a number of steps leads to.
func _along(steps: float) -> float:
	var last := Catalog.BATTLE_STOPS.size() - 1
	var from := 0.0
	var at := 26.0
	for stop in last:
		var to := float(Catalog.battle_far(stop))
		if steps < to:
			return lerpf(at, spot(stop), (steps - from) / (to - from))
		from = to
		at = spot(stop)
	return lerpf(at, _curve.get_baked_length() - 100.0, clampf((steps - from) / Catalog.BATTLE_STOPS[last], 0.0, 1.0))


func _place_pawn(at: float) -> void:
	_pawn.position = _curve.sample_baked(at) + Vector2(0, 6)


func _walk(from: int, to: int) -> void:
	_walking = true
	var a := _along(from)
	var b := _along(to)
	var go := _pawn.create_tween()
	go.tween_interval(0.35)
	go.tween_method(_place_pawn, a, b, clampf((b - a) / 170.0, 0.7, 2.6)).set_trans(Tween.TRANS_SINE)
	go.tween_callback(func() -> void:
		_walking = false
		_pawn.rotation = 0.0
		Sounds.play(self, "coo", -8.0))
	for i in int(clampf((b - a) / 170.0, 0.7, 2.6) / 0.24):
		_pawn.create_tween().tween_callback(Sounds.play.bind(self, "snow_step", -14.0, 1.1)).set_delay(0.4 + 0.24 * i)


func _put_stop(stop: int) -> void:
	var gives := Save.season_stop(stop)
	var ready_ := Save.season_ready(stop)
	var got: bool = stop in Save.battle.taken
	var button := Button.new()
	button.name = "Stop%d" % stop
	button.focus_mode = Control.FOCUS_NONE
	for state: String in ["normal", "hover", "pressed", "disabled", "focus"]:
		button.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	button.size = Vector2(STOP, STOP)
	button.pivot_offset = button.size / 2.0
	button.position = _curve.sample_baked(spot(stop)) - button.size / 2.0
	var plate := Hud.picture_of(load(ART % ("season_stop_gold" if ready_ or got else "season_stop")), STOP)
	plate.name = "Plate"
	plate.size = button.size
	button.add_child(plate)
	var big := 84.0 if gives.has("frame") else 66.0 if gives.has("egg") or gives.has("arena") else 58.0
	var picture := Hud.picture_of(picture_of(gives) if not gives.has("arena") else load("res://assets/ui/button_map.png") as Texture2D, big)
	picture.name = "Picture"
	picture.size = Vector2(big, big)
	picture.position = (button.size - picture.size) / 2.0 - Vector2(0, 2)
	button.add_child(picture)
	if gives.has("coins"):
		var count := Label.new()
		count.text = str(gives.coins)
		Hud.outlined(count, 26)
		count.size = Vector2(STOP, 34)
		count.position = Vector2(0, STOP - 38)
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		button.add_child(count)
	if got:
		plate.modulate = Color(0.86, 0.90, 0.94)
		picture.modulate = Color(1, 1, 1, 0.55)
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 46)
		tick.size = Vector2(46, 46)
		tick.position = Vector2(STOP - 44, -4)
		button.add_child(tick)
	if ready_:
		var beat := button.create_tween().set_loops()
		beat.tween_property(button, "scale", Vector2.ONE * 1.13, 0.4).set_trans(Tween.TRANS_SINE)
		beat.tween_property(button, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_SINE)
	button.pressed.connect(take.bind(stop))
	_sheet.add_child(button)


func _put_chest() -> void:
	_chest = Button.new()
	_chest.name = "Chest"
	_chest.focus_mode = Control.FOCUS_NONE
	for state: String in ["normal", "hover", "pressed", "disabled", "focus"]:
		_chest.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	_chest.size = Vector2(190, 190)
	_chest.pivot_offset = Vector2(95, 170)
	_chest.position = PLACE - Vector2(95, 128)
	var picture := Hud.picture_of(load(ART % "season_chest"), 190)
	picture.size = _chest.size
	_chest.add_child(picture)
	_chest.pressed.connect(open_chest)
	_sheet.add_child(_chest)
	if Save.season_ready(Catalog.BATTLE_STOPS.size() - 1):
		var hop := _chest.create_tween().set_loops()
		hop.tween_property(_chest, "rotation", 0.07, 0.09)
		hop.tween_property(_chest, "rotation", -0.07, 0.12)
		hop.tween_property(_chest, "rotation", 0.0, 0.09)
		hop.tween_interval(0.5)


func _draw_glow() -> void:
	var last := Catalog.BATTLE_STOPS.size() - 1
	for stop in last:
		if Save.season_ready(stop):
			_glow.draw_circle(_curve.sample_baked(spot(stop)), 62.0 + 7.0 * sin(_time * 6.0), Color(1.0, 0.86, 0.3, 0.55), true, -1.0, true)
	if Save.season_ready(last):
		for i in 12:
			var a := i * TAU / 12.0 + _time * 0.4
			_glow.draw_colored_polygon(PackedVector2Array([PLACE - Vector2(0, 30), PLACE - Vector2(0, 30) + Vector2.from_angle(a - 0.12) * 210.0, PLACE - Vector2(0, 30) + Vector2.from_angle(a + 0.12) * 210.0]), Color(1.0, 0.88, 0.35, 0.42))


func _process(delta: float) -> void:
	_time += delta
	_glow.queue_redraw()
	if _walking:  # a waddle
		_pawn.rotation = 0.16 * sin(_time * 13.0)
	else:
		_pawn.get_child(0).position.y = -100.0 - 3.0 * absf(sin(_time * 2.4))


func _refresh() -> void:
	for old in _closet.get_children():
		_closet.remove_child(old)
		old.queue_free()
	var face := portrait(species, Save.battle.frame, 176 if Save.battle.frame != "" else 142)
	face.position = Vector2(7, 7) if Save.battle.frame != "" else Vector2(24, 20)
	_closet.add_child(face)
	var ball := Hud.picture_of(load("res://assets/ui/%s.png" % Catalog.BATTLE_LOOKS[Save.battle.look]) if Save.battle.look != "" else BattleHud.picture_of_style(species), 74)
	ball.size = Vector2(74, 74)
	ball.position = Vector2(110, 110)
	_closet.add_child(ball)


# --- taking ---

func _open_window() -> bool:
	return is_instance_valid(_window) and not _window.is_queued_for_deletion()


func take(stop: int) -> void:
	if _open_window():
		return
	var button: Button = _sheet.get_node("Stop%d" % stop)
	var gives := Save.season_take(stop)
	if gives.is_empty():
		if not stop in Save.battle.taken:
			Ice.shake(button)
		return
	Buzz.go(20)
	var middle := button.get_global_transform_with_canvas() * (button.size / 2.0)
	Sounds.play(self, "success", -6.0)
	_sheet.remove_child(button)
	button.queue_free()
	_put_stop(stop)
	_sheet.move_child(_sheet.get_node("Stop%d" % stop), 2)
	if gives.has("coins"):
		_bar.coins_from(self, middle, gives.coins)
	else:
		_show([gives])
	changed.emit()


## Things that have just been won, one after another, big in the middle.
func _show(things: Array) -> void:
	if things.is_empty() or not is_inside_tree():
		return
	var prize := BattlePrize.new()
	prize.gives = things[0]
	prize.species = species
	prize.done.connect(func(wear: bool) -> void:
		for kind: String in ["look", "frame"]:
			if wear and prize.gives.has(kind):
				Save.season_wear(kind, prize.gives[kind])
				Sounds.play(self, "dress", -6.0)
		_refresh()
		changed.emit()
		_show.call_deferred(things.slice(1)))
	_window = prize
	add_child(prize)


func open_chest() -> void:
	if _open_window():
		return
	if not Save.season_ready(Catalog.BATTLE_STOPS.size() - 1):
		Ice.shake(_chest)
		return
	var chest := BattleChest.new()
	chest.gives = Save.season_over()
	chest.done.connect(func() -> void:
		_put_medals(_bar.get_parent())
		_build()
		_bar.amount = -1
		changed.emit()
		_show(chest.gives.things))
	_bar.amount = -1
	_window = chest
	add_child(chest)
	changed.emit()


func open_closet() -> void:
	if _open_window():
		return
	Sounds.play(self, "click", -8.0)
	var closet := BattleCloset.new()
	closet.species = species
	closet.changed.connect(_refresh)
	_window = closet
	add_child(closet)


func go_back() -> void:
	if _backed == Engine.get_process_frames():  # the button of the phone tells the battle and this map
		return
	_backed = Engine.get_process_frames()
	if _open_window():
		_window.go_back()
		return
	queue_free()
