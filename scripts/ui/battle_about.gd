class_name BattleAbout
extends Control
## What the throw, the star and the gadget of a penguin do: three round buttons, a name and one or two short sentences, on the left side.
## On the right the penguin shows it (battle_demo.gd).

signal closed
signal turned(kind: String)

const WORDS: Dictionary[String, String] = {"throw": "ATTACK", "star": "POWER", "gadget": "GADGET"}
const WIDE := 440.0

var species: String
var kind := "throw"
var _medals: Dictionary[String, Medallion] = {}
var _title: Label
var _text: Label
var _hint: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var panel := PanelContainer.new()
	panel.name = "Panel"
	var look := IceBox.make("window", 0.5)
	look.content_margin_left = 30.0
	look.content_margin_right = 30.0
	look.content_margin_top = 40.0
	look.content_margin_bottom = 28.0
	panel.add_theme_stylebox_override("panel", look)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	panel.custom_minimum_size = Vector2(WIDE, 520)
	add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	panel.add_child(box)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 6)
	box.add_child(row)
	for id in WORDS:
		var medal := Medallion.new()
		medal.name = id.capitalize()
		medal.picture = load({"throw": BattleHud.ATTACK, "star": BattleHud.POWER, "gadget": BattleHud.GADGET}[id] % species)
		medal.pressed.connect(func() -> void:
			if kind != id:
				Sounds.play(self, "click", -8.0)
				turn(id)
				turned.emit(id))
		row.add_child(medal)
		_medals[id] = medal
	_title = _line(box, 42, Color("#1f4f8a"))
	_text = _line(box, 32, Color("#26486b"))
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_hint = _line(box, 23, Color("#6a86a6"))
	var close := Hud.button_of("close", 104)
	close.name = "Close"
	close.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	close.position = Vector2(-104, 0)
	close.pressed.connect(closed.emit)
	add_child(close)
	turn(kind)


func _line(box: Control, tall: int, color: Color) -> Label:
	var line := Ice.label("", tall)
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	line.add_theme_color_override("font_color", color)
	line.add_theme_constant_override("line_spacing", -6)
	line.custom_minimum_size.x = WIDE - 60.0
	box.add_child(line)
	return line


func turn(to: String) -> void:
	kind = to
	var words := tr("BATTLE_%s_%s" % [WORDS[kind], species.to_upper()]).split("|")
	_title.text = words[0]
	_text.text = words[words.size() - 1]
	_hint.text = "BATTLE_ABOUT_" + WORDS[kind]
	for id in _medals:
		_medals[id].on = id == kind
		_medals[id].queue_redraw()


## A round picture; the chosen one is bigger and has a yellow ring.
class Medallion:
	extends Button
	var picture: Texture2D
	var on := false
	var _big := 0.82

	func _ready() -> void:
		flat = true
		focus_mode = Control.FOCUS_NONE
		custom_minimum_size = Vector2(122, 122)
		for state: String in ["normal", "pressed", "hover", "hover_pressed", "disabled", "focus"]:
			add_theme_stylebox_override(state, StyleBoxEmpty.new())

	func _process(delta: float) -> void:
		var goal := (1.0 if on else 0.78) * (0.92 if button_pressed else 1.0)
		if not is_equal_approx(_big, goal):
			_big = move_toward(_big, goal, delta * 2.0)
			queue_redraw()

	func _draw() -> void:
		var middle := size / 2.0
		if on:
			draw_circle(middle, 60.0 * _big, Color("#ffd23c"), true, -1.0, true)
		draw_texture_rect(picture, Rect2(middle - Vector2.ONE * 54.0 * _big, Vector2.ONE * 108.0 * _big), false, Color.WHITE if on else Color(1, 1, 1, 0.85))
