class_name HugsHud
extends CanvasLayer
## The screen of the hug game: choosing the penguin, a stick wherever the finger touches, hearts and the bar to the next power, three cards of ice, the card at the end.

signal back_pressed
signal go_pressed
signal chosen(species: String)
signal buddy_chosen(species: String)
signal again_pressed
signal on_pressed
signal taken(card: Dictionary)
signal prize_taken
signal land_chosen(land: String)

const STAR := preload("res://assets/icons/star.svg")
const WAIT := 0.45

var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _name: Label
var _pick: Control
var _now := ""
var _window: Screen
var _hearts: GridContainer
var _way: Control
var _part := 0.0
var _level := 1
var _pop := 0.0
var _count: HBoxContainer
var _number: Label
var _hugs := 0
var _ring: PowerRing
var _row: HBoxContainer
var _giant: Control
var _giant_part := 1.0
var _giant_white := 0.0
var _stick: Control
var _stick_from := Vector2.INF
var _stick_to := Vector2.ZERO
var _cards: Control
var _prize: HugsPrize
var _buddy: Button
var _friend: TextureButton
var _coins := 0
var _hint: TextureRect
var _time := 0.0
var _species := "kaniek"


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_stick = Control.new()
	_stick.set_anchors_preset(Control.PRESET_FULL_RECT)
	_stick.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stick.draw.connect(_draw_stick)
	_root.add_child(_stick)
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
	_make_round()
	_hint = Hud.picture_of(load(Hud.ART % "tool_hand"), 130)
	_hint.size = Vector2(130, 130)
	_hint.hide()
	_root.add_child(_hint)


func _make_choice() -> void:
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
	_pick = PenguinPicker.opener(_choose, Vector2(0, 30), Vector2(-240, 40), func() -> void: open_list(false))
	var go := SlideHud._big_button("HUGS_GO", "res://assets/icons/play.svg")
	go.name = "Go"
	go.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	go.grow_horizontal = Control.GROW_DIRECTION_BOTH
	go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	go.pressed.connect(go_pressed.emit)
	_choose.add_child(go)
	# left: where to; right: better for ever
	var lands := _tile("Lands", "HUGS_LANDS", load("res://assets/ui/hugs_land_%s.jpg" % Save.hugs.land), true)
	lands.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	lands.position -= Vector2(0, 176)
	lands.pressed.connect(open_lands)
	_choose.add_child(lands)
	var parts := _tile("Parts", "HUGS_PARTS", load(Hud.ART % "hugs_strong"), false)
	parts.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	parts.position -= Vector2(200, 176)
	parts.pressed.connect(open_parts)
	_choose.add_child(parts)
	var badge := Ice.badge(parts)
	badge.visible = Catalog.HUGS_PARTS.keys().any(func(what: String) -> bool: return Save.hugs_price(what) > 0 and Save.coins >= Save.hugs_price(what))
	_buddy = Button.new()  # a friend runs along: its face, or a plus
	_buddy.name = "Buddy"
	_buddy.custom_minimum_size = Vector2(132, 132)
	_buddy.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_buddy.position = Vector2(174, -26)
	_buddy.size = Vector2(132, 132)
	_buddy.pressed.connect(func() -> void: open_list(true))
	_choose.add_child(_buddy)
	if int(Save.hugs.best) > 0:
		var best := HBoxContainer.new()
		best.mouse_filter = Control.MOUSE_FILTER_IGNORE
		best.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
		best.position.y = 116
		best.add_child(Hud.picture_of(load(Hud.ART % "hugs_hug"), 92))
		var many := Label.new()
		Hud.outlined(many, 54)
		many.text = str(int(Save.hugs.best))
		best.add_child(many)
		_choose.add_child(best)


func _tile(id: String, text: String, picture: Texture2D, wide: bool) -> Button:
	var tile := Button.new()
	tile.name = id
	tile.custom_minimum_size = Vector2(200, 176)
	Ice.card(tile)
	var art := Hud.picture_of(picture, 112)
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED if wide else TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.clip_contents = true
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 18
	art.offset_right = -18
	art.offset_top = 16
	art.offset_bottom = -50
	tile.add_child(art)
	var title := Ice.label(text, 28)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -50
	title.offset_bottom = -12
	tile.add_child(title)
	return tile


