class_name KartHud
extends RaceHud
## The screen of the kart race: like the belly race, but with a garage, a gas pedal, a map and laps.

signal car_chosen(id: String)
signal auto_changed(on: bool)
signal stop_chosen(stop: int)
signal map_opened
signal map_closed
signal looks_pressed
signal ghost_changed
signal balloons_pressed

var pad: KartPad
var wind: KartWind
var _garage: Button
var _career: Button
var _balloons: Button
var _screws: Control
var _species := "kaniek"
var _track: Button
var _auto: Button
var _ghost: Button
var _looks: Button
var _here := ""
var _map: KartMap
var _lap: Label
var _laps: Control
var _lamps: KartLamps


func _prices() -> Dictionary[String, int]:
	return Catalog.KART_TRACKS


func _is_open(id: String) -> bool:
	return Save.kart_open(id)


## Twelve pictures would be too many here: only the chosen one, it opens all the others.
func _tracks_here() -> Array:
	return []


func _best() -> Dictionary:
	return Save.kart.best


func _card_picture(id: String) -> String:
	return "res://assets/ui/kart_track_%s.jpg" % id


func _ready() -> void:
	super()
	_teach = false


## Races have tracks, the career, the workshop and the ghost here; the balloon battle has not.
func _races() -> bool:
	return true


func _make_choice() -> void:
	super()
	(_pick.get_node("List") as Control).position = Vector2(-370, -40)  # not in front of the kart
	_make_garage()
	_make_track()
	if _races():
		_make_ways()


## The chosen track (or arena); it opens all the others.
func _make_track() -> void:
	_track = Button.new()
	_track.name = "Track"
	_track.custom_minimum_size = Vector2(230, 176)
	_track.size = _track.custom_minimum_size
	_track.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_track.position = Vector2(4, -180)
	_track.pressed.connect(open_tracks)
	_choose.add_child(_track)


func _make_ways() -> void:
	_career = Button.new()
	_career.name = "Career"
	_career.custom_minimum_size = Vector2(190, 176)
	_career.size = _career.custom_minimum_size
	_career.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_career.position = Vector2(246, -180)
	_career.pressed.connect(func() -> void:
		map_opened.emit()
		open_map(_species, {}))
	_choose.add_child(_career)
	var look := Ice.card(_career, Ice.SKY, Ice.ORANGE, true, false, 0.6)
	look.picture = load("res://assets/ui/kart_career_card.jpg")
	(_career.get_theme_stylebox("pressed") as IceBox).picture = look.picture
	var cup := Hud.picture_of(load(Hud.ART % "kart_cup_gold"), 128)
	cup.size = Vector2(128, 128)
	cup.position = Vector2(31, 2)
	_career.add_child(cup)
	var name_ := Label.new()
	Hud.outlined(name_, 34)
	name_.text = "KART_CAREER"
	name_.size = Vector2(190, 44)
	name_.position = Vector2(0, 122)
	name_.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_career.add_child(name_)
	Ice.badge(_career)
	_balloons = Button.new()
	_balloons.name = "Balloons"
	_balloons.custom_minimum_size = Vector2(190, 176)
	_balloons.size = _balloons.custom_minimum_size
	_balloons.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_balloons.position = Vector2(448, -180)
	_balloons.pressed.connect(balloons_pressed.emit)
	_choose.add_child(_balloons)
	var party := Ice.card(_balloons, Ice.SKY, Ice.ORANGE, true, false, 0.6)
	party.picture = load("res://assets/ui/kart_balloons_card.jpg")
	(_balloons.get_theme_stylebox("pressed") as IceBox).picture = party.picture
	var title := Label.new()
	Hud.outlined(title, 34)
	title.text = "KART_BALLOONS"
	title.size = Vector2(190, 44)
	title.position = Vector2(0, 122)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_balloons.add_child(title)
	_ghost = Button.new()
	_ghost.name = "Ghost"
	_ghost.custom_minimum_size = Vector2(226, 84)
	_ghost.size = _ghost.custom_minimum_size
	_ghost.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_ghost.position = Vector2(4, 32)
	_ghost.pressed.connect(func() -> void:
		Save.kart.ghost = not Save.kart.ghost
		Save.save_game()
		_show_switch(_ghost, "KART_GHOST", Save.kart.ghost)
		ghost_changed.emit())
	_choose.add_child(_ghost)
	_looks = Button.new()
	_looks.name = "Looks"
	_looks.custom_minimum_size = Vector2(196, 124)
	_looks.size = _looks.custom_minimum_size
	_looks.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_looks.position = Vector2(-210, 86)
	_looks.pressed.connect(looks_pressed.emit)
	_choose.add_child(_looks)
	var room := Ice.card(_looks, Ice.SKY, Ice.ORANGE, true, false, 0.6)
	room.picture = load("res://assets/ui/kart_shop_card.jpg")
	(_looks.get_theme_stylebox("pressed") as IceBox).picture = room.picture
	var word := Label.new()
	Hud.outlined(word, 32)
	word.text = "KART_LOOKS"
	word.size = Vector2(196, 40)
	word.position = Vector2(0, 76)
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_looks.add_child(word)


