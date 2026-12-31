class_name HugsPrize
extends Control
## The show of a chest: it falls down, shakes, bursts open, and one, two or three windows with whirling powers come out. A tap stops the next window.
## what = HugsRound.prize: everything is drawn and given already, the show only tells about it.

signal done

const LIGHT: Array[Color] = [Color("#54c8ff"), Color("#c07bff"), Color("#ffcf33")]
const PARTY: Array[Color] = [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b"), Color("#ff8ad8"), Color("#ffffff")]
const STAR := preload("res://assets/icons/star.svg")
const SIDE := 190.0
const LAND_AT := 0.26
const SHAKES: Array[float] = [0.45, 0.80, 1.15]
const OPEN_AT := 1.55
const SPIN_AT := 1.85

var what: Dictionary
var species := "kaniek"
## fall, shake, spin, end
var stage := "fall"
var _time := 0.0
var _chest: TextureRect
var _dim: ColorRect
var _light: Control
var _sparks: Control
var _button: Button
var _purse: Control
var _purse_text: Label
var _reels: Array[Reel] = []
var _bits: Array[Dictionary] = []
var _shook := 0
var _glow := 0.0
var _flash := 0.0
var _color := LIGHT[0]
var _stopped := 0
var _ended := 0.0
var _jump := 0.0
var _tick := 0.0


static func make(prize: Dictionary, who: String) -> HugsPrize:
	var show_ := HugsPrize.new()
	show_.what = prize
	show_.species = who
	return show_


func _ready() -> void:
	name = "Prize"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_dim = ColorRect.new()
	_dim.color = Color(0.05, 0.10, 0.30, 0.74)
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dim.modulate.a = 0.0
	add_child(_dim)
	_light = _layer(_draw_light)
	_chest = Hud.picture_of(load(Hud.ART % ("hugs_box_gold" if what.gold else "hugs_box_chest")), 300)
	_chest.size = Vector2(300, 300)
	_chest.pivot_offset = Vector2(150, 285)
	add_child(_chest)
	for i in what.cards.size():
		var reel := Reel.new()
		reel.card = what.cards[i]
		reel.species = species
		reel.last = 1.25 + 0.85 * i
		reel.steps = 20 + 13 * i
		reel.hide()
		add_child(reel)
		_reels.append(reel)
	_sparks = _layer(_draw_sparks)
	_purse = Hud.picture_of(CoinBar.COIN, 92)
	_purse.size = Vector2(92, 92)
	_purse.hide()
	add_child(_purse)
	_purse_text = Label.new()
	Hud.outlined(_purse_text, 58)
	_purse_text.position = Vector2(98, 6)
	_purse.add_child(_purse_text)
	_button = SlideHud._big_button("HUGS_TAKE", "res://assets/icons/play.svg")
	_button.name = "Take"
	_button.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_button.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_button.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_button.offset_right = -36
	_button.offset_bottom = -26
	_button.pressed.connect(finish)
	_button.hide()
	add_child(_button)
	Game.music.make_room(3.6 + 0.85 * _reels.size())


func _layer(how: Callable) -> Control:
	var one := Control.new()
	one.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	one.mouse_filter = Control.MOUSE_FILTER_IGNORE
	one.draw.connect(how)
	add_child(one)
	return one


## The middle of the opened chest.
func _heart() -> Vector2:
	return Vector2(size.x * 0.5, size.y - 170.0)


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_time += delta
	_tick -= delta
	_dim.modulate.a = minf(1.0, _time * 5.0)
	_flash = maxf(0.0, _flash - delta * 3.2)
	_jump = maxf(0.0, _jump - delta * 5.0)
	var place := _heart() - Vector2(150, 160)
	var shape := Vector2.ONE
	var turn := 0.0
	match stage:
		"fall":
			var part := minf(1.0, _time / LAND_AT)
			place.y -= (1.0 - part * part) * (size.y * 0.9)
			shape = Vector2(0.92, 1.12)
			if part >= 1.0:
				stage = "shake"
				_jump = 1.0
				Sounds.play(self, "hugs_chest_land", -2.0)
				Buzz.go(45)
				for side: float in [-1.0, 1.0]:
					_burst(_heart() + Vector2(110 * side, 120), 9, Color.WHITE, 420.0, 15.0)
		"shake":
			if _shook < SHAKES.size() and _time >= SHAKES[_shook]:
				_color = LIGHT[mini(_shook, _reels.size() - 1)]  # the light tells how good it is
				Sounds.play(self, "hugs_chest_shake", -6.0 + 2.0 * _shook, 1.0 + 0.14 * _shook)
				if _shook > 0 and _shook < _reels.size():
					Sounds.play(self, "gold_ting", -7.0, 0.9 + 0.2 * _shook)
				_burst(_heart() - Vector2(0, 30), 6 + 5 * _shook, _color, 520.0, 13.0)
				Buzz.go(20 + 15 * _shook)
				_shook += 1
			var since := _time - (SHAKES[_shook - 1] if _shook > 0 else 9.0)
			var strong := maxf(0.0, 1.0 - since / 0.34) if since >= 0.0 else 0.0
			turn = sin(_time * 52.0) * 0.075 * strong * (0.7 + 0.35 * _shook)
			place.y -= absf(sin(minf(since, 0.3) / 0.3 * PI)) * 16.0 * _shook if since >= 0.0 else 0.0
			_glow = lerpf(_glow, 0.14 + 0.13 * _shook if _shook > 0 else 0.0, 1.0 - exp(-10.0 * delta))
			if _time > OPEN_AT - 0.14:
				shape = Vector2(1.18, 0.76)
			if _time >= OPEN_AT:
				_open()
		_:
			_glow = lerpf(_glow, 1.0, 1.0 - exp(-7.0 * delta))
			turn = sin(_time * 3.0) * 0.012
	shape *= Vector2(1.0 + 0.20 * _jump * cos(_jump * 9.0), 1.0 - 0.24 * _jump * cos(_jump * 9.0))
	_chest.position = place
	_chest.rotation = turn
	_chest.scale = shape
	if stage == "spin":
		_spin(delta)
	elif stage == "end":
		_ended += delta
		if _ended > 0.45 and not _button.visible:
			_button.show()
			_button.pivot_offset = _button.size / 2.0
			_button.scale = Vector2.ONE * 0.3
			_button.create_tween().tween_property(_button, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		if _reels.size() == 3 and _ended < 1.6 and randf() < delta * 14.0:
			_burst(Vector2(size.x * randf_range(0.08, 0.92), size.y * randf_range(0.08, 0.45)), 14, PARTY[randi() % PARTY.size()], 420.0, 13.0)
	_place_reels()
	_fly(delta)
	_light.queue_redraw()
	_sparks.queue_redraw()


func _open() -> void:
	stage = "spin"
	_chest.texture = load(Hud.ART % ("hugs_box_gold_open" if what.gold else "hugs_box_chest_open"))
	_jump = 1.0
	_flash = 1.0
	Sounds.play(self, "hugs_chest_open", -3.0)
	Buzz.go(80)
	_burst(_heart() - Vector2(0, 60), 26, _color, 900.0, 17.0)
	_burst(_heart() - Vector2(0, 60), 16, Color.WHITE, 700.0, 13.0)
	for i in clampi(int(what.coins) + 6, 12, 40):
		_bits.append({"at": _heart() + Vector2(randf_range(-70, 70), -50), "way": Vector2(randf_range(-430, 430), randf_range(-1080, -620)), "time": -0.035 * i, "last": 2.2, "size": randf_range(42, 60), "coin": true, "turn": randf() * TAU, "color": Color.WHITE})
	_purse.show()
	for reel in _reels:
		reel.show()


func _place_reels() -> void:
	var gap := SIDE + 46.0
	for i in _reels.size():
		var reel := _reels[i]
		if not reel.visible:
			continue
		var goal := Vector2(size.x * 0.5 + (i - (_reels.size() - 1) / 2.0) * gap, size.y * 0.5 - 138.0)
		var part := clampf((_time - OPEN_AT - 0.05 * i) / 0.34, 0.0, 1.0)
		var out := 1.0 + 2.2 * pow(part - 1.0, 3.0) + 1.2 * pow(part - 1.0, 2.0)  # jumps out a bit too far and back
		reel.position = _heart().lerp(goal, out) - Vector2.ONE * SIDE / 2.0
		reel.scale = Vector2.ONE * maxf(0.05, out) * (1.0 + 0.22 * reel.bang + (0.03 * sin(_time * 5.0 + i) if reel.stopped else 0.0))
		reel.rotation = 0.10 * reel.bang * sin(reel.bang * 14.0)
	_purse.position = _heart() + Vector2(-440, 6)
	if stage in ["spin", "end"]:
		var many := int(roundf(float(what.coins) * clampf((_time - OPEN_AT) / 1.3, 0.0, 1.0)))
		var text := "+%d" % many
		if text != _purse_text.text:
			_purse_text.text = text


func _spin(delta: float) -> void:
	if _time < SPIN_AT:
		return
	for i in _reels.size():
		var reel := _reels[i]
		if reel.stopped:
			continue
		if reel.go(delta) and _tick <= 0.0 and i == _stopped:
			_tick = 0.032
			Sounds.play(self, "hugs_tick", -9.0, 0.9 + 0.5 * reel.part() + 0.15 * i)
		if reel.stopped:
			_stop(i)
	if _stopped == _reels.size():
		_finale()


func _stop(i: int) -> void:
	_stopped += 1
	var reel := _reels[i]
	var gold: bool = reel.card.get("super", false)
	var middle := reel.position + Vector2.ONE * SIDE / 2.0
	Sounds.play(self, "hugs_stop", -4.0, [1.0, 1.122, 1.26][i])
	Buzz.go(40 + 15 * i)
	_flash = maxf(_flash, 0.35)
	_burst(middle, 22, reel.tone(), 760.0, 17.0)
	_burst(middle, 10, Color.WHITE, 560.0, 12.0)
	for k in 5:
		_bits.append({"at": middle, "way": Vector2.from_angle(TAU * k / 5.0 - PI / 2.0) * 520.0, "time": 0.0, "last": 0.7, "size": 46.0, "star": true, "turn": randf() * TAU, "color": Color.WHITE})
	if gold:
		Sounds.play(self, "hugs_super", -5.0)


func _finale() -> void:
	stage = "end"
	_ended = 0.0
	var many := _reels.size()
	var best: bool = many == 3 or what.cards.any(func(card: Dictionary) -> bool: return card.get("super", false))
	Sounds.play(self, "hugs_jackpot" if best else "hugs_win", -3.0 if best else -6.0, 1.0 if many != 2 or best else 1.06)
	Buzz.go(120 if best else 50)
	if many > 1:
		var word := Label.new()
		word.name = "Word"
		word.text = ["HUGS_TWO", "HUGS_THREE"][many - 2]
		word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		Hud.outlined(word, 84)
		word.add_theme_constant_override("outline_size", 26)
		word.add_theme_color_override("font_color", LIGHT[many - 1].lightened(0.25))
		word.size = Vector2(1000, 120)
		word.pivot_offset = word.size / 2.0
		word.position = Vector2(size.x * 0.5 - 500, maxf(4.0, size.y * 0.5 - 350.0))
		word.scale = Vector2.ONE * 0.1
		word.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(word)
		word.create_tween().tween_property(word, "scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	for i in 26 * many - 10:
		_bits.append({"at": Vector2(size.x * randf(), -20.0 - randf() * 260.0), "way": Vector2(randf_range(-60, 60), randf_range(60, 220)), "time": 0.0, "last": 3.4, "size": randf_range(12, 20), "paper": true, "turn": randf() * TAU, "color": PARTY[randi() % PARTY.size()]})


func _burst(at: Vector2, many: int, color: Color, fast: float, big: float) -> void:
	for i in many:
		_bits.append({"at": at, "way": Vector2.from_angle(randf() * TAU) * fast * randf_range(0.35, 1.0), "time": 0.0, "last": randf_range(0.45, 0.9), "size": big * randf_range(0.6, 1.2), "turn": 0.0, "color": color.lerp(Color.WHITE, randf() * 0.35)})


func _fly(delta: float) -> void:
	var left: Array[Dictionary] = []
	for bit in _bits:
		bit.time += delta
		if bit.time >= bit.last or bit.at.y > size.y + 60.0:
			continue
		if bit.time > 0.0:
			bit.way.y += (1500.0 if bit.has("coin") else 260.0 if bit.has("paper") else 700.0) * delta
			if not bit.has("coin"):
				bit.way *= exp(-(1.6 if bit.has("paper") else 3.2) * delta)
			bit.at += bit.way * delta
			bit.turn += delta * 6.0
		left.append(bit)
	_bits = left


func _draw_light() -> void:
	var middle := _heart() - Vector2(0, 20)
	if stage in ["spin", "end"]:
		middle = middle.lerp(Vector2(size.x * 0.5, size.y * 0.5 - 60.0), minf(1.0, (_time - OPEN_AT) * 4.0) * 0.75)
	if _glow > 0.02:
		var far := size.length() * (0.12 + 0.55 * _glow)
		for i in 14:
			var a := i * TAU / 14.0 + _time * 0.45
			var wide := 0.10 + 0.035 * sin(_time * 4.0 + i * 2.0)
			var tone := _color if i % 2 else _color.lightened(0.45)
			_light.draw_polygon(PackedVector2Array([middle, middle + Vector2.from_angle(a - wide) * far, middle + Vector2.from_angle(a + wide) * far]), PackedColorArray([Color(tone, 0.75 * _glow), Color(tone, 0.0), Color(tone, 0.0)]))
		for i in 6:
			_light.draw_circle(middle, (270.0 - i * 36.0) * (0.4 + 0.8 * _glow), Color(_color.lightened(0.3), 0.10 * _glow))
	if _flash > 0.0:
		_light.draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, _flash * 0.75))


func _draw_sparks() -> void:
	for bit in _bits:
		if bit.time <= 0.0:
			continue
		var end := minf(1.0, (bit.last - bit.time) * 4.0)
		var big: float = bit.size * end
		if bit.has("coin"):
			_sparks.draw_set_transform(bit.at, sin(bit.turn) * 0.4, Vector2(maxf(0.18, absf(cos(bit.turn * 1.3))), 1.0))
			_sparks.draw_texture_rect(CoinBar.COIN, Rect2(-Vector2.ONE * bit.size / 2.0, Vector2.ONE * bit.size), false)
		elif bit.has("star"):
			_sparks.draw_set_transform(bit.at, bit.turn, Vector2.ONE)
			_sparks.draw_texture_rect(STAR, Rect2(-Vector2.ONE * big / 2.0, Vector2.ONE * big), false)
		elif bit.has("paper"):
			_sparks.draw_set_transform(bit.at, bit.turn, Vector2(1.0, maxf(0.15, absf(cos(bit.turn * 1.7)))))
			_sparks.draw_rect(Rect2(-big / 2.0, -big / 2.0, big, big), Color(bit.color, end))
		else:
			_sparks.draw_set_transform(bit.at, 0.0, Vector2.ONE)
			_sparks.draw_circle(Vector2.ZERO, big / 2.0, bit.color, true, -1.0, true)
	_sparks.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## A tap: the next window stops at once; after the show it takes everything.
func _gui_input(event: InputEvent) -> void:
	var press := event as InputEventMouseButton
	if press == null or not press.pressed or press.button_index != MOUSE_BUTTON_LEFT:
		return
	accept_event()
	if stage == "shake" and _time > 0.6:  # somebody who has seen it many times
		_shook = SHAKES.size()
		_color = LIGHT[_reels.size() - 1]
		_time = maxf(_time, OPEN_AT - 0.14)
	elif stage == "spin" and _time >= SPIN_AT + 0.12 and _stopped < _reels.size():
		_reels[_stopped].hurry = true
	elif stage == "end" and _ended > 0.8:
		finish()


func finish() -> void:
	if stage != "end" or is_queued_for_deletion():
		return
	queue_free()
	done.emit()


## A window with powers that whirl by and stop at the right one.
class Reel extends Control:
	var card: Dictionary
	var species := "kaniek"
	var last := 1.4
	var steps := 24
	var stopped := false
	var hurry := false
	var bang := 0.0
	var _at := 0.0
	var _run := 0.0
	var _pictures: Array[Texture2D] = []
	var _inside: Control
	var _name: Label
	var _new: Label

	func _ready() -> void:
		size = Vector2.ONE * SIDE
		pivot_offset = size / 2.0
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ids: Array = HugsBook.POWERS.keys() + Array(HugsBook.BOOSTS)
		ids.shuffle()
		for id: String in ids:
			_pictures.append(HugsHud.picture(id, species))
		_inside = Control.new()
		_inside.clip_contents = true
		_inside.position = Vector2(12, 12)
		_inside.size = size - Vector2(24, 24)
		_inside.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_inside.draw.connect(_draw_inside)
		add_child(_inside)
		_name = Label.new()
		_name.text = "HUGS_" + (card.id as String).to_upper()
		_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		Hud.outlined(_name, 36)
		_name.size = Vector2(SIDE + 44, 44)
		_name.position = Vector2(-22, SIDE + 2)
		_name.hide()
		add_child(_name)
		if card.get("super", false) or int(card.level) == 1:
			_new = Label.new()
			_new.text = "HUGS_SUPER" if card.get("super", false) else "HUGS_NEW"
			_new.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			Hud.outlined(_new, 40)
			_new.add_theme_color_override("font_color", Color("#ffe14d"))
			_new.size = Vector2(SIDE, 48)
			_new.position = Vector2(34, -24)
			_new.pivot_offset = _new.size / 2.0
			_new.rotation = 0.16
			_new.hide()
			add_child(_new)

	func tone() -> Color:
		return Color("#ffcf33") if card.get("super", false) else Color("#b56bff") if card.get("boost", false) else Color("#4cc3ff")

	func part() -> float:
		return clampf(_run / last, 0.0, 1.0)

	## True when another picture comes by.
	func go(delta: float) -> bool:
		if hurry:
			_run = maxf(_run, last - 0.30)  # one short moment more
		_run += delta
		var before := floorf(_at + 0.5)
		var t := part()
		_at = steps * (1.0 - pow(1.0 - t, 2.6))
		if hurry:
			_at = maxf(_at, steps - 3.0 + 3.0 * (1.0 - pow(1.0 - clampf((_run - last + 0.30) / 0.30, 0.0, 1.0), 2.0)))
		if t >= 1.0:
			_at = steps
			stopped = true
			bang = 1.0
			_name.show()
			if _new:
				_new.show()
		_inside.queue_redraw()
		queue_redraw()
		return floorf(_at + 0.5) != before

	func _process(delta: float) -> void:
		if bang > 0.0:
			bang = maxf(0.0, bang - delta * 3.4)
			queue_redraw()
			_inside.queue_redraw()

	func _draw_inside() -> void:
		var side := _inside.size.x
		var fast := 0.0 if stopped else pow(1.0 - part(), 1.6)
		for k in range(floori(_at) - 1, floori(_at) + 3):
			var y := (_at - k) * side
			var texture := HugsHud.picture(card.id, species) if k == steps else _pictures[posmod(k, _pictures.size())]
			if absf(y) > side:
				continue
			var tall := side * 0.90 * (1.0 + 0.35 * fast)
			var wide := side * 0.90 * (1.0 - 0.10 * fast)
			for ghost in (3 if fast > 0.35 else 1):  # so quick that it leaves a trace
				_inside.draw_texture_rect(texture, Rect2(side / 2.0 - wide / 2.0, side / 2.0 + y - tall / 2.0 - ghost * side * 0.22 * fast, wide, tall), false, Color(1, 1, 1, 1.0 / (1.0 + ghost * 1.6)))
		if bang > 0.0:
			_inside.draw_rect(Rect2(Vector2.ZERO, _inside.size), Color(1, 1, 1, bang * bang * 0.9))

	func _draw() -> void:
		var color := tone() if stopped else Color("#dff3ff")
		var box := StyleBoxFlat.new()
		box.bg_color = Color("#143a75") if not stopped else tone().darkened(0.45)
		box.border_color = color
		box.set_border_width_all(10 if not stopped else 13)
		box.set_corner_radius_all(34)
		box.shadow_color = Color(color, 0.55 if stopped else 0.20)
		box.shadow_size = 18 if stopped else 8
		draw_style_box(box, Rect2(Vector2.ZERO, size))
		if stopped and not card.get("super", false) and int(card.level) > 0:
			for k in HugsBook.MOST:
				draw_texture_rect(STAR, Rect2(SIDE / 2.0 + (k - 2) * 33.0 - 15.0, SIDE + 48.0, 30, 30), false, Color.WHITE if k < int(card.level) else Color(0.25, 0.36, 0.60, 0.7))
