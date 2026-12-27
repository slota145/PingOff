class_name FactorySign
extends Control
## A small round sign in a corner of a picture: tick = done, plus = build it, link = it needs a belt, wanted = a customer waits for it.

var what := "tick"


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	paint(self, Vector2.ZERO, what, 15.0)


static func paint(on: CanvasItem, at: Vector2, sign_: String, r: float) -> void:
	var color: Color = {"tick": Color("#4fb54a"), "plus": Color("#3d8fd6"), "link": Color("#ff8a1f"), "wanted": Color("#ff5a4a")}[sign_]
	on.draw_circle(at, r + 3.0, Color.WHITE, true, -1.0, true)
	on.draw_circle(at, r, color, true, -1.0, true)
	var w := r * 0.30
	match sign_:
		"tick":
			on.draw_polyline(PackedVector2Array([at + Vector2(-0.5, 0.0) * r, at + Vector2(-0.12, 0.40) * r, at + Vector2(0.52, -0.38) * r]), Color.WHITE, w, true)
		"plus":
			on.draw_line(at + Vector2(-0.55, 0) * r, at + Vector2(0.55, 0) * r, Color.WHITE, w, true)
			on.draw_line(at + Vector2(0, -0.55) * r, at + Vector2(0, 0.55) * r, Color.WHITE, w, true)
		"link":
			on.draw_line(at + Vector2(-0.55, 0) * r, at + Vector2(0.5, 0) * r, Color.WHITE, w, true)
			on.draw_polyline(PackedVector2Array([at + Vector2(0.05, -0.5) * r, at + Vector2(0.55, 0) * r, at + Vector2(0.05, 0.5) * r]), Color.WHITE, w, true)
		"wanted":
			on.draw_line(at + Vector2(0, -0.6) * r, at + Vector2(0, 0.12) * r, Color.WHITE, w * 1.2, true)
			on.draw_circle(at + Vector2(0, 0.52) * r, w * 0.65, Color.WHITE, true, -1.0, true)
