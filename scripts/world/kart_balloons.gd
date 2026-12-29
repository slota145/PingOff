extends Node3D
## The balloon battle with karts (docs/references/kart_balloons.jpg): the picture, the sounds and the thumbs. The rules are in kart/kart_melee.gd.

const LAMP := 0.85
const NOTE := 3.0
const PODIUM := Vector3(0, 0, 34.0)
const TOPS: Array[Vector3] = [Vector3(0, 1.45, 0), Vector3(-1.75, 1.0, 0), Vector3(1.75, 0.75, 0)]
const CONFETTI: Array[Color] = [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b")]

static var where := "snow"
## A stop of the career that is played here (-1 = a free battle); only for the next time this scene is loaded.
static var stop := -1

@onready var camera: Camera3D = %Camera
@onready var hud: KartBalloonsHud = %Hud

## The stop that is played now, -1 = none.
var career := -1
## choose, ready (lamps), run, finish (the time is over), card (podium)
var state := "choose"
var species := "kaniek"
var arena: KartArena
## The arena of the free battles, while the career plays somewhere else.
var _own := "snow"
var world: KartWorld
var game: KartMelee
var me: KartFighter
var actors: Array[KartFighterActor] = []
var result: Dictionary = {}
## The computer drives for the player, too (tests and pictures).
var robot := false
var _things: Node3D
var _boxes: Array[Node3D] = []
var _coins: Array[MeshInstance3D] = []
var _shots: Array[Dictionary] = []
var _age := 0.0
var _lit := 0
var _view := Vector3(0, 0, 1)
var _high := 0.0
var _shake := 0.0
var _noted := 0.0
var _combo := 0
var _combo_left := 0.0
var _pops := 0
var _pops_left := 0.0
var _late := false
var _banked := true
var _engine: AudioStreamPlayer
var _slip: AudioStreamPlayer
var _air: AudioStreamPlayer
var _marks: KartMarks
var _tilt := 0.0
var _drifted := false
var _tricked := false
var _honk := 0.0


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("kart_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.chosen.connect(choose)
	hud.car_chosen.connect(choose_car)
	hud.track_chosen.connect(choose_arena)
	hud.go_pressed.connect(start)
	hud.again_pressed.connect(_again)
	hud.teams_changed.connect(_grid)
	hud.power_pressed.connect(press)
	hud.pad.drift_pressed.connect(hop)
	_marks = KartMarks.new()
	add_child(_marks)
	_air = Sounds.loop(self, "glide", -60.0)
	_engine = Sounds.loop(self, "kart_engine", -60.0)
	_slip = Sounds.loop(self, "kart_drift", -60.0)
	for sound: AudioStreamPlayer in [_air, _engine, _slip]:
		sound.play()
	var kart: GDScript = load("res://scripts/world/kart.gd")
	if not kart.favourite in Save.penguins:
		kart.favourite = Save.penguins[0]
	species = kart.favourite
	if not Save.arena_open(where):
		where = "snow"
	career = stop
	stop = -1
	if career >= 0 and not KartCareer.at(career, Save.kart.career.season).balloons:
		career = -1
	if career >= 0:
		_own = where
		where = KartCareer.at(career, Save.kart.career.season).track
	_lay()
	if career >= 0:
		where = _own
		start()


func _on_quality_changed() -> void:
	world.shadows = Game.shadows()


# --- choosing ---

func _lay() -> void:
	for old: Node in [world, _things]:
		if old:
			old.queue_free()
	_boxes.clear()
	_coins.clear()
	_shots.clear()
	for actor in actors:
		actor.queue_free()
	actors.clear()
	arena = KartArena.new(where)
	_things = Node3D.new()
	add_child(_things)
	for at in arena.boxes:
		var node := KartKit.light("cube")
		_things.add_child(node)
		node.position = _on(at, 1.1)
		_boxes.append(node)
	for at in arena.coins:
		var node := MeshInstance3D.new()
		node.mesh = SlideTheme.common()["Coin"]
		node.scale = Vector3.ONE * 1.9
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_things.add_child(node)
		node.position = _on(at, 0.8)
		_coins.append(node)
	world = KartWorld.new()
	world.shadows = Game.shadows()
	add_child(world)
	world.build_arena(arena)
	_grid()


func _on(at: Vector2, up := 0.0) -> Vector3:
	return Vector3(at.x, arena.height(at) + up, at.y)


func _grid() -> void:
	for actor in actors:
		actor.queue_free()
	actors.clear()
	var others: Array[String] = []
	for one: String in Catalog.RARITY:
		if one != species:
			others.append(one)
	others.shuffle()
	var cars: Array[String] = []
	for one: String in Catalog.KARTS:
		if one != Save.kart.car and Catalog.KARTS[one] >= 0:
			cars.append(one)
	cars.shuffle()
	game = KartMelee.new(arena, ([species] as Array[String]) + others.slice(0, KartMelee.COUNT - 1), ([Save.kart.car] as Array[String]) + cars.slice(0, KartMelee.COUNT - 1),
		Save.kart.balloons.level if career < 0 else KartCareer.level(career, Save.kart.career.fails, Save.kart.career.season), Save.kart.balloons.teams and career < 0, randi())
	me = game.me
	for part in KartCareer.PARTS:
		me.set(part, int(Save.kart.career.parts[part]))
	me.look = Save.kart_look(me.car)
	var luck := RandomNumberGenerator.new()
	luck.randomize()
	for i: int in [2, 5]:
		game.fighters[i].look = KartLook.surprise(luck)
	for who in game.fighters:
		var actor := KartFighterActor.new()
		add_child(actor)
		actor.set_up_in(who, arena, Color(Color(str(world.data.get("dust", "#f4fbff"))), 0.6), KartFighterActor.BLUE if game.friends(who, me) else KartFighterActor.RED)
		actors.append(actor)
		actor.visible = who == me or game.teams and game.friends(who, me)
		actor.pose(0.0)
	game.coin.connect(_on_coin)
	game.opened.connect(_on_opened)
	game.got.connect(func(who: KartFighter, _what: String) -> void:
		if who == me:
			Sounds.play(self, "race_pass", -12.0, 1.3))
	game.used.connect(_on_used)
	game.boosted.connect(_on_boosted)
	game.jumped.connect(func(who: KartFighter) -> void:
		if who == me:
			Sounds.play(self, "jump", -7.0, randf_range(0.95, 1.1))
			actors[0].penguin.quack())
	game.landed.connect(_on_landed)
	game.tricked.connect(_on_tricked)
	game.glowed.connect(func(who: KartFighter, glow: int) -> void:
		if who == me:
			Sounds.play(self, "power", -11.0, 1.0 + 0.22 * glow)
			Buzz.go(25, 0.25 + 0.2 * glow))
	game.popped.connect(_on_popped)
	game.refilled.connect(_on_refilled)
	game.guarded.connect(_on_guarded)
	game.rubbed.connect(_on_rubbed)
	game.honked.connect(func(who: KartFighter) -> void:
		if who == me and _honk <= 0.0:
			_honk = 0.35
			_horn(me.car, -5.0)
			actors[0].car.bounce(0.4))
	game.thrown.connect(_on_thrown)
	game.gone.connect(_on_gone)
	game.ended.connect(_on_ended)
	hud.show_all(species, Save.kart.car, where, Save.penguins.size() > 1)
	_camera(0.0)


func choose(one: String) -> void:
	if state != "choose" or not one in Save.penguins:
		return
	species = one
	load("res://scripts/world/kart.gd").favourite = one
	_grid()
	Puff.burst(self, actors[0].position + Vector3(0, 1, 0), 24)
	actors[0].penguin.trick("wave")
	actors[0].penguin.quack()


func choose_car(id: String) -> void:
	if state != "choose" or not Save.has_kart(id):
		return
	Save.kart.car = id
	Save.save_game()
	_grid()
	Puff.burst(self, actors[0].position + Vector3(0, 0.6, 0), 30, 80.0)
	actors[0].car.bounce(1.0)
	_horn(id, -4.0)


func choose_arena(id: String) -> void:
	if state != "choose" or id == where:
		return
	where = id
	_lay()


# --- the battle ---

func start() -> void:
	if state != "choose":
		return
	if career < 0 and not Save.arena_open(where):
		if Save.buy_arena(where):
			Sounds.play(self, "success", -4.0)
			hud.show_all(species, Save.kart.car, where, Save.penguins.size() > 1)
			_confetti(actors[0].position + Vector3(0, 1.5, 0))
		else:
			hud.too_poor()
		return
	_banked = false
	for actor in actors:
		actor.show()
	state = "ready"
	_age = 0.0
	hud.start_battle(game)
	Sounds.play(self, "kart_rev", -5.0)
	actors[0].penguin.quack()


func press() -> void:
	if state == "run":
		game.press(me)


func hop() -> void:
	if state == "run":
		game.hop(me)


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_age += delta
	_honk -= delta
	if state == "run":
		_thumbs(delta)
	match state:
		"ready":
			_lamps_go()
		"run":
			game.step(delta)
			if state == "run":
				_run(delta)
	for actor in actors:
		if state != "card":
			actor.pose(delta)
			actor.car.rich = actor.who == me or (actor.who as KartFighter).at.distance_to(me.at) < 34.0
	_show_things()
	_show_shots(delta)
	_camera(delta)
	_noises(delta)


func _thumbs(delta: float) -> void:
	var pad := hud.pad
	var arrows := Input.get_axis("ui_left", "ui_right")
	me.steer = pad.steer if arrows == 0.0 else arrows
	me.gas = pad.gas or Input.is_action_pressed("ui_up")
	me.slip = pad.drift or Input.is_key_pressed(KEY_SHIFT)
	if Input.is_action_just_pressed("ui_accept"):
		press()
	if robot:
		KartHunter.think(game, me, delta)


func _lamps_go() -> void:
	var lit := int((_age - 0.7) / LAMP) + 1 if _age > 0.7 else 0
	if lit == _lit:
		return
	_lit = lit
	hud.lamp(lit)
	if lit < 3:
		Sounds.play(self, "race_beep", -7.0)
		for actor in actors:
			actor.car.bounce(0.6)
	else:
		state = "run"
		_age = 0.0
		game.start()
		Sounds.play(self, "race_go", -4.0)
		hud.shout("RACE_START", Color("#8dff9a"), true)
		get_tree().create_timer(0.9).timeout.connect(hud.lamp.bind(4))


func _run(delta: float) -> void:
	_combo_left -= delta
	if _combo_left <= 0.0:
		_combo = 0
	_pops_left -= delta
	if _pops_left <= 0.0:
		_pops = 0
	hud.show_battle(game)
	hud.wind.fast = clampf((me.speed - KartMelee.TOP * 0.95) / 9.0, 0.0, 1.0)
	_drifted = _drifted or me.drift != 0
	hud.pad.call_drift = false
	hud.pad.call_trick = not _tricked and me.flying and me.trick == 0
	var to := game.target(me) if me.power == "snowball" else null
	var spot := Vector2.INF
	if to:
		var at := Vector3(to.at.x, to.high + 1.0, to.at.y)
		if not camera.is_position_behind(at):
			spot = camera.unproject_position(at)
	hud.aim(spot)
	if game.left <= 10.0 and not _late:
		_late = true
		Game.music.hurry(true)
		hud.shout("KART_TIME", Color("#ff9d5c"))
	if _late and int(game.left) != int(game.left + delta) and game.left > 0.5:
		Sounds.play(self, "race_beep", -13.0, 1.2)
	_noted += delta
	if _noted > NOTE:
		_note()


## Higher than in the race: one has to see who comes from where.
func _camera(delta: float) -> void:
	var at := Vector3(me.at.x, me.high, me.at.y)
	match state:
		"choose":
			var nose := KartArena.way(me.turn)
			var way := Vector3(nose.x, 0, nose.y)
			var side := Vector3(-way.z, 0, way.x)
			camera.position = at + way * 5.4 + side * (2.2 + 0.25 * sin(_age * 0.5)) + Vector3(0, 2.0, 0)
			camera.look_at(at + Vector3(0, 1.45, 0))
			camera.fov = 52.0
			_view = way
			_high = at.y
			return
		"card":
			var foot := _podium_place()
			camera.position = foot * Vector3(0, 2.6, 9.8)
			camera.look_at(foot * Vector3(0, 1.8, 0))
			camera.fov = 48.0
			return
	var turn := me.way + wrapf(me.turn - me.way, -PI, PI) * 0.35
	var nose := KartArena.way(turn)
	_view = _view.lerp(Vector3(nose.x, 0, nose.y), 1.0 - exp(-4.0 * delta))
	if _view.length_squared() < 0.01:
		_view = Vector3(nose.x, 0, nose.y)
	_view = _view.normalized()
	_high = lerpf(_high, at.y, 1.0 - exp(-6.0 * delta))
	at.y = _high
	_shake = maxf(0.0, _shake - delta * 2.2)
	var wobble := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.10
	if state == "finish":
		var t := smoothstep(0.2, 1.8, _age)
		var way := _view.rotated(Vector3.UP, t * 2.7)
		camera.position = _free(at, at - way * lerpf(7.2, 5.4, t) + Vector3(0, lerpf(3.9, 2.4, t), 0))
		camera.look_at(at + Vector3(0, 1.4, 0))
		return
	var rolls := clampf(me.speed / KartMelee.TOP, 0.0, 1.0)
	camera.position = _free(at, at - _view * 7.2 + Vector3(0, 3.9, 0)) + wobble
	camera.look_at(at + _view * 5.0 + Vector3(0, 0.9, 0) + wobble)
	_tilt = lerpf(_tilt, (me.wheel * 0.03 + me.drift * 0.03) * rolls, 1.0 - exp(-5.0 * delta))
	camera.rotate_object_local(Vector3.BACK, -_tilt)
	camera.fov = lerpf(camera.fov, 62.0 + 5.0 * rolls + 12.0 * clampf((me.speed - KartMelee.TOP) / 9.0, 0.0, 1.0), 1.0 - exp(-5.0 * delta))


## Never inside a wall or the big thing in the middle.
func _free(from: Vector3, to: Vector3) -> Vector3:
	var flat := arena.push_out(Vector2(to.x, to.z), 0.7, to.y - 0.6)
	if flat.length() > arena.radius + 6.0:
		flat = flat.normalized() * (arena.radius + 6.0)
	var out := Vector3(flat.x, to.y, flat.y)
	return out if out.distance_to(from) > 2.0 else to


func _noises(delta: float) -> void:
	var on := state in ["ready", "run"]
	var quick := 1.0 - exp(-6.0 * delta)
	_engine.volume_db = lerpf(_engine.volume_db, (-15.0 if me.gas else -20.0) if on else -60.0, quick)
	_engine.pitch_scale = lerpf(_engine.pitch_scale, clampf(0.75 + me.speed / 30.0, 0.7, 1.9), quick)
	_slip.volume_db = lerpf(_slip.volume_db, -10.0 if me.drift != 0 and not me.flying and state == "run" else -60.0, 1.0 - exp(-10.0 * delta))
	_slip.pitch_scale = lerpf(_slip.pitch_scale, 0.95 + 0.2 * me.glow() + 0.1 * minf(me.sparks, 2.5), quick)
	_air.volume_db = lerpf(_air.volume_db, lerpf(-34.0, -14.0, clampf(me.speed / 30.0, 0.0, 1.0)) if state == "run" and me.speed > 8.0 else -60.0, quick)
	_air.pitch_scale = clampf(0.7 + me.speed / 40.0, 0.7, 1.7)
	var nose := KartArena.way(me.turn)
	_marks.go_on(_on(me.at - nose * 0.8, 0.035), Vector3(-nose.y, 0, nose.x) * 0.62, on and me.drift != 0 and me.car != "hover" and not me.flying and absf(arena.slope(me.at, nose)) < 0.08, delta)


# --- what lies around ---

func _show_things() -> void:
	for i in _boxes.size():
		var node := _boxes[i]
		var there := game.there(i) and state != "card"
		if there and not node.visible:
			node.scale = Vector3.ONE * 0.1
			node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		node.visible = there
		node.rotation.y = _age * 1.5 + i
		node.position.y = arena.height(arena.boxes[i]) + 1.1 + 0.12 * sin(_age * 2.6 + i)
	for i in _coins.size():
		_coins[i].visible = game.coin_there(i) and state != "card"
		_coins[i].rotation.y = _age * 3.0 - i * 0.3


func _on_thrown(shot: Dictionary) -> void:
	var node := KartKit.model("snowball" if shot.kind == "snowball" else "puddle")
	_things.add_child(node)
	node.scale = Vector3.ONE * 0.2
	node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_shots.append({"shot": shot, "node": node})
	_show_shots(0.0)


func _show_shots(delta: float) -> void:
	for one in _shots:
		var shot: Dictionary = one.shot
		if not is_instance_valid(one.node):
			continue
		var node: Node3D = one.node
		var rolls: bool = shot.kind == "snowball"
		node.position = Vector3(shot.at.x, float(shot.y) + (0.75 if rolls else 0.05), shot.at.y)
		node.rotation = Vector3(node.rotation.x + delta * 14.0 if rolls else 0.0, float(shot.angle) + (0.0 if rolls else PI), 0)


func _on_gone(shot: Dictionary) -> void:
	for one: Dictionary in _shots.duplicate():
		if is_same(one.shot, shot):
			_shots.erase(one)
			if is_instance_valid(one.node):
				if _near(shot.at):
					Puff.burst(self, (one.node as Node3D).position, 20, 80.0, 4.5, Color("#f4faff") if shot.kind == "snowball" else Color("#8fdcff"), 0.12, 0.8)
				(one.node as Node).queue_free()


func _near(at: Vector2) -> bool:
	return at.distance_to(me.at) < 42.0


# --- what happens ---

func _on_coin(_who: KartFighter, i: int) -> void:
	_combo = _combo + 1 if _combo_left > 0.0 else 0
	_combo_left = 0.7
	Sounds.play(self, "coin", -7.0, 1.0 + 0.06 * mini(_combo, 14))
	hud.set_coins(me.coins)
	Puff.burst(self, _coins[i].position, 7, 80.0, 3.0, Color("#ffd84d"), 0.07, 0.5)


func _on_opened(who: KartFighter, i: int) -> void:
	if _near(arena.boxes[i]):
		Puff.burst(self, _boxes[i].position, 24, 90.0, 5.0, Color("#bdf3ff"), 0.12, 0.7)
	if who == me:
		Sounds.play(self, "gift_break", -5.0)
		if me.rolling > 0.0:
			Sounds.play(self, "gift_roll", -9.0)


func _on_used(who: KartFighter, what: String) -> void:
	if who == me:
		actors[0].penguin.quack()
	elif not _near(who.at):
		return
	var quiet := 0.0 if who == me else -10.0
	Sounds.play(self, {"chili": "hot_hot", "bubble": "bubble_blow", "rainbow": "rainbow_bridge", "giant": "melon_giant", "snowball": "floe_kick", "fish": "fish_school"}.get(what, "power"), -4.0 + quiet)
	if what == "snowball":
		actors[who.index].car.bounce(0.5)
		if who == me:
			Buzz.go(30, 0.5)


func _on_boosted(who: KartFighter, how: String) -> void:
	if who != me:
		return
	Buzz.go(60, 0.7)
	Sounds.play(self, "kart_boost", -6.0, {"gold": 1.15, "pink": 1.3, "trick": 1.2}.get(how, 1.0))
	Puff.burst(self, actors[0].position + Vector3(0, 0.4, 0), 18, 60.0, 4.0, Color("#ff6fd0") if how == "pink" else Color("#ffd23c") if how in ["gold", "trick"] else Color("#6ff5ff"), 0.08)


func _on_landed(who: KartFighter) -> void:
	actors[who.index].car.bounce(1.0)
	if _near(who.at):
		Puff.burst(self, actors[who.index].position, 14, 75.0, 3.6, Color(str(world.data.get("dust", "#f4fbff"))), 0.12)
	if who == me:
		Sounds.play(self, "kart_land", -5.0)
		_shake = maxf(_shake, 0.4)
		Buzz.go(45, 0.6)


func _on_tricked(who: KartFighter) -> void:
	if who != me:
		return
	_tricked = true
	Sounds.play(self, "floe_combo", -6.0, 1.0 + 0.06 * mini(me.tricks, 8))
	actors[0].penguin.quack()
	hud.shout("KART_TRICK", Color("#ffe14d"))


func _on_rubbed(who: KartFighter, hard: float) -> void:
	if who == me:
		Sounds.play(self, "bumper", lerpf(-15.0, -6.0, hard))
		actors[0].car.bounce(0.4 + 0.6 * hard)
		_shake = maxf(_shake, hard * 0.7)
		Buzz.go(30 + int(50 * hard), 0.3 + 0.5 * hard)


## A balloon bursts: loud and colourful, most of all when it was the player who did it.
func _on_popped(who: KartFighter, by: KartFighter, _how: String) -> void:
	var actor := actors[who.index]
	var mine := by == me
	if mine or who == me or _near(who.at):
		Sounds.play(self, "kart_pop", 0.0 if mine or who == me else -12.0, randf_range(0.94, 1.08))
		var at := actor.balloon_at()
		for color: Color in [actor.color, Color("#ffd23c"), Color("#5fd0ff"), Color("#ff8ad8")]:
			Puff.burst(self, at, 12 if mine or who == me else 6, 90.0, 6.0, color, 0.11, 1.0)
		actor.penguin.quack()
		actor.car.bounce(1.0)
	if mine:
		_pops += 1
		_pops_left = 4.0
		Buzz.go(90, 0.9)
		_shake = maxf(_shake, 0.45)
		Sounds.play(self, "floe_ding", -5.0, 1.0 + 0.10 * mini(_pops, 7))
		actors[0].penguin.trick("flap")
		hud.shout(tr("KART_POPS") % _pops if _pops > 1 else "KART_POP", Color("#ffe14d"), _pops > 2)
		hud.place_changed(true)
	elif who == me:
		Buzz.go(110, 0.9)
		_shake = 0.8
		hud.shout("RACE_OPPS", Color("#ff8a5c"))


func _on_refilled(who: KartFighter) -> void:
	if who == me:
		Sounds.play(self, "kart_blow", -3.0)
		hud.shout("KART_FRESH", Color("#8fe8ff"))
	elif _near(who.at):
		Sounds.play(self, "kart_blow", -16.0)


func _on_guarded(who: KartFighter) -> void:
	if _near(who.at):
		Puff.burst(self, actors[who.index].position + Vector3(0, 0.9, 0), 28, 90.0, 5.5, Color("#8fe8ff"), 0.10, 0.6)
		Sounds.play(self, "bubble_pop", -4.0 if who == me else -12.0)


func _horn(car: String, volume: float) -> void:
	Sounds.play(self, Catalog.KART_HORNS.get(car, "kart_horn"), volume)


func _confetti(at: Vector3) -> void:
	for color in CONFETTI:
		Puff.burst(self, at + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3)), 24, 60.0, 9.0, color, 0.12, 1.8)


