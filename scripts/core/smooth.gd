class_name Smooth
extends Node
## Keeps the game smooth (a child of Game). When the phone cannot keep up, the 3D picture gets a little less sharp (buttons and texts stay sharp),
## and it gets sharper again when there is time to spare. For the author's tests it can show how many pictures a second there are.

const LEAST := 0.6
const STEP := 0.1
## Pictures a second that are good enough, seconds of trouble before it helps, seconds of peace before it tries more.
const GOOD := 50.0
const TROUBLE := 2.0
const PEACE := 14.0

## Works on phones only; tests switch it on.
var active := OS.has_feature("mobile")
var sharpness := 1.0
var _bad := 0.0
var _fine := 0.0
var _rate := 60.0
## Loading a scene is no trouble: it waits a moment.
var _wait := 3.0
var _scene: Node
## Sharpness that was too much in this scene; what helped nothing (the processor is slow, not the picture).
var _most := 1.0
var _before := 0.0
var _useless := false
var _label: Label


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _process(delta: float) -> void:
	watch(delta)


func watch(delta: float) -> void:
	if delta <= 0.0:
		return
	_rate = lerpf(_rate, 1.0 / delta, 1.0 - exp(-2.0 * delta))
	if _label:
		_label.text = "%d kl./s · %d%% · %dk · %d" % [roundi(_rate), roundi(sharpness * 100.0), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000,
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]
	if not active:
		return
	var tree := get_tree()
	if tree and tree.current_scene != _scene:
		_scene = tree.current_scene
		_wait = 3.0
		_most = 1.0
		_useless = false
		_before = 0.0 if sharpness >= 1.0 else _before
		_bad = 0.0
		_fine = 0.0
	if _wait > 0.0 or delta > 0.25:  # loading, or back from another app
		_wait -= delta
		_rate = maxf(_rate, GOOD)
		return
	if _rate < GOOD:
		_bad += delta
		_fine = 0.0
	else:
		_fine += delta
		_bad = 0.0
	if _bad > TROUBLE and not _useless:
		_bad = 0.0
		if _before > 0.0 and _rate < _before * 1.06 and sharpness <= 1.0 - 2.0 * STEP + 0.01:
			_useless = true  # two steps and not faster: rather a nice picture
			_sharpen(1.0)
			return
		if is_equal_approx(sharpness, 1.0):
			_before = _rate
		_most = sharpness - STEP
		_sharpen(maxf(LEAST, sharpness - STEP))
	elif _fine > PEACE and sharpness < _most - 0.01:
		_fine = 0.0
		_sharpen(minf(_most, sharpness + STEP))


func _sharpen(value: float) -> void:
	sharpness = value
	get_tree().root.scaling_3d_scale = value


func counts() -> bool:
	return _label != null


## The counter for the author, in the corner over everything.
func count(on: bool) -> void:
	if not on and _label:
		_label.get_parent().queue_free()
		_label = null
	elif on and not _label:
		var layer := CanvasLayer.new()
		layer.layer = 100
		add_child(layer)
		_label = Label.new()
		_label.add_theme_font_size_override("font_size", 26)
		_label.add_theme_color_override("font_color", Color("#fff27a"))
		_label.add_theme_color_override("font_outline_color", Color("#10253c"))
		_label.add_theme_constant_override("outline_size", 10)
		_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_label.position = Vector2(330, 2)
		layer.add_child(_label)
