class_name SiteCard
extends Screen
## The end of a site: coins of the whole site, the bones of the dinosaur found so far, the way to the next site.

signal next

var coins := 0
var bones := 0


func _ready() -> void:
	var box := make_window("SITE_DONE", 14)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	box.add_child(row)
	var have := posmod(bones - 1, SiteGame.BONES.size()) + 1 if bones > 0 else 0
	for i in SiteGame.BONES.size():
		var frame := Button.new()
		frame.disabled = true
		frame.custom_minimum_size = Vector2(170, 170)
		Ice.card(frame, Ice.PAPER if i < have else Color("#c9d6e2"), Color("#ffd24a") if i == have - 1 else Color.TRANSPARENT)
		var picture := Hud.picture_of(load(Hud.ART % ("site_" + SiteGame.BONES[i])), 130)
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
		if i >= have:
			picture.modulate = Color(0.3, 0.42, 0.56, 0.45)
		frame.add_child(picture)
		row.add_child(frame)
	box.add_child(Ice.sum(coins, 74, 60))
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 24)
	box.add_child(line)
	var stay := Button.new()
	stay.name = "Stay"
	stay.text = "SITE_STAY"
	stay.custom_minimum_size = Vector2(260, 96)
	stay.add_theme_font_size_override("font_size", 36)
	stay.pressed.connect(go_back)
	line.add_child(stay)
	var go := SlideHud._big_button("SITE_NEXT", "res://assets/icons/play.svg")
	go.name = "Next"
	go.pressed.connect(next.emit)
	line.add_child(go)


func go_back() -> void:
	queue_free()
