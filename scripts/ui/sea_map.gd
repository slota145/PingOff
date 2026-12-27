class_name SeaMapWindow
extends Screen
## The treasure map: everything worth a visit as big round buttons; a tap chooses where the gull will lead.

signal chosen(mark: Dictionary)

const WIDE := 1010.0

var marks: Array[Dictionary] = []
var here := Vector2.ZERO
var yaw := 0.0
var course := Vector2.INF


func _ready() -> void:
	var box := make_window("", 0)
	var sheet := TextureRect.new()
	sheet.name = "Sheet"
	sheet.texture = load("res://assets/ui/sea_chart.jpg")
	sheet.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sheet.custom_minimum_size = Vector2(WIDE, WIDE * 9.0 / 16.0)
	box.add_child(sheet)
	for id in SeaChart.islands():  # the stars of every island
		var bits := int(Save.sea.stars.get(id, 0))
		var at := SeaChart.on_map(SeaChart.at(id)) * sheet.custom_minimum_size + Vector2(-33, 20)
		for i in 3:
			var star := Hud.picture_of(load("res://assets/ui/battle_star.png"), 22)
			star.size = Vector2(22, 22)
			star.position = at + Vector2(i * 22, 0)
			star.mouse_filter = Control.MOUSE_FILTER_IGNORE
			star.modulate = Color.WHITE if bits & (1 << i) else Color(0.25, 0.30, 0.40, 0.35)
			sheet.add_child(star)
	var used: Array[Vector2] = []
	var i := 0
	for mark in marks:
		var at := SeaChart.on_map(mark.at) * sheet.custom_minimum_size
		for k in 12:  # buttons do not lie on each other
			for other in used:
				if at.distance_to(other) < 64.0:
					at = other + (at - other + Vector2(0.1, 0.03)).normalized() * 65.0
		at = at.clamp(Vector2(40, 40), sheet.custom_minimum_size - Vector2(40, 40))
		used.append(at)
		var on := Button.new()
		on.name = "Mark%d" % i
		i += 1
		for state: String in ["normal", "hover", "pressed", "focus"]:
			on.add_theme_stylebox_override(state, StyleBoxEmpty.new())
		on.size = Vector2.ONE * 72
		on.position = at - on.size / 2.0
		on.pivot_offset = on.size / 2.0
		if course != Vector2.INF and course.distance_to(mark.at) < 12.0:
			var glow := Panel.new()
			var look := StyleBoxFlat.new()
			look.bg_color = Color("#ffd23c")
			look.set_corner_radius_all(42)
			glow.add_theme_stylebox_override("panel", look)
			glow.size = Vector2.ONE * 84
			glow.position = Vector2.ONE * -6
			glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
			on.add_child(glow)
		var picture := Hud.picture_of(SeaMarks.picture(mark.kind), 72)
		picture.size = Vector2.ONE * 72
		on.add_child(picture)
		on.pressed.connect(func() -> void:
			chosen.emit(mark)
			go_back())
		sheet.add_child(on)
	var me := Control.new()
	me.name = "Me"
	me.mouse_filter = Control.MOUSE_FILTER_IGNORE
	me.position = SeaChart.on_map(here) * sheet.custom_minimum_size
	me.draw.connect(func() -> void:
		var way := Vector2(sin(yaw), cos(yaw))
		var side := way.orthogonal()
		for size_: float in [1.0, 0.72]:
			me.draw_colored_polygon(PackedVector2Array([way * 34.0 * size_, side * 22.0 * size_ - way * 20.0 * size_, -way * 10.0 * size_, -side * 22.0 * size_ - way * 20.0 * size_]), Color.WHITE if size_ == 1.0 else Color("#1f7fd0")))
	sheet.add_child(me)
	var beat := me.create_tween().set_loops()
	beat.tween_property(me, "scale", Vector2.ONE * 1.3, 0.5).set_trans(Tween.TRANS_SINE)
	beat.tween_property(me, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_SINE)


func go_back() -> void:
	queue_free()
