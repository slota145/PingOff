class_name FactoryMarks
extends Control
## Drawn over the factory: what customers want, what machines lack, and the wing that shows what to do next.

var camera: Camera3D
## [{at: Vector3, arts: [[Texture2D, sign ("" = none, see FactorySign)]], big: bool, out: bool}]. out = an arrow behind the last one: these things want to go on.
var bubbles: Array[Dictionary] = []
## The way of the wing on the floor; with only one point it taps there. On the screen: wing_at (Vector2.INF = nowhere).
var way: PackedVector3Array = []
var tap := Vector2.INF
var _time := 0.0
var _wing: Texture2D


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_wing = load("res://assets/ui/factory_wing.png")


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	if camera and not is_instance_valid(camera):
		return
	for one in bubbles:
		if camera.is_position_behind(one.at):
			continue
		var r := 40.0 if one.big else 27.0
		var there := camera.unproject_position(one.at) + Vector2(0, 3.0 * sin(_time * 3.0 + float(one.at.x)))
		if there.x < -60 or there.x > size.x + 60 or there.y < -60 or there.y > size.y + 60:
			continue
		var arts: Array = one.arts
		var step := r * 1.75
		var out: bool = one.get("out", false)
		var half := (arts.size() - 1) * step / 2.0 + (r * 0.55 if out else 0.0)
		for layer: Array in [[r + 4.0, Color("#26486b")], [r, Color.WHITE]]:
			var w: float = layer[0]
			draw_circle(there - Vector2(half, 0), w, layer[1], true, -1.0, true)
			draw_circle(there + Vector2(half, 0), w, layer[1], true, -1.0, true)
			draw_rect(Rect2(there - Vector2(half, w), Vector2(half, w) * 2.0), layer[1])
			draw_colored_polygon(PackedVector2Array([there + Vector2(-w * 0.42, w * 0.80), there + Vector2(w * 0.42, w * 0.80), there + Vector2(0, w * 1.42)]), layer[1])
		for i in arts.size():
			var spot := there + Vector2(i * step - (arts.size() - 1) * step / 2.0 - (r * 0.55 if out else 0.0), 0)
			var side := r * (1.62 if arts.size() == 1 else 1.45)
			draw_texture_rect(arts[i][0], Rect2(spot - Vector2.ONE * side / 2.0, Vector2.ONE * side), false)
			if arts[i][1] != "":
				FactorySign.paint(self, spot + Vector2(r * 0.62, -r * 0.72), arts[i][1], 11.0)
		if out:
			var tip := there + Vector2(half + r * 0.55 + 4.0 * sin(_time * 6.0), 0)
			draw_line(tip - Vector2(r * 0.75, 0), tip, Color("#ff8a1f"), 7.0, true)
			draw_polyline(PackedVector2Array([tip + Vector2(-11, -11), tip, tip + Vector2(-11, 11)]), Color("#ff8a1f"), 7.0, true)
	var at := Vector2.INF
	var fade := 1.0
	if way.size() > 1:
		var t := fmod(_time, 2.6) / 2.6
		var along := smoothstep(0.12, 0.85, t) * (way.size() - 1)
		var i := mini(int(along), way.size() - 2)
		at = camera.unproject_position(way[i].lerp(way[i + 1], along - i))
		fade = smoothstep(0.0, 0.1, t) * smoothstep(1.0, 0.9, t)
		var before := camera.unproject_position(way[0])
		for k in range(1, i + 2):
			var next := camera.unproject_position(way[k]) if k <= i else at
			draw_line(before, next, Color(1, 0.85, 0.3, 0.75 * fade), 12.0, true)
			before = next
	elif tap != Vector2.INF:
		at = tap + Vector2(0, -10.0 + 12.0 * absf(sin(_time * 3.4)))
	if at != Vector2.INF:
		draw_circle(at, 13.0, Color(1, 0.85, 0.3, 0.8 * fade), true, -1.0, true)
		draw_texture_rect(_wing, Rect2(at + Vector2(-2, 2), Vector2(84, 84)), false, Color(1, 1, 1, fade))
