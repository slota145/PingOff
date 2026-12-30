class_name SiteAim
extends Control
## Shows where the button is going to work: a ring on the ground (bucket, drill, wrecking ball), corners round a block, the cross of the gun. Drawn on the
## screen, so that nothing can hide it.

enum {NONE, RING, BLOCK, CROSS}

const LINE := Color("#1b3a5c")

var what := NONE
var color := Color.WHITE
## The ring on the screen; for a block and the cross only the middle and the size count.
var ring := PackedVector2Array()
var middle := Vector2.ZERO
var big := 40.0
## The gun is ready again, 0..1.
var ready_ := 1.0
var _pop := 0.0
var _time := 0.0
var _shown := NONE


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Something has come into the cross.
func pop() -> void:
	_pop = 1.0


func _process(delta: float) -> void:
	_time += delta
	_pop = maxf(0.0, _pop - delta * 5.0)
	if what != NONE or _shown != NONE:
		_shown = what
		queue_redraw()


func _draw() -> void:
	match what:
		RING:
			if ring.size() < 4:
				return
			for wide: float in [11.0, 6.0]:
				for i in range(0, ring.size(), 2):  # dashes that go round
					var a := ring[i].lerp(ring[(i + 1) % ring.size()], fposmod(_time * 1.5, 1.0) * 0.999)
					var k := (i + 1) % ring.size()
					var b := ring[k].lerp(ring[(k + 1) % ring.size()], fposmod(_time * 1.5, 1.0) * 0.999)
					draw_line(a, b, Color(LINE, 0.55) if wide > 8.0 else color, wide, true)
			var tip := middle - Vector2(0, 8.0 + 9.0 * absf(sin(_time * 4.0)))
			for grow: float in [6.0, 0.0]:
				draw_colored_polygon(PackedVector2Array([tip + Vector2(0, grow), tip + Vector2(-19 - grow, -25 - grow), tip + Vector2(19 + grow, -25 - grow)]), Color(LINE, 0.7) if grow > 0.0 else color)
		BLOCK:
			var r := big * (1.0 + 0.05 * sin(_time * 7.0) + 0.35 * _pop)
			for wide: float in [13.0, 7.0]:
				for x: float in [-1.0, 1.0]:
					for y: float in [-1.0, 1.0]:
						var at := middle + Vector2(x, y) * r
						draw_polyline(PackedVector2Array([at - Vector2(x * r * 0.55, 0), at, at - Vector2(0, y * r * 0.55)]), Color(LINE, 0.6) if wide > 8.0 else color, wide, true)
		CROSS:
			var r := 40.0 * (1.0 + 0.3 * _pop)
			for wide: float in [12.0, 6.0]:
				var paint := Color(LINE, 0.6) if wide > 8.0 else color
				draw_arc(middle, r, 0, TAU, 40, paint, wide, true)
				for i in 4:
					var way := Vector2.from_angle(i * PI / 2.0)
					draw_line(middle + way * (r - 12.0), middle + way * (r + 20.0), paint, wide, true)
				draw_circle(middle, wide * 0.8, paint, true, -1.0, true)
			if ready_ < 1.0:
				draw_arc(middle, r, -PI / 2.0, -PI / 2.0 + TAU * ready_, 40, Color("#ffd23f"), 9.0, true)
