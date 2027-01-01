class_name HeroHud
extends CanvasLayer
## The screen of the heroes: choosing the penguin and the suit, the thumbs, golden fish found and where the next one is, the clock of a course, a new hero.

signal back_pressed
signal go_pressed
signal chosen(species: String)
signal hero_chosen(hero: String)
signal card_closed

const STAR := preload("res://assets/icons/star.svg")
const WARN := Color("#ffe14d")

var pad: HeroPad
var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _name: Label
var _pick: Control
var _now := ""
var _cards: Dictionary[String, Button] = {}
var _window: Screen
var _count: HBoxContainer
var _number: Label
var _clock: PanelContainer
var _clock_text: Label
var _clock_stars: Array[TextureRect] = []
var _arrow: Control
var _arrow_far := 0
var _arrow_way := Vector2.ZERO
var _card: Control
var _fish: Texture2D = load("res://assets/ui/hero_fish.png")
var _streaks: Control
var _fast := 0.0
var _time := 0.0


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_streaks = Control.new()
	_streaks.set_anchors_preset(Control.PRESET_FULL_RECT)
	_streaks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_streaks.draw.connect(_draw_streaks)
	_root.add_child(_streaks)
	_arrow = Control.new()
	_arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_arrow.draw.connect(_draw_arrow)
	_arrow.hide()
	_root.add_child(_arrow)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	pad = HeroPad.new()
	pad.hide()
	_area.add_child(pad)
	_bar = CoinBar.new()
	_area.add_child(_bar)
	_count = HBoxContainer.new()
	_count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_count.position = Vector2(8, 116)
	_count.add_theme_constant_override("separation", 8)
	_area.add_child(_count)
	_count.add_child(Hud.picture_of(_fish, 88))
	_number = Label.new()
	Hud.outlined(_number, 50)
	_count.add_child(_number)
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)
	_make_clock()
	_make_choice()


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
	_pick = PenguinPicker.opener(_choose, Vector2(0, 30), Vector2(-240, 20), open_list)
	var go := SlideHud._big_button("HERO_GO", "res://assets/icons/play.svg")
	go.name = "Go"
	go.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	go.grow_horizontal = Control.GROW_DIRECTION_BOTH
	go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	go.pressed.connect(go_pressed.emit)
	_choose.add_child(go)
	var column := VBoxContainer.new()
	column.name = "Heroes"
	column.add_theme_constant_override("separation", 10)
	_choose.add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	column.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	column.grow_vertical = Control.GROW_DIRECTION_BOTH
	column.offset_top = 48
	column.offset_bottom = 48
	for hero in HeroBook.ORDER:
		var card := Button.new()
		card.name = hero
		card.custom_minimum_size = Vector2(226, 172)
		card.pressed.connect(hero_chosen.emit.bind(hero))
		column.add_child(card)
		_cards[hero] = card


func show_heroes(hero: String, fish: int) -> void:
	for id in _cards:
		var card := _cards[id]
		for child in card.get_children():
			child.queue_free()
		var open := HeroBook.open(id, fish)
		Ice.card(card, (HeroBook.HEROES[id].color as Color).lightened(0.62) if open else Ice.PAPER, Ice.GREEN if id == hero else Color.TRANSPARENT)
		var face := Hud.picture_of(load("res://assets/ui/hero_face_%s.png" % id), 118)
		face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		face.offset_top = 10
		face.offset_bottom = -46
		if not open:
			face.modulate = Color(0.35, 0.47, 0.62, 0.75)
		card.add_child(face)
		if open:
			var title := Ice.label("HERO_" + id.to_upper(), 28)
			title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
			title.offset_top = -50
			title.offset_bottom = -12
			card.add_child(title)
		else:
			var line := HBoxContainer.new()
			line.alignment = BoxContainer.ALIGNMENT_CENTER
			line.mouse_filter = Control.MOUSE_FILTER_IGNORE
			line.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
			line.offset_top = -62
			line.offset_bottom = -8
			line.add_child(Hud.picture_of(_fish, 52))
			line.add_child(Ice.label("%d/%d" % [fish, int(HeroBook.HEROES[id].fish)], 34))
			card.add_child(line)
	show_fish(fish)


func refuse(hero: String) -> void:
	Ice.shake(_cards[hero], "egg_crack", 1.4)