func show_runner(species: String, buddy: String, others: bool) -> void:
	_species = species
	_name.text = "NAME_" + species.to_upper()
	_now = species
	_pick.visible = others
	_buddy.visible = others
	for child in _buddy.get_children():
		child.queue_free()
	Ice.card(_buddy, Ice.SKY if buddy != "" else Ice.PAPER, Ice.GREEN if buddy != "" else Color.TRANSPARENT)
	if buddy != "":
		var face := Hud.picture_of(load(Hud.ART % ("penguin_" + buddy)), 100)
		face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
		_buddy.add_child(face)
	else:
		var plus := Ice.label("+", 84)
		plus.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		plus.offset_bottom = -8
		_buddy.add_child(plus)


func open_list(for_buddy: bool) -> void:
	if is_instance_valid(_window):
		return
	if for_buddy and Save.hugs.friend:  # a second tap: alone again
		buddy_chosen.emit("")
		return
	var list := PenguinPicker.new()
	list.now = _now if not for_buddy else str(Save.hugs.buddy)
	list.chosen.connect(buddy_chosen.emit if for_buddy else chosen.emit)
	_window = list
	_root.add_child(list)


func open_lands() -> void:
	if is_instance_valid(_window):
		return
	var window := HugsLands.new()
	window.chosen.connect(land_chosen.emit)
	_window = window
	_root.add_child(window)


func open_parts() -> void:
	if is_instance_valid(_window):
		return
	_window = HugsParts.new()
	_root.add_child(_window)


func close_window() -> bool:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		_window.go_back()
		return true
	return false


# --- the round ---

func _make_round() -> void:
	_way = Control.new()
	_way.name = "Way"
	_way.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_way.offset_left = -270
	_way.offset_right = 270
	_way.offset_bottom = 60
	_way.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_way.draw.connect(_draw_way)
	_way.hide()
	_area.add_child(_way)
	_hearts = GridContainer.new()
	_hearts.columns = 7
	_hearts.position = Vector2(0, 118)
	_hearts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hearts.add_theme_constant_override("h_separation", -4)
	_hearts.add_theme_constant_override("v_separation", -6)
	_hearts.hide()
	_area.add_child(_hearts)
	_count = HBoxContainer.new()
	_count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_count.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_count.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_count.position = Vector2(-120, 12)
	_count.hide()
	_area.add_child(_count)
	_number = Label.new()
	Hud.outlined(_number, 54)
	_count.add_child(_number)
	_count.add_child(Hud.picture_of(load(Hud.ART % "hugs_hug"), 82))
	_ring = PowerRing.new()  # how long until the giant comes
	_ring.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_ring.position = Vector2(-106, 118)
	_ring.hide()
	_area.add_child(_ring)
	_row = HBoxContainer.new()
	_row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_row.add_theme_constant_override("separation", 4)
	_row.modulate.a = 0.9
	_row.hide()
	_area.add_child(_row)
	_giant = Control.new()
	_giant.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_giant.offset_left = -226
	_giant.offset_right = 256
	_giant.offset_top = 66
	_giant.offset_bottom = 116
	_giant.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_giant.draw.connect(_draw_giant)
	_giant.hide()
	_area.add_child(_giant)


func set_running(play: HugsRound) -> void:
	_choose.hide()
	for one: Control in [_way, _hearts, _count, _ring, _row]:
		one.show()
	_ring.picture = load(Hud.ART % "hugs_hug")
	_bar.amount = 0
	update(play)
	show_powers(play)


