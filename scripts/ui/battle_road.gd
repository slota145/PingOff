class_name BattleRoad
extends Screen
## The cup road: rewards for won rounds one after another. The next one shows how much is missing, a ready one shines and is taken by a tap.
## A funny snowball that has been won can be put on or taken off here.

signal taken(at: Vector2, coins: int)

const CARD := Vector2(158, 250)
const PICTURES: Dictionary[String, String] = {"melon": "throw_melon", "rainbow": "throw_rainbow", "icefish": "throw_fish", "gold": "throw_gold", "star": "battle_star"}

var _row: HBoxContainer
var _scroll: ScrollContainer


static func picture_of(step: Dictionary) -> Texture2D:
	if step.has("egg"):
		return load("res://assets/ui/button_egg.png")
	if step.has("look"):
		return load("res://assets/ui/%s.png" % PICTURES[step.look])
	if step.has("arena"):
		var own := "res://assets/ui/battle_arena_%d.png" % step.arena
		return load(own if ResourceLoader.exists(own) else "res://assets/ui/button_map.png")
	return CoinBar.COIN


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
	box.add_theme_constant_override("separation", 20)
	panel.add_child(box)
	var top := HBoxContainer.new()
	box.add_child(top)
	var back := Button.new()
	back.text = "BACK"
	back.icon = load("res://assets/icons/back.svg")
	back.pressed.connect(go_back)
	top.add_child(back)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(gap)
	top.add_child(Hud.picture_of(load("res://assets/ui/battle_cup.png"), 76))
	var count := Label.new()
	count.text = str(int(Save.battle.cups))
	Hud.outlined(count, 56)
	top.add_child(count)
	_scroll = ScrollContainer.new()
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_scroll.custom_minimum_size = Vector2(1080, CARD.y + 60)
	_scroll.scroll_deadzone = 16
	box.add_child(_scroll)
	_row = HBoxContainer.new()
	_row.name = "Row"
	_row.add_theme_constant_override("separation", 14)
	_scroll.add_child(_row)
	_fill()
	await get_tree().process_frame
	if is_inside_tree():
		_scroll.scroll_horizontal = int((maxi(0, int(Save.battle.road) - 1)) * (CARD.x + 14))


func _fill() -> void:
	for card in _row.get_children():
		_row.remove_child(card)
		card.queue_free()
	for number in maxi(Catalog.BATTLE_ROAD.size(), int(Save.battle.road)) + 2:
		_row.add_child(_card(number, Catalog.battle_step(number)))


func _card(number: int, step: Dictionary) -> Button:
	var road := int(Save.battle.road)
	var cups := int(Save.battle.cups)
	var got := number < road
	var ready_ := number == road and cups >= int(step.cups)
	var card := Button.new()
	card.name = "Step%d" % number
	card.custom_minimum_size = CARD
	card.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	card.pivot_offset = CARD / 2.0
	var worn: bool = step.get("look", "") == Save.battle.look and got and step.has("look")
	var look := StyleBoxFlat.new()
	look.bg_color = Color("#ffe9a8") if ready_ else Color("#cdf2d2") if got else Color("#d9f1fc")
	look.set_corner_radius_all(26)
	look.set_border_width_all(7)
	look.border_color = Color("#ff9a2e") if ready_ or worn else Color("#6fcf7c") if got else Color("#ffffff") if number == road else Color("#b8d4ea")
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		card.add_theme_stylebox_override(state, look)
	var picture := Hud.picture_of(picture_of(step), 112)
	picture.size = Vector2(112, 112)
	picture.position = Vector2(23, 24)
	card.add_child(picture)
	if step.has("coins"):
		var coins := Label.new()
		coins.text = str(step.coins)
		Hud.outlined(coins, 40)
		coins.position = Vector2(58, 104)
		card.add_child(coins)
	if got:
		var tick := Hud.picture_of(load("res://assets/icons/check.svg"), 52)
		tick.position = Vector2(CARD.x - 62, 8)
		card.add_child(tick)
	if number == road and not ready_:  # how much is missing
		var from := 0 if number == 0 else int(Catalog.battle_step(number - 1).cups)
		var bar := ProgressBar.new()
		bar.show_percentage = false
		bar.max_value = int(step.cups) - from
		bar.value = cups - from
		bar.position = Vector2(18, 164)
		bar.size = Vector2(CARD.x - 36, 20)
		var full := StyleBoxFlat.new()
		full.bg_color = Color("#ffc63a")
		full.set_corner_radius_all(10)
		var empty := full.duplicate() as StyleBoxFlat
		empty.bg_color = Color(0.09, 0.24, 0.44, 0.45)
		bar.add_theme_stylebox_override("fill", full)
		bar.add_theme_stylebox_override("background", empty)
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(bar)
	var cup := Hud.picture_of(load("res://assets/ui/battle_cup.png"), 46)
	cup.position = Vector2(26, 192)
	card.add_child(cup)
	var needed := Label.new()
	needed.text = str(int(step.cups))
	Hud.outlined(needed, 38)
	needed.position = Vector2(80, 184)
	card.add_child(needed)
	if ready_:
		var beat := card.create_tween().set_loops()
		beat.tween_property(card, "scale", Vector2.ONE * 1.06, 0.35).set_trans(Tween.TRANS_SINE)
		beat.tween_property(card, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_SINE)
		card.pressed.connect(_take.bind(card))
	elif got and step.has("look"):
		card.pressed.connect(func() -> void:
			Save.battle.look = "" if Save.battle.look == step.look else step.look
			Save.save_game()
			_fill.call_deferred())
	return card


func _take(card: Button) -> void:
	var step := Save.road_take()
	if step.is_empty():
		return
	var middle := card.get_global_transform_with_canvas() * (CARD / 2.0)
	Sounds.play(self, "success", -6.0)
	Sounds.play(self, "confetti", -10.0)
	taken.emit(middle, int(step.get("coins", 0)))
	_fill.call_deferred()


func go_back() -> void:
	queue_free()
