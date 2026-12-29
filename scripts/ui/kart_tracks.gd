class_name KartTracks
extends Screen
## All tracks as pictures: five climates side by side, three tracks in each. A tap takes one; what is closed shows its price.

signal chosen(id: String)

const CARD := Vector2(214, 142)

var now := ""


func _ready() -> void:
	var box := make_window("", 8)
	var grid := GridContainer.new()
	grid.name = "Grid"
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	box.add_child(grid)
	for id: String in Catalog.KART_TRACKS:
		var card := Button.new()
		card.name = id
		card.custom_minimum_size = CARD
		fill(card, id, id == now)
		card.pressed.connect(func() -> void:
			Sounds.play(self, "click", -8.0)
			chosen.emit(id)
			go_back())
		grid.add_child(card)
	var bar := CoinBar.new()
	bar.position = Vector2(20, 16)
	add_child(bar)


## The picture of a track with the best place or the price.
static func fill(card: Button, id: String, marked: bool) -> void:
	for old in card.get_children():
		card.remove_child(old)
		old.queue_free()
	var look := Ice.card(card, Ice.SKY, Ice.ORANGE if marked else Color.TRANSPARENT, marked, false, 0.6)
	var file := "res://assets/ui/kart_track_%s.jpg" % id
	if ResourceLoader.exists(file):
		look.picture = load(file)
		(card.get_theme_stylebox("pressed") as IceBox).picture = look.picture
	if not Save.kart_open(id):
		var price := Ice.price(Catalog.KART_TRACKS[id], Save.coins >= Catalog.KART_TRACKS[id], 26)
		Ice.hang(price, card, 8.0)
	elif Save.kart.best.has(id):
		var best := RaceMedal.new()
		best.place = Save.kart.best[id]
		card.add_child(best)
		best.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
		best.offset_left = -62
		best.offset_top = -64
		best.offset_right = -18
		best.offset_bottom = -20


func go_back() -> void:
	queue_free()
