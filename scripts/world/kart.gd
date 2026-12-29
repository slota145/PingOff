extends Node3D
## Kart racing (docs/references/kart_scene.jpg): the picture, the sounds and the thumbs. The rules are in kart/kart_round.gd.

## Half tones of the bars of the xylophone, do re mi.
const TONES: Array[int] = [0, 2, 4, 7, 9, 12, 14]
const LAMP := 0.85
const NOTE := 3.0
## The podium stands on the road after the start.
const PODIUM := 30.0
const TOPS: Array[Vector3] = [Vector3(0, 1.45, 0), Vector3(-1.75, 1.0, 0), Vector3(1.75, 0.75, 0)]

static var favourite := ""
static var where := "town"
## The career: the stop that is raced (-1 = a free race), what the last race there brought (for the map), what to do first after this scene is loaded.
static var stop := -1
static var news: Dictionary = {}
static var first := ""
## So long the camera looks at a champion before the lamps.
const MEET := 1.8
const MEET_ALL := 1.3

@onready var camera: Camera3D = %Camera
@onready var hud: KartHud = %Hud

## choose, meet (a champion is introduced), ready (lamps), run, finish (rolling out), card (podium)
var state := "choose"
var species := "kaniek"
var track: KartTrack
var world: KartWorld
var race: KartRound
var me: KartRacer
var actors: Array[KartActor] = []
var result: Dictionary = {}
## The computer drives for the player, too (tests and pictures).
var robot := false
var _things: Node3D
var _movers: Array[KartMoverActor] = []
## The strips of the last lap.
var _late: Array[Node3D] = []
var _cubes: Dictionary[int, Node3D] = {}
## The pictures over the places where the road parts: {node, s, yaw, y}.
var _signs: Array[Dictionary] = []
## The bar of the xylophone under the wheels (-1 = none).
var _bar := -1
var _coins: Dictionary[int, MeshInstance3D] = {}
var _screws: Dictionary[int, Node3D] = {}
## The track of the free races, while the career drives somewhere else.
var _free := "town"
var _met := -1
## The track is driven the other way round; "night", "dusk" or "".
var _back := false
var _sky := ""
var _lights: Node3D
var _shots: Array[Dictionary] = []
var _age := 0.0
var _lit := 0
var _view := Vector3(0, 0, 1)
var _high := 0.0
var _shake := 0.0
var _noted := 0.0
var _combo := 0
var _combo_left := 0.0
var _banked := true
var _engine: AudioStreamPlayer
var _slip: AudioStreamPlayer
var _air: AudioStreamPlayer
var _marks: KartMarks
var _tilt := 0.0
## Has the player found the drift button and the trick in this race?
var _drifted := false
var _tricked := false
var _ghost: KartGhost
var _honk := 0.0


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("kart_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.chosen.connect(choose)
	hud.car_chosen.connect(choose_car)
	hud.track_chosen.connect(choose_track)
	hud.go_pressed.connect(start)
	hud.again_pressed.connect(_again)
	hud.stop_chosen.connect(start_stop)
	hud.map_opened.connect(func() -> void: news = {})
	hud.map_closed.connect(_leave_career)
	hud.power_pressed.connect(press)
	hud.pad.drift_pressed.connect(hop)
	hud.looks_pressed.connect(func() -> void:
		where = _free
		Game.go(Game.KART_SHOP))
	hud.ghost_changed.connect(_call_ghost)
	hud.balloons_pressed.connect(func() -> void:
		where = _free
		Game.go(Game.KART_BALLOONS))
	_marks = KartMarks.new()
	add_child(_marks)
	_air = Sounds.loop(self, "glide", -60.0)
	_air.play()
	_engine = Sounds.loop(self, "kart_engine", -60.0)
	_engine.play()
	_slip = Sounds.loop(self, "kart_drift", -60.0)
	_slip.play()
	if not favourite in Save.penguins:
		favourite = Save.penguins[0]
	species = favourite
	if not Save.kart_open(where):
		where = "town"
	_free = where
	var then := first
	first = ""
	if then == "map":
		stop = -1
		_go_to(Save.career_stop())
	elif then != "stop":
		stop = -1
	elif stop >= 0:
		_go_to(stop)
	_lay()
	if then == "map":
		hud.open_map(species, news)
	elif then == "stop":
		start()


func _on_quality_changed() -> void:
	world.shadows = Game.shadows()


# --- choosing ---

func _lay() -> void:
	for old: Node in [world, _things]:
		if old:
			old.queue_free()
	_cubes.clear()
	_coins.clear()
	_screws.clear()
	_shots.clear()
	_late.clear()
	_signs.clear()
	_bar = -1
	_movers.clear()
	for actor in actors:
		actor.queue_free()
	actors.clear()
	track = KartTrack.new(where, _back)
	_things = Node3D.new()
	add_child(_things)
	for strip in track.strips:
		_put(KartKit.light("strip"), strip.s, strip.u, 0.03, strip.cut)
	for strip in track.late:
		var node := KartKit.light("strip")
		_put(node, strip.s, strip.u, 0.03, strip.cut)
		node.hide()
		_late.append(node)
	for cube in track.cubes:
		var node := KartKit.light("cube")
		_put(node, cube.s, cube.u, 1.1, cube.cut)
		_cubes[cube.id] = node
	for one in track.coins:
		var node := MeshInstance3D.new()
		node.mesh = SlideTheme.common()["Coin"]
		node.scale = Vector3.ONE * 1.9
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_put(node, one.s, one.u, track.ramp_at(one.s, one.cut) + 0.75, one.cut)
		_coins[one.id] = node
	_lay_signs()
	_put(KartKit.model("gate"), 0.0, 0.0, 0.0)
	_lights = KartKit.model("lights")
	_put(_lights, 5.0, -track.half_at(5.0) - 1.3, 0.0)
	for s: float in [18.0, track.long - 16.0]:
		for side: float in [-1.0, 1.0]:
			_put(KartKit.model("tires"), s, side * (track.half_at(s) + 1.6), 0.0)
	for s: float in _bends():
		var side := -signf(track.bend_at(s))
		var arrow := KartKit.model("arrow")
		_put(arrow, s, side * (track.half_at(s) + 2.0), 0.0)
		arrow.rotation.y += PI
		arrow.add_to_group("kart_arrows")
		arrow.set_meta("s", s)
		arrow.scale.x = -side  # it points into the bend
	world = KartWorld.new()
	world.shadows = Game.shadows()
	add_child(world)
	world.sky = _sky
	world.build(where)
	if _back:
		for down in track.downs:
			_things.add_child(KartRamp.slope(track, down, 0))
		for i in track.sides.size():
			for down in track.sides[i].downs:
				_things.add_child(KartRamp.slope(track, down, i + 1))
	if _sky != "":
		_things.add_child(KartRamp.lanterns(track))
	_grid()


## Big pictures over the two roads where they part: presents this way, coins that way.
func _lay_signs() -> void:
	for i in range(1, track.sides.size()):
		var road := track.sides[i]
		var own := "cube" if track.cubes.any(func(one: Dictionary) -> bool: return one.cut == i + 1) else "coin"
		_sign(own, road.split + 3.0, 0.0, i + 1)
		var other := "coin" if own == "cube" else "cube"
		var there: Array = track.coins if other == "coin" else track.cubes
		if there.any(func(one: Dictionary) -> bool: return one.cut == 0 and one.s > road.split and one.s < road.join):
			_sign(other, road.split + 3.0, -road.side * 1.5, 0)


func _sign(what: String, s: float, u: float, cut: int) -> void:
	var node: Node3D
	if what == "cube":
		node = KartKit.light("cube")
		node.scale = Vector3.ONE * 1.9
	else:
		var coin := MeshInstance3D.new()
		coin.mesh = SlideTheme.common()["Coin"]
		coin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		coin.scale = Vector3.ONE * 5.0
		node = coin
	_put(node, s, u, 5.4, cut)
	_signs.append({"node": node, "s": s, "yaw": node.rotation.y, "y": node.position.y})


## Where a sign before a bend helps: the sharpest place of every long bend.
func _bends() -> Array[float]:
	var out: Array[float] = []
	var s := 30.0
	while s < track.long - 20.0:
		var bend := absf(track.bend_at(s))
		if bend > 0.019 and bend >= absf(track.bend_at(s - 6.0)) and bend >= absf(track.bend_at(s + 6.0)) and (out.is_empty() or s - out.back() > 55.0) and not _forked(s, -signf(track.bend_at(s))) and not track.no_road(s):
			out.append(s)
		s += 3.0
	return out


## Is the road open to this side, because a side road begins or ends here?
func _forked(s: float, to: float) -> bool:
	return track.sides.any(func(road: KartTrack.Road) -> bool:
		return to * road.side > 0.0 and ((s > road.from - 4.0 and s < road.split + 22.0) or (s > road.join - 22.0 and s < road.to + 4.0)))


func _put(node: Node3D, s: float, u: float, up: float, cut := 0) -> void:
	var way := KartActor.direction(track, s, 0.0, cut)
	node.position = track.at(s, u, cut) + Vector3.UP * up
	node.rotation = Vector3(-atan(track.slope_at(s, cut)) if up < 0.1 and absf(u) < 6.0 else 0.0, atan2(way.x, way.z), 0)
	_things.add_child(node)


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
	var who := ([species] as Array[String]) + others.slice(0, KartRound.COUNT - 1)
	var with := ([Save.kart.car] as Array[String]) + cars.slice(0, KartRound.COUNT - 1)
	var career: Dictionary = Save.kart.career
	var champions := KartCareer.rivals(stop) if stop >= 0 else ([] as Array[String])
	if stop >= 0 and KartCareer.at(stop, career.season).duel:
		who.resize(2)
		with.resize(2)
	for i in champions.size():
		var spot := KartRound.CHAMPIONS[i] if who.size() > 2 else KartRound.DUEL
		who[spot] = "champ_" + champions[i]
		with[spot] = KartCareer.CARS[champions[i]]
	race = KartRound.new(track, who, with, Save.kart.level if stop < 0 else KartCareer.level(stop, career.fails, career.season), randi())
	me = race.me
	var better := 0
	for part in KartCareer.PARTS:
		me.set(part, int(career.parts[part]))
		better += int(career.parts[part])
	if stop >= 0:
		race.make_career(stop, career.fails, career.season)
	else:
		race.keep_up(better)
	for node in _screws.values():
		node.queue_free()
	_screws.clear()
	for one in race.screws:
		var node := KartKit.light("screw")
		_put(node, one.s, one.u, track.ramp_at(one.s, one.cut) + 0.95, one.cut)
		_screws[one.id] = node
	me.look = Save.kart_look(me.car)
	var luck := RandomNumberGenerator.new()
	luck.randomize()
	for i: int in [2, 5]:  # two of the others show what there is in the workshop
		if i < race.racers.size() and race.racers[i].champion == "":
			race.racers[i].look = KartLook.surprise(luck)
	for racer in race.racers:
		var actor := KartActor.new()
		add_child(actor)
		actor.set_up(racer, track, Color(Color(world.data.get("dust", "#f4fbff")), 0.6))
		if _sky == "night":
			actor.add_child(KartRamp.beam())
		actors.append(actor)
		actor.visible = racer == me  # the others come with the lamps
		actor.pose(0.0)
	for old in _movers:
		old.queue_free()
	_movers.clear()
	for mover in race.movers:
		var actor := KartMoverActor.new()
		_things.add_child(actor)
		actor.set_up(mover, track)
		_movers.append(actor)
	race.coin.connect(_on_coin)
	race.screwed.connect(_on_screwed)
	race.bumped.connect(_on_bumped)
	race.lifted.connect(_on_lifted)
	race.finale.connect(_on_finale)
	race.turned_off.connect(_on_turned_off)
	race.opened.connect(_on_opened)
	race.got.connect(_on_got)
	race.used.connect(_on_used)
	race.boosted.connect(_on_boosted)
	race.jumped.connect(_on_jumped)
	race.landed.connect(_on_landed)
	race.tricked.connect(_on_tricked)
	race.glowed.connect(_on_glowed)
	race.help = KartRound.HELP if Game.kart_help() else 0.0
	race.hit.connect(_on_hit)
	race.guarded.connect(_on_guarded)
	race.rubbed.connect(_on_rubbed)
	race.honked.connect(_on_honked)
	race.squashed.connect(_on_squashed)
	race.overtook.connect(_on_overtook)
	race.lapped.connect(_on_lapped)
	race.thrown.connect(_on_thrown)
	race.gone.connect(_on_gone)
	race.finished.connect(_on_finished)
	_call_ghost()
	hud.show_all(species, Save.kart.car, where, Save.penguins.size() > 1)
	_camera(0.0)


## The best drive on this track, if there is one and the player wants it.
func _call_ghost() -> void:
	if _ghost:
		_ghost.queue_free()
	_ghost = KartGhost.new()
	add_child(_ghost)
	_ghost.set_up(where + ("_back" if _back else ""))


func choose(one: String) -> void:
	if state != "choose" or not one in Save.penguins:
		return
	species = one
	favourite = one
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


func choose_track(id: String) -> void:
	if state != "choose" or id == where:
		return
	where = id
	_free = id
	_lay()


# --- the career ---

## A stop on the map was chosen: its track, its champions, and off it goes.
func start_stop(which: int) -> void:
	if state != "choose":
		return
	stop = which
	var at := KartCareer.at(stop, Save.kart.career.season)
	if at.balloons:
		load("res://scripts/world/kart_balloons.gd").stop = stop
		where = _free
		Game.go(Game.KART_BALLOONS)
		return
	if where != at.track or _back != at.back or _sky != at.sky:
		_go_to(stop)
		_lay()
	else:
		_grid()
	start()


## The track of a stop (a balloon battle has its own scene: then the map lies over the free track).
func _go_to(which: int) -> void:
	var at := KartCareer.at(which, Save.kart.career.season)
	where = _free if at.balloons else str(at.track)
	_back = at.back
	_sky = at.sky


func _leave_career() -> void:
	if state == "choose" and (where != _free or _back or _sky != ""):
		where = _free
		_back = false
		_sky = ""
		_lay()


## The big button on the last card.
func _again() -> void:
	if stop >= 0:
		news = result.merged({"stop": stop})
		first = "map" if result.get("passed", false) else "stop"
		where = _free
	Game.go(Game.KART)


func _meet(delta_age: float) -> void:
	var champions := race.racers.filter(func(one: KartRacer) -> bool: return one.champion != "")
	var each := MEET if champions.size() == 1 else MEET_ALL
	var now := int(delta_age / each)
	if now >= champions.size():
		_ready_go()
		return
	if now != _met:
		_met = now
		var who: KartRacer = champions[now]
		for actor in actors:  # nobody stands in front of him
			actor.visible = actor.who == who
		hud.meet("NAME_CHAMP_" + who.champion.to_upper())
		if now == 0:
			Sounds.play(self, "kart_champion", -3.0)
		_horn(who.car, -9.0)
		actors[who.index].car.bounce(1.0)
		actors[who.index].penguin.trick("wave")


func _on_screwed(_who: KartRacer, one: Dictionary) -> void:
	var node := _screws[int(one.id)]
	_screws.erase(int(one.id))
	Puff.burst(self, node.global_position, 16, 90.0, 4.0, Color("#ffd23c"), 0.10, 0.7)
	node.queue_free()
	Sounds.play(self, "kart_screw", -3.0)
	Buzz.go(30, 0.5)
	hud.set_screws(me.screws)


# --- the race ---

func start() -> void:
	if state != "choose":
		return
	if stop < 0 and not Save.kart_open(where):
		if Save.buy_kart_track(where):
			Sounds.play(self, "success", -4.0)
			hud.show_all(species, Save.kart.car, where, Save.penguins.size() > 1)
			_confetti(3.0)
		else:
			hud.too_poor()
		return
	_banked = false
	for actor in actors:
		actor.show()
	if stop >= 0 and not KartCareer.rivals(stop).is_empty():
		state = "meet"
		_age = 0.0
		_met = -1
		return
	_ready_go()


func _ready_go() -> void:
	for actor in actors:
		actor.show()
	state = "ready"
	_age = 0.0
	hud.run_with(race, stop >= 0)
	Sounds.play(self, "kart_rev", -5.0)
	actors[0].penguin.quack()


func press() -> void:
	if state == "run" or state == "ready":
		race.press(me)


## The drift button goes down.
func hop() -> void:
	if state == "run":
		race.hop(me)


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_age += delta
	_honk -= delta
	if state == "ready" or state == "run":
		_thumbs(delta)
	match state:
		"meet":
			_meet(_age)
		"ready":
			race.step(delta)
			_lamps_go()
		"run", "finish":
			race.step(delta)
			_run(delta)
	for actor in actors:
		if state != "card":
			actor.pose(delta)
			actor.car.rich = actor.who == me or absf(actor.who.s - me.s) < 45.0
	if state == "run":
		_ghost.go(race.time, actors[0], camera.position)
		hud.show_ghost(_ghost.where())
	for actor in _movers:
		actor.pose(delta)
		if actor.mover.warns() and not actor.rang and _near(actor.mover.s) and state == "run":
			Sounds.play(self, "kart_train", -9.0)
		actor.rang = actor.mover.warns()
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
	if robot and state == "run":
		KartBrain.think(race, me, delta)


func _lamps_go() -> void:
	var lit := int((_age - 0.7) / LAMP) + 1 if _age > 0.7 else 0
	if lit == _lit:
		return
	_lit = lit
	hud.lamp(lit)
	for i in 3:
		var lamp := _lights.find_child(["Red", "Yellow", "Green"][i], true, false) as Node3D
		if lamp:
			lamp.visible = i == lit - 1
	if lit < 3:
		Sounds.play(self, "race_beep", -7.0)
		for actor in actors:
			actor.car.bounce(0.6)
	else:
		state = "run"
		_age = 0.0
		race.start()
		Sounds.play(self, "race_go", -4.0)
		hud.shout("RACE_START", Color("#8dff9a"), true)
		get_tree().create_timer(0.9).timeout.connect(hud.lamp.bind(4))


func _run(delta: float) -> void:
	_combo_left -= delta
	if _combo_left <= 0.0:
		_combo = 0
	hud.show_drive(race)
	if state != "run":
		return
	_bars()
	hud.wind.fast = clampf((me.speed - KartRound.TOP * 0.86) / 9.0, 0.0, 1.0)
	hud.wind.draft = clampf(me.draft * 1.4, 0.0, 1.0)
	_drifted = _drifted or me.drift != 0
	hud.pad.call_drift = not _drifted and not me.flying and absf(track.bend_at(me.s + 6.0, me.cut)) * me.speed > 0.85
	hud.pad.call_trick = not _tricked and me.flying and me.trick == 0
	_noted += delta
	if _noted > NOTE:
		_note()


## The camera hangs behind the kart; it looks a little further into the bend than the kart.
func _camera(delta: float) -> void:
	match state:
		"choose":
			var at := track.at(me.s, me.u)
			var way := KartActor.direction(track, me.s, 0.0)
			var side := Vector3(-way.z, 0, way.x)
			camera.position = at + way * 4.6 + side * (2.0 + 0.25 * sin(_age * 0.5)) + Vector3(0, 1.75, 0)
			camera.look_at(at + Vector3(0, 0.95, 0))
			camera.fov = 50.0
			_view = way
			_high = at.y
			return
		"meet":
			var who: KartRacer = race.racers.filter(func(one: KartRacer) -> bool: return one.champion != "")[maxi(_met, 0)]
			var at := track.at(who.s, who.u)
			var way := KartActor.direction(track, who.s, 0.0)
			var side := Vector3(-way.z, 0, way.x) * (1.0 if who.u < 0.0 else -1.0)
			camera.position = at + way * (4.4 - 0.25 * fmod(_age, MEET)) + side * 1.5 + Vector3(0, 1.35, 0)
			camera.look_at(at + Vector3(0, 0.85, 0))
			camera.fov = 46.0
			_view = KartActor.direction(track, me.s, 0.0)
			_high = track.at(me.s, me.u).y
			return
		"card":
			var foot := _podium_place()
			camera.position = foot * Vector3(0, 2.3, 9.4)
			camera.look_at(foot * Vector3(0, 1.75, 0))
			camera.fov = 48.0
			return
	var quick := 1.0 - exp(-4.5 * delta)
	# it looks where the kart goes, not where the road goes: one feels the turn
	var to := KartActor.direction(track, me.s + 1.5, lerpf(me.way, me.turn, 0.35) * 0.9, me.cut)
	_view = _view.lerp(to, quick).normalized()
	var at := track.at(me.s, me.u, me.cut)
	_high = lerpf(_high, at.y + me.high * 0.75, 1.0 - exp(-7.0 * delta))
	at.y = _high
	_shake = maxf(0.0, _shake - delta * 2.2)
	var wobble := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.10
	if state == "finish":  # round to the front: look how happy they are
		var t := smoothstep(0.2, 1.8, _age)
		var way := _view.rotated(Vector3.UP, t * 2.7)
		camera.position = at - way * lerpf(6.4, 5.0, t) + Vector3(0, lerpf(3.1, 2.0, t), 0)
		camera.look_at(at + Vector3(0, 1.0, 0))
		return
	var fast := clampf((me.speed - KartRound.TOP) / 9.0, 0.0, 1.0)
	var rolls := clampf(me.speed / KartRound.TOP, 0.0, 1.0)
	wobble += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.018 * fast
	camera.position = at - _view * 6.2 + Vector3(0, 2.75, 0) + wobble
	camera.look_at(at + _view * 6.0 + Vector3(0, 0.85, 0) + wobble)
	_tilt = lerpf(_tilt, (me.wheel * 0.035 + me.drift * 0.03) * rolls, 1.0 - exp(-5.0 * delta))
	camera.rotate_object_local(Vector3.BACK, -_tilt)
	camera.fov = lerpf(camera.fov, 60.0 + 7.0 * rolls + 14.0 * fast, 1.0 - exp(-5.0 * delta))


func _noises(delta: float) -> void:
	var on := state in ["ready", "run", "finish"]
	var quick := 1.0 - exp(-6.0 * delta)
	_engine.volume_db = lerpf(_engine.volume_db, (-15.0 if me.gas else -20.0) if on else -60.0, quick)
	_engine.pitch_scale = lerpf(_engine.pitch_scale, clampf(0.75 + me.speed / 33.0 + (0.12 if state == "ready" and me.gas else 0.0), 0.7, 1.9), quick)
	_slip.volume_db = lerpf(_slip.volume_db, -10.0 if me.drift != 0 and not me.flying and state == "run" else -60.0, 1.0 - exp(-10.0 * delta))
	_slip.pitch_scale = lerpf(_slip.pitch_scale, 0.95 + 0.2 * me.glow() + 0.1 * minf(me.sparks, 2.5), quick)
	_air.volume_db = lerpf(_air.volume_db, lerpf(-34.0, -13.0, clampf(me.speed / 34.0, 0.0, 1.0)) if state == "run" and me.speed > 8.0 else -60.0, quick)
	_air.pitch_scale = clampf(0.7 + me.speed / 40.0, 0.7, 1.7)
	var back := KartActor.direction(track, me.s, me.turn, me.cut)
	var side := Vector3(-back.z, 0, back.x)
	_marks.go_on(track.at(me.s, me.u, me.cut) - back * 0.8 + Vector3.UP * 0.035, side * 0.62, on and me.drift != 0 and me.car != "hover" and not me.flying and track.ramp_at(me.s, me.cut) == 0.0, delta)


## The xylophone plays under the wheels: every bar has its own note, the same colour always the same one.
func _bars() -> void:
	var now := -1
	if me.cut > 0 and not me.flying and me.speed > 3.0:
		for one: Array in world.data.get("bars", []):
			if int(one[0]) != me.cut:
				continue
			var m := track.metre_on(me.s, me.cut)
			if m > float(one[1]) and m < float(one[2]):
				now = int((m - float(one[1])) / (float(one[2]) - float(one[1])) * int(one[3]))
	if now >= 0 and now != _bar:
		Sounds.play(self, "kart_bar", -5.0, pow(2.0, TONES[now % 7] / 12.0))
	_bar = now


# --- what lies on the road ---

func _seen(s: float) -> bool:
	var far := track.ahead(me.s, s)
	return far > -12.0 and far < 110.0


func _show_things() -> void:
	for one in _signs:
		var node: Node3D = one.node
		node.visible = _seen(one.s) and state != "card"
		if node.visible:
			node.rotation.y = float(one.yaw) + 0.5 * sin(_age * 2.0)
			node.position.y = float(one.y) + 0.25 * sin(_age * 3.0)
	for one in race.screws:
		var node := _screws[int(one.id)]
		var far := float(one.s) - me.s
		node.visible = far > -12.0 and far < 130.0 and state != "card"
		if node.visible:
			node.rotation.y = _age * 2.6
			node.position.y = track.at(one.s, one.u, one.cut).y + 1.0 + 0.12 * sin(_age * 4.0)
	for cube in track.cubes:
		var node := _cubes[cube.id]
		var there := race.there(cube)
		if there and not node.visible and _seen(cube.s):
			node.scale = Vector3.ONE * 0.1
			node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		node.visible = there and _seen(cube.s)
		if node.visible:
			node.rotation.y = _age * 1.5 + int(cube.id)
			node.position.y = track.at(cube.s, cube.u, cube.cut).y + 1.1 + 0.12 * sin(_age * 2.6 + int(cube.id))
	for one in track.coins:
		var node := _coins[one.id]
		node.visible = _seen(one.s) and race.coin_there(one)
		if node.visible:
			node.rotation.y = _age * 3.0 - float(one.s) * 0.3


func _on_thrown(shot: Dictionary) -> void:
	var node := KartKit.model("snowball" if shot.kind == "snowball" else "puddle")
	_things.add_child(node)
	node.scale = Vector3.ONE * 0.2
	node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_shots.append({"shot": shot, "node": node})


func _show_shots(delta: float) -> void:
	for one in _shots:
		var shot: Dictionary = one.shot
		var node: Node3D = one.node
		if not is_instance_valid(node):
			continue
		var rolls: bool = shot.kind == "snowball"
		var way := KartActor.direction(track, shot.s, 0.0, shot.cut)
		node.position = track.at(shot.s, shot.u, shot.cut) + Vector3.UP * (track.ramp_at(shot.s, shot.cut) + (0.7 if rolls else 0.04))
		if rolls:
			node.rotation = Vector3(node.rotation.x + delta * 13.0, atan2(way.x, way.z), 0)
		else:
			node.rotation.y = atan2(way.x, way.z) + PI  # the fish looks at who comes


func _on_gone(shot: Dictionary) -> void:
	for one: Dictionary in _shots.duplicate():
		if is_same(one.shot, shot):
			_shots.erase(one)
			if is_instance_valid(one.node):
				if _near(shot.s):
					Puff.burst(self, (one.node as Node3D).position, 26, 80.0, 4.5, Color("#f4faff") if shot.kind == "snowball" else Color("#8fdcff"), 0.12, 0.8)
				(one.node as Node).queue_free()


func _near(s: float) -> bool:
	var far := track.ahead(me.s, s)
	return far > -10.0 and far < 50.0


# --- what happens ---

func _on_coin(who: KartRacer, thing: Dictionary) -> void:
	if who != me:
		return
	_combo = _combo + 1 if _combo_left > 0.0 else 0
	_combo_left = 0.7
	Sounds.play(self, "coin", -7.0, 1.0 + 0.06 * mini(_combo, 14))
	hud.set_coins(me.coins)
	Puff.burst(self, _coins[thing.id].position, 7, 80.0, 3.0, Color("#ffd84d"), 0.07, 0.5)


func _on_opened(who: KartRacer, thing: Dictionary) -> void:
	if _near(thing.s):
		Puff.burst(self, _cubes[thing.id].position, 24, 90.0, 5.0, Color("#bdf3ff"), 0.12, 0.7)
	if who == me:
		Sounds.play(self, "gift_break", -5.0)
		if me.rolling > 0.0:
			Sounds.play(self, "gift_roll", -9.0)


func _on_got(who: KartRacer, _what: String) -> void:
	if who == me:
		Sounds.play(self, "race_pass", -12.0, 1.3)


func _on_used(who: KartRacer, what: String) -> void:
	if who == me:
		actors[0].penguin.quack()
	elif not _near(who.s):
		return
	var quiet := 0.0 if who == me else -8.0
	match what:
		"chili":
			Sounds.play(self, "hot_hot", -4.0 + quiet)
			Sounds.play(self, "kart_boost", -5.0 + quiet)
		"bubble":
			Sounds.play(self, "bubble_blow", -4.0 + quiet)
		"magnet":
			Sounds.play(self, "power", -4.0 + quiet, 1.2)
		"rainbow":
			Sounds.play(self, "rainbow_bridge", -4.0 + quiet)
		"giant":
			Sounds.play(self, "melon_giant", -4.0 + quiet)
		"snowball":
			Sounds.play(self, "snow_roll", -4.0 + quiet)
		"fish":
			Sounds.play(self, "fish_school", -5.0 + quiet)
		"cloud":
			Sounds.play(self, "storm_blow", -5.0 + quiet)


func _on_boosted(who: KartRacer, how: String) -> void:
	if who != me:
		return
	if how == "landing":
		return
	Buzz.go(70 if how in ["pink", "gold", "trick"] else 40, 0.7)
	if how == "pink":
		_shake = 0.5
	Sounds.play(self, "kart_boost", -8.0 if how == "blue" else -5.0, {"gold": 1.15, "start": 1.1, "pink": 1.3, "draft": 1.2, "trick": 1.2}.get(how, 1.0))
	Puff.burst(self, actors[0].position + Vector3(0, 0.4, 0), 18, 60.0, 4.0, Color("#ff6fd0") if how == "pink" else Color("#ffd23c") if how in ["gold", "start", "trick"] else Color("#6ff5ff"), 0.08)


func _on_jumped(who: KartRacer) -> void:
	if who == me:
		Sounds.play(self, "jump", -7.0, randf_range(0.95, 1.1))
		actors[0].penguin.quack()


func _on_tricked(who: KartRacer) -> void:
	if not _near(who.s):
		return
	Sounds.play(self, "jump", -6.0 if who == me else -14.0, 1.35)
	if who == me:
		_tricked = true
		Buzz.go(30, 0.5)
		Sounds.play(self, "floe_combo", -6.0, 1.0 + 0.06 * mini(me.tricks, 8))
		actors[0].penguin.quack()
		hud.shout("KART_TRICK", Color("#ffe14d"))
		for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff")]:
			Puff.burst(self, actors[0].position + Vector3(0, 0.8, 0), 9, 90.0, 5.0, color, 0.09, 0.8)


## Every new colour of the sparks sounds a bit higher.
func _on_glowed(who: KartRacer, glow: int) -> void:
	if who == me:
		Sounds.play(self, "power", -11.0, 1.0 + 0.22 * glow)
		Buzz.go(25, 0.25 + 0.2 * glow)


func _on_landed(who: KartRacer) -> void:
	actors[who.index].car.bounce(1.0)
	if _near(who.s):
		Puff.burst(self, actors[who.index].position, 18, 75.0, 3.6, Color(world.data.get("dust", "#f4fbff")), 0.12)
	if who == me:
		Sounds.play(self, "kart_land", -5.0)
		_shake = maxf(_shake, 0.4)
		Buzz.go(45, 0.6)


func _on_rubbed(who: KartRacer, hard: float) -> void:
	if who == me:
		Sounds.play(self, "bumper", lerpf(-15.0, -5.0, hard))
		actors[0].car.bounce(0.4 + 0.6 * hard)
		_shake = maxf(_shake, hard)
		Buzz.go(30 + int(60 * hard), 0.3 + 0.6 * hard)


func _on_hit(who: KartRacer, by: String) -> void:
	if not _near(who.s):
		return
	Puff.burst(self, actors[who.index].position + Vector3(0, 0.8, 0), 24, 80.0, 4.5, Color("#8fdcff") if by == "fish" else Color("#f4faff"), 0.13, 0.8)
	Sounds.play(self, {"fish": "slime_slip", "cloud": "storm_blow"}.get(by, "snow_hit"), -5.0 if who == me else -11.0)
	actors[who.index].penguin.quack()
	if who == me:
		_shake = 0.8
		Buzz.go(110, 0.9)
		hud.shout("RACE_OPPS", Color("#ff8a5c"))
		if by == "cloud":
			hud.storm()


func _on_guarded(who: KartRacer, _by: String) -> void:
	if _near(who.s):
		Puff.burst(self, actors[who.index].position + Vector3(0, 0.9, 0), 28, 90.0, 5.5, Color("#8fe8ff"), 0.10, 0.6)
		Sounds.play(self, "bubble_pop", -4.0 if who == me else -10.0)


func _on_squashed(who: KartRacer, by: KartRacer) -> void:
	if _near(who.s):
		Sounds.play(self, "pillow_puff" if by == me else "bumper", -5.0)
		Puff.burst(self, actors[who.index].position + Vector3(0, 0.6, 0), 20, 90.0, 4.5, Color("#f4fbff"), 0.12)
		if by == me:
			hud.shout("SLIDE_BOOM", Color("#ff8a5c"))


## Something big was in the way.
func _on_bumped(who: KartRacer, mover: KartMover, strong: bool) -> void:
	if mover.index < _movers.size():
		_movers[mover.index].hit(strong)
	if not _near(who.s):
		return
	var kind := mover.kind
	var quiet := 0.0 if who == me else -9.0
	Puff.burst(self, _movers[mover.index].position + Vector3(0, 1.0, 0), 26, 90.0, 5.0, {"egg": Color("#fff0cc"), "tricera": Color("#a9de62"), "asteroid": Color("#cfc6ee"), "robot": Color("#ffd35c"), "train": Color("#ffd35c"), "donut": Color("#ff9fcc"), "ginger": Color("#d99a55"), "jelly": Color("#ff5a6c"), "crab": Color("#ff8a4a"), "puffer": Color("#9fe4f0"), "octo": Color("#b98af0"), "spook": Color("#e8f6ff"), "jack": Color("#ff9a3a"), "knight": Color("#ffe08a")}.get(kind, Color("#f4faff")), 0.14, 0.8)
	Sounds.play(self, {"snowball": "snow_hit", "plow": "horn", "train": "kart_train", "robot": "kart_robot", "tricera": "kart_roar", "egg": "boing", "asteroid": "bumper", "donut": "boing", "ginger": "kart_crunch", "jelly": "kart_jelly", "crab": "kart_crab", "puffer": "kart_puffer", "octo": "kart_octo", "spook": "kart_spook", "jack": "kart_jack", "knight": "kart_knight"}.get(kind, "bumper"), -5.0 + quiet)
	if strong:
		Sounds.play(self, "pillow_puff", -3.0 + quiet)
	actors[who.index].car.bounce(1.0)
	if who == me:
		Buzz.go(90, 0.8)
		_shake = 0.8
		hud.shout("SLIDE_BOOM" if strong else "RACE_OPPS", Color("#ff8a5c"))


## The light of the saucer.
func _on_lifted(who: KartRacer, _mover: KartMover) -> void:
	if not _near(who.s):
		return
	Puff.burst(self, actors[who.index].position + Vector3(0, 0.6, 0), 30, 90.0, 6.0, Color("#d8ff9a"), 0.10, 0.9)
	Sounds.play(self, "kart_saucer", -4.0 if who == me else -13.0)
	if who == me:
		Buzz.go(70, 0.7)
		actors[0].penguin.quack()
		hud.shout("KART_WOW", Color("#c9ff7a"))


func _on_turned_off(who: KartRacer) -> void:
	if who == me:
		Sounds.play(self, "floe_combo", -8.0)
		if track.sides[who.cut - 1].kind == "":  # a second road takes as long as the main one
			hud.shout("KART_CUT", Color("#ffe14d"))


## The last lap: golden strips, the world celebrates, the music is quicker.
func _on_finale() -> void:
	for i in _late.size():
		var node := _late[i]
		node.scale = Vector3.ONE * 0.1
		node.show()
		node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(0.05 * i)
	world.finale()
	Game.music.hurry(true)
	Sounds.play(self, "confetti", -8.0)


func _on_honked(who: KartRacer) -> void:
	if who == me and _honk <= 0.0:
		_honk = 0.35
		_horn(me.car, -5.0)
		actors[0].car.bounce(0.4)


func _horn(car: String, volume: float) -> void:
	Sounds.play(self, Catalog.KART_HORNS.get(car, "kart_horn"), volume)


func _on_overtook(who: KartRacer, two: KartRacer) -> void:
	if state != "run" or _age < 2.0:
		return
	if who == me:
		Sounds.play(self, "race_pass", -13.0, 1.15)
		hud.place_changed(true)
	elif two == me:
		hud.place_changed(false)


func _on_lapped(who: KartRacer, lap: int) -> void:
	if who == me and lap == KartRound.LAPS:
		hud.shout("KART_LAST", Color("#ffe14d"))
		Sounds.play(self, "success", -7.0)


func _on_finished(who: KartRacer) -> void:
	if who != me:
		return
	state = "finish"
	_age = 0.0
	_ghost.away()
	if _ghost.done(me.time, me.species, me.car):
		get_tree().create_timer(1.5).timeout.connect(func() -> void:
			if state == "finish":
				hud.shout("KART_GHOST_BEATEN", Color("#bfeeff")))
	Game.music.hurry(false)
	hud.over()
	Sounds.play(self, "race_finish", -3.0)
	Sounds.play(self, "cheer", -5.0)
	world.wave()
	hud.shout(tr("RACE_PLACE") % me.place if me.place > 1 else "RACE_WIN", Color("#ffe14d") if me.place == 1 else Color("#8fe8ff"), me.place == 1)
	_confetti(me.s + 6.0)
	bank()
	get_tree().create_timer(3.0).timeout.connect(_to_podium)


func _confetti(s: float) -> void:
	for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b")]:
		Puff.burst(self, track.at(s, randf_range(-4.0, 4.0)) + Vector3(0, 1.6, 0), 24, 60.0, 9.0, color, 0.12, 1.8)


# --- the podium ---

func _podium_place() -> Transform3D:
	var way := KartActor.direction(track, PODIUM, 0.0)
	return Transform3D(Basis(Vector3.UP, atan2(-way.x, -way.z)), track.at(PODIUM, 0.0))


func _to_podium() -> void:
	if state != "finish":
		return
	race.hurry()
	state = "card"
	_age = 0.0
	hud.white()
	var foot := _podium_place()
	var podium := KartKit.model("podium")
	_things.add_child(podium)
	podium.transform = foot
	for node: Node3D in _cubes.values() + _coins.values():
		node.hide()
	for one in _shots:
		if is_instance_valid(one.node):
			(one.node as Node3D).hide()
	for actor in _movers:
		actor.hide()
	var all := race.racers.duplicate()
	all.sort_custom(func(a: KartRacer, b: KartRacer) -> bool: return a.place < b.place)
	for i in all.size():
		var actor := actors[all[i].index]
		var at: Vector3 = TOPS[i] if i < 3 else Vector3([-3.6, 3.6, -4.9, 4.9, -6.2][i - 3], 0.0, 0.9 + 0.35 * ((i - 3) / 2))
		actor.step_out(podium, foot * Transform3D(Basis(Vector3.UP, 0.0 if i < 3 else -0.4 * signf(at.x)), at))
		actor.penguin.eyes = "happy"
		actor.penguin.wings = 0.0
		actor.penguin.trick(["signature", "dance", "hop", "wave", "flap", "wave", "hop", "flap"][i])
	if me.place == 1:
		var cup := KartKit.model("cup" if str(result.get("cup", "")) == "" else "cup_" + str(result.cup))
		podium.add_child(cup)
		cup.position = Vector3(1.0, 1.45, 0.55)
		cup.scale = Vector3.ONE * 0.1
		cup.create_tween().tween_property(cup, "scale", Vector3.ONE * 0.9, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(0.5)
	_confetti(PODIUM - 1.0)
	Sounds.play(self, "confetti", -5.0)
	Sounds.play(self, "cheer", -4.0)
	var mine := actors[0].penguin
	get_tree().create_timer(1.4).timeout.connect(func() -> void:
		if state == "card" and is_instance_valid(mine):
			hud.show_card(me.place, result, camera.unproject_position(mine.global_position))
			if str(result.get("cup", "")) != "" or str(result.get("car", "")) != "":
				Sounds.play(self, "floe_trumpet", -6.0))


# --- the money box ---

## Whatever happens to the phone, the coins from the road are the player's.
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
	if me.done():
		result = Save.kart_over(where, me.place, me.coins) if stop < 0 else Save.career_over(stop, me.place, race.champion_places(), me.coins, me.screws)
	else:  # gone in the middle: only what was found
		Save.ride = 0
		Save.add_coins(me.coins)
		Save.progress("coins", me.coins)
		Save.kart.career.screws += me.screws
		Save.save_game()


func go_back() -> void:
	if hud.close_window():
		return
	bank()
	if stop >= 0 and state != "choose":  # back to the map
		news = result.merged({"stop": stop})
		first = "map"
		where = _free
		Game.go(Game.KART)
		return
	where = _free
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED and is_node_ready():
		_note()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()