# --- the end ---

func _on_ended() -> void:
	state = "finish"
	_age = 0.0
	Game.music.hurry(false)
	hud.show_battle(game)
	hud.over()
	Sounds.play(self, "race_finish", -3.0)
	Sounds.play(self, "cheer", -5.0)
	var won := me.place == 1
	if game.teams:
		hud.shout("KART_TEAM_WON" if won else "KART_TEAM_LOST", Color("#ffe14d") if won else Color("#8fe8ff"), won)
	else:
		hud.shout("RACE_WIN" if won else tr("RACE_PLACE") % me.place, Color("#ffe14d") if won else Color("#8fe8ff"), won)
	_confetti(actors[0].position + Vector3(0, 2.0, 0))
	bank()
	get_tree().create_timer(2.8).timeout.connect(_to_podium)


## On the free ground in front of the barrier, with the middle of the arena behind it.
func _podium_place() -> Transform3D:
	var from := arena.starts[0]
	var at := Vector2(from.x, from.y) * 0.86
	return Transform3D(Basis(Vector3.UP, atan2(at.x, at.y)), _on(at))


func _to_podium() -> void:
	if state != "finish":
		return
	state = "card"
	_age = 0.0
	hud.white()
	var foot := _podium_place()
	var podium := KartKit.model("podium")
	_things.add_child(podium)
	podium.transform = foot
	for one in _shots:
		if is_instance_valid(one.node):
			(one.node as Node3D).hide()
	_marks.hide()
	var all := game.fighters.duplicate()
	all.sort_custom(func(a: KartFighter, b: KartFighter) -> bool: return a.place < b.place if a.place != b.place else a.points > b.points if a.points != b.points else a.index < b.index)
	for i in all.size():
		var actor := actors[all[i].index]
		var at: Vector3 = TOPS[i] if i < 3 else Vector3([-3.3, 3.3, -4.5, 4.5, -5.6][i - 3], 0.0, 0.9 + 0.35 * ((i - 3) / 2))
		actor.step_out(podium, foot * Transform3D(Basis(Vector3.UP, 0.0 if i < 3 else -0.4 * signf(at.x)), at))
		actor.penguin.eyes = "happy"
		actor.penguin.wings = 0.0
		actor.penguin.trick(["signature", "dance", "hop", "wave", "flap", "wave", "hop", "flap"][i])
	_confetti(foot * Vector3(0, 3.0, -0.5))
	get_tree().create_timer(0.7).timeout.connect(func() -> void:
		var mine := actors[0].penguin
		if state == "card" and is_instance_valid(mine):
			hud.show_card(me.place, result, camera.unproject_position(mine.global_position)))


