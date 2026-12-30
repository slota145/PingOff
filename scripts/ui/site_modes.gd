class_name SiteModes
extends Screen
## What to do on the building site: the sandbox, or a whole town that wants to be flattened. Two big pictures; a tap chooses.

signal chosen(mode: String)

const TEXT: Dictionary[String, String] = {"site": "SITE_MODE_BUILD", "town": "SITE_MODE_TOWN"}
const STAMPS: Dictionary[String, String] = {"site": "site_hook", "town": "site_house"}


func _ready() -> void:
	var box := make_window("SITE_WHAT", 10)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	box.add_child(row)
	for mode in TEXT:
		var column := VBoxContainer.new()
		row.add_child(column)
		var card := Button.new()
		card.name = mode
		card.custom_minimum_size = Vector2(480, 360)
		card.focus_mode = Control.FOCUS_NONE
		Ice.card(card, Ice.PAPER, Color.TRANSPARENT, false, false, 0.9)
		for state: String in ["normal", "pressed"]:
			(card.get_theme_stylebox(state) as IceBox).picture = load("res://assets/ui/site_mode_%s.jpg" % mode)
		column.add_child(card)
		var stamp := Hud.picture_of(load(Hud.ART % STAMPS[mode]), 120)
		stamp.size = Vector2(120, 120)
		stamp.position = Vector2(10, 8)
		card.add_child(stamp)
		if mode == "town":  # which town it is, and how much of it is flat already
			var number := Ice.label(str(int(Save.site.town) + 1), 54)
			Hud.outlined(number, 54)
			number.position = Vector2(400, 290)
			card.add_child(number)
		column.add_child(Ice.label(TEXT[mode], 44))
		card.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			chosen.emit(mode)
			go_back())


func go_back() -> void:
	queue_free()