func update(play: HugsRound) -> void:
	if play.hugs != _hugs:
		_hugs = play.hugs
		_number.pivot_offset = _number.size / 2.0
		_number.scale = Vector2.ONE * minf(1.5, _number.scale.x + 0.14)
	_part = clampf(play.flakes / float(HugsBook.need(play.level)), 0.0, 1.0)
	_level = play.level
	_number.text = str(play.hugs)
	while _hearts.get_child_count() < play.most_hearts:
		var heart := Hud.picture_of(load("res://assets/icons/heart.svg"), 54)
		heart.pivot_offset = Vector2(27, 27)
		_hearts.add_child(heart)
	for i in _hearts.get_child_count():
		var heart := _hearts.get_child(i) as TextureRect
		var full := i < play.hearts
		if heart.get_meta("full", not full) != full:
			heart.set_meta("full", full)
			heart.modulate = Color.WHITE if full else Color(0.16, 0.26, 0.42, 0.5)
			heart.scale = Vector2.ONE * 1.8
			heart.create_tween().tween_property(heart, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_ring.visible = play.giant == null and not play.calm
	_ring.left = clampf(1.0 - (play.next_giant - play.time) / (HugsBook.GIANT_AT if play.giants == 0 else HugsBook.NEXT_GIANT), 0.0, 1.0)
	_giant.visible = play.giant != null
	if play.giant:
		_giant_part = play.giant.life / play.giant.most
		_giant.queue_redraw()
	_way.queue_redraw()


## The powers one has, with dots for their stars.
func show_powers(play: HugsRound) -> void:
	for child in _row.get_children():
		child.queue_free()
	for from: Dictionary in [play.powers, play.boosts]:
		for id: String in from:
			var art := Hud.picture_of(picture(id, play.species), 66)
			art.draw.connect(func() -> void:
				if from[id] > HugsBook.MOST:
					art.draw_arc(Vector2(33, 33), 33, 0, TAU, 40, Color("#ffcf33"), 6.0, true)
					return
				for k in int(from[id]):
					var where := Vector2(33 + (k - (from[id] - 1) / 2.0) * 12.0, 64)
					art.draw_circle(where, 6.5, Color("#1f4f86"))
					art.draw_circle(where, 4.5, Color("#ffd23d")))
			_row.add_child(art)


static func picture(id: String, species: String) -> Texture2D:
	if id == "own":
		return load(Hud.ART % ("attack_" + species))
	if id == "dinner":
		return load(Hud.ART % "hugs_heart")
	return load(Hud.ART % ("hugs_" + id))


func _draw_way() -> void:
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.10, 0.27, 0.48, 0.75)
	box.set_corner_radius_all(20)
	_way.draw_style_box(box, Rect2(24, 8, _way.size.x - 24, 40))
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color("#58d3ff").lerp(Color.WHITE, _pop * 0.7)
	fill.set_corner_radius_all(13)
	var wide := (_way.size.x - 58.0) * _part
	if wide > 8.0:
		_way.draw_style_box(fill, Rect2(50, 15, wide, 26))
	var r := 30.0 + 5.0 * _pop
	_way.draw_circle(Vector2(30, 28), r, Color("#1f4f86"), true, -1.0, true)
	_way.draw_circle(Vector2(30, 28), r - 5.0, Color("#ffd23d"), true, -1.0, true)
	var font := Ice.FONT
	var text := str(_level)
	var size := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 34)
	_way.draw_string(font, Vector2(30 - size.x / 2.0, 40), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, Color("#7a3d00"))


func _draw_giant() -> void:
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.36, 0.08, 0.16, 0.8)
	box.set_corner_radius_all(20)
	_giant.draw_style_box(box, Rect2(0, 6, _giant.size.x, 38))
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color("#ff5d7a").lerp(Color.WHITE, _giant_white)
	fill.set_corner_radius_all(14)
	var wide := (_giant.size.x - 14.0) * _giant_part
	if wide > 10.0:
		_giant.draw_style_box(fill, Rect2(7, 12, wide, 26))
	_giant.draw_texture_rect(load("res://assets/icons/heart.svg"), Rect2(-26, -4, 58, 58), false)


func flake() -> void:
	_pop = minf(1.0, _pop + 0.35)


func set_coins(count: int) -> void:
	_coins = count
	_bar.amount = count
	_bar.pop()


func hold_bank() -> void:
	_bar.amount = _coins


func show_stick(from: Vector2, to: Vector2) -> void:
	_stick_from = from
	_stick_to = to
	_stick.queue_redraw()


func _draw_stick() -> void:
	if _stick_from == Vector2.INF:
		return
	_stick.draw_circle(_stick_from, 92, Color(1, 1, 1, 0.20), true, -1.0, true)
	_stick.draw_arc(_stick_from, 92, 0, TAU, 60, Color(1, 1, 1, 0.55), 5.0, true)
	var off := (_stick_to - _stick_from).limit_length(74)
	_stick.draw_circle(_stick_from + off, 42, Color(1, 1, 1, 0.75), true, -1.0, true)


func hint(on: bool) -> void:
	_hint.visible = on


func _process(delta: float) -> void:
	_time += delta
	_pop = maxf(0.0, _pop - delta * 4.0)
	_number.scale = _number.scale.lerp(Vector2.ONE, 1.0 - exp(-9.0 * delta))
	_giant_white = maxf(0.0, _giant_white - delta * 6.0)
	if _hint.visible:
		_hint.position = _root.size * Vector2(0.30, 0.68) + Vector2(cos(_time * 2.4), sin(_time * 2.4)) * 70.0 - Vector2(40, 20)


func hit_giant() -> void:
	_giant_white = 1.0


# --- three cards ---

