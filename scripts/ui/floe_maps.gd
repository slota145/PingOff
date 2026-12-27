class_name FloeMaps
extends Screen
## Where to play a short match: one big picture for every small arena.

signal chosen(map: String)


func _ready() -> void:
	var box := make_window("FLOE_MAP", 6)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 20)
	box.add_child(row)
	for map in FloeArena.MAPS:
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation", 8)
		row.add_child(column)
		var card := Button.new()
		card.name = "Map" + map.capitalize()
		card.custom_minimum_size = Vector2(330, 340)
		card.focus_mode = Control.FOCUS_NONE
		var look := IceBox.make("card", 0.55)
		look.picture = load("res://assets/ui/floe_card_%s.jpg" % map)
		for state: String in ["normal", "hover", "pressed"]:
			card.add_theme_stylebox_override(state, look)
		column.add_child(card)
		var word := Ice.label("FLOE_MAP_" + map.to_upper(), 30)
		word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		column.add_child(word)
		card.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			chosen.emit(map)
			go_back())


func go_back() -> void:
	queue_free()
