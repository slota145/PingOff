class_name SeaHud
extends CanvasLayer
## The screen of the open sea: choosing the ship and the crew, the thumbs, the map, coins and short words.

signal back_pressed
signal go_pressed
signal ship_chosen(id: String)
signal sailor_chosen(slot: int, species: String)
signal map_opened
signal yard_opened
signal course_chosen(mark: Dictionary)

var _word: Label
var pad: SeaPad
var marks: SeaMarks
## The Kraken's ink on the glass.
var ink: SeaInk
var _root: Control
var _area: Control
var _bar: CoinBar
var _choose: Control
var _run: Control
var _crew: HBoxContainer
var _name: Label
var _cards: Dictionary[String, Button] = {}
var _go: Button
var _price: PanelContainer
var _window: Screen
var _white: ColorRect
var _stars: HBoxContainer


func _ready() -> void:
	_root = _layer(self)
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	marks = SeaMarks.new()
	_root.add_child(marks)
	ink = SeaInk.new()
	_root.add_child(ink)
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	_run = _layer(_area)
	_run.hide()
	pad = SeaPad.new()
	pad.name = "Pad"
	_run.add_child(pad)
	var chart := Hud.button_of("sea_map", 112)
	chart.name = "Map"
	chart.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	chart.position = Vector2(-236, -4)
	chart.pressed.connect(map_opened.emit)
	_run.add_child(chart)
	_bar = CoinBar.new()
	_area.add_child(_bar)
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)
	_make_choice()
	_white = ColorRect.new()
	_white.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_white.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_white.hide()
	_root.add_child(_white)


func _layer(parent: Node) -> Control:
	var one := Control.new()
	one.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	one.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(one)
	return one


func _make_choice() -> void:
	_choose = _layer(_area)
	_crew = HBoxContainer.new()
	_crew.name = "Crew"
	_crew.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_crew.add_theme_constant_override("separation", 10)
	_crew.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_crew.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_crew.position.x += 70
	_choose.add_child(_crew)
	var row := GridContainer.new()
	row.columns = 4
	row.name = "Ships"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("h_separation", 8)
	row.add_theme_constant_override("v_separation", 8)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_choose.add_child(row)
	for id: String in Catalog.SHIPS:
		var card := Button.new()
		card.name = id
		card.custom_minimum_size = Vector2(140, 108)
		card.pressed.connect(ship_chosen.emit.bind(id))
		row.add_child(card)
		_cards[id] = card
	_name = Label.new()
	Hud.outlined(_name, 54)
	_name.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_name.position = Vector2(8, -302)
	_choose.add_child(_name)
	_go = Button.new()
	_go.name = "Go"
	_go.theme_type_variation = "BigButton"
	_go.add_theme_font_size_override("font_size", 44)
	_go.add_theme_constant_override("icon_max_width", 48)
	_go.custom_minimum_size = Vector2(310, 112)
	_go.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_go.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_go.pressed.connect(go_pressed.emit)
	_choose.add_child(_go)
	var yard := Hud.button_of("sea_yard", 150)
	yard.name = "Yard"
	yard.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	yard.position = Vector2(-230, -280)
	yard.pressed.connect(yard_opened.emit)
	_choose.add_child(yard)


# --- choosing ---

func show_choice(ship: String, crew: Array) -> void:
	_run.hide()
	_choose.show()
	marks.hide()
	_name.text = "SHIP_" + ship.to_upper()
	for id in _cards:
		var card := _cards[id]
		_clear(card)
		Ice.card(card, Color("#ffe48a") if id == ship else Ice.PAPER, Ice.ORANGE if id == ship else Color.TRANSPARENT)
		var file := Hud.ART % ("sea_ship_" + id)
		var picture := Hud.picture_of(load(file if ResourceLoader.exists(file) else Hud.ART % "sea_ship"), 86)
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
		card.add_child(picture)
		if not Save.has_ship(id):
			var lock := Hud.picture_of(load("res://assets/ui/lock.png"), 46)
			lock.size = Vector2(46, 46)
			lock.position = Vector2(88, 56)
			card.add_child(lock)
	_clear(_crew)
	for i in crew.size():
		_crew.add_child(_sailor(i, crew[i], crew))
	var open := Save.has_ship(ship)
	_go.text = "SEA_GO" if open else ""
	_go.icon = load("res://assets/icons/play.svg") if open else null
	if is_instance_valid(_price):
		_price.queue_free()
	if not open:
		_price = Ice.price(Catalog.SHIPS[ship], Save.coins >= Catalog.SHIPS[ship], 50)
		_price.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		_price.grow_horizontal = Control.GROW_DIRECTION_BOTH
		_price.grow_vertical = Control.GROW_DIRECTION_BOTH
		_go.add_child(_price)


func _clear(what: Control) -> void:
	for old in what.get_children():
		what.remove_child(old)
		old.queue_free()


