class_name KartHud
extends RaceHud
## The screen of the kart race: like the belly race, but with a garage, a gas pedal, a map and laps.

signal car_chosen(id: String)
signal auto_changed(on: bool)

var pad: KartPad
var wind: KartWind
var _garage: Button
var _track: Button
var _auto: Button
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


func _make_choice() -> void:
	super()
	(_pick.get_node("List") as Control).position = Vector2(-370, -40)  # not in front of the kart
	_track = Button.new()
	_track.name = "Track"
	_track.custom_minimum_size = Vector2(300, 176)
	_track.size = _track.custom_minimum_size
	_track.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_track.position = Vector2(4, -180)
	_track.pressed.connect(open_tracks)
	_choose.add_child(_track)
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
		_show_auto()
		auto_changed.emit(Save.kart.auto))
	_choose.add_child(_auto)
	_show_auto()


## Who holds the gas: the thumb or the kart itself.
func _show_auto() -> void:
	for old in _auto.get_children():
		_auto.remove_child(old)
		old.queue_free()
	var on: bool = Save.kart.auto
	Ice.card(_auto, Color("#b9f3c4") if on else Ice.PAPER, Color.TRANSPARENT)
	var switch := KartSwitch.new()
	switch.on = on
	switch.position = Vector2(16, 21)
	_auto.add_child(switch)
	var text := Ice.label("KART_AUTO", 25)
	text.position = Vector2(100, 24)
	_auto.add_child(text)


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
	list.chosen.connect(track_chosen.emit)
	_window = list
	_root.add_child(list)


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
	_here = track
	KartTracks.fill(_track, track, false)
	var sign_ := Label.new()  # there is more behind it
	Hud.outlined(sign_, 34)
	sign_.text = "KART_TRACK"
	sign_.position = Vector2(16, 6)
	_track.add_child(sign_)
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


func run_with(race: KartRound) -> void:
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


func over() -> void:
	pad.hide()
	wind.fast = 0.0
	wind.draft = 0.0


func _process(delta: float) -> void:
	_time += delta


func _input(_event: InputEvent) -> void:
	pass  # the pad does it
