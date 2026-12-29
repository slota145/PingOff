class_name KartCareerMap
extends Screen
## A map of the career (the author's pictures): the stops, a cup for every land, the golden arena. The kart of the player stands at the next stop and drives
## there after a race. A tap on a stop shows what waits there; the small picture below leads to the other map.

signal chosen(stop: int)
signal closed

## The picture is always as big as this inside; the sheet fills the screen.
const SHEET := Vector2(1600, 900)
## Of both maps, in the order of KartCareer.
const PICTURES: Array[String] = ["kart_career", "kart_career_2"]
const STOPS: Array[Vector2] = [Vector2(122, 618), Vector2(213, 688), Vector2(344, 693), Vector2(480, 455), Vector2(642, 633), Vector2(720, 690), Vector2(830, 705), Vector2(929, 668),
	Vector2(904, 500), Vector2(803, 433), Vector2(697, 378), Vector2(986, 399), Vector2(1180, 626), Vector2(1265, 686), Vector2(1387, 701), Vector2(1230, 389), Vector2(1335, 235),
	Vector2(506, 818), Vector2(334, 793), Vector2(197, 721), Vector2(272, 592), Vector2(660, 425), Vector2(822, 517), Vector2(1005, 628), Vector2(1342, 622),
	Vector2(1313, 510), Vector2(1176, 472), Vector2(1057, 415), Vector2(1149, 340), Vector2(1392, 205)]
## Where the road bends on the way to a stop.
const BENDS: Dictionary[int, Array] = {3: [Vector2(455, 640), Vector2(408, 520)], 4: [Vector2(590, 480), Vector2(640, 550)], 8: [Vector2(975, 610), Vector2(955, 540)],
	11: [Vector2(650, 320), Vector2(780, 258), Vector2(930, 290)], 12: [Vector2(1090, 455), Vector2(1155, 530)], 15: [Vector2(1500, 650), Vector2(1430, 520), Vector2(1330, 420)], 16: [Vector2(1215, 330)],
	18: [Vector2(420, 826)], 19: [Vector2(245, 765)], 20: [Vector2(180, 660), Vector2(215, 612)], 21: [Vector2(345, 545), Vector2(366, 490), Vector2(407, 425), Vector2(525, 392)], 22: [Vector2(745, 455)],
	23: [Vector2(905, 585)], 24: [Vector2(1120, 662), Vector2(1235, 662)], 25: [Vector2(1388, 565)], 27: [Vector2(1100, 445)], 28: [Vector2(1030, 385), Vector2(1080, 352)], 29: [Vector2(1235, 310), Vector2(1318, 255)]}
const CUPS: Dictionary[String, Vector2] = {"snow": Vector2(434, 790), "room": Vector2(958, 796), "dino": Vector2(722, 338), "space": Vector2(1475, 788),
	"candy": Vector2(692, 778), "sea": Vector2(407, 432), "castle": Vector2(1408, 520)}

## Which of the two maps this is.
var map := 0
var car := "red"
var species := "kaniek"
## What the last race brought (Save.career_over() and "stop"), empty = just looking.
var news: Dictionary = {}
var _sheet: Control
var _pawn: Control
var _screws: Label
var _screw_box: Control
var _tools: Button
var _window: Screen
var _next := 0
var _time := 0.0
var _ring: Control
var _busy := false
## Prizes of golden cups, still to be shown.
var _prizes: Array[String] = []
var _backed := -1


