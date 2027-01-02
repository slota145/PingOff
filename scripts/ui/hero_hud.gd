class_name HeroHud
extends CanvasLayer
## The screen of the heroes: choosing the penguin and the suit, the thumbs, golden fish found and where the next one is, the clock of a course, a new hero.

signal back_pressed
signal go_pressed
signal base_pressed
signal chosen(species: String)
signal hero_chosen(hero: String)
signal film_skipped
signal card_closed
signal trail_chosen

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
var _arrow: HeroMark
var _gem: HeroMark
var _foe: HeroMark
var _foe_bar: HeroFoeBar
var _gems_row: HBoxContainer
var _gems: Label
var _calls: Array[HeroMark] = []
var _arts: Dictionary[String, Texture2D] = {}
var _heart: Texture2D = load("res://assets/ui/hugs_heart.png")
var _helps: Label
var _helps_row: HBoxContainer
var _helped := 0
var _card: Control
var medal: SeaMedal
var _fame: Button
var _film: Control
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
	for kind in HeroDeeds.KINDS:
		_arts[kind] = load("res://assets/ui/hero_%s.png" % {"fire": "flame", "gang": "masked"}.get(kind, kind))
	for k in HeroDeeds.AT_ONCE + 1:
		var mark := HeroMark.new()
		mark.color = Color("#ff5d8f")
		_root.add_child(mark)
		_calls.append(mark)
	_arrow = HeroMark.new()
	_arrow.art = _fish
	_root.add_child(_arrow)
	_gem = HeroMark.new()
	_gem.color = Color("#43d8f2")
	_gem.art = load("res://assets/ui/robot_crystal.png")
	_root.add_child(_gem)
	_foe = HeroMark.new()
	_foe.color = Color("#ff4038")
	_foe.wide = 46.0
	_root.add_child(_foe)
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
	_helps_row = HBoxContainer.new()
	_helps_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_helps_row.position = Vector2(8, 208)
	_helps_row.add_theme_constant_override("separation", 8)
	_area.add_child(_helps_row)
	_helps_row.add_child(Hud.picture_of(_heart, 78))
	_helps = Label.new()
	Hud.outlined(_helps, 50)
	_helps_row.add_child(_helps)
	_gems_row = HBoxContainer.new()
	_gems_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_gems_row.position = Vector2(8, 296)
	_gems_row.add_theme_constant_override("separation", 8)
	_gems_row.hide()
	_area.add_child(_gems_row)
	_gems_row.add_child(Hud.picture_of(_gem.art, 78))
	_gems = Label.new()
	Hud.outlined(_gems, 50)
	_gems_row.add_child(_gems)
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)
	_make_clock()
	_foe_bar = HeroFoeBar.new()
	_area.add_child(_foe_bar)
	_foe_bar.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_make_medal()
	_make_choice()


## The badge beside the coins: a window before one starts, only a picture in the city.
func _make_medal() -> void:
	_fame = Button.new()
	_fame.name = "Fame"
	_fame.flat = true
	_fame.focus_mode = Control.FOCUS_NONE
	_fame.add_theme_stylebox_override("hover", StyleBoxEmpty.new())
	_fame.add_theme_stylebox_override("pressed", StyleBoxEmpty.new())
	_fame.position = Vector2(318, 0)
	_fame.size = Vector2(124, 124)
	_fame.pressed.connect(open_fame)
	_area.add_child(_fame)
	medal = SeaMedal.new()
	medal.family = "hero"
	medal.radius = 50.0
	medal.position = Vector2(60, 58)
	_fame.add_child(medal)
	medal.show_rank(Save.hero_rank())


func open_fame() -> void:
	if is_instance_valid(_window) or not _choose.visible:
		return
	Sounds.play(self, "click", -6.0)
	var window := HeroFame.new()
	window.chosen.connect(trail_chosen.emit)
	_window = window
	_root.add_child(window)


func busy() -> bool:
	return is_instance_valid(_window) or is_instance_valid(_card) or is_instance_valid(_film)


