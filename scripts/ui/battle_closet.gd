class_name BattleCloset
extends Screen
## What the player has won on the season road: the snowball it throws and the frame round its face. The first card is always the penguin's own way; shadows are still to be won.

signal changed

const CARD := Vector2(116, 116)
const COLUMNS := 9

static var page := "look"
var species := "kaniek"
var _box: VBoxContainer
var _grid: GridContainer


func _ready() -> void:
	name = "ClosetWindow"
	_box = make_window("", 16)
	var tabs := HBoxContainer.new()
	tabs.name = "Tabs"
	tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	tabs.add_theme_constant_override("separation", 24)
	_box.add_child(tabs)
	for kind: String in ["look", "frame"]:
		var tab := Button.new()
		tab.name = kind
		tab.focus_mode = Control.FOCUS_NONE
		tab.custom_minimum_size = Vector2(170, 104)
		var picture := Hud.picture_of(load("res://assets/ui/throw_ball.png" if kind == "look" else BattleSeason.ART % "frame_gold"), 96)
		var side := 84.0 if kind == "look" else 140.0
		picture.size = Vector2(side, side)
		picture.position = Vector2(85, 54) - picture.size / 2.0
		tab.add_child(picture)
		tab.pressed.connect(func() -> void:
			page = kind
			Sounds.play(self, "click", -8.0)
			_fill())
		tabs.add_child(tab)
	_grid = GridContainer.new()
	_grid.name = "Grid"
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	_grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var room := Control.new()
	room.custom_minimum_size = Vector2(COLUMNS * (CARD.x + 8) - 8, 2 * CARD.y + 70)
	_box.add_child(room)
	room.add_child(_grid)
	_fill()


func _fill() -> void:
	for kind: String in ["look", "frame"]:
		Ice.card(_box.get_node("Tabs/" + kind) as Button, Color("#ffe48a") if kind == page else Ice.PAPER, Ice.ORANGE if kind == page else Color.TRANSPARENT)
	for old in _grid.get_children():
		_grid.remove_child(old)
		old.queue_free()
	var all: Array = [""]
	all.append_array(Catalog.BATTLE_LOOKS.keys() if page == "look" else Catalog.BATTLE_FRAMES)
	_grid.columns = COLUMNS if page == "look" else 5
	var big := CARD if page == "look" else Vector2(150, 144)
	for what: String in all:
		var owned: bool = what == "" or what in Save.battle[page + "s"]
		var card := Button.new()
		card.name = what if what != "" else "own"
		card.focus_mode = Control.FOCUS_NONE
		card.custom_minimum_size = big
		card.disabled = not owned
		var worn: bool = Save.battle[page] == what
		Ice.card(card, Color("#ffe48a") if worn else Ice.PAPER if owned else Color("#c9d6e2"), Ice.ORANGE if worn else Color.TRANSPARENT, worn)
		var side := 88.0 if page == "look" else 132.0
		var picture: Control
		if page == "frame":
			picture = BattleSeason.portrait(species, what, side)
		else:
			picture = Hud.picture_of(BattleHud.picture_of_style(species) if what == "" else load("res://assets/ui/%s.png" % Catalog.BATTLE_LOOKS[what]) as Texture2D, side)
		picture.size = Vector2(side, side)
		picture.position = (big - picture.size) / 2.0
		if not owned:
			picture.modulate = Color(0.10, 0.18, 0.32, 0.6)
		card.add_child(picture)
		card.pressed.connect(func() -> void:
			Save.season_wear(page, what)
			Sounds.play(self, "dress", -6.0)
			changed.emit()
			_fill.call_deferred())
		_grid.add_child(card)
	_grid.reset_size()
	var room := _grid.get_parent() as Control
	_grid.position = Vector2((room.custom_minimum_size.x - _grid.get_combined_minimum_size().x) / 2.0, 0)


func go_back() -> void:
	queue_free()