func show_cards(cards: Array[Dictionary], species: String) -> void:
	close_cards()
	_way.hide()
	show_stick(Vector2.INF, Vector2.ZERO)
	_cards = Control.new()
	_cards.name = "Cards"
	_cards.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_cards.mouse_filter = Control.MOUSE_FILTER_STOP
	_root.add_child(_cards)
	var dim := ColorRect.new()
	dim.color = Color(0.07, 0.20, 0.40, 0.55)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cards.add_child(dim)
	dim.modulate.a = 0.0
	dim.create_tween().tween_property(dim, "modulate:a", 1.0, 0.2)
	var title := Label.new()
	title.text = "HUGS_CHOOSE"
	Hud.outlined(title, 60)
	title.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	title.grow_horizontal = Control.GROW_DIRECTION_BOTH
	title.position.y = 18
	_cards.add_child(title)
	var tall := minf(_root.size.y * 0.70, 560.0)
	var wide := tall * 340.0 / 506.0
	var gap := wide * 0.12
	var left := _root.size.x / 2.0 - (wide * cards.size() + gap * (cards.size() - 1)) / 2.0
	for i in cards.size():
		var one := _card(cards[i], species, Vector2(wide, tall))
		one.name = "Card%d" % i
		one.position = Vector2(left + i * (wide + gap), _root.size.y * 0.52 - tall / 2.0)
		one.pivot_offset = Vector2(wide, tall) / 2.0
		one.scale = Vector2.ONE * 0.1
		one.disabled = true
		_cards.add_child(one)
		var pop := one.create_tween()
		pop.tween_interval(0.07 * i)
		pop.tween_property(one, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pop.tween_interval(maxf(0.0, WAIT - 0.32 - 0.07 * i))  # the finger that steers must not choose by chance
		pop.tween_property(one, "disabled", false, 0.0)
		if cards[i].get("super", false):
			var breath := one.create_tween().set_loops()
			breath.tween_interval(0.6)
			breath.tween_property(one, "rotation", 0.03, 0.12)
			breath.tween_property(one, "rotation", -0.03, 0.2)
			breath.tween_property(one, "rotation", 0.0, 0.12)


func _card(card: Dictionary, species: String, size: Vector2) -> Button:
	var one := Button.new()
	one.flat = true
	one.focus_mode = Control.FOCUS_NONE
	one.size = size
	for state: String in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]:
		one.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	var paper := TextureRect.new()
	paper.texture = load(Hud.ART % ("hugs_card_" + ("gold" if card.get("super", false) else "violet" if card.get("boost", false) else "blue")))
	paper.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	paper.size = size
	paper.mouse_filter = Control.MOUSE_FILTER_IGNORE
	one.add_child(paper)
	var side := size.x * 0.66
	var art := Hud.picture_of(picture(card.id, species), side)
	art.size = Vector2.ONE * side
	art.position = Vector2(size.x * 0.5 - side / 2.0, size.y * 0.352 - side / 2.0)
	one.add_child(art)
	if card.get("super", false):  # what it has joined with
		var with := Hud.picture_of(picture(card.with, species), side * 0.46)
		with.size = Vector2.ONE * side * 0.46
		with.position = Vector2(size.x * 0.60, size.y * 0.40)
		one.add_child(with)
	var text := Ice.label("HUGS_" + (card.id as String).to_upper(), 30)
	text.position = Vector2(size.x * 0.15, size.y * 0.635)
	text.size = Vector2(size.x * 0.70, size.y * 0.13)
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	one.add_child(text)
	if tr(text.text).length() > 11:
		text.add_theme_font_size_override("font_size", 24)
	if card.get("super", false) or int(card.level) <= 1:
		var word := Label.new()
		word.text = "HUGS_SUPER" if card.get("super", false) else "HUGS_NEW"
		word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		Hud.outlined(word, 44)
		word.add_theme_color_override("font_color", Color("#ffe14d"))
		word.size = Vector2(size.x, 60)
		word.position.y = size.y * 0.775
		one.add_child(word)
	else:
		for k in HugsBook.MOST:
			var star := Hud.picture_of(STAR, size.x * 0.13)
			star.size = Vector2.ONE * size.x * 0.13
			star.pivot_offset = star.size / 2.0
			star.position = Vector2(size.x * (0.5 + (k - 2) * 0.135) - star.size.x / 2.0, size.y * 0.805)
			if k >= int(card.level):
				star.modulate = Color(0.35, 0.50, 0.68, 0.35)
			one.add_child(star)
			if k == int(card.level) - 1:
				var blink := star.create_tween().set_loops()
				blink.tween_property(star, "scale", Vector2.ONE * 1.35, 0.35).set_trans(Tween.TRANS_SINE)
				blink.tween_property(star, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_SINE)
	one.pressed.connect(_on_card.bind(one, card))
	return one


