class_name FloeModes
extends Screen
## What to play in "the last one on the floe": one big picture for every way to play it. A tap chooses and closes.

signal chosen(mode: String)

var now := ""


func _ready() -> void:
	var box := make_window("FLOE_WHAT", 6)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 18)
	box.add_child(row)
	for mode in FloeHud.MODES:
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation", 6)
		row.add_child(column)
		var card := Button.new()
		card.name = "Mode" + mode.capitalize()
		card.custom_minimum_size = Vector2(252, 350)
		card.focus_mode = Control.FOCUS_NONE
		Ice.card(card, Ice.PAPER, Ice.GREEN if mode == now else Color.TRANSPARENT, mode == now, false, 0.7)
		for state: String in ["normal", "pressed"]:
			(card.get_theme_stylebox(state) as IceBox).picture = load("res://assets/ui/floe_play_%s.jpg" % mode)
		column.add_child(card)
		if mode == now:
			var tick := Hud.picture_of(load(Hud.ART % "trail_done"), 78)
			tick.size = Vector2(78, 78)
			tick.position = Vector2(162, 258)
			card.add_child(tick)
		column.add_child(Ice.label("FLOE_MODE_" + mode.to_upper(), 36))
		card.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			chosen.emit(mode)
			go_back())


func go_back() -> void:
	queue_free()
