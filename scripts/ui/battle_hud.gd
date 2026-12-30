class_name BattleHud
extends CanvasLayer
## The screen of the snowball battle: choosing the penguin (its battle level, medals, the season road), the round, the card at the end.

signal back_pressed
signal go_pressed
signal chosen(species: String)
signal again_pressed
signal change_pressed
signal upgrade_pressed
signal mode_chosen
## A tap on one of the three pictures of the penguin: "throw", "star" or "gadget". And: enough of it.
signal about_pressed(kind: String)
signal about_closed
## Other sparks or another dance: kind = spark or dance.
signal rank_chosen(kind: String)

const ATTACK := "res://assets/ui/attack_%s.png"
const POWER := "res://assets/ui/power_%s.png"
const GADGET := "res://assets/ui/gadget_%s.png"
## What the bought levels 2..5 bring, as pictures.
const GIFTS: Array[String] = ["res://assets/ui/throw_ball.png", "res://assets/ui/battle_heart.png", "res://assets/ui/battle_star.png", "res://assets/ui/throw_rainbow.png"]

var pad: BattlePad
var score: BattleScore
var marks: BattleMarks
var _root: Control
var _area: Control
var _bar: CoinBar
var _home: Control
var _choose: Control
var _pick: Control
var _now := ""
var _name: Label
## The level of the penguin: a tap shows what it has won and what comes.
var _rank: Button
var _fresh: Control
var _day: Control
var _count: Label
var _panel: PanelContainer
var _style: TextureRect
var _star: TextureRect
var _gadget: TextureRect
var _flakes: Array[TextureRect] = []
var _buy: Button
var _gift: TextureRect
var _hand: TextureRect
var _road: RoadBar
## The way to play and, for the big maps, where: buttons with pictures.
var _mode: Button
var _land: Button
var _card: Control
var _window: Screen
var about: BattleAbout
var _hint := false
var _hint_time := 0.0
var _hint_press := false
var _hint_moved := false
var _time := 0.0


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	marks = BattleMarks.new()
	marks.hide()
	_root.add_child(marks)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	pad = BattlePad.new()
	pad.hide()
	_area.add_child(pad)
	score = BattleScore.new()
	score.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	score.position.x -= BattleScore.WIDE / 2.0
	score.position.y = -12
	score.hide()
	_area.add_child(score)
	_bar = CoinBar.new()
	_area.add_child(_bar)
	var home := Hud.button_of("button_home", 104)
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)
	_home = home
	_make_choice()
	_hand = Hud.picture_of(load(Hud.ART % "tool_hand"), 150)
	_hand.size = Vector2(150, 150)
	_hand.hide()
	_root.add_child(_hand)


