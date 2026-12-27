class_name BattleAlbum
extends PenguinPicker
## The list of penguins for the snowball battle: a new one shines, medals show with whom rounds have been won, shadows still wait in eggs.


func _init() -> void:
	high = 446.0


func _head(box: VBoxContainer) -> void:
	var top := HBoxContainer.new()
	top.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(top)
	top.add_child(Hud.picture_of(load("res://assets/ui/throw_ball.png"), 64))
	var count := Label.new()
	count.text = "%d / %d" % [Save.battle_tried(), Catalog.THROWS.size()]
	Hud.outlined(count, 44)
	top.add_child(count)


func _order() -> Array[String]:
	var out := Battle.order()
	for species: String in Catalog.RARITY:
		if not species in out:
			out.append(species)
	return out


func _decorate(card: Button, species: String) -> void:
	var one := Save.battle_of(species)
	var style := Hud.picture_of(BattleHud.picture_of_style(species), 42)
	style.position = Vector2(4, CARD.y - 82)
	card.add_child(style)
	var flakes := HBoxContainer.new()
	flakes.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flakes.add_theme_constant_override("separation", -4)
	flakes.position = Vector2(48, CARD.y - 58)
	for i in int(one[2]) - 1:
		flakes.add_child(Hud.picture_of(load("res://assets/icons/snowflake.svg"), 21))
	card.add_child(flakes)
	if int(one[0]) == 0:
		var fresh := BattleHud.Fresh.new()
		fresh.position = Vector2(CARD.x - 28, 28)
		fresh.scale = Vector2.ONE * 0.62
		card.add_child(fresh)
	else:
		var medal := BattleHud.Medal.new()
		medal.show_medal(Save.battle_medal(species), int(one[1]))
		medal.position = Vector2(CARD.x - 24, 32)
		medal.scale = Vector2.ONE * 0.68
		card.add_child(medal)
