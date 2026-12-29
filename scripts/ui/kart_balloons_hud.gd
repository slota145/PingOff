class_name KartBalloonsHud
extends KartHud
## The screen of the balloon battle: arenas instead of tracks, points and time instead of laps, a round map.

signal teams_changed

var _teams: Button
var _clock: Label
var _mine: Label
var _their: Label
var _my_mark: KartBalloonMark
var _their_mark: KartBalloonMark
var _radar: KartRadar
var _aim: KartAimMark


func _races() -> bool:
	return false


func _prices() -> Dictionary[String, int]:
	return Catalog.KART_ARENAS


func _is_open(id: String) -> bool:
	return Save.arena_open(id)


func _tracks_here() -> Array:
	return Catalog.KART_ARENAS.keys()


func _best() -> Dictionary:
	return {} if Save.kart.balloons.teams else Save.kart.balloons.best


func _card_picture(id: String) -> String:
	return "res://assets/ui/kart_arena_%s.jpg" % id


func _make_choice() -> void:
	super()
	_teams = Button.new()
	_teams.name = "Teams"
	_teams.custom_minimum_size = Vector2(226, 84)
	_teams.size = _teams.custom_minimum_size
	_teams.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_teams.position = Vector2(4, 32)
	_teams.pressed.connect(func() -> void:
		Save.kart.balloons.teams = not Save.kart.balloons.teams
		Save.save_game()
		teams_changed.emit())
	_choose.add_child(_teams)


func show_all(species: String, car: String, track: String, others: bool) -> void:
	show_choice(species, track, others)
	_species = species
	_here = track
	_show_garage(car)
	_show_switch(_teams, "KART_TEAMS", Save.kart.balloons.teams)


func _make_run() -> void:
	super()
	_clock = _number(74)
	_clock.position = Vector2(-90, -10)
	_mine = _number(64)
	_their = _number(64)
	_my_mark = _mark()
	_their_mark = _mark()
	_their_mark.color = KartFighterActor.RED
	_radar = KartRadar.new()
	_radar.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_radar.size = Vector2(196, 196)
	_radar.position = Vector2(-322, -4)
	_run.add_child(_radar)
	_aim = KartAimMark.new()
	_root.add_child(_aim)
	_root.move_child(_aim, 0)


func _number(font: int) -> Label:
	var label := Label.new()
	Hud.outlined(label, font)
	label.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	label.size = Vector2(180, 90)
	label.pivot_offset = label.size / 2.0
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_run.add_child(label)
	return label


func _mark() -> KartBalloonMark:
	var mark := KartBalloonMark.new()
	mark.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	mark.size = Vector2(56, 78)
	_run.add_child(mark)
	return mark


func start_battle(game: KartMelee) -> void:
	_screws.hide()
	_choose.hide()
	_run.show()
	_bar.amount = 0
	_place.text = ""
	_laps.hide()
	_map.hide()
	_place.visible = not game.teams
	_their.visible = game.teams
	_their_mark.visible = game.teams
	# alone: place, time, points; teams: blue, time, red
	_put(_place, -270, -26)
	_put(_my_mark, -250 if game.teams else 96, 2)
	_put(_mine, -260 if game.teams else 86, -8)
	_put(_their_mark, 194, 2)
	_put(_their, 80, -8)
	for label: Label in [_mine, _their]:
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_radar.heads.clear()
	for who in game.fighters:
		_radar.heads.append(load("res://assets/ui/penguin_%s.png" % who.species))
	_radar.hide()
	pad.who = game.me
	pad.auto = Save.kart.auto
	show_battle(game)


## So far from the middle of the upper edge.
static func _put(what: Control, x: float, y: float) -> void:
	var size_ := what.size
	what.offset_left = x
	what.offset_right = x + size_.x
	what.offset_top = y
	what.offset_bottom = y + size_.y


func lamp(lit: int) -> void:
	super(lit)
	_laps.hide()
	_map.hide()
	if lit >= 3:
		_radar.show()


func show_battle(game: KartMelee) -> void:
	_radar.show_battle(game)
	var left := ceili(game.left)
	var text := "%d:%02d" % [left / 60, left % 60]
	if text != _clock.text:
		_clock.text = text
		_clock.add_theme_color_override("font_color", Color("#ff8a5c") if left <= 10 else Color.WHITE)
		if left <= 10:
			_bump(_clock)
	_count(_mine, game.points_of(0) if game.teams else game.me.points)
	if game.teams:
		_count(_their, game.points_of(1))
	elif game.me.place != _shown:
		_shown = game.me.place
		_place.text = "%d." % _shown
		_place.add_theme_color_override("font_color", PLACE_COLORS[_shown - 1])


func _count(label: Label, points: int) -> void:
	if label.text != str(points):
		label.text = str(points)
		_bump(label)


func _bump(label: Label) -> void:
	label.scale = Vector2.ONE * 1.5
	label.create_tween().tween_property(label, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## at = where on the screen the one stands who would be hit (Vector2.INF = nobody).
func aim(at: Vector2) -> void:
	_aim.on = at != Vector2.INF
	if _aim.on:
		_aim.position = at if _aim._size < 0.1 else _aim.position.lerp(at, 0.5)


func over() -> void:
	super()
	aim(Vector2.INF)
