class_name SeaPromotion
extends Control
## A new medal of pirate fame: rays, the medal flies in with a bounce, what it brings pops out of it, and then it flies into the corner. Nobody has to tap anything.

signal over

var family := "sea"
var rank := 1
var gives: Dictionary = {}
## Where the small medal is.
var goal := Vector2(60, 170)
var _time := 0.0
var _rays := 0.0


func _ready() -> void:
	name = "Promotion"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var middle := Vector2(size.x * 0.5, size.y * 0.40)
	var medal := SeaMedal.new()
	medal.family = family
	medal.radius = 118.0
	medal.ring = false
	medal.rank = rank
	medal.position = Vector2(middle.x, -160)
	add_child(medal)
	var word := Label.new()
	word.text = "%s_RANK_%d" % [family.to_upper(), SeaMedal.which(rank)]
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	Hud.outlined(word, 78)
	word.add_theme_constant_override("outline_size", 24)
	word.add_theme_color_override("font_color", Color("#ffe14d"))
	word.size = Vector2(1100, 110)
	word.pivot_offset = word.size / 2.0
	word.position = middle + Vector2(-550, 138)
	word.scale = Vector2.ZERO
	add_child(word)
	var gift := SeaFame.gift(gives, 130)
	gift.size = Vector2(130, 130)
	gift.pivot_offset = Vector2(65, 65)
	gift.position = middle - Vector2(65, 65)
	gift.scale = Vector2.ZERO
	gift.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(gift)
	move_child(gift, 0)
	var show := create_tween()
	show.tween_property(medal, "position:y", middle.y, 0.55).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	show.parallel().tween_property(self, "_rays", 1.0, 0.5).set_delay(0.3)
	show.tween_property(word, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	show.tween_property(gift, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	show.parallel().tween_property(gift, "position:x", middle.x + 165.0, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	show.tween_interval(1.9)
	show.tween_property(self, "_rays", 0.0, 0.25)
	show.parallel().tween_property(word, "scale", Vector2.ZERO, 0.25)
	show.parallel().tween_property(gift, "scale", Vector2.ZERO, 0.25)
	show.tween_property(medal, "position", goal, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	show.parallel().tween_property(medal, "radius", 46.0, 0.45)
	show.tween_callback(func() -> void:
		over.emit()
		queue_free())


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	if _rays <= 0.01:
		return
	var middle := Vector2(size.x * 0.5, size.y * 0.40)
	for i in 12:
		var a := i * TAU / 12.0 + _time * 0.35
		var far := 330.0 * _rays
		draw_colored_polygon(PackedVector2Array([middle + Vector2.from_angle(a - 0.02) * 60.0, middle + Vector2.from_angle(a - 0.12) * far, middle + Vector2.from_angle(a + 0.12) * far]), Color(1.0, 0.93, 0.5, 0.42 * _rays))
	draw_circle(middle, 170.0 * _rays, Color(1.0, 0.95, 0.65, 0.35 * _rays), true, -1.0, true)
