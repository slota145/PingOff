class_name HeroFoeBar
extends Control
## How much of the machine of a great foe still holds: its face, and one piece of the bar for every part. Nothing to read.

const HIGH := 46.0
const LONG := 430.0

var who: HeroVillains.Villain
var _face: Texture2D
var _id := ""
var _shown: Array[float] = []


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


func show_foe(to: HeroVillains.Villain) -> void:
	visible = to != null and to.state not in ["come", "beaten", "gone"]
	if not visible:
		return
	if who != to:
		who = to
		_id = to.id
		_face = load("res://assets/ui/hero_foe_%s.png" % _id)
		_shown.clear()
		for part in who.parts:
			_shown.append(1.0)
	for k in _shown.size():
		_shown[k] = lerpf(_shown[k], who.parts[k].health / who.parts[k].full, 0.15)
	queue_redraw()


func _draw() -> void:
	if who == null or _face == null:
		return
	var full := 0.0
	for part in who.parts:
		full += part.full
	var x := -LONG / 2.0 + 34.0
	var back := StyleBoxFlat.new()
	back.bg_color = Color("#16304e")
	back.set_corner_radius_all(22)
	draw_style_box(back, Rect2(x - 20.0, 24.0, LONG + 12.0, HIGH + 12.0))
	var others := who.parts.any(func(one: HeroVillains.Part) -> bool: return not one.gone and not one.locked)
	for k in who.parts.size():
		var part := who.parts[k]
		var wide := (LONG - 22.0) * part.full / full - 7.0
		var box := StyleBoxFlat.new()
		box.set_corner_radius_all(13)
		box.bg_color = Color("#2d5078")
		draw_style_box(box, Rect2(x + 7.0, 30.0, wide, HIGH))
		if _shown[k] > 0.02:
			var fill := StyleBoxFlat.new()
			fill.set_corner_radius_all(13)
			fill.bg_color = Color("#8b93a5") if part.locked and others else Color("#ffc928") if who.state == "open" else Color("#ff5146")
			draw_style_box(fill, Rect2(x + 7.0, 30.0, maxf(24.0, wide * _shown[k]), HIGH))
			draw_rect(Rect2(x + 18.0, 37.0, maxf(0.0, maxf(24.0, wide * _shown[k]) - 24.0), 8.0), Color(1, 1, 1, 0.35))
		x += wide + 7.0
	draw_texture_rect(_face, Rect2(-LONG / 2.0 - 62.0, 0.0, 106.0, 106.0), false)
