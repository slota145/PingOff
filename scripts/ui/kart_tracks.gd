class_name KartTracks
extends Screen
## All tracks as pictures: seven climates side by side, three tracks in each. A tap takes one; what is closed shows its price.
## The same window shows the arenas of the balloon battle (arenas = true), fewer and bigger.

signal chosen(id: String)

const CARD := Vector2(160, 110)
const ARENA := Vector2(268, 187)

var now := ""
var arenas := false


func _ready() -> void:
	var box := make_window("", 8)
	var grid := GridContainer.new()
	grid.name = "Grid"
	grid.columns = 4 if arenas else 7
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 9)
	box.add_child(grid)
	for id: String in Catalog.KART_ARENAS if arenas else Catalog.KART_TRACKS:
		var card := Button.new()
		card.name = id
		card.custom_minimum_size = ARENA if arenas else CARD
		fill(card, id, id == now, arenas)
		card.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			chosen.emit(id)
			go_back())
		grid.add_child(card)
	var bar := CoinBar.new()
	bar.position = Vector2(20, 16)
	add_child(bar)


## The picture of a track with the best place or the price.
static func fill(card: Button, id: String, marked: bool, arena := false) -> void:
	for old in card.get_children():
		card.remove_child(old)
		old.queue_free()
	var look := Ice.card(card, Ice.SKY, Ice.ORANGE if marked else Color.TRANSPARENT, marked, false, 0.6)
	var file := ("res://assets/ui/kart_arena_%s.jpg" if arena else "res://assets/ui/kart_track_%s.jpg") % id
	var cost: int = (Catalog.KART_ARENAS if arena else Catalog.KART_TRACKS)[id]
	var places: Dictionary = Save.kart.best if not arena else {} if Save.kart.balloons.teams else Save.kart.balloons.best
	if ResourceLoader.exists(file):
		look.picture = load(file)
		(card.get_theme_stylebox("pressed") as IceBox).picture = look.picture
	if not (Save.arena_open(id) if arena else Save.kart_open(id)):
		var price := Ice.price(cost, Save.coins >= cost, 26)
		Ice.hang(price, card, 8.0)
	elif places.has(id):
		var best := RaceMedal.new()
		best.place = places[id]
		card.add_child(best)
		best.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
		best.offset_left = -62
		best.offset_top = -64
		best.offset_right = -18
		best.offset_bottom = -20


func go_back() -> void:
	queue_free()
