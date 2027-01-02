class_name HeroFame
extends Screen
## Fame of the heroes: the badge, how far it is to the next one and what that brings, the pictures that fly behind the hero (a tap puts one on) and the surprises
## in the city. Pale ones wait, with the number of the badge that brings them.

signal chosen

const CARD := Vector2(108, 106)

var _grid: GridContainer


func _ready() -> void:
	name = "Fame"
	var box := make_window("HERO_FAME", 14)
	var now := Save.hero_rank()
	var gives := Catalog.hero_rank_gives(int(now.rank) + 1)
	var top := HBoxContainer.new()
	top.alignment = BoxContainer.ALIGNMENT_CENTER
	top.add_theme_constant_override("separation", 18)
	box.add_child(top)
	top.add_child(_medal(now, 58.0, true))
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
	top.add_child(_medal({"rank": int(now.rank) + 1, "have": 0, "need": 1}, 46.0, false))
	top.add_child(SeaFame.gift(gives, 92))
	var city := HBoxContainer.new()
	city.name = "City"
	city.alignment = BoxContainer.ALIGNMENT_CENTER
	city.add_theme_constant_override("separation", 10)
	box.add_child(city)
	for id: String in Catalog.HERO_GLORY:
		city.add_child(_card(id, Catalog.HERO_GLORY[id], false))
	_grid = GridContainer.new()
	_grid.name = "Trails"
	_grid.columns = 8
	_grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	box.add_child(_grid)
	_fill()


func _medal(now: Dictionary, radius: float, ring: bool) -> Control:
	var hold := Control.new()
	hold.custom_minimum_size = Vector2(radius * 2.2, radius * 2.35)
	hold.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hold.add_child(_badge(now, radius, ring, Vector2.ONE * radius * 1.1))
	return hold


static func _badge(now: Dictionary, radius: float, ring: bool, at: Vector2) -> SeaMedal:
	var medal := SeaMedal.new()
	medal.family = "hero"
	medal.radius = radius
	medal.ring = ring
	medal.position = at
	medal.show_rank(now)
	return medal


func _fill() -> void:
	for old in _grid.get_children():
		_grid.remove_child(old)
		old.queue_free()
	_grid.add_child(_card("", 1, true))
	for id: String in Catalog.HERO_TRAILS:
		_grid.add_child(_card(id, Catalog.HERO_TRAILS[id], true))


func _card(id: String, level: int, trail: bool) -> Button:
	var card := Button.new()
	card.name = id if id != "" else "none"
	card.focus_mode = Control.FOCUS_NONE
	card.custom_minimum_size = CARD
	var owned := level <= int(Save.hero_rank().rank)
	card.disabled = not owned
	var worn: bool = trail and owned and Save.hero.trail == id
	Ice.card(card, Color("#ffe48a") if worn else Ice.PAPER if owned else Color("#c9d6e2"), Ice.ORANGE if worn else Color.TRANSPARENT, worn)
	var art := "glory_" + id if not trail else "smoke_" + id if id != "" else "hero_face_" + str(Save.hero.hero)
	var picture := Hud.picture_of(load("res://assets/ui/%s.png" % art), 78)
	picture.size = Vector2(78, 78)
	picture.position = (CARD - picture.size) / 2.0
	card.add_child(picture)
	if not owned:
		picture.modulate = Color(0.80, 0.88, 0.97, 0.5)
		card.add_child(_badge({"rank": level, "have": 0, "need": 1}, 23.0, false, Vector2(CARD.x - 27, CARD.y - 32)))
	card.pressed.connect(func() -> void:
		if not trail:
			picture.pivot_offset = picture.size / 2.0
			var hop := picture.create_tween()
			hop.tween_property(picture, "scale", Vector2.ONE * 1.25, 0.1)
			hop.tween_property(picture, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			Sounds.play(self, "plop", -5.0, 1.2)
			return
		Save.wear_hero_trail(id)
		Sounds.play(self, "dress", -6.0)
		chosen.emit()
		_fill.call_deferred())
	return card


func go_back() -> void:
	queue_free()
