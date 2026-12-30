class_name BattlePrize
extends Screen
## Something won on the season road (a snowball, a frame, an egg, an arena) or with a level (sparks, a dance), big in the middle. One button; what can be worn may be put on at once.

signal done(wear: bool)

const TITLES: Dictionary[String, String] = {"look": "BATTLE_NEW_BALL", "frame": "BATTLE_NEW_FRAME", "egg": "BATTLE_NEW_EGG", "arena": "BATTLE_NEW_ARENA", "spark": "BATTLE_NEW_SPARK", "dance": "BATTLE_NEW_DANCE"}

var gives: Dictionary = {}
var species := "kaniek"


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
	var big := 440.0 if gives.has("frame") else 280.0
	var thing: Control = BattleSeason.portrait(species, gives.frame, big) if gives.has("frame") else Hud.picture_of(BattleRank.picture_of(gives) if gives.has("spark") or gives.has("dance") else BattleSeason.picture_of(gives), big)
	thing.size = Vector2(big, big)
	thing.position = Vector2(-big, -big) / 2.0
	thing.pivot_offset = Vector2(big, big) / 2.0
	thing.scale = Vector2.ONE * 0.1
	middle.add_child(thing)
	thing.create_tween().tween_property(thing, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var title := Label.new()
	for kind in TITLES:
		if gives.has(kind):
			title.text = TITLES[kind]
	Hud.outlined(title, 72)
	title.add_theme_constant_override("outline_size", 22)
	title.add_theme_color_override("font_color", Color("#ffe14d"))
	title.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	title.grow_horizontal = Control.GROW_DIRECTION_BOTH
	title.offset_top = 14
	add_child(title)
	var wearable := gives.has("look") or gives.has("frame") or gives.has("spark") or gives.has("dance")
	var row := HBoxContainer.new()
	row.name = "Row"
	row.add_theme_constant_override("separation", 26)
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	row.offset_top = -30
	row.offset_bottom = -30
	add_child(row)
	if wearable:
		var later := Button.new()
		later.name = "Later"
		later.icon = load("res://assets/icons/check.svg")
		later.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		later.add_theme_constant_override("icon_max_width", 64)
		later.custom_minimum_size = Vector2(130, 116)
		later.pressed.connect(_end.bind(false))
		row.add_child(later)
	var wear := Button.new()
	wear.name = "Wear"
	wear.text = "TRAIL_WEAR" if wearable else "BATTLE_UPGRADED"
	wear.theme_type_variation = "BigButton"
	wear.add_theme_font_size_override("font_size", 50)
	wear.custom_minimum_size = Vector2(320, 116)
	wear.pressed.connect(_end.bind(wearable))
	row.add_child(wear)


func _end(wear: bool) -> void:
	if not is_queued_for_deletion():
		queue_free()
		done.emit(wear)


func go_back() -> void:
	_end(false)