# --- the money box ---

func _note() -> void:
	_noted = 0.0
	if state == "run" and me.coins != Save.ride:
		Save.ride = me.coins
		Save.save_game()


func bank() -> void:
	if _banked:
		return
	_banked = true
	hud.hold_bank()
	if game.over and career >= 0:  # every popped balloon is a screw
		result = Save.career_over(career, me.place, [] as Array[int], me.coins, mini(me.points, KartCareer.ON_ROAD), me.points)
	elif game.over:
		result = Save.balloons_over(where, me.place, game.teams, me.points, me.coins)
	else:
		Save.ride = 0
		Save.add_coins(me.coins)
		Save.progress("coins", me.coins)
		Save.save_game()


## The big button on the last card.
func _again() -> void:
	if career >= 0 and result.get("passed", false):
		_to_map()
		return
	stop = career
	Game.go(Game.KART_BALLOONS)


func _to_map() -> void:
	var kart: GDScript = load("res://scripts/world/kart.gd")
	kart.news = result.merged({"stop": career})
	kart.first = "map"
	Game.go(Game.KART)


func go_back() -> void:
	if hud.close_window():
		return
	bank()
	Game.music.hurry(false)
	if career >= 0:
		_to_map()
		return
	Game.go(Game.KART)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_node_ready():
		go_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED and is_node_ready():
		_note()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()