func _ready() -> void:
	name = "Career"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	map = Save.kart.career.map
	_next = Save.career_stop(map)
	_sheet = Control.new()
	_sheet.name = "Sheet"
	_sheet.size = SHEET
	_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_sheet)
	var picture := TextureRect.new()
	picture.texture = load(Hud.ART.replace(".png", ".jpg") % PICTURES[map])
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.size = SHEET
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sheet.add_child(picture)
	for land in KartCareer.lands(map):
		_put_cup(land)
	_ring = Control.new()
	_ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ring.position = STOPS[_next]
	_ring.draw.connect(_draw_ring)
	_sheet.add_child(_ring)
	for i in range(KartCareer.FIRST[map], KartCareer.FINALS[map] + 1):
		_put_stop(i)
	_put_pawn()
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(safe)
	var area := Control.new()
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(area)
	_screw_box = screw_box()
	area.add_child(_screw_box)
	_screws = _screw_box.get_node("Number")
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(go_back)
	area.add_child(home)
	_tools = Button.new()
	_tools.name = "Tools"
	_tools.custom_minimum_size = Vector2(150, 150)
	_tools.size = _tools.custom_minimum_size
	_tools.position = Vector2(0, 96)
	_tools.focus_mode = Control.FOCUS_NONE
	Ice.card(_tools, Ice.PAPER, Color.TRANSPARENT)
	var box := Hud.picture_of(load(Hud.ART % "kart_tools"), 126)
	box.position = Vector2(12, 8)
	box.size = Vector2(126, 126)
	_tools.add_child(box)
	_tools.pressed.connect(open_tools)
	area.add_child(_tools)
	Ice.badge(_tools)
	_other_map(area)
	if KartCareer.is_final(_next) and int(Save.kart.career.stars[_next]) > 0:
		_offer_season(area)
	resized.connect(_fit)
	_fit()
	_refresh()
	_season_sign(area)
	if not news.is_empty():
		_tell()
	_prizes = Save.new_prizes()
	if not _prizes.is_empty():
		create_tween().tween_callback(_show_prize).set_delay(1.1)


## The plate with the golden screws.
static func screw_box() -> Control:
	var out := Panel.new()
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var paper := StyleBoxFlat.new()
	paper.bg_color = Color("#1f4f86")
	paper.border_color = Color("#bfe9ff")
	paper.set_border_width_all(5)
	paper.set_corner_radius_all(38)
	out.add_theme_stylebox_override("panel", paper)
	out.size = Vector2(206, 76)
	out.pivot_offset = Vector2(44, 38)
	var picture := Hud.picture_of(load(Hud.ART % "kart_screw"), 84)
	picture.size = Vector2(84, 84)
	picture.position = Vector2(2, -4)
	out.add_child(picture)
	var number := Label.new()
	number.name = "Number"
	Hud.outlined(number, 42)
	number.position = Vector2(86, 4)
	number.size = Vector2(108, 66)
	number.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	number.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	out.add_child(number)
	return out


func _fit() -> void:
	var big := maxf(size.x / SHEET.x, size.y / SHEET.y)
	_sheet.scale = Vector2.ONE * big
	_sheet.position = (size - SHEET * big) * Vector2(0.5, 0.62)  # the sky may be cut off, not the cups


func _refresh() -> void:
	_screws.text = str(int(Save.kart.career.screws))
	Ice.show_badge(_tools.get_node("Badge"), Save.can_buy_part(), false)


# --- what is on the map ---

func _put_cup(land: String) -> void:
	var cup := Hud.picture_of(load(Hud.ART % ("kart_cup_" + land)), 120)
	cup.name = "Cup" + land.capitalize()
	var side := 98.0 if land in ["dino", "room"] else 116.0
	cup.size = Vector2(side, side)
	cup.pivot_offset = Vector2(side / 2.0, side)
	cup.position = CUPS[land] - Vector2(side / 2.0, side * 0.9)
	_sheet.add_child(cup)
	if not land in Save.kart.career.cups:  # a shadow: here belongs something
		cup.modulate = Color(0.12, 0.2, 0.36, 0.3)