func _make_choice() -> void:
	_choose = Control.new()
	_choose.set_anchors_preset(Control.PRESET_FULL_RECT)
	_choose.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_choose)
	_name = Label.new()
	Hud.outlined(_name, 68)
	_name.add_theme_constant_override("outline_size", 22)
	_name.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_name.position.y = -14
	_name.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_choose.add_child(_name)
	var go := SlideHud._big_button("BATTLE_GO", "res://assets/icons/play.svg")
	go.name = "Go"
	go.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	go.grow_horizontal = Control.GROW_DIRECTION_BOTH
	go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	go.pressed.connect(go_pressed.emit)
	_choose.add_child(go)
	# how it throws, its star, its level and the button to raise it
	_panel = PanelContainer.new()
	_panel.name = "Panel"
	_panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var look := (_panel.get_theme_stylebox("panel") as StyleBoxFlat).duplicate() as StyleBoxFlat
	look.bg_color = Color(0.88, 0.95, 1.0, 0.94)
	for side in 4:
		look.set_content_margin(side, 16)
	_panel.add_theme_stylebox_override("panel", look)
	_choose.add_child(_panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	_panel.add_child(box)
	var both := HBoxContainer.new()
	both.alignment = BoxContainer.ALIGNMENT_CENTER
	both.add_theme_constant_override("separation", 8)
	box.add_child(both)
	_style = Hud.picture_of(null, 100)
	both.add_child(_style)
	_star = Hud.picture_of(null, 100)
	both.add_child(_star)
	_gadget = Hud.picture_of(null, 100)
	both.add_child(_gadget)
	var asks := {"throw": _style, "star": _star, "gadget": _gadget}
	for kind: String in asks:
		var ask := Ask.new()
		ask.name = "About" + kind.capitalize()
		ask.pressed.connect(func() -> void: about_pressed.emit(kind))
		(asks[kind] as Control).add_child(ask)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 2)
	box.add_child(row)
	for i in 5:
		var flake := Hud.picture_of(load("res://assets/icons/snowflake.svg"), 44)
		flake.pivot_offset = Vector2(22, 22)
		row.add_child(flake)
		_flakes.append(flake)
	_buy = Button.new()
	_buy.name = "Upgrade"
	_buy.theme_type_variation = "BigButton"
	_buy.add_theme_font_size_override("font_size", 42)
	_buy.icon = CoinBar.COIN
	_buy.add_theme_constant_override("icon_max_width", 46)
	_buy.custom_minimum_size = Vector2(286, 92)
	_buy.alignment = HORIZONTAL_ALIGNMENT_LEFT
	_buy.pressed.connect(upgrade_pressed.emit)
	box.add_child(_buy)
	_gift = Hud.picture_of(null, 66)
	_gift.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_gift.position = Vector2(-86, -36)
	_buy.add_child(_gift)
	var up := UpArrow.new()
	up.position = Vector2(40, 34)
	_gift.add_child(up)
	# all penguins
	_pick = PenguinPicker.opener(_choose, Vector2(0, 40), Vector2(190, 30), _open.bind("all"), Vector2(220, 320))
	_count = Label.new()
	Hud.outlined(_count, 36)
	_count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_count.size = Vector2(170, 50)
	_count.position = Vector2(-19, 118)
	_pick.get_node("List").add_child(_count)
	_road = RoadBar.new()
	_road.name = "Road"
	_road.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	_road.position = Vector2(4, 124)
	_road.pressed.connect(_open.bind("road"))
	_choose.add_child(_road)
	_mode = _picture_button("Mode", Vector2(-262, -196), Vector2(262, 196), "mode")
	_land = _picture_button("Land", Vector2(-262, -330), Vector2(262, 122), "land")
	_rank = rank_button(52.0)
	_rank.pressed.connect(_open.bind("rank"))
	_choose.add_child(_rank)
	Ice.badge(_rank)
	_fresh = Fresh.new()
	_choose.add_child(_fresh)
	_day = Day.new()
	_choose.add_child(_day)


func _picture_button(what: String, at: Vector2, big: Vector2, window: String) -> Button:
	var card := Button.new()
	card.name = what
	card.focus_mode = Control.FOCUS_NONE
	Ice.card(card, Ice.PAPER, Color.TRANSPARENT, false, false, 0.7)
	card.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	card.position = at
	card.size = big
	card.pressed.connect(func() -> void: _open(window))
	_choose.add_child(card)
	var word := Label.new()
	word.name = "Word"
	Hud.outlined(word, 34)
	word.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	word.grow_vertical = Control.GROW_DIRECTION_BEGIN
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.offset_bottom = 4
	card.add_child(word)
	return card


static func _show_picture(card: Button, file: String, text: String) -> void:
	for state: String in ["normal", "pressed"]:
		(card.get_theme_stylebox(state) as IceBox).picture = load(file)
	(card.get_node("Word") as Label).text = text
	card.queue_redraw()


func show_mode() -> void:
	var mode: String = Save.battle.mode
	_show_picture(_mode, BattleModes.PICTURE % mode, "BATTLE_MODE_" + mode.to_upper())
	_land.visible = Catalog.BATTLE_MODES[mode].has("teams")
	var land: String = Save.battle.land if Save.battle.land != "" else "surprise"
	_show_picture(_land, BattleLands.PICTURE % land, "")


func _process(delta: float) -> void:
	_time += delta
	if _choose.visible:
		var middle := _choose.size / 2.0
		_rank.position = Vector2(middle.x - 196, 66)
		_fresh.position = Vector2(middle.x + 104, 116)
		_day.position = Vector2(middle.x + 104, 196 if _fresh.visible else 116)
		_star.rotation = 0.12 * sin(_time * 4.0)
		_star.pivot_offset = _star.size / 2.0
	_hint_time += delta
	_hand.visible = _hint
	if _hint:
		_show_hand()


# --- choosing ---