## Stars jump out of a point of the screen and fly into the badge.
func stars_from(at: Vector2, count: int) -> void:
	var goal := _fame.global_position + medal.position - Vector2(26, 26)
	for i in count:
		var star := Hud.picture_of(load("res://assets/ui/battle_star.png"), 52)
		star.size = Vector2(52, 52)
		star.pivot_offset = Vector2(26, 26)
		star.position = at - Vector2(26, 26)
		star.scale = Vector2.ZERO
		star.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_root.add_child(star)
		var fly := star.create_tween()
		fly.tween_interval(0.10 * i)
		fly.tween_property(star, "scale", Vector2.ONE * 1.3, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		fly.parallel().tween_property(star, "position", star.position + Vector2.from_angle(-PI / 2 + (i - count * 0.5) * 0.5) * 90.0, 0.3).set_ease(Tween.EASE_OUT)
		fly.tween_property(star, "position", goal, 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		fly.parallel().tween_property(star, "scale", Vector2.ONE * 0.7, 0.55)
		fly.tween_callback(func() -> void:
			Sounds.play(self, "star_dust", -16.0, 1.0 + 0.08 * i)
			_ring_up()
			star.queue_free())


## A full ring waits for the next badge to be shown.
func _ring_up() -> void:
	var now := Save.hero_rank()
	medal.rank = int(Save.hero.get("medal", 1))
	var full := 1.0 if int(now.rank) > medal.rank else float(now.have) / float(now.need)
	var grow := medal.create_tween()
	grow.tween_property(medal, "part", full, 0.25)
	grow.parallel().tween_property(medal, "scale", Vector2.ONE * 1.25, 0.10)
	grow.tween_property(medal, "scale", Vector2.ONE, 0.16)


## A new badge: gives = what Save.next_hero_medal() says. Smaller and higher than at sea, so the hero stays in the picture.
func promote(gives: Dictionary) -> void:
	var show := SeaPromotion.new()
	show.family = "hero"
	show.rank = gives.rank
	show.gives = gives
	_root.add_child(show)
	show.pivot_offset = Vector2(show.size.x / 2.0, 0)
	show.scale = Vector2.ONE * 0.7
	show.goal = show.get_transform().affine_inverse() * (_fame.global_position + medal.position)
	show.over.connect(_ring_up)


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
	var base := Hud.button_of("hero_cave", 168)
	base.name = "Base"
	base.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	base.position = Vector2(4, -226)
	base.pressed.connect(base_pressed.emit)
	_choose.add_child(base)
	var sign_ := Label.new()
	sign_.text = "HERO_BASE"
	sign_.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	Hud.outlined(sign_, 42)
	sign_.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	sign_.position = Vector2(-10, -56)
	sign_.size = Vector2(196, 52)
	_choose.add_child(sign_)
	var column := VBoxContainer.new()  # rows of four, the last one on the right, clear of the button
	column.name = "Heroes"
	column.add_theme_constant_override("separation", 10)
	_choose.add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	column.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	column.grow_vertical = Control.GROW_DIRECTION_BOTH
	column.offset_top = 48
	column.offset_bottom = 48
	var row: HBoxContainer
	for hero in HeroBook.ORDER:
		if _cards.size() % 4 == 0:
			row = HBoxContainer.new()
			row.alignment = BoxContainer.ALIGNMENT_END
			row.add_theme_constant_override("separation", 10)
			column.add_child(row)
		var card := Button.new()
		card.name = hero
		card.custom_minimum_size = Vector2(166, 158)
		card.pressed.connect(hero_chosen.emit.bind(hero))
		row.add_child(card)
		_cards[hero] = card


func show_heroes(hero: String, fish: int, helps: int) -> void:
	for id in _cards:
		var card := _cards[id]
		for child in card.get_children():
			child.queue_free()
		var open := HeroBook.open(id, fish, helps)
		Ice.card(card, (HeroBook.HEROES[id].color as Color).lightened(0.62) if open else Ice.PAPER, Ice.GREEN if id == hero else Color.TRANSPARENT)
		var face := Hud.picture_of(load("res://assets/ui/hero_face_%s.png" % id), 104)
		face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		face.offset_top = 10
		face.offset_bottom = -46
		if not open:
			face.modulate = Color(0.35, 0.47, 0.62, 0.75)
		card.add_child(face)
		if open:
			var title := Ice.label("HERO_" + id.to_upper(), 20 if tr("HERO_" + id.to_upper()).length() < 13 else 17)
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
			var by_heart: bool = HeroBook.HEROES[id].has("helps")
			line.add_child(Hud.picture_of(_heart if by_heart else _fish, 46))
			line.add_child(Ice.label("%d/%d" % [helps if by_heart else fish, int(HeroBook.HEROES[id].get("helps" if by_heart else "fish"))], 30))
			card.add_child(line)
	show_fish(fish)
	show_helps(helps)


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
	if is_instance_valid(_film):
		film_skipped.emit()
		return true
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		_window.go_back()
		return true
	if is_instance_valid(_card):
		_close_card()
		return true
	return false


# --- a film ---

## Black bars, and a button to go on with the game.
func show_film(on: bool) -> void:
	if is_instance_valid(_film):
		_film.queue_free()
		_film = null
	_root.visible = not on
	if not on:
		return
	pad.let_go()
	_film = Control.new()
	_film.set_anchors_preset(Control.PRESET_FULL_RECT)
	_film.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_film)
	for k in 2:
		var bar := ColorRect.new()
		bar.color = Color("#0c1420")
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bar.set_anchors_preset(Control.PRESET_TOP_WIDE if k == 0 else Control.PRESET_BOTTOM_WIDE)
		bar.offset_top = 0 if k == 0 else -62
		bar.offset_bottom = 62 if k == 0 else 0
		_film.add_child(bar)
	var on_ := Button.new()
	on_.name = "Skip"
	on_.flat = true
	on_.focus_mode = Control.FOCUS_NONE
	on_.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	on_.offset_left = -190
	on_.offset_top = -150
	on_.offset_right = -50
	on_.offset_bottom = -30
	on_.draw.connect(func() -> void:
		var middle := on_.size / 2.0
		on_.draw_circle(middle, 54.0, Color(1, 1, 1, 0.85), true, -1.0, true)
		on_.draw_circle(middle, 47.0, Color("#3a84e6"), true, -1.0, true)
		for k in 2:
			var x := middle.x - 24.0 + 24.0 * k
			on_.draw_colored_polygon(PackedVector2Array([Vector2(x, middle.y - 20), Vector2(x + 25, middle.y), Vector2(x, middle.y + 20)]), Color.WHITE))
	on_.pressed.connect(film_skipped.emit)
	_film.add_child(on_)


## A great name in the film.
func film_title(key: String, color: Color) -> void:
	if not is_instance_valid(_film):
		return
	for other in _film.find_children("*", "Label", false, false):
		other.queue_free()
	var word := Label.new()
	word.text = key
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	Hud.outlined(word, 104)
	word.add_theme_constant_override("outline_size", 30)
	word.add_theme_color_override("font_color", color.lightened(0.35))
	word.size = Vector2(1400, 150)
	word.pivot_offset = word.size / 2.0
	word.position = Vector2(_film.size.x / 2.0 - 700.0, _film.size.y - 250.0)
	word.scale = Vector2.ONE * 2.2
	word.modulate.a = 0.0
	_film.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "modulate:a", 1.0, 0.1)
	pop.parallel().tween_property(word, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(0.95)
	pop.tween_property(word, "modulate:a", 0.0, 0.25)
	pop.tween_callback(word.queue_free)


# --- in the city ---

func set_running() -> void:
	_choose.hide()
	pad.show()


func show_fish(found: int) -> void:
	_number.text = "%d/%d" % [found, HeroBook.FISH.size()]


## Crystals for the next robot; nothing when all robots are awake.
func show_gems(gems: int) -> void:
	for id in HeroBook.ROBOT_ORDER:
		if gems < int(HeroBook.ROBOTS[id].crystals):
			_gems.text = "%d/%d" % [gems, HeroBook.ROBOTS[id].crystals]
			_gems_row.show()
			if gems > 0 and pad.visible:
				_gems_row.pivot_offset = Vector2(40, 40)
				var pop := _gems_row.create_tween()
				pop.tween_property(_gems_row, "scale", Vector2.ONE * 1.45, 0.14)
				pop.tween_property(_gems_row, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			return
	_gems_row.hide()


## Good deeds; until the next hero comes also how many it takes.
func show_helps(helps: int) -> void:
	var goal := 0
	for id in HeroBook.ORDER:
		var need := int(HeroBook.HEROES[id].get("helps", 0))
		if need > helps and (goal == 0 or need < goal):
			goal = need
	_helps.text = "%d/%d" % [helps, goal] if goal else str(helps)
	if helps > _helped and pad.visible:
		_helps_row.pivot_offset = Vector2(40, 40)
		var pop := _helps_row.create_tween()
		pop.tween_property(_helps_row, "scale", Vector2.ONE * 1.45, 0.14)
		pop.tween_property(_helps_row, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_helped = helps


func coins_from(at: Vector2, count: int) -> void:
	_bar.coins_from(_root, at, count, 30 if _bar.coming() < 12 else maxi(1, count / 4))  # after a mighty blow one still wants to see something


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


## The golden fish, everybody who calls for help (the one to go to also from the edge of the screen), or the way home of who sits on the back.
func show_marks(camera: Camera3D, fish: Vector3, deeds: HeroDeeds, gem := Vector3.INF) -> void:
	var nearest := deeds.nearest()
	var n := 0
	for deed in deeds.deeds:
		if n >= _calls.size() or _foe_bar.visible and not deeds.with_me:  # one thing at a time
			break
		var mark := _calls[n]
		if deed.state == "done" or (deeds.with_me and deed != nearest):
			continue
		if deed != nearest and deed.at.distance_to(camera.global_position) > 240.0:
			continue
		mark.art = _heart if deed.state == "with" else _arts[deed.kind]
		mark.wide = 40.0 if deed == nearest else 30.0
		mark.point(camera, deeds.spot(deed), _root.size, deed == nearest)
		n += 1
	for k in range(n, _calls.size()):
		_calls[k].hide()
	_arrow.point(camera, fish + Vector3(0, 3, 0) if fish != Vector3.INF else fish, _root.size, true)
	_gem.point(camera, gem + Vector3(0, 2, 0) if gem != Vector3.INF else gem, _root.size, true)
	for k in n:
		_arrow.keep_off(_calls[k])
		_gem.keep_off(_calls[k])
	_gem.keep_off(_arrow)


## The face of a great foe shows where it is; near it, how much of its machine still holds.
func show_foe(camera: Camera3D, who: HeroVillains.Villain, free: bool) -> void:
	if who == null or who.state in ["beaten", "gone"]:
		_foe.hide()
		_foe_bar.hide()
		return
	var far := camera.global_position.distance_to(who.at)
	_foe_bar.show_foe(who if free and far < 150.0 else null)
	var head := who.at + Vector3(0, 22.0 if who.id == "mors" else 18.0 if who.id == "frost" else 30.0, 0)
	_foe.art = load("res://assets/ui/hero_foe_%s.png" % who.id)
	_foe.point(camera, Vector3.INF if far < 90.0 and camera.is_position_in_frustum(who.at + Vector3(0, 8.0, 0)) else head, _root.size, true)
	for mark: HeroMark in _calls + [_arrow, _gem]:
		mark.keep_off(_foe)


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


## A new hero or a robot: a big card in the middle, everything waits.
func show_new(hero: String) -> void:
	var metal := HeroBook.ROBOTS.has(hero)
	var shine: Color = (HeroBook.ROBOTS[hero] if metal else HeroBook.HEROES[hero]).color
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
			rays.draw_colored_polygon(PackedVector2Array([middle, middle + Vector2.from_angle(a) * 900.0, middle + Vector2.from_angle(a + 0.2) * 900.0]), Color(shine.lightened(0.5), 0.30)))
	_card.add_child(rays)
	var beat := rays.create_tween().set_loops()
	beat.tween_callback(rays.queue_redraw)
	beat.tween_interval(0.03)
	var art := Hud.picture_of(load("res://assets/ui/%s_full_%s.png" % ["robot" if metal else "hero", hero]), 400)
	art.size = Vector2(560, 560) if metal else Vector2(420, 420)
	art.pivot_offset = art.size / 2.0
	art.position = _root.size * Vector2(0.5, 0.45) - art.size / 2.0
	art.scale = Vector2.ZERO
	_card.add_child(art)
	var pop := art.create_tween()
	pop.tween_property(art, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for k in 2:
		var word := Label.new()
		word.text = (["ROBOT_NEW", "ROBOT_" + hero.to_upper()] if metal else ["HERO_NEW", "HERO_" + hero.to_upper()])[k]
		word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		Hud.outlined(word, [60, 76][k])
		word.add_theme_constant_override("outline_size", 24)
		word.add_theme_color_override("font_color", [WARN, Color.WHITE][k])
		word.size = Vector2(1100, 110)
		word.position = Vector2(_root.size.x / 2.0 - 550.0, [14.0, _root.size.y * 0.5 + 158.0][k])
		_card.add_child(word)
	var on := SlideHud._big_button("ROBOT_TRY" if metal else "HERO_TRY", "res://assets/icons/play.svg")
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