func _put_stop(i: int) -> void:
	var button := Button.new()
	button.name = "Stop%d" % i
	button.flat = true
	button.focus_mode = Control.FOCUS_NONE
	var room := Vector2(330, 190) if KartCareer.is_final(i) else Vector2(86, 84)
	button.size = room
	button.position = STOPS[i] - room / 2.0
	button.disabled = i > _next
	for state: String in ["normal", "hover", "pressed", "disabled", "focus"]:
		button.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	button.pressed.connect(open_stop.bind(i))
	_sheet.add_child(button)
	var got := int(Save.kart.career.stars[i])
	if KartCareer.is_champion(i):
		var head := Hud.picture_of(load(Hud.ART % ("penguin_champ_" + KartCareer.land_of(i))), 74)
		head.name = "Champion"
		head.size = Vector2(74, 74)
		head.position = Vector2(6, -34)
		head.mouse_filter = Control.MOUSE_FILTER_IGNORE
		button.add_child(head)
		if i > _next:
			head.modulate = Color(0.55, 0.62, 0.75, 0.9)
	var signs := KartSign.kinds(Save.career_at(i))
	for k in signs.size():
		var sign_ := KartSign.new(signs[k], 50.0 if not KartCareer.is_final(i) else 60.0)
		sign_.position = Vector2(room.x / 2.0 - sign_.size.x / 2.0 + (k - (signs.size() - 1) / 2.0) * 46.0, -40.0 if not KartCareer.is_champion(i) else -72.0)
		button.add_child(sign_)
		if i > _next:
			sign_.modulate = Color(0.75, 0.8, 0.9, 0.92)
	for k in got:
		var star := Hud.picture_of(load("res://assets/ui/battle_star.png"), 34)
		star.name = "Star%d" % k
		star.size = Vector2(34, 34)
		star.pivot_offset = Vector2(17, 17)
		star.position = Vector2(room.x / 2.0 - 17 + (k - (got - 1) / 2.0) * 30.0, room.y * 0.5 + 4 - 6 * float(got == 3 and k == 1))
		button.add_child(star)


func _put_pawn() -> void:
	_pawn = Control.new()
	_pawn.name = "Pawn"
	_pawn.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sheet.add_child(_pawn)
	var from: int = news.get("stop", _next)
	_pawn.position = STOPS[from if news.get("first", false) else _next]
	var kart := Hud.picture_of(load(Hud.ART % ("kart_car_" + car)), 112)
	kart.size = Vector2(112, 84)
	kart.position = Vector2(-56, -78)
	var head := Hud.picture_of(load(Hud.ART % ("penguin_" + species)), 62)
	head.size = Vector2(62, 62)
	head.position = Vector2(-34, -112)
	_pawn.add_child(head)
	_pawn.add_child(kart)


func _draw_ring() -> void:
	if _busy:
		return
	var big := Vector2(100, 46) if KartCareer.is_final(_next) else Vector2(38, 24)
	for i in 2:
		var t := fmod(_time * 0.7 + i * 0.5, 1.0)
		_ring.draw_set_transform(Vector2.ZERO, 0.0, big * (1.0 + 0.55 * t) / 40.0)
		_ring.draw_arc(Vector2.ZERO, 40.0, 0.0, TAU, 40, Color(1.0, 0.85, 0.2, 1.0 - t), 7.0, true)


func _process(delta: float) -> void:
	_time += delta
	_ring.queue_redraw()
	if not _busy:
		_pawn.rotation = 0.05 * sin(_time * 3.0)


# --- after a race ---

