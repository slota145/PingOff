class_name SeaFame
extends Screen
## Pirate fame: the medal, how far it is to the next one and what that brings, and all pictures that can bubble up behind the ship. A tap puts one on;
## pale ones wait, with the number of the medal that brings them.

signal chosen

const CARD := Vector2(124, 118)

var _grid: GridContainer


func _ready() -> void:
	name = "Fame"
	var box := make_window("SEA_FAME", 18)
	var now := Save.sea_rank()
	var gives := Catalog.sea_rank_gives(int(now.rank) + 1)
	var top := HBoxContainer.new()
	top.alignment = BoxContainer.ALIGNMENT_CENTER
	top.add_theme_constant_override("separation", 18)
	box.add_child(top)
	top.add_child(_medal(now, 62.0, true))
	var bar := ProgressBar.new()
	bar.name = "Bar"
	bar.show_percentage = false
	bar.max_value = now.need
	bar.value = now.have
	bar.custom_minimum_size = Vector2(390, 40)
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var full := StyleBoxFlat.new()
	full.bg_color = Color("#ffc42e")
	full.set_corner_radius_all(20)
	var empty := full.duplicate() as StyleBoxFlat
	empty.bg_color = Color(0.09, 0.24, 0.44, 0.45)
	bar.add_theme_stylebox_override("fill", full)
	bar.add_theme_stylebox_override("background", empty)
	top.add_child(bar)
	top.add_child(_medal({"rank": int(now.rank) + 1, "have": 0, "need": 1}, 48.0, false))
	top.add_child(gift(gives, 92))
	_grid = GridContainer.new()
	_grid.name = "Foams"
	_grid.columns = 7
	_grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	box.add_child(_grid)
	_fill()


## Picture of what a medal brings.
static func gift(gives: Dictionary, size_: int) -> Control:
	var picture := Hud.picture_of(load("res://assets/ui/smoke_%s.png" % gives.foam) if gives.has("foam") else load("res://assets/ui/glory_%s.png" % gives.glory) if gives.has("glory") else CoinBar.COIN, size_)
	picture.name = "Gift"
	if gives.has("coins"):
		var count := Label.new()
		count.text = str(gives.coins)
		Hud.outlined(count, int(size_ * 0.38))
		count.position = Vector2(size_ * 0.3, size_ * 0.6)
		picture.add_child(count)
	return picture


func _medal(now: Dictionary, radius: float, ring: bool) -> Control:
	var hold := Control.new()
	hold.custom_minimum_size = Vector2(radius * 2.2, radius * 2.35)
	hold.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var medal := SeaMedal.new()
	medal.radius = radius
	medal.ring = ring
	medal.position = Vector2(radius * 1.1, radius * 1.1)
	medal.show_rank(now)
	hold.add_child(medal)
	return hold


func _fill() -> void:
	for old in _grid.get_children():
		_grid.remove_child(old)
		old.queue_free()
	_grid.add_child(_card("", 1))
	for id: String in Catalog.SEA_FOAMS:
		_grid.add_child(_card(id, Catalog.SEA_FOAMS[id]))


func _card(id: String, level: int) -> Button:
	var card := Button.new()
	card.name = id if id != "" else "none"
	card.focus_mode = Control.FOCUS_NONE
	card.custom_minimum_size = CARD
	var owned := level <= int(Save.sea_rank().rank)
	card.disabled = not owned
	var worn := owned and Save.sea_foam() == id
	Ice.card(card, Color("#ffe48a") if worn else Ice.PAPER if owned else Color("#c9d6e2"), Ice.ORANGE if worn else Color.TRANSPARENT, worn)
	var picture := Hud.picture_of(load("res://assets/ui/smoke_%s.png" % id) if id != "" else load("res://assets/ui/sea_ship_%s.png" % Save.sea.ship), 88)
	picture.size = Vector2(88, 88)
	picture.position = (CARD - picture.size) / 2.0
	card.add_child(picture)
	if not owned:
		picture.modulate = Color(0.80, 0.88, 0.97, 0.5)
		var medal := SeaMedal.new()
		medal.radius = 24.0
		medal.ring = false
		medal.rank = level
		medal.position = Vector2(CARD.x - 28, CARD.y - 34)
		card.add_child(medal)
	card.pressed.connect(func() -> void:
		Save.wear_sea_foam(id)
		Sounds.play(self, "dress", -6.0)
		chosen.emit()
		_fill.call_deferred())
	return card


func go_back() -> void:
	queue_free()
