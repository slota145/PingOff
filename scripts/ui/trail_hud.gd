class_name TrailHud
extends CanvasLayer
## The screen over the snowy trail: home, coins, the wardrobe, the three tasks, a big button to the next round, and the card of a prize.

signal back_pressed
signal play_pressed
signal home_pressed

var _area: SafeArea
var _root: Control
var _coins: CoinBar
var _play: Button
var _back: TextureButton
var _prize: Control
var _done := Callable()
var _window: Screen
var _lap: TrailLap


func _ready() -> void:
	_area = SafeArea.new()
	_area.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_area)
	_root = Control.new()
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_root)
	var home := Hud.button_of("button_home", 104)
	home.name = "Home"
	home.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	home.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	home.pressed.connect(func() -> void: Game.go(Game.ENCLOSURE))
	_root.add_child(home)
	_coins = CoinBar.new()
	_root.add_child(_coins)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 16)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_root.add_child(row)
	var closet := Button.new()
	closet.name = "Closet"
	closet.focus_mode = Control.FOCUS_NONE
	closet.custom_minimum_size = Vector2(130, 118)
	Ice.card(closet)
	var picture := Hud.picture_of(load(Hud.ART % (Save.floe.gun if Save.floe.gun else Save.floe.glider)), 100)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side: String in ["left", "top"]:
		picture.set("offset_" + side, 10)
	for side: String in ["right", "bottom"]:
		picture.set("offset_" + side, -10)
	closet.add_child(picture)
	closet.pressed.connect(func() -> void: open_closet(picture))
	row.add_child(closet)
	var tasks := FloeTasks.new()
	tasks.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	tasks.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_root.add_child(tasks)
	_play = Button.new()
	_play.name = "Play"
	_play.text = "FLOE_PLAY"
	_play.icon = load("res://assets/icons/play.svg")
	_play.theme_type_variation = "BigButton"
	_play.add_theme_font_size_override("font_size", 46)
	_play.add_theme_constant_override("icon_max_width", 48)
	_play.custom_minimum_size = Vector2(290, 112)
	_play.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_play.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_play.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_play.pressed.connect(play_pressed.emit)
	_root.add_child(_play)
	_lap = TrailLap.new()
	_lap.hide()
	add_child(_lap)
	move_child(_lap, 0)
	_back = Hud.button_of("button_return", 104)
	_back.name = "ToPenguin"
	_back.pivot_offset = Vector2(52, 52)
	_back.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_back.pressed.connect(home_pressed.emit)
	_back.hide()
	_root.add_child(_back)


## The number of the walk over the head of the penguin, from the second one on.
func show_lap(number: int) -> void:
	_lap.number = number
	_lap.visible = number > 1
	_lap.queue_redraw()


func lap_at(at: Vector2) -> void:
	_lap.position = at


