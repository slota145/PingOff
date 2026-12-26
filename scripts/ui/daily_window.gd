class_name DailyWindow
extends Screen
## Today: three tasks in pictures, the treasure hidden in the bay, and a present for doing all the tasks.

## Coins taken, and where they fly from.
signal taken(at: Vector2, coins: int)
signal treasure_pressed

var _cards: HBoxContainer
var _bonus: Button


static func picture(kind: String) -> Texture2D:
	return load(Hud.ART % {"metres": "task_slide", "coins": "coin"}.get(kind, "tool_" + kind))


func _ready() -> void:
	var box := make_window("DAILY", 14)
	_cards = HBoxContainer.new()
	_cards.add_theme_constant_override("separation", 14)
	box.add_child(_cards)
	_bonus = Button.new()
	_bonus.custom_minimum_size.y = 118
	_bonus.pressed.connect(_take.bind(-1, _bonus))
	box.add_child(_bonus)
	_fill()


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
	Ice.card(_bonus, Color("#d5f5d0") if ready or Save.daily.bonus else Ice.PAPER, Ice.GREEN if ready or Save.daily.bonus else Color.TRANSPARENT, ready)
	var line := HBoxContainer.new()
	line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	line.offset_top = 8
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
	line.add_child(Ice.sum(Catalog.DAY_BONUS, 54, 44))
	if Save.daily.bonus:
		line.add_child(Hud.picture_of(load("res://assets/icons/check.svg"), 60))
	if ready:
		_call(_bonus)


## A picture, what to do, how much is done, and the reward: a coin, a big "Take!" or a tick.
func _task_card(number: int) -> Button:
	var task: Dictionary = Save.daily.tasks[number]
	var ready := Save.task_ready(task)
	var column := _card(picture(task.kind), "TASK_" + str(task.kind).to_upper(), Color("#d5f5d0") if ready else Color("#e2eaf0") if task.taken else Ice.PAPER,
		Ice.GREEN if ready or task.taken else Color.TRANSPARENT, ready)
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
		marks.add_child(Ice.label("%d / %d%s" % [task.done, task.goal, " m" if task.kind == "metres" else ""], 34))
	if task.taken:
		column.add_child(Hud.picture_of(load("res://assets/icons/star.svg"), 60))
	elif ready:
		var take := Ice.label("TASK_TAKE", 44)
		take.add_theme_color_override("font_color", Color("#1f8a43"))
		column.add_child(take)
		_call(card)
	else:
		column.add_child(Ice.sum(Catalog.TASKS[task.kind].coins, 46, 38))
	card.name = str(task.kind)
	card.pressed.connect(_take.bind(number, card))
	return card


func _treasure_card() -> Button:
	var dug: bool = Save.daily.treasure
	var column := _card(load(Hud.ART % "chest"), "TREASURE", Color("#e2eaf0") if dug else Ice.PAPER, Ice.GREEN if dug else Color.TRANSPARENT)
	var space := Control.new()
	space.custom_minimum_size.y = 50
	space.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(space)
	if dug:
		column.add_child(Hud.picture_of(load("res://assets/icons/check.svg"), 60))
	else:
		column.add_child(Ice.label("TREASURE_FIND", 38))
	var card: Button = column.get_parent()
	card.name = "treasure"
	card.pressed.connect(func() -> void:
		if not dug:
			queue_free()
			treasure_pressed.emit())
	return card


func _card(art: Texture2D, title: String, back: Color, edge: Color, glow := false) -> VBoxContainer:
	var card := Button.new()
	card.custom_minimum_size = Vector2(262, 344)
	card.pivot_offset = card.custom_minimum_size / 2.0
	Ice.card(card, back, edge, glow)
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_top = 26
	column.offset_bottom = -14
	column.add_theme_constant_override("separation", 0)
	card.add_child(column)
	var picture_ := Hud.picture_of(art, 140)
	column.add_child(picture_)
	column.add_child(Ice.label(title, 34))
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
