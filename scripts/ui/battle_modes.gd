class_name BattleModes
extends Screen
## What to play in the snowball battle: one big picture for every way to play it. A tap chooses and closes.

signal chosen(mode: String)

const PICTURE := "res://assets/ui/battle_play_%s.jpg"


func _ready() -> void:
	var box := make_window("BATTLE_WHAT", 6)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	for mode: String in Catalog.BATTLE_MODES:
		var on: bool = mode == Save.battle.mode
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation", 6)
		row.add_child(column)
		var card := Button.new()
		card.name = "Mode" + mode.capitalize()
		card.custom_minimum_size = Vector2(200, 278)
		card.focus_mode = Control.FOCUS_NONE
		Ice.card(card, Ice.PAPER, Ice.GREEN if on else Color.TRANSPARENT, on, false, 0.7)
		for state: String in ["normal", "pressed"]:
			(card.get_theme_stylebox(state) as IceBox).picture = load(PICTURE % mode)
		column.add_child(card)
		if on:
			var tick := Hud.picture_of(load(Hud.ART % "trail_done"), 66)
			tick.size = Vector2(66, 66)
			tick.position = Vector2(126, 202)
			card.add_child(tick)
		column.add_child(Ice.label("BATTLE_MODE_" + mode.to_upper(), 27))
		card.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			chosen.emit(mode)
			go_back())


func go_back() -> void:
	queue_free()