func _tell() -> void:
	var stop: int = news.stop
	var button: Button = _sheet.get_node("Stop%d" % stop)
	for k in int(news.get("stars", 0)):
		var star := button.get_node_or_null("Star%d" % k) as Control
		if star:
			star.scale = Vector2.ZERO
			star.create_tween().tween_property(star, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(0.3 + 0.2 * k)
	var cup: String = news.get("cup", "")
	var show_ := create_tween()
	show_.tween_interval(0.9)
	if CUPS.has(cup):
		var picture: Control = _sheet.get_node("Cup" + cup.capitalize())
		picture.scale = Vector2.ZERO
		show_.tween_callback(Sounds.play.bind(self, "success", -4.0))
		show_.tween_property(picture, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if news.get("first", false) and _next != stop:
		_busy = true
		show_.tween_callback(Sounds.play.bind(self, "kart_rev", -9.0))
		var at := STOPS[stop]
		for to: Vector2 in BENDS.get(_next, []) + [STOPS[_next]]:
			show_.tween_callback(_turn_pawn.bind(to.x < at.x))
			show_.tween_property(_pawn, "position", to, maxf(0.18, at.distance_to(to) / 420.0))
			at = to
		show_.tween_callback(_turn_pawn.bind(false))
		show_.tween_callback(set.bind("_busy", false))
		show_.tween_property(_pawn, "scale", Vector2(1.2, 0.8), 0.1)
		show_.tween_property(_pawn, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## The kart on its picture looks to the right.
func _turn_pawn(left: bool) -> void:
	_pawn.scale.x = -1.0 if left else 1.0


## Which round of the map this is.
func _season_sign(area: Control) -> void:
	if Save.career_season(map) < 2 or area.has_node("Season"):
		return
	var word := Label.new()
	word.name = "Round"
	Hud.outlined(word, 54)
	word.text = tr("KART_SEASON") % Save.career_season(map)
	word.add_theme_color_override("font_color", Color("#ffe14d"))
	word.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	word.grow_horizontal = Control.GROW_DIRECTION_BOTH
	area.add_child(word)


func _show_prize() -> void:
	if _prizes.is_empty() or is_instance_valid(_window) and not _window.is_queued_for_deletion():
		return
	var prize := KartPrize.new()
	prize.id = _prizes.pop_front()
	prize.done.connect(func(wear: bool) -> void:
		if wear:
			var kind := prize.id.get_slice("_", 0)
			Save.dress_kart(Save.kart.car, kind, prize.id.trim_prefix(kind + "_"))
			Sounds.play(self, "dress", -6.0)
		if not _prizes.is_empty():
			create_tween().tween_callback(_show_prize).set_delay(0.3))
	_window = prize
	add_child(prize)


func _offer_season(area: Control) -> void:
	var button := Button.new()
	button.name = "Season"
	button.theme_type_variation = "BigButton"
	button.text = tr("KART_SEASON") % (Save.career_season(map) + 1)
	button.icon = load("res://assets/icons/play.svg")
	button.add_theme_font_size_override("font_size", 40)
	button.add_theme_constant_override("icon_max_width", 40)
	button.custom_minimum_size = Vector2(290, 96)
	button.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	button.grow_horizontal = Control.GROW_DIRECTION_BOTH
	button.pressed.connect(func() -> void:
		Save.new_season(map)
		_again())
	area.add_child(button)


## Everything anew, with the map that is saved.
func _again() -> void:
	var kart: GDScript = load("res://scripts/world/kart.gd")
	kart.first = "map"
	kart.news = {}
	Game.go(Game.KART)


## A small picture of the other map with an arrow.
func _other_map(area: Control) -> void:
	var button := Button.new()
	button.name = "OtherMap"
	button.custom_minimum_size = Vector2(156, 114)
	button.size = button.custom_minimum_size
	button.focus_mode = Control.FOCUS_NONE
	button.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	button.position = Vector2(0, -114)
	var look := Ice.card(button, Ice.SKY, Ice.ORANGE, true, false, 0.6)
	look.picture = load("res://assets/ui/%s_card.jpg" % PICTURES[1 - map])
	(button.get_theme_stylebox("pressed") as IceBox).picture = look.picture
	var arrow := Hud.picture_of(load("res://assets/icons/play.svg"), 56)
	arrow.name = "Arrow"
	arrow.size = Vector2(56, 56)
	arrow.position = Vector2(94, 50)
	button.add_child(arrow)
	button.pressed.connect(func() -> void:
		Sounds.play(self, "click", -8.0)
		Save.look_at_map(1 - map)
		_again())
	area.add_child(button)


# --- windows ---

func open_stop(stop: int) -> void:
	if is_instance_valid(_window) or stop > _next:
		return
	Sounds.play(self, "click", -8.0)
	var card := KartStop.new()
	card.stop = stop
	card.go.connect(func() -> void: chosen.emit(stop))
	_window = card
	add_child(card)


func open_tools() -> void:
	if is_instance_valid(_window):
		return
	Sounds.play(self, "click", -8.0)
	var shop := KartWorkshop.new()
	shop.changed.connect(_refresh)
	_window = shop
	add_child(shop)


func go_back() -> void:
	if _backed == Engine.get_process_frames():  # the button of the phone tells the race and this map
		return
	_backed = Engine.get_process_frames()
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		_window.go_back()
		return
	closed.emit()
	queue_free()
