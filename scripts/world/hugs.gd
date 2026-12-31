extends Node3D
## "Help, hugs!" (docs/references/hug_scene.jpg): a crowd of loving snowmen runs after the penguin. One finger steers, the penguin throws by itself, snowflakes bring
## new powers, a giant comes at the end. The rules are in hugs/hugs_round.gd, numbers in hugs/hugs_book.gd.

const EYE := Vector3(0, 11.2, 7.6)
const STICK := 74.0

## Steps of a cheerful scale, and how many hugs in a row are called out.
const TUNE: Array[int] = [0, 2, 4, 7, 9, 12, 14, 16]
const ROWS: Array[int] = [25, 50, 100, 200]

static var favourite := "kaniek"

@onready var camera: Camera3D = %Camera
@onready var hud: HugsHud = %Hud

## choose, run, won (the giant leaves), card, hug (the end), over
var state := "choose"
var play: HugsRound
var view: HugsView
var land: HugsLand
var robot := false
var brain := HugsBrain.new(0.7)
var _finger := Vector2.INF
var _shake := 0.0
var _slow := 0.0
var _after := 0.0
var _banked := 0
var _touched := false
var _new_record := false
var _calm: Dictionary[String, float] = {}
var _flake_pitch := 0.0
var _series := 0
var _series_time := 0.0
var _eye := Vector3.ZERO
var _look := Vector3.ZERO


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("hugs_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.go_pressed.connect(start)
	hud.chosen.connect(func(species: String) -> void: _change(species, str(Save.hugs.buddy) if Save.hugs.friend else ""))
	hud.buddy_chosen.connect(_on_buddy)
	hud.again_pressed.connect(func() -> void: Game.go(Game.HUGS))
	hud.land_chosen.connect(func(_land: String) -> void: Game.go(Game.HUGS))
	hud.on_pressed.connect(go_on)
	hud.taken.connect(_on_taken)
	hud.prize_taken.connect(_on_prize)
	if not favourite in Save.penguins:
		favourite = Save.penguins[0] if not Save.penguins.is_empty() else "kaniek"
	var where: String = Save.hugs.land
	var field := HugsField.new(where, randi() % 100000)
	play = HugsRound.new(favourite, where, field, Save.hugs_level(where), _parts(), _friend(), randi())
	land = HugsLand.new()
	add_child(land)
	land.build(field)
	view = HugsView.new()
	add_child(view)
	view.build(play)
	_listen()
	hud.show_runner(favourite, _friend(), Save.penguins.size() > 1)
	for i in 14:  # they are already waiting
		var foe := play.call_in("plain" if i % 3 else "baby", Vector2.from_angle(TAU * i / 14.0 + 0.2) * (5.2 + (i % 3) * 0.7))
		foe.turn = (-foe.at).angle()
	_see(1.0)


func _parts() -> Dictionary:
	return Save.hugs.parts


func _friend() -> String:
	return str(Save.hugs.buddy) if Save.hugs.friend and Save.hugs.buddy in Save.penguins and Save.hugs.buddy != favourite else ""


func _on_quality_changed() -> void:
	if is_instance_valid(land) and land.sun:
		land.sun.shadow_enabled = Game.shadows()


func _change(species: String, friend: String) -> void:
	if state != "choose" or not species in Save.penguins:
		return
	favourite = species
	if friend == species:
		friend = ""
	var before := play
	play = HugsRound.new(species, before.land, before.field, Save.hugs_level(before.land), _parts(), friend, randi())
	play.foes = before.foes
	view.queue_free()
	view = HugsView.new()
	add_child(view)
	view.build(play)
	_listen()
	hud.show_runner(species, friend, true)
	Sounds.play(self, "quack_1", -8.0, Catalog.PITCH.get(species, 1.0))


func _on_buddy(species: String) -> void:
	if species == favourite:
		return
	Save.hugs.friend = species != ""
	if species != "":
		Save.hugs.buddy = species
	Save.save_game()
	_change(favourite, species)


func start() -> void:
	if state != "choose":
		return
	state = "run"
	play.parts.clear()
	for id: String in Save.hugs.parts:
		play.parts[id] = int(Save.hugs.parts[id])
	play.most_hearts = HugsRound.HEARTS + play.part("heart")
	play.hearts = play.most_hearts
	hud.set_running(play)
	hud.hint(not robot)
	Sounds.play(self, "race_go", -8.0)
	Sounds.play(self, "hugs_crowd", -9.0)
	Save.hugs.seen = true


## A sound that may come many times at once: only every so often.
func _say(clip: String, loud: float, pitch := 1.0, pause := 0.06) -> void:
	if _calm.get(clip, 0.0) > 0.0:
		return
	_calm[clip] = pause
	Sounds.play(self, clip, loud, pitch)


func _listen() -> void:
	play.popped.connect(func(foe: HugsFoe) -> void:
		_series += 1
		_series_time = 0.9
		# one after another they play a scale, higher and higher
		var note := TUNE[mini(_series / 2, TUNE.size() - 1)]
		_say("hugs_pop", -10.0 if foe.r < 0.6 else -6.0, pow(2.0, note / 12.0) * (0.72 if foe.r > 0.6 else 0.92), 0.05)
		if _series in ROWS:
			var k := ROWS.find(_series)
			hud.shout("%d!" % _series, [Color("#8fe3ff"), Color("#ffe14d"), Color("#ffab3d"), Color("#ff8ad8")][k], 0.24)
			Sounds.play(self, "floe_combo" if k == 0 else "floe_combo_big", -6.0, 1.0 + 0.06 * k)
			Buzz.go(25 + 15 * k))
	play.struck.connect(func(foe: HugsFoe, _strong: bool) -> void:
		if foe.giant != "":
			hud.hit_giant()
			_say("hugs_smack", -9.0, randf_range(0.72, 0.82), 0.1)
		else:
			_say("hugs_smack", -12.0, randf_range(0.95, 1.2), 0.06))
	play.hugged.connect(func(_foe: HugsFoe) -> void:
		Sounds.play(self, "hugs_hug", -5.0, randf_range(0.95, 1.1))
		Buzz.go(60)
		_shake = 0.35)
	play.flake_came.connect(func(worth: int) -> void:
		hud.flake()
		_flake_pitch = minf(_flake_pitch + 0.045, 0.9)
		_say("hugs_flake", -17.0 if worth < 3 else -13.0, 0.9 + _flake_pitch, 0.05))
	play.level_came.connect(func() -> void:
		if not play.over:
			Sounds.play(self, "hugs_level", -7.0)
			Buzz.go(25))
	play.thrown.connect(_on_thrown)
	play.landed.connect(_on_landed)
	play.broke.connect(func(_what: String, _at: Vector2) -> void: _say("crate_knock", -9.0, 1.2))
	play.found.connect(_on_found)
	play.crowd_comes.connect(func(_how: String) -> void: Sounds.play(self, "hugs_crowd", -8.0, randf_range(0.95, 1.1)))
	play.giant_came.connect(func(_foe: HugsFoe) -> void:
		Sounds.play(self, "hugs_giant", -3.0)
		hud.shout("HUGS_GIANT", Color("#ff9db0"))
		Game.music.hurry(true)
		Buzz.go(120)
		_shake = 0.5)
	play.giant_acts.connect(func(_foe: HugsFoe, what: String) -> void: Sounds.play(self, {"reach": "boss_choo", "throw": "throw", "stomp": "boing"}.get(what, "throw"), -9.0, 0.75))
	play.giant_gone.connect(_on_giant_gone)
	play.ended.connect(_on_ended)


func _on_thrown(shot: HugsShot) -> void:
	match shot.power:
		"own":
			view.throw(shot)
			if shot.mighty:
				_say("hugs_throw", -8.0, 0.72, 0.1)
			elif shot.who == play.species:
				_say("hugs_throw", -13.0, randf_range(0.95, 1.12), 0.1)
			else:
				_say("throw", -20.0, 1.25, 0.1)
		"boomerang":
			_say("disc", -15.0, 1.1, 0.2)
		"hedgehog":
			_say("crystal", -17.0, 1.3, 0.3)
		"ball":
			_say("giant_roll", -13.0, 1.1, 0.5)
		"drone":
			_say("throw", -22.0, 1.4, 0.15)
		"accordion":
			_say("hugs_accordion", -9.0, [1.0, 1.12, 1.26, 1.33][randi() % 4], 0.5)
		"cocoa":
			_say("plop", -10.0, 0.8, 0.3)
		"rocket":
			_say("slide_whistle", -20.0, 1.3, 0.6)
		"fish":
			_say("fish", -13.0, 1.1, 0.3)


func _on_landed(what: String, _at: Vector2, size: float) -> void:
	match what:
		"fish":
			_say("splash", -12.0, 1.2, 0.12)
		"bolt":
			_say("hugs_zap", -12.0, randf_range(0.9, 1.15), 0.08)
		"rocket":
			_say("kart_pop", -11.0, randf_range(0.8, 1.2), 0.07)
			_shake = maxf(_shake, 0.12)
		"mighty":
			_say("hugs_crit", -7.0, randf_range(0.96, 1.05), 0.08)
			_shake = maxf(_shake, 0.16)
			Buzz.go(18)
		"lob":
			_say("floe_splat", -14.0, randf_range(0.9, 1.1), 0.1)
		"bubble":
			_say("bubble_pop", -12.0, randf_range(0.9, 1.2), 0.07)
		"caught":
			_say("bubble_blow", -14.0, 1.1, 0.4)
		"mark":
			_say("boss_stomp" if size > 1.5 else "floe_splat_big", -6.0, 1.0, 0.1)
			_shake = maxf(_shake, 0.4 if size > 1.5 else 0.15)
			Buzz.go(35)
		"box":
			_say("crate_open", -9.0, 1.1, 0.2)


func _on_found(what: String, at: Vector2, count: int) -> void:
	match what:
		"coin":
			_say("coin", -10.0, randf_range(1.0, 1.1), 0.05)
		"chest", "chest_gold":
			pass  # the show has its own sounds
		"gift":
			Sounds.play(self, "gift_break", -5.0)
			Sounds.play(self, "floe_coins", -7.0)
			Sounds.play(self, "giggle", -9.0, 1.3)
		"heart", "dinner":
			Sounds.play(self, "heart_back", -6.0)
		"magnet":
			Sounds.play(self, "site_magnet", -7.0)
		"hourglass":
			Sounds.play(self, "ice_freeze", -5.0)
	if what.begins_with("chest"):
		return
	if count > 0:
		hud.set_coins(play.coins)
	if count > 3 and is_inside_tree():
		hud.shout("+%d" % count, Color("#ffe14d"), 0.36)
	view.bits.burst(HugsView._at(at, 0.4), 4, Color.WHITE)


func _on_taken(card: Dictionary) -> void:
	play.take(card)
	hud.show_powers(play)
	hud.update(play)
	if card.get("super", false):
		Sounds.play(self, "hugs_super", -3.0)
		hud.shout("HUGS_SUPER", Color("#ffe14d"))
		_shake = 0.4
		Buzz.go(90)
	else:
		Sounds.play(self, "power_up", -9.0, 1.0 + 0.04 * int(card.level))
	view.bits.burst(HugsView._at(play.at, 0.6), 30, Color("#ffe14d") if card.get("super", false) else Color("#8fdcff"), 6.0, 0.2, 0.7)


## The show of the chest is over.
func _on_prize() -> void:
	play.prize_over()
	hud.show_powers(play)
	hud.set_coins(play.coins)
	hud.update(play)
	view.joy()
	Sounds.play(self, "hugs_end", -9.0, 1.25)
	Buzz.go(40)


func _on_giant_gone(foe: HugsFoe) -> void:
	state = "won"
	_after = 0.0
	_slow = 0.7
	_shake = 0.6
	Buzz.go(150)
	Game.music.hurry(false)
	Sounds.play(self, "hugs_end", -4.0)
	Sounds.play(self, "cheer", -8.0)
	for i in 40:
		view.bits.burst(HugsView._at(foe.at + Vector2.from_angle(i) * randf() * 2.0, 0.5 + randf() * 3.0), 3, Color(HugsView.RAINBOW[i % 6]), 6.0, 0.22, 1.1, 6.0)
	Save.hugs.wins[play.land] = int(Save.hugs.wins.get(play.land, 0)) + (1 if play.giants == 1 else 0)
	Save.hugs.fails[play.land] = 0
	bank()


func _on_ended() -> void:
	state = "hug"
	_after = 0.0
	hud.close_cards()
	hud.show_stick(Vector2.INF, Vector2.ZERO)
	Game.music.hurry(false)
	Sounds.play(self, "hugs_end", -3.0)
	if play.giants == 0:
		Save.hugs.fails[play.land] = mini(int(Save.hugs.fails.get(play.land, 0)) + 1, int(Save.hugs.wins.get(play.land, 0)) + 3)
	play.coins += 3 + int(play.time / 12.0)
	hud.set_coins(play.coins)
	bank()


## Coins go to the money box at once: nothing can be lost.
func bank() -> void:
	hud.hold_bank()
	var new_ones := play.coins - _banked
	_banked = play.coins
	if new_ones > 0:
		Save.add_coins(new_ones)
		Save.progress("coins", new_ones)
	if play.hugs > int(Save.hugs.best) and state != "choose":
		_new_record = int(Save.hugs.best) > 0
		Save.hugs.best = play.hugs
	Save.save_game()


func go_on() -> void:
	if state != "card":
		return
	state = "run"
	play.go_on()
	hud.update(play)
	Sounds.play(self, "race_go", -8.0)


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	for clip in _calm:
		_calm[clip] -= delta
	_flake_pitch = maxf(0.0, _flake_pitch - delta * 0.9)
	_series_time -= delta
	if _series_time <= 0.0:
		_series = 0
	var pace := delta
	if _slow > 0.0:
		_slow -= delta
		pace = delta * 0.35
	match state:
		"run":
			if robot:
				brain.lead(play, delta)
				if hud.choosing():
					hud.close_cards()
					hud.show_powers(play)
				hud.close_prize()
			if not play.prize.is_empty():
				_show_prize()
			elif play.waiting > 0:
				if not hud.choosing():
					play.stick = Vector2.ZERO
					_finger = Vector2.INF
					hud.show_cards(play.cards(), play.species)
			else:
				play.step(pace)
			if state == "run":
				hud.update(play)
		"won":  # the snowmen are gone, the chest is there: collect for a moment
			if robot:
				play.stick = Vector2.ZERO
				if hud.choosing():
					hud.close_cards()
				play.prize_over()
				while play.waiting > 0:
					play.take(play.cards()[0])
			if not play.prize.is_empty():
				_show_prize()
			elif play.waiting > 0:
				if not hud.choosing() and _after > 1.0:
					play.stick = Vector2.ZERO
					_finger = Vector2.INF
					hud.show_cards(play.cards(), play.species)
				elif not hud.choosing():
					_after += delta
			else:
				_after += delta
				play.step(pace)
			hud.update(play)
			var chest := play.goods.any(func(thing: Dictionary) -> bool: return thing.kind == "chest_gold")
			if _after > 3.0 and play.prize.is_empty() and (not chest or _after > 14.0):
				_finish(true)
		"hug":
			_after += delta
			view.gather(delta)
			if _after > 2.8:
				_finish(false)
		"over", "hug_over":
			view.gather(delta)
	view.frame(pace, state in ["run", "won"] and play.waiting == 0 and play.prize.is_empty())
	land.frame(play.at, delta)
	_see(1.0 - exp(-7.0 * delta))


func _show_prize() -> void:
	if hud.showing():
		return
	play.stick = Vector2.ZERO
	_finger = Vector2.INF
	bank()
	hud.show_prize(play.prize, play.species)


func _finish(won: bool) -> void:
	state = "card" if won else "over"
	play.stick = Vector2.ZERO
	play.speed = 0.0
	_finger = Vector2.INF
	hud.show_stick(Vector2.INF, Vector2.ZERO)
	bank()
	hud.show_end(play, won, _new_record)
	_new_record = false
	Sounds.play(self, "success" if won else "heart_back", -8.0)


func _see(part: float) -> void:
	var here := Vector3(play.at.x, 0, play.at.y)
	var eye := EYE
	var at := Vector3(0, 0.3, -0.7)
	match state:
		"choose":
			eye = Vector3(0, 3.6, 5.6)
			at = Vector3(0, 0.75, -0.6)
		"hug", "over":
			eye = Vector3(0, 5.2, 6.0)
			at = Vector3(0, 1.0, 0.0)
		"won", "card":
			eye = Vector3(0, 9.6, 8.4)
			at = Vector3(0, 0.8, -1.4)
		_:
			if play.giant:
				eye = EYE * 1.13
				at.z -= 2.8
	_eye = _eye.lerp(eye, part * (0.45 if state != "run" else 0.6))
	_look = _look.lerp(at, part * 0.5) if part < 1.0 else at
	if part >= 1.0:
		_eye = eye
	_shake = maxf(0.0, _shake - get_process_delta_time() * 1.8)
	var jolt := Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * _shake * _shake * 0.3
	camera.look_at_from_position(here + _eye + jolt, here + _look, Vector3.UP)


func _unhandled_input(event: InputEvent) -> void:
	if not state in ["run", "won"] or play.waiting > 0 or not play.prize.is_empty() or robot:
		return
	var press := event as InputEventMouseButton
	if press and press.button_index == MOUSE_BUTTON_LEFT:
		_finger = press.position if press.pressed else Vector2.INF
		play.stick = Vector2.ZERO
		hud.show_stick(_finger, press.position)
		if press.pressed:
			hud.hint(false)
	var drag := event as InputEventMouseMotion
	if drag and _finger != Vector2.INF:
		var off := drag.position - _finger
		if off.length() > STICK * 1.5:  # the stick comes along: turning back is quick
			_finger = drag.position - off.normalized() * STICK * 1.5
			off = drag.position - _finger
		play.stick = (off / STICK).limit_length(1.0) if off.length() > 9.0 else Vector2.ZERO
		if play.stick != Vector2.ZERO:
			play.stick = play.stick.normalized() * maxf(play.stick.length(), 0.55)
		hud.show_stick(_finger, drag.position)


func go_back() -> void:
	if state in ["run", "won", "card"]:
		bank()
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and not hud.close_window():
		go_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED and state == "run":
		bank()
