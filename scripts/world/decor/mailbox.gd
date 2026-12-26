extends DecorPiece
## Post for the penguins: a letter with a heart flies out, now and then a few coins with it.

const COINS := 5
## Seconds between letters with coins, also when the bay has been left in between.
const REST := 60.0

static var _paid := -INF

var _door: Node3D
var _flag: Node3D
var _open: Tween
var _letter: Node3D
var _fly: Tween


func setup() -> void:
	wide = 0.45
	tall = 1.25
	feet = [Vector3(0, 0, 0.16)]
	_door = node("Door")
	_flag = node("Flag")
	_letter = load_model("letter")
	_letter.hide()
	_letter.top_level = true
	add_child(_letter)


func live(_delta: float) -> void:
	if _open == null or not _open.is_running():
		_flag.rotation.x = 0.05 * sin(time * 1.4)


func play() -> void:
	Sounds.play(self, "creak", -12.0, 1.7)
	if _open:
		_open.kill()
	_open = _door.create_tween()
	_open.tween_property(_door, "rotation:x", 1.9, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_open.parallel().tween_property(_flag, "rotation:x", 1.5, 0.2)
	_open.tween_callback(_send)
	_open.tween_interval(0.9)
	_open.tween_property(_door, "rotation:x", 0.0, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_open.parallel().tween_property(_flag, "rotation:x", 0.0, 0.6).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	_open.tween_callback(func() -> void: Sounds.play(self, "click", -8.0, 0.8))


func _send() -> void:
	if _fly and _fly.is_running():
		_fly.kill()
	var out := Vector3(sin(spot.z), 0, cos(spot.z))
	var from := home + out * 0.3 + Vector3(0, 0.9, 0)
	var to := home + out * 1.1 + Vector3(0.1, 2.35, 0.3)
	_letter.show()
	Sounds.play(self, "success", -10.0, 1.3)
	Puff.burst(decor, from + out * 0.15, 14, 40.0, 2.4, Color("#ff8fb0"), 0.045, 0.9, (out + Vector3.UP).normalized(), -3.0)
	_fly = _letter.create_tween()
	_fly.tween_method(func(t: float) -> void:
		var up := 1.0 - pow(1.0 - minf(t * 1.8, 1.0), 3.0)
		_letter.position = from.lerp(to, up) + Vector3(sin(t * 9.0) * 0.12, t * 0.35, 0)
		_letter.rotation = Vector3(-0.35, spot.z * (1.0 - up) + TAU * up, sin(t * 11.0) * 0.18)
		_letter.scale = Vector3.ONE * minf(1.7, 0.4 + up * 1.4) * clampf((1.0 - t) * 6.0, 0.02, 1.0), 0.0, 1.0, 2.2)
	_fly.tween_callback(_letter.hide)
	for who in decor.friends(home, 2, 5.0):
		take(who)
		who.steps.append({"face": toward(who.position)})
		who.steps.append({"trick": "hop"})
		MenuBay.hearts(enclosure, who, 3)
		let_go(who)
	var now := Time.get_ticks_msec() / 1000.0
	if now - _paid > REST and not enclosure.egg.active:
		_paid = now
		Save.add_coins(COINS)
		Save.save_game()
		enclosure.hud.coins_from(enclosure.camera.unproject_position(to), COINS)


func visit() -> void:
	_flag.rotation.x = 0.0
	if _open == null or not _open.is_running():
		_open = _door.create_tween()  # somebody has written
		_open.tween_property(_flag, "rotation:x", 0.7, 0.15)
		_open.tween_property(_flag, "rotation:x", 0.0, 0.9).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
