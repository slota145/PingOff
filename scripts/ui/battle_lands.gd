class_name BattleLands
extends Screen
## Where to play on the big maps of the snowball battle: a picture for every map, and a surprise (another one every time).

signal chosen(land: String)

const PICTURE := "res://assets/ui/battle_land_%s.jpg"


func _ready() -> void:
	var box := make_window("FLOE_MAP", 6)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 22)
	grid.add_theme_constant_override("v_separation", 8)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	box.add_child(grid)
	var ready_ := BattleArena.lands().map(func(number: int) -> String: return BattleArena.LANDS[number - BattleArena.FIRST_LAND])
	for land: String in [""] + ready_:
		var on: bool = land == Save.battle.land
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation", 2)
		grid.add_child(column)
		var card := Button.new()
		card.name = "Land" + (land if land != "" else "surprise").capitalize()
		card.custom_minimum_size = Vector2(330, 172)
		card.focus_mode = Control.FOCUS_NONE
		Ice.card(card, Ice.PAPER, Ice.GREEN if on else Color.TRANSPARENT, on, false, 0.6)
		for state: String in ["normal", "pressed"]:
			(card.get_theme_stylebox(state) as IceBox).picture = load(PICTURE % (land if land != "" else "surprise"))
		column.add_child(card)
		if on:
			var tick := Hud.picture_of(load(Hud.ART % "trail_done"), 62)
			tick.size = Vector2(62, 62)
			tick.position = Vector2(254, 98)
			card.add_child(tick)
		column.add_child(Ice.label("BATTLE_LAND_" + (land if land != "" else "surprise").to_upper(), 28))
		card.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			chosen.emit(land)
			go_back())


func go_back() -> void:
	queue_free()