func show_runner(species: String, others: bool) -> void:
	_name.text = "NAME_" + species.to_upper()
	_now = species
	_pick.visible = others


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
	if is_instance_valid(_card):
		_close_card()
		return true
	return false


# --- in the city ---

func set_running() -> void:
	_choose.hide()
	pad.show()


func show_fish(found: int) -> void:
	_number.text = "%d/%d" % [found, HeroBook.FISH.size()]


func coins_from(at: Vector2, count: int) -> void:
	_bar.coins_from(_root, at, count)


func _make_clock() -> void:
	_clock = PanelContainer.new()
	_clock.add_theme_stylebox_override("panel", Ice.wide("plate", Color.WHITE, 24.0))
	_clock.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_clock.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_clock.position.x -= 90.0  # left of the faces
	_clock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clock.hide()
	_area.add_child(_clock)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_theme_constant_override("separation", 6)
	_clock.add_child(line)
	for k in 3:
		var star := Hud.picture_of(STAR, 54)
		line.add_child(star)
		_clock_stars.append(star)
	_clock_text = Ice.label("", 44)
	_clock_text.custom_minimum_size.x = 150
	line.add_child(_clock_text)


## rings = "3/10"; the stars go out one after another.
func show_clock(on: bool, rings := "", stars := 0) -> void:
	_clock.visible = on
	if not on:
		return
	_clock_text.text = rings
	for k in 3:
		_clock_stars[k].modulate = Color.WHITE if k < stars else Color(0.35, 0.47, 0.62, 0.4)


## An arrow with a golden fish: on the edge of the screen if it is out of sight, or over the fish.
func show_arrow(camera: Camera3D, to: Vector3) -> void:
	_arrow.visible = to != Vector3.INF
	if not _arrow.visible:
		return
	var view := _root.size
	var local := camera.global_transform.affine_inverse() * to
	var at := Vector2.ZERO
	var inner := Rect2(Vector2(80, 210), view - Vector2(240, 480))
	var seen := local.z < -1.0
	if seen:
		at = camera.unproject_position(to + Vector3(0, 3.0, 0))
		seen = inner.grow(70.0).has_point(at)
	_arrow_far = int(camera.global_position.distance_to(to))
	if seen:
		_arrow_way = Vector2.DOWN
	else:
		var way := Vector2(local.x, -local.y * 0.6)
		if local.z > 0.0:
			way.y = absf(way.y) * 0.3
		way = way.normalized() if way.length() > 0.01 else Vector2.RIGHT
		var half := inner.size / 2.0
		at = inner.get_center() + way * minf(half.x / maxf(absf(way.x), 0.001), half.y / maxf(absf(way.y), 0.001))
		_arrow_way = way
	_arrow.position = at if seen else _arrow.position.lerp(at, 0.25)
	_arrow.modulate.a = 0.95 if _arrow_far > 12 else 0.0
	_arrow.queue_redraw()


func _draw_arrow() -> void:
	var r := 36.0 * (1.0 + 0.06 * sin(_time * 6.0))
	var tip := _arrow_way * (r + 22.0)
	var side := _arrow_way.orthogonal() * 17.0
	_arrow.draw_colored_polygon(PackedVector2Array([tip, _arrow_way * (r - 2.0) + side, _arrow_way * (r - 2.0) - side]), Color("#ffc928"))
	_arrow.draw_circle(Vector2.ZERO, r + 5.0, Color("#ffc928"), true, -1.0, true)
	_arrow.draw_texture_rect(_fish, Rect2(Vector2(-r, -r), Vector2(r, r) * 2.0), false)


## Bright lines rush past when it is really fast.
func rush(fast: float) -> void:
	_fast = fast
	_streaks.visible = fast > 0.02
	if _streaks.visible:
		_streaks.queue_redraw()


func _draw_streaks() -> void:
	var view := _streaks.size
	var middle := view * Vector2(0.5, 0.46)
	for k in 26:
		var a := TAU * k / 26.0 + 0.4 * sin(k * 5.3)
		var t := fposmod(_time * 2.6 + k * 0.377, 1.0)
		var way := Vector2(cos(a), sin(a) * 0.8)
		var near := view.x * (0.34 + 0.36 * t)
		_streaks.draw_line(middle + way * near, middle + way * (near + 60.0 + 130.0 * t), Color(1, 1, 1, 0.34 * _fast * sin(t * PI)), 3.0, true)