## One of the crew: a face with its job; a tap changes it for another one.
func _sailor(slot: int, species: String, crew: Array) -> Button:
	var card := Button.new()
	card.name = "Sailor%d" % slot
	card.custom_minimum_size = Vector2(118, 140)
	Ice.card(card, Color("#ffe48a") if slot == 0 else Ice.PAPER, Catalog.COLORS[Catalog.RARITY[species]])
	var face := Hud.picture_of(load(Hud.ART % ("penguin_" + species)), 84)
	face.size = Vector2(90, 90)
	face.position = Vector2(14, 8)
	card.add_child(face)
	var job := Hud.picture_of(load("res://assets/ui/sea_%s.png" % ("wheel" if slot == 0 else SeaCrew.ICONS[SeaCrew.job(species)])), 50)
	job.size = Vector2(50, 50)
	job.position = Vector2(34, 86)
	card.add_child(job)
	card.pressed.connect(func() -> void:
		if is_instance_valid(_window):
			return
		var list := SeaPicker.new()
		list.now = species
		list.aboard = crew
		list.chosen.connect(func(one: String) -> void: sailor_chosen.emit(slot, one))
		_window = list
		_root.add_child(list))
	return card


func too_poor() -> void:
	Ice.shake(_go)
	_bar.shake()


# --- ashore ---

## The three stars of this island: a treasure, somebody helped, something played with. bits < 0 = not on land; new_ = this one was just won.
func show_stars(bits: int, new_ := 0) -> void:
	if is_instance_valid(_stars):
		_stars.queue_free()
	_stars = null
	if bits < 0:
		return
	_stars = HBoxContainer.new()
	_stars.name = "Stars"
	_stars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stars.add_theme_constant_override("separation", 14)
	_stars.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_run.add_child(_stars)
	_stars.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	for i in 3:
		var have := bits & (1 << i) != 0
		var one := Hud.picture_of(load("res://assets/ui/sea_%s.png" % ["shovel", "rescue", "star"][i]), 76)
		one.custom_minimum_size = Vector2(76, 76)
		one.pivot_offset = Vector2(38, 38)
		one.modulate = Color.WHITE if have else Color(0.80, 0.88, 1.0, 0.66)
		_stars.add_child(one)
		if have:
			var tick := Hud.picture_of(load("res://assets/ui/battle_star.png"), 40)
			tick.size = Vector2(40, 40)
			tick.position = Vector2(46, 44)
			one.add_child(tick)
		if new_ == 1 << i:
			var pop := one.create_tween()
			one.scale = Vector2.ONE * 2.4
			pop.tween_property(one, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# --- sailing ---

func sail() -> void:
	_choose.hide()
	_run.show()
	marks.show()


func show_run(on: bool) -> void:
	_run.visible = on
	marks.visible = on


func open_map(all: Array[Dictionary], here: Vector2, yaw: float, course: Vector2) -> void:
	if is_instance_valid(_window):
		return
	var map := SeaMapWindow.new()
	map.marks = all
	map.here = here
	map.yaw = yaw
	map.course = course
	map.chosen.connect(course_chosen.emit)
	_window = map
	_root.add_child(map)
	pad.let_go()


## done(ship) is called when it closes.
func open_yard(ship: String, captain: String, done: Callable) -> void:
	if is_instance_valid(_window):
		return
	var yard := SeaYard.new()
	yard.ship = ship
	yard.captain = captain
	_window = yard
	yard.tree_exited.connect(func() -> void:
		if is_inside_tree() and not is_queued_for_deletion():
			done.call(yard.ship))
	_root.add_child(yard)


func window_open() -> bool:
	return is_instance_valid(_window) and not _window.is_queued_for_deletion()


func close_window() -> bool:
	if not window_open():
		return false
	_window.go_back()
	return true


func coins_from(at: Vector2, count: int) -> void:
	_bar.coins_from(_root, at, count)


func flash() -> void:
	_white.color = Color.WHITE
	_white.show()
	var fade := _white.create_tween()
	fade.tween_property(_white, "color:a", 0.0, 0.5)
	fade.tween_callback(_white.hide)


func shout(text: String, color: Color, big := false, stay := 0.7) -> void:
	if is_instance_valid(_word):  # one word at a time
		_word.hide()
	var word := Label.new()
	_word = word
	word.text = text
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Hud.outlined(word, 124 if big else 78)
	word.add_theme_constant_override("outline_size", 34 if big else 22)
	word.add_theme_color_override("font_color", color)
	word.size = Vector2(1300, 200)
	word.pivot_offset = word.size / 2.0
	word.position = _root.size * Vector2(0.5, 0.25) - word.size / 2.0
	word.rotation = randf_range(-0.05, 0.05)
	word.scale = Vector2.ONE * 0.2
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(word)
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(stay)
	pop.tween_property(word, "modulate:a", 0.0, 0.25)
	pop.tween_callback(word.queue_free)
