class_name KartWind
extends Control
## White streaks at the edges of the screen: how fast it goes. Blue ones and closer together: in the wind behind somebody.

const COUNT := 26

## 0..1
var fast := 0.0
var draft := 0.0
var _fast := 0.0
var _draft := 0.0
var _time := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _process(delta: float) -> void:
	_time += delta
	_fast = lerpf(_fast, fast, 1.0 - exp(-6.0 * delta))
	_draft = lerpf(_draft, draft, 1.0 - exp(-8.0 * delta))
	visible = _fast > 0.03 or _draft > 0.03 or fast > 0.03 or draft > 0.03
	if visible:
		queue_redraw()


func _draw() -> void:
	var middle := size * Vector2(0.5, 0.42)
	var out := size * 0.5
	var strong := maxf(_fast, _draft)
	var color := Color.WHITE.lerp(Color("#8fe8ff"), _draft)
	for i in COUNT:
		# every streak has its own place and its own time
		var run := fposmod(_time * (2.2 + fposmod(i * 0.37, 1.0)) + i * 0.618, 1.0)
		var way := Vector2.from_angle(TAU * (i + 0.6 * sin(i * 7.1 + floorf(_time * 2.6 + i * 0.618))) / COUNT)
		var from := middle + way * out * lerpf(0.66 - 0.12 * _draft, 0.98, run)
		var to := from + way * out * (0.12 + 0.26 * strong)
		var side := (to - from).normalized().orthogonal() * (2.0 + 5.0 * strong)
		var seen := strong * sin(PI * run)
		draw_colored_polygon(PackedVector2Array([from - way * 8.0, to + side * 1.9, to - side * 1.9]), Color(0.25, 0.5, 0.85, 0.22 * seen))  # to be seen on snow
		draw_colored_polygon(PackedVector2Array([from, to + side, to - side]), Color(color, 0.8 * seen))