func shout(text: String, color := Color.WHITE, high := 0.26) -> void:
	var word := Label.new()
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	Hud.outlined(word, 84)
	word.add_theme_constant_override("outline_size", 26)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(1100, 130)
	word.pivot_offset = word.size / 2.0
	word.position = _root.size * Vector2(0.5, high) - word.size / 2.0
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for old in _root.get_children():  # never one word on another
		if old is Label:
			old.queue_free()
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(0.9)
	pop.tween_property(word, "modulate:a", 0.0, 0.3)
	pop.tween_callback(word.queue_free)


## Stars of a finished course fly up in the middle.
func show_stars(stars: int) -> void:
	for k in 3:
		var star := TextureRect.new()
		star.texture = STAR
		star.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		star.size = Vector2(130, 130)
		star.pivot_offset = star.size / 2.0
		star.position = _root.size * Vector2(0.5, 0.42) + Vector2((k - 1) * 140.0, 18.0 * absf(k - 1)) - star.size / 2.0
		star.modulate = Color.WHITE if k < stars else Color(0.25, 0.36, 0.52, 0.55)
		star.scale = Vector2.ZERO
		star.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_root.add_child(star)
		var pop := star.create_tween()
		pop.tween_interval(0.18 * k)
		if k < stars:
			pop.tween_callback(func() -> void: Sounds.play(self, "hero_ring", -5.0, 1.0 + 0.14 * k))
		pop.tween_property(star, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pop.tween_interval(1.5 - 0.18 * k)
		pop.tween_property(star, "modulate:a", 0.0, 0.3)
		pop.tween_callback(star.queue_free)


## A new hero: a big card in the middle, everything waits.
func show_new(hero: String) -> void:
	pad.let_go()
	pad.hide()
	_card = Control.new()
	_card.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.add_child(_card)
	var dim := ColorRect.new()
	dim.color = Color(0.06, 0.18, 0.38, 0.6)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_card.add_child(dim)
	var rays := Control.new()
	rays.set_anchors_preset(Control.PRESET_FULL_RECT)
	rays.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rays.draw.connect(func() -> void:
		var middle := rays.size * Vector2(0.5, 0.46)
		for k in 14:
			var a := TAU * k / 14.0 + _time * 0.35
			rays.draw_colored_polygon(PackedVector2Array([middle, middle + Vector2.from_angle(a) * 900.0, middle + Vector2.from_angle(a + 0.2) * 900.0]), Color((HeroBook.HEROES[hero].color as Color).lightened(0.5), 0.30)))
	_card.add_child(rays)
	var beat := rays.create_tween().set_loops()
	beat.tween_callback(rays.queue_redraw)
	beat.tween_interval(0.03)
	var art := Hud.picture_of(load("res://assets/ui/hero_full_%s.png" % hero), 400)
	art.size = Vector2(420, 420)
	art.pivot_offset = art.size / 2.0
	art.position = _root.size * Vector2(0.5, 0.45) - art.size / 2.0
	art.scale = Vector2.ZERO
	_card.add_child(art)
	var pop := art.create_tween()
	pop.tween_property(art, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for k in 2:
		var word := Label.new()
		word.text = ["HERO_NEW", "HERO_" + hero.to_upper()][k]
		word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		Hud.outlined(word, [60, 76][k])
		word.add_theme_constant_override("outline_size", 24)
		word.add_theme_color_override("font_color", [WARN, Color.WHITE][k])
		word.size = Vector2(1100, 110)
		word.position = Vector2(_root.size.x / 2.0 - 550.0, [14.0, _root.size.y * 0.5 + 158.0][k])
		_card.add_child(word)
	var on := SlideHud._big_button("HERO_TRY", "res://assets/icons/play.svg")
	on.name = "On"
	_card.add_child(on)
	on.size = Vector2(300, 104)
	on.position = Vector2(_root.size.x / 2.0 - 150.0, _root.size.y - 124.0)
	on.pressed.connect(_close_card)


func _close_card() -> void:
	if is_instance_valid(_card):
		_card.queue_free()
		_card = null
		pad.show()
		card_closed.emit()


func _process(delta: float) -> void:
	_time += delta
