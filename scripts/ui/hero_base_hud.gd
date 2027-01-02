class_name HeroBaseHud
extends CanvasLayer
## The screen of the base: taps and drags go to the base, close to something there are its name, arrows to the next one and a button to the city.

signal back_pressed
signal return_pressed
signal tapped(at: Vector2)
signal dragged(by: float)
signal turned(by: int)
signal shift_pressed
signal go_pressed
## number on the stage (0 = the player), penguin
signal chosen(n: int, species: String)

const FAR := 24.0


class Mark:
	var what := ""
	var index := 0
	var at := Vector3.ZERO
	var box: HBoxContainer


var _root: Control
var _area: Control
var _title: Label
var _left: TextureButton
var _right: TextureButton
var _return: TextureButton
var _shift: TextureButton
var _go: Button
var _window: Screen
var _marks: Array[Mark] = []
var _down := Vector2.INF
var _moved := 0.0


func _ready() -> void:
	_root = Control.new()
	_root.name = "Root"
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_STOP
	_root.gui_input.connect(_on_input)
	add_child(_root)
	var safe := SafeArea.new()
	safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	safe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(safe)
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_area)
	_title = Label.new()
	Hud.outlined(_title, 72)
	_title.add_theme_constant_override("outline_size", 22)
	_title.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_title.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_area.add_child(_title)
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.position = Vector2(-104, 0)
	home.pressed.connect(back_pressed.emit)
	_area.add_child(home)
	_return = Hud.button_of("button_return", 112)
	_return.name = "Return"
	_return.pressed.connect(return_pressed.emit)
	_area.add_child(_return)
	_left = _arrow(-1)
	_right = _arrow(1)
	_shift = Hud.button_of("robot_shift", 140)
	_shift.name = "Shift"
	_shift.pressed.connect(shift_pressed.emit)
	_area.add_child(_shift)
	_shift.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_shift.position = Vector2(-480, -150)
	_go = SlideHud._big_button("HERO_GO", "res://assets/icons/play.svg")
	_go.name = "Go"
	_go.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_go.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_go.pressed.connect(go_pressed.emit)
	_area.add_child(_go)
	show_close("", "", false, false, false)


func _arrow(way: int) -> TextureButton:
	var out := Hud.button_of("button_back", 116)
	out.name = "Left" if way < 0 else "Right"
	out.flip_h = way > 0
	out.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT if way < 0 else Control.PRESET_CENTER_RIGHT)
	out.position = Vector2(6 if way < 0 else -122, -62)
	out.pressed.connect(turned.emit.bind(way))
	_area.add_child(out)
	return out


## Close to something; an empty name = the whole base.
func show_close(key: String, _what: String, got: bool, arrows: bool, shifts: bool) -> void:
	var close := key != ""
	_title.text = key if close else "HERO_BASE"
	_title.pivot_offset = _title.size / 2.0
	_return.visible = close
	_left.visible = arrows
	_right.visible = arrows
	_shift.visible = shifts
	_go.visible = close and got
	if close:
		_title.scale = Vector2.ONE * 1.3
		_title.create_tween().tween_property(_title, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# --- what is missing ---

func add_mark(what: String, index: int, at: Vector3, art: String, text: String) -> void:
	var mark := Mark.new()
	mark.what = what
	mark.index = index
	mark.at = at
	mark.box = HBoxContainer.new()
	mark.box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mark.box.add_theme_constant_override("separation", 2)
	var size := 62.0
	mark.box.add_child(Hud.picture_of(load(art), size))
	var number := Label.new()
	number.text = text
	Hud.outlined(number, 40)
	mark.box.add_child(number)
	mark.box.hide()
	_root.add_child(mark.box)
	_root.move_child(mark.box, 0)
	_marks.append(mark)


func place_marks(camera: Camera3D, look: String, index: int, still: bool) -> void:
	for mark in _marks:
		var mine := look == "all" or mark.what == look and mark.index == index
		mark.box.visible = still and mine and not camera.is_position_behind(mark.at)
		if mark.box.visible:
			mark.box.scale = Vector2.ONE * (1.0 if look == "all" else 1.7)
			mark.box.position = camera.unproject_position(mark.at) - mark.box.size * mark.box.scale / 2.0


## Not yet: the numbers shake.
func refuse() -> void:
	for mark in _marks:
		if mark.box.visible:
			mark.box.pivot_offset = mark.box.size / 2.0
			Ice.shake(mark.box, "egg_crack", 1.4)


# --- fingers ---

func _on_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_down = event.position
			_moved = 0.0
		elif _down != Vector2.INF:
			_down = Vector2.INF
			if _moved < FAR:
				tapped.emit(event.position)
			elif _left.visible and absf(_moved) > 90.0:
				turned.emit(-1 if event.position.x > _began else 1)
	elif event is InputEventMouseMotion and _down != Vector2.INF:
		if _moved == 0.0:
			_began = _down.x
		_moved += event.relative.length()
		if _moved >= FAR and not _left.visible:
			dragged.emit(event.relative.x)


var _began := 0.0


## The list of penguins for a place on the stage.
func open_list(n: int, now: String) -> void:
	if is_instance_valid(_window) or Save.penguins.size() < 2:
		return
	var list := PenguinPicker.new()
	list.now = now
	list.chosen.connect(func(species: String) -> void: chosen.emit(n, species))
	_window = list
	_root.add_child(list)


func close_window() -> bool:
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		_window.go_back()
		return true
	return false
