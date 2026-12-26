class_name DailyWindow
extends Screen
## Today: three tasks in pictures, the treasure hidden in the bay, and a present for doing all the tasks.

## Coins taken, and where they fly from.
signal taken(at: Vector2, coins: int)
signal treasure_pressed

const FONT := preload("res://ui/fonts/baloo2_800.ttf")

var _cards: HBoxContainer
var _bonus: Button


static func picture(kind: String) -> Texture2D:
	return load(Hud.ART % {"metres": "task_slide", "coins": "coin"}.get(kind, "tool_" + kind))


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(0.1, 0.25, 0.45, 0.45)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var safe := SafeArea.new()
	safe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(safe)
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	panel.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	safe.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 16)
	panel.add_child(box)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 24)
	box.add_child(top)
	var back := Button.new()
	back.text = "BACK"
	back.icon = load("res://assets/icons/back.svg")
	back.pressed.connect(go_back)
	top.add_child(back)
	var title := _text("DAILY", 46)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	_cards = HBoxContainer.new()
	_cards.add_theme_constant_override("separation", 14)
	box.add_child(_cards)
	_bonus = Button.new()
	_bonus.custom_minimum_size.y = 108
	_bonus.pressed.connect(_take.bind(-1, _bonus))
	box.add_child(_bonus)
	_fill()


static func _text(text: String, size: int) -> Label:
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_override("font", FONT)
	label.add_theme_font_size_override("font_size", size)
	return label


static func _paint(card: Button, back: Color, edge: Color) -> void:
	var look := StyleBoxFlat.new()
	look.bg_color = back
	look.set_corner_radius_all(26)
	look.set_border_width_all(6)
	look.border_color = edge
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		card.add_theme_stylebox_override(state, look)


func _fill() -> void:
	for card in _cards.get_children():
		_cards.remove_child(card)
		card.queue_free()
	for i in (Save.daily.tasks as Array).size():
		_cards.add_child(_task_card(i))
	_cards.add_child(_treasure_card())
	for part in _bonus.get_children():
		_bonus.remove_child(part)
		part.queue_free()
	var ready := Save.bonus_ready()
	_paint(_bonus, Color("#c9f2c6") if ready or Save.daily.bonus else Color("#e4eff7"), Color("#4fc36a") if ready or Save.daily.bonus else Color("#8fb4d0"))
	var line := HBoxContainer.new()
	line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 16)
	_bonus.add_child(line)
	for task: Dictionary in Save.daily.tasks:
		var star := Hud.picture_of(load("res://assets/icons/star.svg"), 60)
		if not task.taken:
			star.modulate = Color(0.35, 0.50, 0.68, 0.35)
		line.add_child(star)
	var gift := Hud.picture_of(load("res://assets/icons/gift.svg"), 66)
	line.add_child(gift)
	line.add_child(Shop._sum(Catalog.DAY_BONUS, 54, 44))
	if Save.daily.bonus:
		line.add_child(Hud.picture_of(load("res://assets/icons/check.svg"), 60))
	if ready:
		_call(_bonus)


## A picture, what to do, how much is done, and the reward: a coin, a big "Take!" or a tick.
func _task_card(number: int) -> Button:
	var task: Dictionary = Save.daily.tasks[number]
	var ready := Save.task_ready(task)
	var column := _card(picture(task.kind), "TASK_" + str(task.kind).to_upper(), Color("#c9f2c6") if ready else Color("#e2eaf0") if task.taken else Color("#d9f1fc"),
		Color("#4fc36a") if ready or task.taken else Color("#8fb4d0"))
	var card: Button = column.get_parent()
	var marks := HBoxContainer.new()
	marks.name = "Marks"
	marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	marks.alignment = BoxContainer.ALIGNMENT_CENTER
	marks.custom_minimum_size.y = 50
	column.add_child(marks)
	if int(task.goal) <= 5:
		for i in int(task.goal):
			var mark := Hud.picture_of(load("res://assets/icons/check.svg"), 46)
			if i >= int(task.done):
				mark.modulate = Color(0.35, 0.50, 0.68, 0.35)
			marks.add_child(mark)
	else:
		marks.add_child(_text("%d / %d%s" % [task.done, task.goal, " m" if task.kind == "metres" else ""], 34))
	if task.taken:
		column.add_child(Hud.picture_of(load("res://assets/icons/star.svg"), 60))
	elif ready:
		var take := _text("TASK_TAKE", 44)
		take.add_theme_color_override("font_color", Color("#1f8a43"))
		column.add_child(take)
		_call(card)
	else:
		column.add_child(Shop._sum(Catalog.TASKS[task.kind].coins, 46, 38))
	card.name = str(task.kind)
	card.pressed.connect(_take.bind(number, card))
	return card


func _treasure_card() -> Button:
	var dug: bool = Save.daily.treasure
	var column := _card(load(Hud.ART % "chest"), "TREASURE", Color("#e2eaf0") if dug else Color("#fff3d6"), Color("#4fc36a") if dug else Color("#ffb52e"))
	var space := Control.new()
	space.custom_minimum_size.y = 50
	space.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(space)
	if dug:
		column.add_child(Hud.picture_of(load("res://assets/icons/check.svg"), 60))
	else:
		column.add_child(_text("TREASURE_FIND", 38))
	var card: Button = column.get_parent()
	card.name = "treasure"
	card.pressed.connect(func() -> void:
		if not dug:
			queue_free()
			treasure_pressed.emit())
	return card


func _card(art: Texture2D, title: String, back: Color, edge: Color) -> VBoxContainer:
	var card := Button.new()
	card.custom_minimum_size = Vector2(262, 336)
	card.pivot_offset = card.custom_minimum_size / 2.0
	_paint(card, back, edge)
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_top = 16
	column.offset_bottom = -14
	column.add_theme_constant_override("separation", 0)
	card.add_child(column)
	var picture_ := Hud.picture_of(art, 140)
	column.add_child(picture_)
	column.add_child(_text(title, 34))
	return column


## Something to take: it breathes.
func _call(card: Control) -> void:
	var breath := card.create_tween().set_loops()
	card.pivot_offset = card.custom_minimum_size / 2.0
	breath.tween_property(card, "self_modulate", Color(1.12, 1.12, 1.12), 0.45)
	breath.tween_property(card, "self_modulate", Color.WHITE, 0.45)


func _take(number: int, card: Button) -> void:
	var coins := Save.take_reward(number)
	if coins == 0:
		Sounds.play(self, "click", -8.0)
		return
	Sounds.play(self, "success" if number >= 0 else "fanfare", -6.0)
	taken.emit(card.get_global_rect().get_center(), coins)
	_fill()


func go_back() -> void:
	queue_free()
