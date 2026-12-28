class_name Ice
extends RefCounted
## The look of the whole interface in one place (docs/references/ui_windows.jpg): wide buttons, cards, tabs, prices, bars and badges.
## Windows are made by Screen.make_window().

const FONT := preload("res://ui/fonts/baloo2_800.ttf")
## Dark letters on light things.
const INK := Color("#1f3d6b")
const ORANGE := Color("#ff9a2e")
const GREEN := Color("#4fc36a")
const STATES: Array[String] = ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]
## Inside of cards: something to have, something the player has, something asleep, something unknown.
const PAPER := Color("#fffaf0")
const SKY := Color("#e2f4fd")
const ASLEEP := Color("#b9cfe3")
const UNKNOWN := Color("#c9d6e2")


## The wide buttons and bars of the theme. Called at the start by Game: a theme file with a script inside would be loaded before the update.
static func dress(theme: Theme) -> void:
	for type: String in ["BigButton", "OrangeButton", "Button"]:
		var kind := "plate" if type == "Button" else "orange"
		var side := 46.0 if type == "BigButton" else 34.0
		for state: String in ["normal", "hover", "pressed", "disabled"]:
			theme.set_stylebox(state, type, wide(kind, {"pressed": Color(0.86, 0.88, 0.92), "disabled": Color(0.80, 0.84, 0.88, 0.75)}.get(state, Color.WHITE), side))
		if kind == "orange":
			theme.set_color("font_outline_color", type, Color("#b34a08"))
			theme.set_constant("outline_size", type, 12)
	theme.set_stylebox("background", "ProgressBar", IceBox.make("trough"))
	theme.set_stylebox("fill", "ProgressBar", IceBox.make("gold"))


## A wide button: "orange" (go!), "blue" or "plate".
static func wide(kind: String, tint := Color.WHITE, side := 34.0) -> IceBox:
	var box := IceBox.make(kind)
	box.tint = tint
	box.content_margin_left = side
	box.content_margin_right = side
	box.content_margin_top = 17.0
	box.content_margin_bottom = 13.0
	return box


## Makes a button a card with snow on it. line = the colour of the line inside the rim, glow = something waits here, frost = not yet.
static func card(button: Button, fill := PAPER, line := Color.TRANSPARENT, glow := false, frost := false, size := 0.55) -> IceBox:
	var looks: Array[IceBox] = []
	for down: bool in [false, true]:
		var box := IceBox.make("card", size)
		box.fill = fill.darkened(0.08) if down else fill
		box.line = line
		box.glow = glow
		box.frost = frost
		box.tint = Color(0.90, 0.92, 0.96) if down else Color.WHITE
		looks.append(box)
	for state in STATES:
		button.add_theme_stylebox_override(state, looks[int(state in ["pressed", "hover_pressed"])])
	return looks[0]


## A coin (or something else) and a number.
static func sum(count: int, size: float, font: int, what: Texture2D = CoinBar.COIN) -> HBoxContainer:
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 8)
	line.add_child(Hud.picture_of(what, size))
	line.add_child(label(str(count), font))
	return line


static func label(text: String, size: int) -> Label:
	var out := Label.new()
	out.text = text
	out.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	out.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.add_theme_font_override("font", FONT)
	out.add_theme_font_size_override("font_size", size)
	return out


## What something costs: orange when the player can pay. As small as its contents.
static func price(count: int, affordable: bool, size := 32, what: Texture2D = CoinBar.COIN) -> PanelContainer:
	var tag := PanelContainer.new()
	tag.name = "Price"
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var paper := StyleBoxFlat.new()
	paper.bg_color = Color("#ffb03a") if affordable else Color("#eef4f9")
	paper.border_color = Color("#d9731a") if affordable else Color("#8fb4d0")
	paper.set_border_width_all(3)
	paper.border_width_bottom = 6
	paper.set_corner_radius_all(roundi(size * 0.8))
	paper.content_margin_left = 10.0
	paper.content_margin_right = 14.0
	paper.content_margin_top = 0.0
	paper.content_margin_bottom = 2.0
	tag.add_theme_stylebox_override("panel", paper)
	var line := sum(count, size * 1.2, size, what)
	line.add_theme_constant_override("separation", 5)
	tag.add_child(line)
	return tag


## Hangs a small thing in the middle of the lower edge of a card, exactly as big as it is.
static func hang(what: Control, card: Control, up: float) -> void:
	var column := VBoxContainer.new()
	column.name = "Hung"
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.alignment = BoxContainer.ALIGNMENT_END
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_bottom = -up
	what.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	column.add_child(what)
	card.add_child(column)


## The red dot with the exclamation mark in the corner of a button; hidden at first.
static func badge(button: Control) -> TextureRect:
	var dot := Hud.picture_of(load("res://assets/ui/badge.png"), 46)
	dot.name = "Badge"
	dot.size = Vector2(46, 46)
	dot.pivot_offset = Vector2(23, 23)
	dot.position = Vector2(button.size.x - 36.0, -6.0)
	dot.hide()
	button.add_child(dot)
	return dot


## It jumps out once, and then waits quietly.
static func show_badge(dot: TextureRect, on: bool, sound: bool) -> void:
	if dot.visible == on:
		return
	dot.visible = on
	if not on:
		return
	dot.scale = Vector2.ZERO
	dot.create_tween().tween_property(dot, "scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if sound:
		Sounds.play(dot, "click", -14.0, 1.7)


## No: the thing shakes its head.
static func shake(what: Control, sound := "quack_2", pitch := 0.8) -> void:
	Sounds.play(what, sound, -10.0, pitch)
	what.pivot_offset = what.size / 2.0
	var tween := what.create_tween()
	for angle: float in [0.05, -0.05, 0.035, -0.035, 0.0]:
		tween.tween_property(what, "rotation", angle, 0.07)