func new_lap(number: int) -> void:
	show_lap(number)
	var word := Label.new()
	word.text = tr("TRAIL_LAP") % number
	Hud.outlined(word, 110)
	word.add_theme_constant_override("outline_size", 30)
	word.add_theme_color_override("font_color", Color("#ffe14d"))
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	word.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	word.grow_horizontal = Control.GROW_DIRECTION_BOTH
	word.grow_vertical = Control.GROW_DIRECTION_BOTH
	word.position.y -= 90
	add_child(word)
	word.pivot_offset = word.size / 2.0
	word.scale = Vector2.ONE * 0.2
	var pop := word.create_tween()
	pop.tween_property(word, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_interval(1.3)
	pop.tween_property(word, "modulate:a", 0.0, 0.3)
	pop.tween_callback(word.queue_free)


## Coins that wait on the stones are not in the plate yet.
func set_up(waiting: int) -> void:
	_coins.amount = Save.coins - waiting


func coins(at: Vector2, count: int) -> void:
	_coins.amount += count
	_coins.coins_from(_root, at, count)


## The arrow back to the penguin: on the left when it is there, else on the right.
func show_way_back(on: bool, left: bool) -> void:
	_back.visible = on
	if on:
		_back.set_anchors_preset(Control.PRESET_CENTER_LEFT if left else Control.PRESET_CENTER_RIGHT)
		_back.position = Vector2(0.0 if left else _root.size.x - _back.size.x, (_root.size.y - _back.size.y) / 2.0)
		_back.scale.x = -1.0 if left else 1.0


func ready_to_play() -> void:
	_play.pivot_offset = _play.size / 2.0
	var breath := _play.create_tween().set_loops()
	breath.tween_property(_play, "scale", Vector2.ONE * 1.07, 0.5).set_trans(Tween.TRANS_SINE)
	breath.tween_property(_play, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_SINE)


func flash() -> void:
	var white := ColorRect.new()
	white.set_anchors_preset(Control.PRESET_FULL_RECT)
	white.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(white)
	var gone := white.create_tween()
	gone.tween_property(white, "modulate:a", 0.0, 0.8)
	gone.tween_callback(white.queue_free)


## The kind of a thing: gun, smoke, dance, shout or glider.
static func slot_of(id: String) -> String:
	return id.get_slice("_", 0)


static func name_of(id: String) -> String:
	return id.to_upper() if id.begins_with("glider_") else "NAME_" + id.to_upper()


## A prize big in the middle, rays behind it; "put it on" or the cross.
func show_prize(id: String, done: Callable) -> void:
	_done = done
	Sounds.play(self, "trail_prize", -6.0)
	_prize = Control.new()
	_prize.name = "Prize"
	_prize.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_prize.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_prize)
	var dim := ColorRect.new()
	dim.color = Color(0.08, 0.16, 0.36, 0.55)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_prize.add_child(dim)
	var middle := Control.new()
	middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	middle.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	middle.position.y -= 50
	_prize.add_child(middle)
	var rays := Rays.new()
	middle.add_child(rays)
	var picture := Hud.picture_of(load(Hud.ART % id), 330)
	picture.size = Vector2(330, 330)
	picture.position = Vector2(-165, -165)
	picture.pivot_offset = Vector2(165, 165)
	picture.scale = Vector2.ONE * 0.1
	middle.add_child(picture)
	var pop := picture.create_tween()
	pop.tween_property(picture, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var name_ := Ice.label(name_of(id), 72)
	Hud.outlined(name_, 72)
	name_.add_theme_constant_override("outline_size", 22)
	name_.add_theme_color_override("font_color", Color("#ffe14d"))
	name_.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	name_.grow_horizontal = Control.GROW_DIRECTION_BOTH
	name_.offset_top = 14
	_prize.add_child(name_)
	var wear := Button.new()
	wear.name = "Wear"
	wear.text = "TRAIL_WEAR"
	wear.theme_type_variation = "BigButton"
	wear.add_theme_font_size_override("font_size", 50)
	wear.custom_minimum_size = Vector2(320, 116)
	wear.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	wear.grow_horizontal = Control.GROW_DIRECTION_BOTH
	wear.grow_vertical = Control.GROW_DIRECTION_BEGIN
	wear.offset_top = -30
	wear.offset_bottom = -30
	wear.pressed.connect(func() -> void:
		Save.wear_look(slot_of(id), id)
		Sounds.play(self, "dress", -6.0)
		close_prize())
	_prize.add_child(wear)
	var close := Hud.button_of("close", 96)
	close.name = "Close"
	close.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	close.position += Vector2(230, -210)
	close.pressed.connect(close_prize)
	_prize.add_child(close)


func close_prize() -> void:
	if not is_instance_valid(_prize):
		return
	_prize.queue_free()
	_prize = null
	if _done.is_valid():
		_done.call()


func open_closet(picture: TextureRect) -> void:
	if is_instance_valid(_window) or is_instance_valid(_prize):
		return
	var window := FloeCloset.new()
	window.chosen.connect(func(_slot: String, _id: String) -> void:
		picture.texture = load(Hud.ART % (Save.floe.gun if Save.floe.gun else Save.floe.glider)))
	window.trail_pressed.connect(window.go_back)
	_window = window
	add_child(window)


## True when something was open.
func close_window() -> bool:
	if is_instance_valid(_prize):
		close_prize()
		return true
	if is_instance_valid(_window) and not _window.is_queued_for_deletion():
		_window.go_back()
		return true
	return false


## Golden rays that turn slowly.
class Rays extends Control:
	func _process(delta: float) -> void:
		rotation += delta * 0.35

	func _draw() -> void:
		for i in 12:
			var a := i * TAU / 12
			draw_colored_polygon(PackedVector2Array([Vector2.ZERO, Vector2.from_angle(a - 0.14) * 420, Vector2.from_angle(a + 0.14) * 420]), Color(1.0, 0.86, 0.35, 0.34))
		for i in 6:
			draw_circle(Vector2.ZERO, 230 - i * 24, Color(1.0, 0.95, 0.7, 0.10))