## The kart and who holds the gas.
func _make_garage() -> void:
	_garage = Button.new()
	_garage.name = "Garage"
	_garage.custom_minimum_size = Vector2(196, 176)
	_garage.size = _garage.custom_minimum_size
	_garage.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_garage.position = Vector2(-210, -100)
	_garage.pressed.connect(open_garage)
	_choose.add_child(_garage)
	_auto = Button.new()
	_auto.name = "Auto"
	_auto.custom_minimum_size = Vector2(226, 84)
	_auto.size = _auto.custom_minimum_size
	_auto.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_auto.position = Vector2(4, -60)
	_auto.pressed.connect(func() -> void:
		Save.kart.auto = not Save.kart.auto
		Save.save_game()
		_show_switch(_auto, "KART_AUTO", Save.kart.auto)
		auto_changed.emit(Save.kart.auto))
	_choose.add_child(_auto)
	_show_switch(_auto, "KART_AUTO", Save.kart.auto)


## A switch with its word: who holds the gas (the thumb or the kart itself), does the ghost drive.
func _show_switch(button: Button, word: String, on: bool) -> void:
	for old in button.get_children():
		button.remove_child(old)
		old.queue_free()
	Ice.card(button, Color("#b9f3c4") if on else Ice.PAPER, Color.TRANSPARENT)
	var switch := KartSwitch.new()
	switch.on = on
	switch.position = Vector2(16, 21)
	button.add_child(switch)
	var text := Ice.label(word, 25)
	text.position = Vector2(100, 24)
	button.add_child(text)


## The ghost on the little map.
func show_ghost(at: Vector3) -> void:
	_map.ghost = Vector2.INF if at == Vector3.INF else Vector2(at.x, at.z)


func _make_run() -> void:
	_run = Control.new()
	_run.set_anchors_preset(Control.PRESET_FULL_RECT)
	_run.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_run.hide()
	_area.add_child(_run)
	wind = KartWind.new()
	_root.add_child(wind)
	_root.move_child(wind, 0)
	_place = Label.new()
	Hud.outlined(_place, 120)
	_place.add_theme_constant_override("outline_size", 28)
	_place.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_place.size = Vector2(170, 140)
	_place.position = Vector2(-150, -26)
	_place.pivot_offset = _place.size / 2.0
	_place.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_run.add_child(_place)
	_laps = Control.new()
	_laps.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_laps.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_laps.position = Vector2(30, 14)
	_run.add_child(_laps)
	var flag := KartFlag.new()
	_laps.add_child(flag)
	_lap = Label.new()
	Hud.outlined(_lap, 54)
	_lap.position = Vector2(62, -14)
	_laps.add_child(_lap)
	_screws = KartCareerMap.screw_box()
	_screws.scale = Vector2.ONE * 0.8
	_screws.position = Vector2(8, 108)
	_screws.hide()
	_run.add_child(_screws)
	_map = KartMap.new()
	_map.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_map.size = Vector2(250, 180)
	_map.position = Vector2(-372, 0)
	_run.add_child(_map)
	pad = KartPad.new()
	pad.name = "Pad"
	pad.power_pressed.connect(power_pressed.emit)
	_run.add_child(pad)
	_lamps = KartLamps.new()
	_lamps.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_lamps.position = Vector2(-150, 120)
	_run.add_child(_lamps)
	_button = RaceButton.new()  # only so that the first race's code finds it
	_button.hide()
	_run.add_child(_button)


func open_tracks() -> void:
	if is_instance_valid(_window):
		return
	var list := KartTracks.new()
	list.now = _here
	list.arenas = not _races()
	list.chosen.connect(track_chosen.emit)
	_window = list
	_root.add_child(list)


## The map of the career covers everything. news: what the last race there brought.
func open_map(species: String, news: Dictionary) -> void:
	if is_instance_valid(_window):
		return
	var map := KartCareerMap.new()
	map.species = species
	map.car = Save.kart.car
	map.news = news
	map.chosen.connect(func(stop: int) -> void:
		map.queue_free()
		stop_chosen.emit(stop))
	map.closed.connect(func() -> void:
		_show_news()
		map_closed.emit())
	_window = map
	_root.add_child(map)


func _show_news() -> void:
	Ice.show_badge(_career.get_node("Badge"), Save.can_buy_part(), false)


## The name of a champion, below.
func meet(who: String) -> void:
	_choose.hide()
	shout(who, Color("#ffd23c"), true)
	var word := _root.get_child(-1) as Control
	word.position.y = _root.size.y * 0.80 - word.size.y / 2.0
	word.rotation = -0.03


func set_screws(count: int) -> void:
	(_screws.get_node("Number") as Label).text = str(count)
	_screws.scale = Vector2.ONE
	_screws.create_tween().tween_property(_screws, "scale", Vector2.ONE * 0.8, 0.3)


