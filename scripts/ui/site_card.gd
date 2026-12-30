class_name SiteCard
extends Screen
## The end of a site: coins of the whole site, the bones of the dinosaur found so far, the way to the next site. The end of a town: all its houses, each with a tick.

signal next

var coins := 0
var bones := 0
## The houses of the town that is flat now; empty = a building site.
var houses: Array[String] = []
## The town of the player: the same once more.
var again := false


func _ready() -> void:
	var box := make_window("SITE_DONE" if houses.is_empty() else "SITE_TOWN_DONE", 14)
	if houses.is_empty():
		_show_bones(box)
	else:
		_show_houses(box)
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
	var go := SlideHud._big_button("SITE_NEXT" if houses.is_empty() else "SITE_AGAIN" if again else "SITE_NEXT_TOWN", "res://assets/icons/play.svg")
	go.name = "Next"
	go.pressed.connect(next.emit)
	line.add_child(go)


func _show_bones(box: VBoxContainer) -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	box.add_child(row)
	var have := posmod(bones - 1, SiteGame.BONES.size()) + 1 if bones > 0 else 0
	for i in SiteGame.BONES.size():
		row.add_child(_frame("site_" + SiteGame.BONES[i], 170.0, i < have, i == have - 1))


func _show_houses(box: VBoxContainer) -> void:
	var grid := GridContainer.new()
	grid.name = "Houses"
	grid.columns = mini(6, houses.size())
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	box.add_child(grid)
	for id in houses:
		var one := _frame("site_" + id, 138.0, true, false)
		var tick := Hud.picture_of(load(Hud.ART % "trail_done"), 50)
		tick.size = Vector2(50, 50)
		tick.position = Vector2(84, 82)
		one.add_child(tick)
		grid.add_child(one)


func _frame(art: String, size_: float, have: bool, new: bool) -> Button:
	var frame := Button.new()
	frame.disabled = true
	frame.custom_minimum_size = Vector2(size_, size_)
	Ice.card(frame, Ice.PAPER if have else Color("#c9d6e2"), Color("#ffd24a") if new else Color.TRANSPARENT)
	var picture := Hud.picture_of(load(Hud.ART % art), int(size_ - 40.0))
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
	if not have:
		picture.modulate = Color(0.3, 0.42, 0.56, 0.45)
	frame.add_child(picture)
	return frame


func go_back() -> void:
	queue_free()
