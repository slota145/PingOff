class_name SiteModes
extends Screen
## What to do on the building site: the sandbox, a whole town that wants to be flattened, or a copy of the town
## the player has built. Big pictures; a tap chooses.

signal chosen(mode: String)

const TEXT: Dictionary[String, String] = {"site": "SITE_MODE_BUILD", "town": "SITE_MODE_TOWN", "own": "SITE_MODE_OWN"}
const STAMPS: Dictionary[String, String] = {"site": "site_hook", "town": "site_house", "own": "site_house_new"}


func _ready() -> void:
	var box := make_window("SITE_WHAT", 10)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 22)
	box.add_child(row)
	var mine := SiteGame.houses_of(SiteGame.own_town())
	for mode in TEXT:
		var empty: bool = mode == "own" and mine == 0
		var column := VBoxContainer.new()
		row.add_child(column)
		var card := Button.new()
		card.name = mode
		card.custom_minimum_size = Vector2(330, 300)
		card.focus_mode = Control.FOCUS_NONE
		Ice.card(card, Ice.PAPER, Color.TRANSPARENT, false, empty, 0.8)
		for state: String in ["normal", "pressed"]:
			(card.get_theme_stylebox(state) as IceBox).picture = load("res://assets/ui/site_mode_%s.jpg" % mode)
		column.add_child(card)
		var stamp := Hud.picture_of(load(Hud.ART % STAMPS[mode]), 104)
		stamp.size = Vector2(104, 104)
		stamp.position = Vector2(10, 8)
		card.add_child(stamp)
		if empty:
			stamp.hide()
			var lock := Hud.picture_of(load("res://assets/ui/lock.png"), 130)
			lock.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 80)
			card.add_child(lock)
		elif mode != "site":  # which town it is / so many houses of one's own
			var number := Ice.label(str(int(Save.site.town) + 1 if mode == "town" else mine), 54)
			Hud.outlined(number, 54)
			number.position = Vector2(246, 224)
			card.add_child(number)
		var text := Ice.label(TEXT[mode] if not empty else "SITE_MODE_EMPTY", 36)
		column.add_child(text)
		card.pressed.connect(func() -> void:
			if empty:
				Ice.shake(card, "egg_crack", 1.4)
				return
			Sounds.play(self, "click", -8.0)
			chosen.emit(mode)
			go_back())


func go_back() -> void:
	queue_free()
