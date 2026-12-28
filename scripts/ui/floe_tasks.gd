class_name FloeTasks
extends HBoxContainer
## The three little tasks of "the last one on the floe" as pictures with a number: before the round, on its card; and one of them pops up during the round
## whenever something for it has been done.

const CARD := Vector2(126, 118)


static func art(id: String) -> Texture2D:
	return load(Hud.ART % ("floe_cube" if id == "cube" else "task_" + id))


func _ready() -> void:
	name = "Tasks"
	add_theme_constant_override("separation", 10)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	refresh()


func refresh() -> void:
	for old in get_children():
		remove_child(old)
		old.queue_free()
	for one: Dictionary in Save.floe_tasks():
		add_child(card(one))


static func card(task: Dictionary) -> PanelContainer:
	var paper := PanelContainer.new()
	paper.name = task.id
	paper.mouse_filter = Control.MOUSE_FILTER_IGNORE
	paper.custom_minimum_size = CARD
	var look := StyleBoxFlat.new()
	var done: bool = task.have >= task.goal
	look.bg_color = Color("#c9f5b8") if done else Color(1.0, 0.98, 0.94, 0.94)
	look.border_color = Color("#4fc36a") if done else Color("#8fc4e8")
	look.set_border_width_all(4)
	look.set_corner_radius_all(24)
	look.set_content_margin_all(6)
	paper.add_theme_stylebox_override("panel", look)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", -6)
	paper.add_child(box)
	var picture := Hud.picture_of(art(task.id), 72)
	picture.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	box.add_child(picture)
	if done:
		var tick := Hud.picture_of(load(Hud.ART % "trail_done"), 38)
		tick.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		box.add_child(tick)
	else:
		box.add_child(Ice.label("%d/%d" % [task.have, task.goal], 27))
	return paper


## During the round: the card slides down from the top and up again.
static func pop(root: Control, task: Dictionary) -> void:
	var old := root.get_node_or_null("TaskPop")
	if old:
		root.remove_child(old)
		old.queue_free()
	var one := card(task)
	one.name = "TaskPop"
	root.add_child(one)
	one.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	one.grow_horizontal = Control.GROW_DIRECTION_BOTH
	one.pivot_offset = CARD / 2.0
	one.position.x -= 250.0  # beside the words
	var done: bool = task.have >= task.goal
	one.position.y = -140
	var move := one.create_tween()
	move.tween_property(one, "position:y", 106.0, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if done:
		Sounds.play(root, "success", -6.0)
		move.tween_property(one, "scale", Vector2.ONE * 1.35, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		move.tween_property(one, "scale", Vector2.ONE, 0.25)
	move.tween_interval(1.5 if done else 0.8)
	move.tween_property(one, "position:y", -160.0, 0.25)
	move.tween_callback(one.queue_free)
