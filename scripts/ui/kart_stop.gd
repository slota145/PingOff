class_name KartStop
extends Screen
## What waits at a stop of the career: the track, whom to beat and what for. One big button.

signal go

var stop := 0


func _ready() -> void:
	var at := KartCareer.at(stop, Save.kart.career.season)
	var box := make_window("", 14)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(row)
	var card := Button.new()
	card.name = "Track"
	card.custom_minimum_size = Vector2(430, 250)
	card.focus_mode = Control.FOCUS_NONE
	var look := Ice.card(card, Ice.SKY, Color.TRANSPARENT, false, false, 0.7)
	look.picture = load(("res://assets/ui/kart_arena_%s.jpg" if at.balloons else "res://assets/ui/kart_track_%s.jpg") % at.track)
	(card.get_theme_stylebox("pressed") as IceBox).picture = look.picture
	card.pressed.connect(_start)
	row.add_child(card)
	var signs := KartSign.kinds(at)
	for k in signs.size():
		var sign_ := KartSign.new(signs[k], 104.0)
		sign_.position = Vector2(-22 + k * 98.0, -26)
		card.add_child(sign_)
	var who := KartCareer.rivals(stop)
	var side := VBoxContainer.new()
	side.alignment = BoxContainer.ALIGNMENT_CENTER
	side.add_theme_constant_override("separation", 8)
	row.add_child(side)
	if who.is_empty():  # one of the first three
		for place: int in [1, 2, 3]:
			var line := HBoxContainer.new()
			line.add_theme_constant_override("separation", 10)
			side.add_child(line)
			var medal := RaceMedal.new()
			medal.place = place
			medal.custom_minimum_size = Vector2(70, 70)
			line.add_child(medal)
			for k in KartCareer.stars(place):
				line.add_child(Hud.picture_of(load("res://assets/ui/battle_star.png"), 44))
	else:
		var heads := GridContainer.new()
		heads.columns = 2 if who.size() > 1 else 1
		side.add_child(heads)
		for land in who:
			heads.add_child(Hud.picture_of(load(Hud.ART % ("penguin_champ_" + land)), 108 if who.size() > 1 else 176))
		if who.size() == 1:
			side.add_child(Ice.label("NAME_CHAMP_" + who[0].to_upper(), 36))
		var cup := Hud.picture_of(load(Hud.ART % ("kart_cup_" + KartCareer.land_of(stop))), 190)
		cup.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		if stop == KartCareer.FINAL and KartCareer.prize(int(Save.kart.career.gold) + 1) != "":  # and something to wear
			var prizes := VBoxContainer.new()
			prizes.alignment = BoxContainer.ALIGNMENT_CENTER
			cup.custom_minimum_size *= 0.8
			prizes.add_child(cup)
			var thing := KartPrize.picture(KartCareer.prize(int(Save.kart.career.gold) + 1), 120.0)
			thing.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			prizes.add_child(thing)
			row.add_child(prizes)
		else:
			row.add_child(cup)
	var start := Button.new()
	start.name = "Go"
	start.text = "SLIDE_GO"
	start.icon = load("res://assets/icons/play.svg")
	start.theme_type_variation = "BigButton"
	start.add_theme_font_size_override("font_size", 46)
	start.add_theme_constant_override("icon_max_width", 48)
	start.custom_minimum_size = Vector2(330, 108)
	start.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	start.pressed.connect(_start)
	box.add_child(start)


func _start() -> void:
	go.emit()


func go_back() -> void:
	queue_free()
