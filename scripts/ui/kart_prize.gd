class_name KartPrize
extends Screen
## A thing for the workshop that only the career gives, big in the middle; one button. id: "paint_aurora", "smoke_notes"...

signal done(wear: bool)

var id := ""


## The picture of anything a kart can wear.
static func picture(what: String, big: float) -> Control:
	var kind := what.get_slice("_", 0)
	var one := what.trim_prefix(kind + "_")
	var out: Control
	if kind == "paint":
		out = KartPaintDrop.new()
		(out as KartPaintDrop).paint = one
	elif kind == "smoke":
		out = KartPuff.new()
		(out as KartPuff).smoke = one
	else:
		out = Hud.picture_of(KartLook.season_picture() if what == KartCareer.NUMBER else load(Hud.ART % ("kart_" + what)), big)
	out.custom_minimum_size = Vector2(big, big)
	out.size = Vector2(big, big)
	return out


static func name_of(what: String) -> String:
	return "KART_LOOK_" + what.to_upper()


func _ready() -> void:
	name = "Prize"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	Sounds.play(self, "trail_prize", -6.0)
	var dim := ColorRect.new()
	dim.color = Color(0.08, 0.16, 0.36, 0.62)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	var middle := Control.new()
	middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	middle.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	middle.position.y -= 40
	add_child(middle)
	middle.add_child(TrailHud.Rays.new())
	var thing := picture(id, 300.0)
	thing.position = Vector2(-150, -150)
	thing.pivot_offset = Vector2(150, 150)
	thing.scale = Vector2.ONE * 0.1
	middle.add_child(thing)
	thing.create_tween().tween_property(thing, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var title := Label.new()
	title.text = name_of(id)
	Hud.outlined(title, 72)
	title.add_theme_constant_override("outline_size", 22)
	title.add_theme_color_override("font_color", Color("#ffe14d"))
	title.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	title.grow_horizontal = Control.GROW_DIRECTION_BOTH
	title.offset_top = 14
	add_child(title)
	var wear := Button.new()
	wear.name = "Wear"
	wear.text = "TRAIL_WEAR"
	wear.theme_type_variation = "BigButton"
	wear.add_theme_font_size_override("font_size", 50)
	wear.custom_minimum_size = Vector2(320, 116)
	wear.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	wear.grow_horizontal = Control.GROW_DIRECTION_BOTH
	wear.grow_vertical = Control.GROW_DIRECTION_BEGIN
	wear.offset_top = -30
	wear.offset_bottom = -30
	wear.pressed.connect(_end.bind(true))
	add_child(wear)


func _end(wear: bool) -> void:
	if not is_queued_for_deletion():
		queue_free()
		done.emit(wear)


func go_back() -> void:
	_end(false)