func show_choice(species: String, others: bool) -> void:
	_card_away()
	_about_away()
	_home.show()
	_choose.show()
	pad.hide()
	score.hide()
	marks.hide()
	hint(false, false, false)
	_bar.show()
	_bar.amount = -1
	_name.text = "NAME_" + species.to_upper()
	_now = species
	_pick.visible = others
	var one := Save.battle_of(species)
	(_rank.get_node("Rank") as BattleRankBadge).show_rank(Save.battle_rank(species))
	Ice.show_badge(_rank.get_node("Badge"), Save.battle_news(species), false)
	_fresh.visible = int(one[0]) == 0
	var day := Save.battle_day()
	_day.visible = day.who == species and int(day.left) > 0
	_style.texture = picture_of_style(species)
	_star.texture = picture_of_power(species)
	_gadget.texture = load(GADGET % species)
	for i in 5:
		_flakes[i].modulate = Color.WHITE if i < int(one[2]) else Color(0.35, 0.5, 0.7, 0.35)
	var price := Save.battle_price(species)
	_buy.visible = price > 0
	if price > 0:
		_buy.text = str(price)
		_buy.modulate = Color.WHITE if Save.coins >= price else Color(0.72, 0.78, 0.86)
		_gift.texture = load(GIFTS[int(one[2]) - 1])
	_panel.reset_size()
	_panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_count.text = "%d/%d" % [Save.battle_tried(), Catalog.THROWS.size()]
	_road.refresh()
	show_mode()


static func picture_of_style(species: String) -> Texture2D:
	return load(ATTACK % species)


static func picture_of_power(species: String) -> Texture2D:
	return load(POWER % species)


