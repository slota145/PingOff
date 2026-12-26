class_name BattleMarks
extends Control
## Over the heads of the penguins: hearts on a plate in the colour of the team, and how many fish they carry. The player also sees its snowballs.

const HEART := preload("res://assets/ui/battle_heart.png")
const FISH := preload("res://assets/ui/battle_fish.png")
const PLATE: Array[Color] = [Color(0.10, 0.36, 0.78, 0.85), Color(0.86, 0.38, 0.06, 0.85)]

var camera: Camera3D
var actors: Array[BattleActor] = []
var _font: Font = load("res://ui/fonts/baloo2_800.ttf")
var _plates: Array[StyleBoxFlat] = []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	for color in PLATE:
		var plate := StyleBoxFlat.new()
		plate.bg_color = color
		plate.set_corner_radius_all(14)
		_plates.append(plate)


func _process(_delta: float) -> void:
	if visible:
		queue_redraw()


func _draw() -> void:
	for actor in actors:
		if not is_instance_valid(actor) or not actor.visible:
			continue
		var who := actor.fighter
		var at := camera.unproject_position(actor.position + Vector3(0, (2.2 if actor.is_player else 1.95) + (actor.penguin.position.y if who.leap > 0.0 else 0.0), 0))
		var big := 27.0 if actor.is_player else 22.0
		var wide := who.hearts * (big + 1.0) + 12.0
		if who.playing():
			_plates[who.team].draw(get_canvas_item(), Rect2(at - Vector2(wide / 2.0, big / 2.0 + 4.0), Vector2(wide, big + 7.0)))
			var left := who.health / who.most * who.hearts
			for i in who.hearts:
				var box := Rect2(at + Vector2((i - who.hearts / 2.0) * (big + 1.0) + 0.5, -big / 2.0), Vector2(big, big * 0.86))
				draw_texture_rect(HEART, box, false, Color(0.05, 0.12, 0.30, 0.55))
				var full := clampf(left - i, 0.0, 1.0)
				if full > 0.0:
					var picture := HEART.get_size()
					draw_texture_rect_region(HEART, Rect2(box.position, Vector2(box.size.x * full, box.size.y)), Rect2(Vector2.ZERO, Vector2(picture.x * full, picture.y)))
			if actor.is_player:
				for i in 3:
					var dot := at + Vector2((i - 1) * 22.0, big / 2.0 + 13.0)
					draw_circle(dot, 7.5, Color(0.08, 0.25, 0.5, 0.75), true, -1.0, true)
					draw_circle(dot, 5.5 * clampf(who.ammo - i, 0.0, 1.0), Color.WHITE, true, -1.0, true)
		if who.fish > 0:
			var box := Rect2(at + Vector2(-34, -big / 2.0 - 36.0), Vector2(38, 29))
			draw_texture_rect(FISH, box, false)
			var text := str(who.fish)
			draw_string_outline(_font, box.position + Vector2(40, 27), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 32, 10, Color("#26486b"))
			draw_string(_font, box.position + Vector2(40, 27), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 32)
