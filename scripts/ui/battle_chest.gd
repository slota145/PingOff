class_name BattleChest
extends Screen
## The chest at the end of a season: it shakes, springs open, coins fly, an egg and the medal of the land come out; the button leads into the next season.
## gives = Save.season_over(): everything is saved already, so nothing is lost when the game is closed here.

signal done

var gives: Dictionary = {}
var _middle: Control
var _chest: TextureRect
var _button: Button
var _coins: Array[Dictionary] = []
var _open := false


func _ready() -> void:
	name = "ChestShow"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var dim := ColorRect.new()
	dim.color = Color(0.08, 0.16, 0.36, 0.72)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	_middle = Control.new()
	_middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_middle.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_middle.position.y += 40
	add_child(_middle)
	_chest = Hud.picture_of(load(BattleSeason.ART % "season_chest"), 330)
	_chest.size = Vector2(330, 330)
	_chest.position = Vector2(-165, -165)
	_chest.pivot_offset = Vector2(165, 300)
	_middle.add_child(_chest)
	_button = SlideHud._big_button("BATTLE_NEW_SEASON", "res://assets/icons/play.svg")
	_button.name = "Next"
	_button.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_button.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_button.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_button.offset_top = -24
	_button.offset_bottom = -24
	_button.pressed.connect(go_back)
	_button.hide()
	add_child(_button)
	Sounds.play(self, "egg_drumroll", -8.0)
	var show_ := _chest.create_tween()
	for i in 8:
		var far := 0.03 + 0.012 * i
		show_.tween_property(_chest, "rotation", far, 0.07)
		show_.tween_property(_chest, "rotation", -far, 0.09)
	show_.tween_property(_chest, "scale", Vector2(1.15, 0.8), 0.12)
	show_.tween_callback(_burst)


func _burst() -> void:
	_open = true
	_chest.rotation = 0.0
	_chest.texture = load(BattleSeason.ART % "season_chest_open")
	_chest.create_tween().tween_property(_chest, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	var rays := TrailHud.Rays.new()
	_middle.add_child(rays)
	_middle.move_child(rays, 0)
	Sounds.play(self, "chest", -4.0)
	Sounds.play(self, "fanfare", -6.0)
	Sounds.play(self, "confetti", -8.0)
	Buzz.go(60)
	for i in 34:
		var coin := Hud.picture_of(CoinBar.COIN, 62)
		coin.size = Vector2(62, 62)
		coin.pivot_offset = Vector2(31, 31)
		_middle.add_child(coin)
		_coins.append({"node": coin, "at": Vector2(randf_range(-60, 60), -40), "speed": Vector2(randf_range(-420, 420), randf_range(-1050, -520)), "wait": i * 0.03})
	# the medal in the middle, the coins and the egg at its sides
	var medal := _fly(Hud.picture_of(load(BattleSeason.ART % ("medal_" + gives.land)), 230), 230, Vector2(0, -215), 0.25)
	medal.name = "Medal"
	var coins := Hud.picture_of(CoinBar.COIN, 130)
	var count := Label.new()
	count.text = "+%d" % gives.coins
	Hud.outlined(count, 54)
	count.position = Vector2(-10, 104)
	count.size = Vector2(150, 60)
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	coins.add_child(count)
	_fly(coins, 130, Vector2(-330, -90), 0.5)
	var egg := Hud.picture_of(load("res://assets/ui/button_egg.png"), 140)
	if int(gives.egg) > 1:
		var many := Label.new()
		many.text = "×%d" % gives.egg
		Hud.outlined(many, 54)
		many.position = Vector2(76, 88)
		egg.add_child(many)
	_fly(egg, 140, Vector2(330, -90), 0.75)
	var wait := _button.create_tween()
	wait.tween_interval(1.5)
	wait.tween_callback(_button.show)


func _fly(what: Control, big: float, to: Vector2, wait: float) -> Control:
	what.size = Vector2(big, big)
	what.pivot_offset = what.size / 2.0
	what.position = Vector2(-big / 2.0, -big / 2.0)
	what.scale = Vector2.ZERO
	_middle.add_child(what)
	var go := what.create_tween()
	go.tween_interval(wait)
	go.tween_callback(Sounds.play.bind(self, "battle_point", -6.0, 0.9 + wait * 0.5))
	go.tween_property(what, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	go.parallel().tween_property(what, "position", to - what.size / 2.0, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return what


func _process(delta: float) -> void:
	for coin in _coins:
		coin.wait -= delta
		coin.node.visible = coin.wait <= 0.0 and coin.at.y < 700.0
		if coin.wait <= 0.0:
			coin.speed.y += 1500.0 * delta
			coin.at += coin.speed * delta
			coin.node.position = coin.at - Vector2(31, 31)
			coin.node.rotation += delta * 5.0


func go_back() -> void:
	if _open and _button.visible and not is_queued_for_deletion():
		queue_free()
		done.emit()
