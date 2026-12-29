class_name KartSign
extends Control
## A round badge at a stop of the career that is special: back (the other way round), night, dusk, balloons, duel.

const PLATES: Dictionary[String, Color] = {"back": Color("#ff8a2b"), "night": Color("#3a3f9e"), "dusk": Color("#ff7f6a"), "balloons": Color("#38b6ff"), "duel": Color("#e8425a")}

var kind := ""


func _init(what := "", big := 60.0) -> void:
	kind = what
	name = "Sign_" + what
	custom_minimum_size = Vector2(big, big)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## The badges of a stop (KartCareer.at()).
static func kinds(at: Dictionary) -> Array[String]:
	var out: Array[String] = []
	if at.balloons:
		out.append("balloons")
	if at.duel:
		out.append("duel")
	if at.back:
		out.append("back")
	if at.sky != "":
		out.append(at.sky)
	return out


func _draw() -> void:
	var r := minf(size.x, size.y) / 2.0
	var c := size / 2.0
	draw_circle(c, r, Color("#26486b"), true, -1.0, true)
	draw_circle(c, r * 0.90, Color.WHITE, true, -1.0, true)
	draw_circle(c, r * 0.78, PLATES[kind], true, -1.0, true)
	match kind:
		"back":  # an arrow that turns round
			draw_arc(c + Vector2(0, -0.06) * r, r * 0.33, PI, TAU, 24, Color.WHITE, r * 0.17, true)
			draw_line(c + Vector2(0.33, -0.08) * r, c + Vector2(0.33, 0.44) * r, Color.WHITE, r * 0.17, true)
			draw_line(c + Vector2(-0.33, -0.08) * r, c + Vector2(-0.33, 0.12) * r, Color.WHITE, r * 0.17, true)
			draw_colored_polygon(PackedVector2Array([c + Vector2(-0.62, 0.08) * r, c + Vector2(-0.04, 0.08) * r, c + Vector2(-0.33, 0.50) * r]), Color.WHITE)
		"night":
			draw_circle(c + Vector2(-0.04, 0.0) * r, r * 0.48, Color("#ffe98a"), true, -1.0, true)
			draw_circle(c + Vector2(0.18, -0.14) * r, r * 0.42, PLATES[kind], true, -1.0, true)
			for one: Vector2 in [Vector2(0.30, -0.30), Vector2(0.42, 0.10), Vector2(0.16, 0.02)]:
				draw_circle(c + one * r, r * 0.06, Color.WHITE, true, -1.0, true)
		"dusk":
			for i in 7:
				var way := Vector2.from_angle(PI + i * PI / 6.0)
				draw_line(c + Vector2(0, 0.22) * r + way * r * 0.46, c + Vector2(0, 0.22) * r + way * r * 0.64, Color("#ffe98a"), r * 0.09, true)
			var sun := PackedVector2Array()
			for i in 21:
				sun.append(c + Vector2(0, 0.22) * r + Vector2.from_angle(PI + i * PI / 20.0) * r * 0.36)
			draw_colored_polygon(sun, Color("#ffe98a"))
			draw_line(c + Vector2(-0.56, 0.30) * r, c + Vector2(0.56, 0.30) * r, Color.WHITE, r * 0.10, true)
		"balloons":
			for one: Array in [[Vector2(-0.30, -0.02), Color("#ff5f6d")], [Vector2(0.30, -0.02), Color("#8be36b")], [Vector2(0, -0.24), Color("#ffd23c")]]:
				var at: Vector2 = c + (one[0] as Vector2) * r
				draw_line(at, c + Vector2(0, 0.62) * r, Color.WHITE, r * 0.05, true)
				draw_circle(at, r * 0.28, Color.WHITE, true, -1.0, true)
				draw_circle(at, r * 0.23, one[1], true, -1.0, true)
		"duel":
			var word := "1:1"
			var big := int(r * 0.86)
			var wide := Ice.FONT.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x
			draw_string(Ice.FONT, c + Vector2(-wide / 2.0, big * 0.34), word, HORIZONTAL_ALIGNMENT_LEFT, -1, big, Color.WHITE)
