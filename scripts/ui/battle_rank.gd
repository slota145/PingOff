class_name BattleRank
extends Screen
## The endless level of one penguin: how far it is to the next one and what that brings, and everything to show it has won: sparks behind the snowballs and dances
## after a won round. A tap puts one on; pale ones wait, with the level that brings them.

## kind = spark or dance.
signal chosen(kind: String)

const CARD := Vector2(116, 112)

var species := "kaniek"
var _rows: Dictionary[String, GridContainer] = {}


static func picture_of(gives: Dictionary) -> Texture2D:
	for kind: String in ["spark", "dance"]:
		if gives.has(kind):
			return load(Hud.ART % gives[kind])
	return CoinBar.COIN


func _ready() -> void:
	name = "RankWindow"
	var box := make_window("", 12)
	var now := Save.battle_rank(species)
	var gives := Catalog.battle_rank_gives(species, int(now.rank) + 1)
	var top := HBoxContainer.new()
	top.alignment = BoxContainer.ALIGNMENT_CENTER
	top.add_theme_constant_override("separation", 14)
	box.add_child(top)
	top.add_child(Hud.picture_of(load(Hud.ART % ("penguin_" + species)), 96))
	top.add_child(_badge(now, 50.0))
	var bar := ProgressBar.new()
	bar.name = "Bar"
	bar.show_percentage = false
	bar.max_value = now.need
	bar.value = now.have
	bar.custom_minimum_size = Vector2(430, 40)
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var full := StyleBoxFlat.new()
	full.bg_color = Color("#7be04a")
	full.set_corner_radius_all(20)
	var empty := full.duplicate() as StyleBoxFlat
	empty.bg_color = Color(0.09, 0.24, 0.44, 0.45)
	bar.add_theme_stylebox_override("fill", full)
	bar.add_theme_stylebox_override("background", empty)
	top.add_child(bar)
	top.add_child(_badge({"rank": int(now.rank) + 1, "have": 0, "need": 1}, 40.0))
	var next := Hud.picture_of(picture_of(gives), 92)
	next.name = "Next"
	if gives.has("coins"):
		var count := Label.new()
		count.text = str(gives.coins)
		Hud.outlined(count, 34)
		count.position = Vector2(30, 56)
		next.add_child(count)
	top.add_child(next)
	for kind: String in ["spark", "dance"]:
		var grid := GridContainer.new()
		grid.name = kind
		grid.columns = 9 if kind == "dance" else 8
		grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		grid.add_theme_constant_override("h_separation", 8)
		grid.add_theme_constant_override("v_separation", 6)
		box.add_child(grid)
		_rows[kind] = grid
	_fill()
	Save.battle_looked(species)


func _badge(now: Dictionary, radius: float) -> Control:
	var hold := Control.new()
	hold.custom_minimum_size = Vector2.ONE * radius * 2.0
	hold.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var badge := BattleRankBadge.new()
	badge.radius = radius
	badge.position = Vector2.ONE * radius
	badge.show_rank(now)
	hold.add_child(badge)
	return hold


func _fill() -> void:
	var rank: int = Save.battle_rank(species).rank
	for kind in _rows:
		var grid := _rows[kind]
		for old in grid.get_children():
			grid.remove_child(old)
			old.queue_free()
		grid.add_child(_card(kind, "", 1, true))
		for level in range(2, 2 * (Catalog.BATTLE_SPARKS.size() + Catalog.BATTLE_DANCES.size()) + 1):
			var gives := Catalog.battle_rank_gives(species, level)
			if gives.has(kind):
				grid.add_child(_card(kind, gives[kind], level, level <= rank))


func _card(kind: String, id: String, level: int, owned: bool) -> Button:
	var card := Button.new()
	card.name = id if id != "" else "none"
	card.focus_mode = Control.FOCUS_NONE
	card.custom_minimum_size = CARD
	card.disabled = not owned
	var worn := owned and Save.battle_worn(species, kind) == id
	Ice.card(card, Color("#ffe48a") if worn else Ice.PAPER if owned else Color("#c9d6e2"), Ice.ORANGE if worn else Color.TRANSPARENT, worn)
	var picture := Hud.picture_of(load(Hud.ART % id) if id != "" else load("res://assets/ui/throw_ball.png") if kind == "spark" else load(Hud.ART % ("penguin_" + species)), 86)
	picture.size = Vector2(86, 86)
	picture.position = (CARD - picture.size) / 2.0
	card.add_child(picture)
	if not owned:
		picture.modulate = Color(0.80, 0.88, 0.97, 0.5)
		var badge := BattleRankBadge.new()
		badge.radius = 21.0
		badge.rank = level
		badge.position = Vector2(CARD.x - 24, CARD.y - 24)
		card.add_child(badge)
	card.pressed.connect(func() -> void:
		Save.battle_put_on(species, kind, id)
		Sounds.play(self, "dress", -6.0)
		chosen.emit(kind)
		_fill.call_deferred())
	return card


func go_back() -> void:
	queue_free()