## A small party: the new snowflake jumps in, the gift flies up.
func upgraded(level: int) -> void:
	var flake := _flakes[level - 1]
	flake.scale = Vector2.ONE * 3.0
	flake.create_tween().tween_property(flake, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	var gift := Hud.picture_of(load(GIFTS[level - 2]), 200)
	gift.size = Vector2(200, 200)
	gift.pivot_offset = gift.size / 2.0
	gift.position = _root.size * Vector2(0.5, 0.42) - gift.size / 2.0
	gift.scale = Vector2.ZERO
	_root.add_child(gift)
	var fly := gift.create_tween()
	fly.tween_property(gift, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	fly.tween_interval(0.5)
	fly.tween_property(gift, "scale", Vector2.ONE * 0.1, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	fly.tween_callback(gift.queue_free)
	shout("BATTLE_UPGRADED", Color("#ffe14d"))


func too_poor() -> void:
	Sounds.play(self, "quack_2", -8.0, 0.8)
	_bar.shake()


func _open(what: String) -> void:
	if what == "all":
		var all := BattleAlbum.new()
		all.now = _now
		all.chosen.connect(chosen.emit)
		_window = all
	elif what == "rank":
		var rank := BattleRank.new()
		rank.species = _now
		rank.chosen.connect(rank_chosen.emit)
		Ice.show_badge(_rank.get_node("Badge"), false, false)
		_window = rank
	elif what == "mode":
		var modes := BattleModes.new()
		modes.chosen.connect(func(mode: String) -> void:
			Save.battle.mode = mode
			Save.save_game()
			show_mode()
			mode_chosen.emit())
		_window = modes
	elif what == "land":
		var lands := BattleLands.new()
		lands.chosen.connect(func(land: String) -> void:
			Save.battle.land = land
			Save.save_game()
			show_mode())
		_window = lands
	else:
		var road := BattleSeason.new()
		road.species = _now
		road.changed.connect(func() -> void:
			_bar.amount = -1
			_road.refresh()
			var bar: RoadBar = _card.find_child("Road", false, false) if is_instance_valid(_card) else null
			if bar:
				bar.refresh())
		_window = road
	_root.add_child(_window)


## The phone's back button closes the window first.
func close_window() -> bool:
	if not is_instance_valid(_window) or _window.is_queued_for_deletion():
		return false
	_window.go_back()
	return true


# --- the round ---

func show_round(battle: BattleRound, actors: Array[BattleActor], camera: Camera3D) -> void:
	_card_away()
	_about_away()
	_home.show()
	_choose.hide()
	_bar.hide()
	pad.let_go()
	pad.set_style(picture_of_style(battle.fighters[0].species), picture_of_power(battle.fighters[0].species), load(GADGET % battle.fighters[0].species))
	pad.ammo = 3.0
	pad.gadget = 1.0  # no sound for this
	pad.golden = battle.fighters[0].golden
	pad.set_star(0.0)
	pad.show()
	score.golden = false
	score.hunt = battle.together > 0
	score.goal = maxi(1, battle.goal)
	score.heist = battle.heist != null
	score.royal = battle.royal != null
	score.yeti = battle.boss != null
	score.face = load("res://assets/ui/penguin_%s.png" % battle.fighters[0].species)
	score.frame = load(BattleSeason.ART % ("frame_" + Save.battle.frame)) if Save.battle.frame != "" else null
	score.show_state(0, 0, ceili(battle.left()))
	if battle.royal:
		score.show_royal(battle.royal.left(), int(BattleRoyal.CALM))
	if battle.heist:
		score._shown.fill(1.0)
		score._safes.fill(1.0)
		score.show_safes(1.0, 1.0, ceili(battle.left()))
	if battle.boss:
		score._shown.fill(1.0)
		score._safes.fill(1.0)
		score.show_yeti(1.0, false, ceili(battle.left()))
	score.show()
	marks.alarm = 0.0
	marks.actors = actors
	marks.camera = camera
	marks.battle = battle if battle.together > 0 or battle.heist else null
	marks.show()


## Instead of a round: what the penguin can do. turned is called when another picture is tapped.
func show_about(species: String, kind: String, turned: Callable) -> void:
	pad.hide()
	score.hide()
	_home.hide()
	about = BattleAbout.new()
	about.species = species
	about.kind = kind
	about.turned.connect(turned)
	about.closed.connect(about_closed.emit)
	_area.add_child(about)


func _about_away() -> void:
	if is_instance_valid(about):
		about.queue_free()
	about = null


## The hand shows the two gestures the first time: run with the left thumb, tap the big button with the right one.
func hint(on: bool, moved: bool, threw: bool, press := false) -> void:
	_hint_press = press
	if on != _hint or moved != _hint_moved:
		_hint_time = 0.0
	_hint = on and not (moved and threw) or press
	_hint_moved = moved


func _show_hand() -> void:
	var t := fmod(_hint_time, 1.7) / 1.7
	if _hint_press:
		_tap_at(pad.gadget_at(), t)
	elif not _hint_moved:
		var from := pad.get_global_transform_with_canvas() * Vector2(170, pad.size.y - 160)
		var way := Vector2.from_angle(-0.5 + sin(_hint_time * 2.2) * 1.2) * 78.0
		_hand.position = from + way - Vector2(60, 22)
		_hand.scale = Vector2.ONE
	else:
		_tap_at(pad.throw_at(), t)


func _tap_at(button: Vector2, t: float) -> void:
	_hand.position = pad.get_global_transform_with_canvas() * button - Vector2(60, 22) + Vector2(20, 34) * absf(cos(t * TAU))
	_hand.scale = Vector2.ONE * (0.88 + 0.12 * absf(cos(t * TAU)))


## A caught fish flies to the counter of the team.
func fish_flies(from: Vector2, team: int, picture: Texture2D = BattleScore.FISH) -> void:
	var fish := Hud.picture_of(picture, 56)
	fish.size = Vector2(56, 56)
	fish.pivot_offset = fish.size / 2.0
	fish.position = from - fish.size / 2.0
	_root.add_child(fish)
	var fly := fish.create_tween()
	fly.tween_property(fish, "position", fish.position - Vector2(0, 40), 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	fly.tween_property(fish, "position", score.place(team) - fish.size / 2.0, 0.38).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fly.parallel().tween_property(fish, "scale", Vector2.ONE * 0.7, 0.38)
	fly.tween_callback(fish.queue_free)


## A comic word in the middle, or a small one at a point.
func shout(text: String, color: Color, big := false, at := Vector2.INF) -> void:
	var word := Label.new()
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(word, 120 if big else 84 if at == Vector2.INF else 52)
	word.add_theme_constant_override("outline_size", 30 if big else 24 if at == Vector2.INF else 16)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(1000, 200)
	word.pivot_offset = word.size / 2.0
	word.position = (_root.size * Vector2(0.5, 0.30) if at == Vector2.INF else at) - word.size / 2.0
	word.rotation = randf_range(-0.08, 0.08)
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.24).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(0.45)
	pop.tween_property(word, "modulate:a", 0.0, 0.25)
	pop.tween_callback(word.queue_free)


## Snow covers the screen; when it is white, done is called and it falls off.
func curtain(done: Callable) -> void:
	var snow := Panel.new()
	var look := StyleBoxFlat.new()
	look.bg_color = Color("#f2f9ff")
	look.corner_radius_top_left = 200
	look.corner_radius_top_right = 200
	look.corner_radius_bottom_left = 200
	look.corner_radius_bottom_right = 200
	snow.add_theme_stylebox_override("panel", look)
	var view := _root.size
	snow.size = view + Vector2(320, 440)
	snow.position = Vector2(-160, -snow.size.y)
	add_child(snow)
	var fall := snow.create_tween()
	fall.tween_property(snow, "position:y", -220.0, 0.26).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	fall.tween_callback(done)
	fall.tween_interval(0.10)
	fall.tween_property(snow, "position:y", view.y + 40.0, 0.34).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	fall.tween_callback(snow.queue_free)


# --- the end ---

## text: "" = won or lost.
func end_round(won: bool, text := "") -> void:
	pad.hide()
	marks.hide()
	hint(false, false, false)
	marks.battle = null
	shout(text if text != "" else "BATTLE_WON" if won else "BATTLE_LOST", Color("#ffe14d") if won else Color("#8fd8ff"), true)


func _card_away() -> void:
	if is_instance_valid(_card):
		_card.queue_free()
		_card = null


func show_card(result: Dictionary, battle: BattleRound, one: Array, from: Vector2) -> void:
	_card_away()
	score.hide()
	_bar.show()
	_bar.amount = -1
	_card = Control.new()
	_card.name = "Card"
	_card.set_anchors_preset(Control.PRESET_FULL_RECT)
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_card)
	var top := VBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_theme_constant_override("separation", 0)
	top.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	top.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_card.add_child(top)
	var row := _row(top, 20 if battle.together == 0 else 12)
	if battle.together > 0:
		_all_teams(row, battle)
	else:
		_two_teams(row, result, battle)
	# what the coins are for: pictures only
	var line := _row(top, 14)
	if result.cup and battle.together > 0:
		line.add_child(_piece(load("res://assets/ui/battle_cup.png"), 92, 0.3))
	line.add_child(_piece(CoinBar.COIN, 78, 0.4))
	line.add_child(_number("+%d" % result.coins, 78, Color.WHITE))
	if result.double:
		line.add_child(_piece(load("res://assets/ui/battle_crown.png"), 70, 0.55))
		line.add_child(_number("×2", 60, Color("#ffe14d")))
	if result.first:
		var new := Fresh.new()
		new.custom_minimum_size = Vector2(96, 70)
		new.shift = Vector2(48, 40)
		line.add_child(new)
	_raise_rank(line, result, battle.fighters[0].species)
	var again := SlideHud._big_button("BATTLE_AGAIN", "res://assets/icons/play.svg")
	again.name = "Again"
	again.custom_minimum_size = Vector2(360, 122)
	again.add_theme_font_size_override("font_size", 54)
	again.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	again.grow_horizontal = Control.GROW_DIRECTION_BOTH
	again.grow_vertical = Control.GROW_DIRECTION_BEGIN
	again.pressed.connect(again_pressed.emit)
	_card.add_child(again)
	var other := Button.new()
	other.name = "Other"
	other.text = "BATTLE_OTHER"
	other.icon = load("res://assets/ui/button_album.png")
	other.add_theme_constant_override("icon_max_width", 60)
	other.add_theme_font_size_override("font_size", 32)
	other.custom_minimum_size = Vector2(290, 88)
	other.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	other.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	other.grow_vertical = Control.GROW_DIRECTION_BEGIN
	other.pressed.connect(change_pressed.emit)
	_card.add_child(other)
	var road := RoadBar.new()
	road.name = "Road"
	road.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	road.position = Vector2(4, -112)
	road.pressed.connect(_open.bind("road"))
	_card.add_child(road)
	road.refresh(result.steps)
	_bar.coins_from(_root, from, result.coins)


## An invisible button with the shield of the level on it.
static func rank_button(radius: float) -> Button:
	var button := Button.new()
	button.name = "RankButton"
	button.focus_mode = Control.FOCUS_NONE
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		button.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	button.custom_minimum_size = Vector2.ONE * radius * 2.0
	button.size = button.custom_minimum_size
	var badge := BattleRankBadge.new()
	badge.name = "Rank"
	badge.radius = radius
	badge.position = Vector2.ONE * radius
	button.add_child(badge)
	return button


## The ring of the level fills; a new level jumps, and what it brings is shown big.
func _raise_rank(line: HBoxContainer, result: Dictionary, species: String) -> void:
	var now := Save.battle_rank(species)
	var button := rank_button(48.0)
	button.pressed.connect(_open.bind("rank"))
	line.add_child(button)
	var badge: BattleRankBadge = button.get_node("Rank")
	badge.show_rank(now)
	var goal := badge.part
	var up: bool = result.rank > 0
	if not up:
		badge.part = maxf(0.0, goal - float(result.points) / float(now.need))
		badge.create_tween().tween_property(badge, "part", goal, 0.6).set_delay(0.9)
		return
	badge.rank = int(result.rank) - 1
	badge.part = 0.6
	var show_ := badge.create_tween()
	show_.tween_interval(0.8)
	show_.tween_property(badge, "part", 1.0, 0.35)
	show_.tween_callback(func() -> void:
		badge.rank = result.rank
		badge.part = goal
		badge.scale = Vector2.ONE * 1.9
		Sounds.play(self, "egg_upgrade", -5.0)
		Buzz.go(30)
		shout(tr("BATTLE_RANK") % result.rank, Color("#a6f56a")))
	show_.tween_property(badge, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	if result.gives.has("coins"):
		return
	show_.tween_interval(0.5)
	show_.tween_callback(func() -> void:
		if is_instance_valid(_window) and not _window.is_queued_for_deletion():
			return
		var prize := BattlePrize.new()
		prize.gives = result.gives
		prize.species = species
		prize.done.connect(func(wear: bool) -> void:
			Save.battle_looked(species)
			for kind: String in ["spark", "dance"]:
				if wear and prize.gives.has(kind):
					Save.battle_put_on(species, kind, prize.gives[kind])
					Sounds.play(self, "dress", -6.0))
		_window = prize
		_root.add_child(prize))


func _two_teams(row: HBoxContainer, result: Dictionary, battle: BattleRound) -> void:
	if battle.boss:  # one star for every mood the penguins have got through, the last one for the bed
		row.add_child(_piece(load("res://assets/ui/battle_yeti_sleep.png"), 132, 0.1))
		var got := 3 if battle.boss.beaten else battle.boss.stage
		for i in 3:
			var star := _piece(load("res://assets/ui/sea_star.png"), 88, 0.2 + 0.18 * i)
			if i >= got:
				star.self_modulate = Color(0.12, 0.25, 0.45, 0.55)
			row.add_child(star)
		if result.cup:
			row.add_child(_piece(load("res://assets/ui/battle_cup.png"), 116, 0.75))
		return
	if battle.heist:
		row.add_child(_piece(BattleScore.SAFES[0], 104, 0.1))
		row.add_child(_number("%d%%" % ceili(battle.heist.safes[0].part() * 100.0), 72, Color("#7fc0ff")))
		row.add_child(_piece(load("res://assets/ui/battle_cup.png") if result.cup else CoinBar.COIN, 124 if result.cup else 84, 0.25))
		row.add_child(_number("%d%%" % ceili(battle.heist.safes[1].part() * 100.0), 72, Color("#ff9a90")))
		row.add_child(_piece(BattleScore.SAFES[1], 104, 0.1))
		return
	row.add_child(_piece(load("res://assets/ui/battle_flag_blue.png"), 76, 0.1))
	row.add_child(_number(str(battle.team_fish(0)), 84, Color("#7fc0ff")))
	row.add_child(_piece(load("res://assets/ui/battle_cup.png") if result.cup else BattleScore.FISH, 128 if result.cup else 100, 0.25))
	row.add_child(_number(str(battle.team_fish(1)), 84, Color("#ffb070")))
	row.add_child(_piece(load("res://assets/ui/battle_flag_orange.png"), 76, 0.1))


## Everybody with the points, the best team first; the player's on blue, the others on red.
func _all_teams(row: HBoxContainer, battle: BattleRound) -> void:
	var rank := battle.ranking()
	var wide := 74.0 if battle.together == 1 else 62.0
	for i in rank.size():
		var plate := PanelContainer.new()
		plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var look := StyleBoxFlat.new()
		look.bg_color = Color(BattleMarks.PLATE[0 if rank[i] == 0 else 2], 0.92)
		look.set_corner_radius_all(22)
		look.set_content_margin_all(6)
		if rank[i] == 0:
			look.set_border_width_all(5)
			look.border_color = Color.WHITE
		plate.add_theme_stylebox_override("panel", look)
		plate.size_flags_vertical = Control.SIZE_SHRINK_END
		row.add_child(plate)
		var column := VBoxContainer.new()
		column.mouse_filter = Control.MOUSE_FILTER_IGNORE
		column.add_theme_constant_override("separation", -10)
		plate.add_child(column)
		if i == 0:
			var crown := Hud.picture_of(load("res://assets/ui/battle_crown.png"), 56)
			crown.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			column.add_child(crown)
		var faces := _row(column, -6)
		for who in battle.fighters:
			if who.team == rank[i]:
				faces.add_child(Hud.picture_of(load("res://assets/ui/penguin_%s.png" % who.species), wide) if who.index > 0 or Save.battle.frame == "" else BattleSeason.portrait(who.species, Save.battle.frame, wide * 1.6))
		var points := _number("%d." % (i + 1) if battle.royal else str(battle.team_points(rank[i])), 44, Color.WHITE)
		points.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		points.add_theme_constant_override("outline_size", 14)
		column.add_child(points)
		plate.scale = Vector2.ZERO
		plate.pivot_offset = Vector2(40, 60)
		plate.create_tween().tween_property(plate, "scale", Vector2.ONE, 0.35).set_delay(0.05 * i).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func confetti() -> void:
	for i in 46:
		var bit := ColorRect.new()
		bit.color = [Color("#ff6f8f"), Color("#ffd23c"), Color("#5fc4ff"), Color("#7fdc7a"), Color("#c79bff")][i % 5]
		bit.size = Vector2(randf_range(12, 22), randf_range(16, 28))
		bit.pivot_offset = bit.size / 2.0
		bit.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bit.position = Vector2(randf() * _root.size.x, randf_range(-260.0, -30.0))
		_root.add_child(bit)
		var fall := bit.create_tween()
		var time := randf_range(1.6, 2.8)
		fall.tween_property(bit, "position", bit.position + Vector2(randf_range(-120, 120), _root.size.y + 320.0), time)
		fall.parallel().tween_property(bit, "rotation", randf_range(-14.0, 14.0), time)
		fall.tween_callback(bit.queue_free)


func _row(parent: Control, gap: int) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", gap)
	parent.add_child(row)
	return row


func _number(text: String, tall: int, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	Hud.outlined(label, tall)
	label.add_theme_constant_override("outline_size", 22)
	label.add_theme_color_override("font_color", color)
	return label


func _piece(texture: Texture2D, wide: float, wait: float) -> TextureRect:
	var piece := Hud.picture_of(texture, wide)
	piece.pivot_offset = Vector2(wide, wide) / 2.0
	piece.scale = Vector2.ZERO
	piece.create_tween().tween_property(piece, "scale", Vector2.ONE, 0.4).set_delay(wait).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return piece


## A tap on a picture tells what it does: an invisible button with a small question mark in the corner.
class Ask:
	extends Button
	var _font: Font = load("res://ui/fonts/baloo2_800.ttf")

	func _ready() -> void:
		focus_mode = Control.FOCUS_NONE
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		for state: String in ["normal", "pressed", "hover", "hover_pressed", "disabled", "focus"]:
			add_theme_stylebox_override(state, StyleBoxEmpty.new())

	func _draw() -> void:
		var at := Vector2(size.x - 14.0, 14.0)
		draw_circle(at, 18.0, Color.WHITE, true, -1.0, true)
		draw_circle(at, 15.0, Color("#2f86e0"), true, -1.0, true)
		var wide := _font.get_string_size("?", HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
		draw_string(_font, at + Vector2(-wide / 2.0, 9.5), "?", HORIZONTAL_ALIGNMENT_LEFT, -1, 26)


## A green arrow: this will be better.
class UpArrow:
	extends Control
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size = Vector2(34, 38)

	func _draw() -> void:
		for grow: float in [4.0, 0.0]:
			var color := Color.WHITE if grow > 0.0 else Color("#3fbf4d")
			draw_colored_polygon(PackedVector2Array([Vector2(17, -grow * 1.4), Vector2(34 + grow * 1.6, 19 + grow * 0.7), Vector2(-grow * 1.6, 19 + grow * 0.7)]), color)
			draw_rect(Rect2(10 - grow, 17 - grow * 0.3, 14 + grow * 2.0, 20 + grow), color)


## Never tried: a shining star with the coins waiting for the first round.
class Fresh:
	extends Control
	var shift := Vector2.ZERO
	var _time := 0.0
	var _font: Font = load("res://ui/fonts/baloo2_800.ttf")

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(delta: float) -> void:
		_time += delta
		if visible:
			queue_redraw()

	func _draw() -> void:
		draw_set_transform(shift)
		for i in 10:
			var way := Vector2.from_angle(i * TAU / 10.0 + _time * 0.8)
			draw_line(way * 30.0, way * (44.0 + 5.0 * sin(_time * 6.0 + i * 2.0)), Color(1.0, 0.93, 0.45, 0.9), 6.0, true)
		draw_circle(Vector2.ZERO, 35, Color.WHITE, true, -1.0, true)
		draw_circle(Vector2.ZERO, 31, Color("#ff9a2e"), true, -1.0, true)
		var text := "+%d" % Catalog.BATTLE_FIRST
		var wide := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
		draw_string_outline(_font, Vector2(-wide / 2.0, 11), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, 8, Color("#26486b"))
		draw_string(_font, Vector2(-wide / 2.0, 11), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30)


## The penguin of the day: a crown, two coins for one, and dots for the rounds left.
class Day:
	extends Control
	const CROWN := preload("res://assets/ui/battle_crown.png")
	var _font: Font = load("res://ui/fonts/baloo2_800.ttf")

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		draw_circle(Vector2.ZERO, 38, Color.WHITE, true, -1.0, true)
		draw_circle(Vector2.ZERO, 34, Color("#8a5be0"), true, -1.0, true)
		draw_texture_rect(CROWN, Rect2(-25, -34, 50, 40), false)
		draw_string_outline(_font, Vector2(-18, 24), "×2", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, 8, Color("#26486b"))
		draw_string(_font, Vector2(-18, 24), "×2", HORIZONTAL_ALIGNMENT_LEFT, -1, 30)
		for i in Catalog.BATTLE_DAY:
			draw_circle(Vector2(-20 + i * 20, 42), 7.5, Color("#26486b"), true, -1.0, true)
			if i < int(Save.battle_day().left):
				draw_circle(Vector2(-20 + i * 20, 42), 5.0, Color("#ffd23c"), true, -1.0, true)


## The season road in short: the medal of its land, a bar filling up to the next reward, and the reward. A tap opens the road.
class RoadBar:
	extends Button
	const LONG := 300.0
	var _filled := 0.0
	var _picture: TextureRect
	var _amount: Label
	var _land: Texture2D
	var _time := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(LONG, 100)
		size = custom_minimum_size
		for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
			add_theme_stylebox_override(state, StyleBoxEmpty.new())
		_picture = Hud.picture_of(null, 78)
		_picture.position = Vector2(LONG - 78, 12)
		_picture.pivot_offset = Vector2(39, 39)
		add_child(_picture)
		_amount = Label.new()
		Hud.outlined(_amount, 28)
		_amount.position = Vector2(LONG - 58, 62)
		add_child(_amount)

	## new = steps just made: the bar grows by them.
	func refresh(new := 0) -> void:
		var stop := Save.season_next()
		var gives := Save.season_stop(stop)
		_land = load(BattleSeason.ART % ("medal_" + Catalog.battle_land(Save.battle.season)))
		_picture.texture = BattleSeason.picture_of(gives) if not gives.has("arena") else load("res://assets/ui/button_map.png") as Texture2D
		_amount.text = str(gives.coins) if gives.has("coins") else ""
		var from := Catalog.battle_far(stop - 1) if stop > 0 else 0
		var goal := clampf(float(int(Save.battle.steps) - from) / Catalog.BATTLE_STOPS[stop], 0.0, 1.0)
		_filled = goal
		if new > 0:
			_filled = clampf(float(int(Save.battle.steps) - new - from) / Catalog.BATTLE_STOPS[stop], 0.0, 1.0)
			create_tween().tween_property(self, "_filled", goal, 0.7).set_delay(0.9).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	func _process(delta: float) -> void:
		_time += delta
		if is_visible_in_tree():
			_picture.scale = Vector2.ONE * (1.0 + (0.12 * sin(_time * 7.0) if _filled >= 1.0 else 0.0))
			queue_redraw()

	func _draw() -> void:
		var bar := Rect2(44, 44, LONG - 96, 30)
		var plate := StyleBoxFlat.new()
		plate.set_corner_radius_all(15)
		plate.bg_color = Color(0.09, 0.24, 0.44, 0.75)
		draw_style_box(plate, bar.grow(4))
		if _filled > 0.02:
			plate.bg_color = Color("#ffc63a")
			draw_style_box(plate, Rect2(bar.position, Vector2(maxf(30.0, bar.size.x * minf(1.0, _filled)), bar.size.y)))
		if _filled >= 1.0:
			draw_circle(Vector2(LONG - 39, 51), 50.0 + 4.0 * sin(_time * 7.0), Color(1.0, 0.86, 0.3, 0.55), true, -1.0, true)
		draw_circle(Vector2(LONG - 39, 51), 43, Color(0.88, 0.95, 1.0, 0.95), true, -1.0, true)
		if _land:
			draw_texture_rect(_land, Rect2(-10, 10, 92, 92), false)
