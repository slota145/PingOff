class_name BattleRankBadge
extends Control
## The endless level of a penguin: a shield with the number, more beautiful from time to time, and a ring that fills up to the next one. Drawn round its middle.

## From this level on: middle, edge, points of the edge (0 = round).
const LOOKS: Dictionary[int, Array] = {1: ["#8fc7ee", "#5b97cc", 0], 2: ["#dc9356", "#a8612c", 0], 3: ["#c3d3e2", "#8296ad", 0], 5: ["#ffcb3d", "#d18a12", 0], 10: ["#3f8ff0", "#1f58b8", 10], 15: ["#ef4a56", "#ad1f38", 10],
	20: ["#3fc46a", "#18803c", 12], 30: ["#a463ea", "#6a2cb4", 8], 40: ["#ff7ac0", "#c83586", 8], 50: ["#3a3f63", "#ffcb3d", 12]}

## Radius of the badge with its ring.
var radius := 52.0
var rank := 1:
	set(value):
		rank = value
		queue_redraw()
## Part of the way to the next level.
var part := 0.0:
	set(value):
		part = value
		queue_redraw()
var _font: Font = load("res://ui/fonts/baloo2_800.ttf")


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func show_rank(now: Dictionary) -> void:
	rank = now.rank
	part = float(now.have) / float(now.need)


static func look_of(level: int) -> Array:
	var out: Array = LOOKS[1]
	for from in LOOKS:
		if level >= from:
			out = LOOKS[from]
	return out


func _edge(far: float, points: int) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in 72:
		var a := i * TAU / 72.0
		out.append(Vector2.from_angle(a - PI / 2.0) * far * (1.0 + (0.07 * cos(points * a) if points > 0 else 0.0)))
	return out


func _draw() -> void:
	var look := look_of(rank)
	draw_circle(Vector2.ZERO, radius, Color.WHITE, true, -1.0, true)
	draw_arc(Vector2.ZERO, radius * 0.87, 0.0, TAU, 48, Color("#31547c"), radius * 0.16, true)
	if part > 0.01:
		draw_arc(Vector2.ZERO, radius * 0.87, -PI / 2.0, -PI / 2.0 + TAU * minf(part, 1.0), 48, Color("#7be04a"), radius * 0.16, true)
	draw_colored_polygon(_edge(radius * 0.72, look[2]), Color(look[1] as String))
	draw_colored_polygon(_edge(radius * 0.59, look[2]), Color(look[0] as String))
	draw_arc(Vector2.ZERO, radius * 0.47, PI * 1.12, PI * 1.62, 14, Color(1, 1, 1, 0.55), radius * 0.09, true)
	if rank >= 50:  # a ring of all colours
		for i in FloeSparks.RAINBOW.size():
			draw_arc(Vector2.ZERO, radius * 0.52, i * TAU / 6.0, (i + 1) * TAU / 6.0, 10, FloeSparks.RAINBOW[i], radius * 0.11, true)
	var text := str(rank)
	var tall := int(radius * [0.95, 0.80, 0.58, 0.45][clampi(text.length() - 1, 0, 3)])
	var wide := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x
	draw_string_outline(_font, Vector2(-wide / 2.0, tall * 0.36), text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, int(tall * 0.28), Color("#26486b"))
	draw_string(_font, Vector2(-wide / 2.0, tall * 0.36), text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall)
