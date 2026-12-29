class_name BattleModes
extends Screen
## What to play in the snowball battle: one big picture for every way to play it. A tap chooses and closes.

signal chosen(mode: String)

const PICTURE := "res://assets/ui/battle_play_%s.jpg"
## What it is about, in the corner of its picture; all others: the crown.
const STAMPS: Dictionary[String, String] = {
	"fish": "res://assets/ui/battle_fish.png", "safe": "res://assets/ui/battle_safe_red.png", "last": "res://assets/ui/battle_cup.png", "pair": "res://assets/ui/battle_cup.png",
	"solo": "res://assets/ui/battle_crown.png", "yeti": "res://assets/ui/battle_yeti.png",
}


func _ready() -> void:
	var box := make_window("BATTLE_WHAT", 6)
	var rows := GridContainer.new()
	rows.columns = 4
	rows.add_theme_constant_override("h_separation", 16)
	rows.add_theme_constant_override("v_separation", 6)
	box.add_child(rows)
	for mode: String in Catalog.BATTLE_MODES:
		var on: bool = mode == Save.battle.mode
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation", -2)
		rows.add_child(column)
		var card := Button.new()
		card.name = "Mode" + mode.capitalize()
		card.custom_minimum_size = Vector2(262, 194)
		card.focus_mode = Control.FOCUS_NONE
		Ice.card(card, Ice.PAPER, Ice.GREEN if on else Color.TRANSPARENT, on, false, 0.7)
		for state: String in ["normal", "pressed"]:
			(card.get_theme_stylebox(state) as IceBox).picture = load(PICTURE % mode)
		column.add_child(card)
		var stamp := Hud.picture_of(load(STAMPS.get(mode, STAMPS.solo)), 82)
		stamp.size = Vector2(82, 82)
		stamp.position = Vector2(4, 2)
		stamp.rotation = -0.12
		card.add_child(stamp)
		if on:
			var tick := Hud.picture_of(load(Hud.ART % "trail_done"), 66)
			tick.size = Vector2(66, 66)
			tick.position = Vector2(190, 120)
			card.add_child(tick)
		column.add_child(Ice.label("BATTLE_MODE_" + mode.to_upper(), 30))
		card.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			chosen.emit(mode)
			go_back())


func go_back() -> void:
	queue_free()