func _on_card(one: Button, card: Dictionary) -> void:
	if not is_instance_valid(_cards) or _cards.has_meta("done"):
		return
	_cards.set_meta("done", true)
	for other in _cards.get_children():
		if other is Button and other != one:
			other.create_tween().tween_property(other, "scale", Vector2.ZERO, 0.14)
	var pop := one.create_tween()
	pop.tween_property(one, "scale", Vector2.ONE * 1.14, 0.1)
	pop.tween_property(one, "scale", Vector2.ZERO, 0.14)
	pop.tween_callback(func() -> void:
		close_cards()
		taken.emit(card))


## The chest: one, two or three powers at once.
func show_prize(prize: Dictionary, species: String) -> void:
	close_cards()
	_way.hide()
	show_stick(Vector2.INF, Vector2.ZERO)
	_prize = HugsPrize.make(prize, species)
	_prize.done.connect(func() -> void:
		_prize = null
		_way.show()
		prize_taken.emit())
	_root.add_child(_prize)


func showing() -> bool:
	return is_instance_valid(_prize)


func close_prize() -> void:
	if showing():
		_prize.queue_free()
		_way.show()
	_prize = null


func close_cards() -> void:
	if is_instance_valid(_cards):
		_cards.name = "Old"
		_way.show()
		_cards.queue_free()
	_cards = null


func choosing() -> bool:
	return is_instance_valid(_cards)


# --- words and the end ---

func shout(text: String, color := Color.WHITE, high := 0.30) -> void:
	var word := Label.new()
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	Hud.outlined(word, 96)
	word.add_theme_constant_override("outline_size", 28)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(1000, 150)
	word.pivot_offset = word.size / 2.0
	word.position = _root.size * Vector2(0.5, high) - word.size / 2.0
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(0.9)
	pop.tween_property(word, "modulate:a", 0.0, 0.3)
	pop.tween_callback(word.queue_free)


## won: the giant went home happy, one may go on without an end. Otherwise everybody hugs the penguin.
func show_end(play: HugsRound, won: bool, record: bool) -> void:
	_way.hide()
	_count.hide()
	_hearts.hide()
	_giant.hide()
	_ring.hide()
	_row.hide()
	var end := Control.new()
	end.name = "End"
	end.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	end.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(end)
	var paper := PanelContainer.new()
	paper.name = "Result"
	paper.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var look := IceBox.make("window", 0.5)
	look.content_margin_left = 48.0
	look.content_margin_right = 48.0
	look.content_margin_top = 34.0
	look.content_margin_bottom = 16.0
	paper.add_theme_stylebox_override("panel", look)
	paper.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	paper.grow_horizontal = Control.GROW_DIRECTION_BOTH
	end.add_child(paper)
	var top := VBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_theme_constant_override("separation", -4)
	paper.add_child(top)
	top.add_child(Ice.label("HUGS_WON" if won else "HUGS_END", 50))
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 14)
	top.add_child(line)
	line.add_child(Hud.picture_of(load(Hud.ART % "hugs_hug"), 84))
	line.add_child(Ice.label(str(play.hugs), 60))
	var gap := Control.new()
	gap.custom_minimum_size.x = 24
	line.add_child(gap)
	line.add_child(Hud.picture_of(CoinBar.COIN, 64))
	line.add_child(Ice.label("+%d" % play.coins, 60))
	if record:
		var sticker := Label.new()
		sticker.text = "SLIDE_RECORD"
		Hud.outlined(sticker, 60)
		sticker.add_theme_color_override("font_color", Color("#ffe14d"))
		sticker.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
		sticker.position += Vector2(270, 40)
		sticker.rotation = 0.16
		end.add_child(sticker)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 30)
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	end.add_child(row)
	if won:
		var on := SlideHud._big_button("HUGS_ON", "res://assets/icons/play.svg")
		on.name = "On"
		on.pressed.connect(func() -> void:
			end.name = "Old"
			end.queue_free()
			_row.show()
			_ring.show()
			_way.show()
			_count.show()
			_hearts.show()
			on_pressed.emit())
		row.add_child(on)
	else:
		var again := SlideHud._big_button("SLIDE_AGAIN", "res://assets/icons/play.svg")
		again.name = "Again"
		again.pressed.connect(again_pressed.emit)
		row.add_child(again)