func open_garage() -> void:
	if is_instance_valid(_window):
		return
	var list := KartGarage.new()
	list.now = Save.kart.car
	list.chosen.connect(car_chosen.emit)
	_window = list
	_root.add_child(list)
	list.tree_exited.connect(func() -> void:
		if is_inside_tree():
			_bar.amount = -1)


func show_all(species: String, car: String, track: String, others: bool) -> void:
	show_choice(species, track, others)
	_species = species
	_show_news()
	_here = track
	_ghost.visible = KartGhost.there(track)
	_show_switch(_ghost, "KART_GHOST", Save.kart.ghost)
	_show_track(track, "KART_TRACK")
	_show_garage(car)


func _show_track(track: String, word: String) -> void:
	KartTracks.fill(_track, track, false, not _races())
	var sign_ := Label.new()  # there is more behind it
	Hud.outlined(sign_, 34)
	sign_.text = word
	sign_.position = Vector2(16, 6)
	_track.add_child(sign_)


func _show_garage(car: String) -> void:
	for old in _garage.get_children():
		_garage.remove_child(old)
		old.queue_free()
	Ice.card(_garage, Ice.PAPER, Color.TRANSPARENT)
	var file := Hud.ART % ("kart_car_" + car)
	var picture := Hud.picture_of(load(file if ResourceLoader.exists(file) else Hud.ART % "kart_car"), 120)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 10
	picture.offset_right = -10
	picture.offset_top = 8
	picture.offset_bottom = -44
	_garage.add_child(picture)
	var title := Ice.label("KART_" + car.to_upper(), 26)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -46
	title.offset_bottom = -10
	_garage.add_child(title)


func run_with(race: KartRound, career := false) -> void:
	_screws.visible = career
	(_screws.get_node("Number") as Label).text = "0"
	_choose.hide()
	_run.show()
	_bar.amount = 0
	_place.text = ""
	_laps.hide()
	_map.hide()
	_map.heads.clear()
	for who in race.racers:
		_map.heads.append(load("res://assets/ui/penguin_%s.png" % who.species))
	_map.show_track(race.track)
	pad.who = race.me
	pad.auto = Save.kart.auto


## 0 = dark, 1 red, 2 yellow, 3 green, 4 = gone.
func lamp(lit: int) -> void:
	_lamps.lit = lit
	_lamps.visible = lit < 4
	_lamps.queue_redraw()
	if lit >= 3:
		_laps.show()
		_map.show()


func show_drive(race: KartRound) -> void:
	_map.show_race(race)
	_lap.text = "%d/%d" % [race.lap_of(race.me), KartRound.LAPS]
	if race.me.place != _shown:
		_shown = race.me.place
		_place.text = "%d." % _shown
		_place.add_theme_color_override("font_color", PLACE_COLORS[_shown - 1])


## In the career also the screws, the cup and the new kart; the big button leads on.
func show_card(place: int, result: Dictionary, from: Vector2) -> void:
	super(place, result, from)
	if not result.has("passed"):
		return
	var again := _area.get_node("Again") as Button
	if result.passed:
		again.text = "KART_MAP"
	var line := _area.get_node("Result").get_child(0)
	line.add_child(Hud.picture_of(load(Hud.ART % "kart_screw"), 80))
	line.add_child(Ice.label("+%d" % int(result.screws), 66))
	var cup: String = result.cup
	if not result.passed:
		shout("KART_NEAR", Color("#8fe8ff"))
	elif cup != "":
		shout("KART_CUP", Color("#ffe14d"), true)
		_prize("Cup", Hud.ART % ("kart_cup_" + cup), "", false)
	if result.car != "":
		_prize("Car", Hud.ART % ("kart_car_" + str(result.car)), "KART_NEW_CAR", true)


## A big picture that jumps out beside the podium.
func _prize(name_: String, file: String, text: String, left: bool) -> void:
	var picture := Hud.picture_of(load(file), 290)
	picture.name = name_
	picture.size = Vector2(290, 250)
	picture.pivot_offset = picture.size / 2.0
	_area.add_child(picture)
	picture.position = Vector2(10 if left else _area.size.x - 300.0, _area.size.y * 0.5 - 100.0)
	if text != "":
		var word := Label.new()
		Hud.outlined(word, 50)
		word.text = text
		word.add_theme_color_override("font_color", Color("#ffe14d"))
		word.size = Vector2(330, 60)
		word.position = Vector2(-20, 226)
		word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		picture.add_child(word)
	picture.scale = Vector2.ZERO
	picture.create_tween().tween_property(picture, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(1.0 if left else 0.5)


func over() -> void:
	pad.hide()
	wind.fast = 0.0
	wind.draft = 0.0


func _process(delta: float) -> void:
	_time += delta


func _input(_event: InputEvent) -> void:
	pass  # the pad does it
