class_name Race
extends Node3D
## The belly race (docs/references/race_scene.jpg): six penguins, three lamps, presents with powers and a podium. This scene shows what the rules
## (race/race_round.gd) decide. A dragged finger steers, the big button uses what was in the present.

## Metres to the side for a finger dragged across the whole screen.
const DRAG := 21.0
const NOTE := 3.0
## Seconds of each lamp.
const LAMP := 0.85
const PODIUM := 64.0
const TOPS: Array[Vector3] = [Vector3(0, 1.0, 0), Vector3(-1.5, 0.7, 0), Vector3(1.5, 0.45, 0)]

## Who raced last time, and where: come first again.
static var favourite := ""
static var where := "mountain"

@onready var camera: Camera3D = %Camera
@onready var _sun: DirectionalLight3D = %Sun
@onready var _world: Environment = ($Env as WorldEnvironment).environment
@onready var _sea: MeshInstance3D = %Sea
@onready var hud: RaceHud = %Hud

## choose, ready (lamps), run, finish (rolling out), card (podium).
var state := "choose"
var track: RaceTrack
var climate: SlideClimate
var race: RaceRound
var actors: Array[RaceActor] = []
var me: Racer
var species := "kaniek"
var result: Dictionary = {}
var _age := 0.0
var _lamps: Array[MeshInstance3D] = []
var _lit := 0
## The nodes of what lies on the way, by number of the thing.
var _nodes: Dictionary[int, MeshInstance3D] = {}
var _shots: Array[Dictionary] = []
var _next := 0
var _look := Vector3.ZERO
var _shake := 0.0
var _noted := 0.0
var _combo := 0
var _combo_left := 0.0
var _banked := true
var _wind: AudioStreamPlayer


func _ready() -> void:
	Game.quality_changed.connect(_on_quality_changed)
	_on_quality_changed()
	Game.music.play("race_song" if Music.SONGS.has("race_song") else "slide_song")
	_wind = Sounds.loop(self, "glide", -60.0)
	_wind.play()
	hud.back_pressed.connect(go_back)
	hud.other_pressed.connect(other)
	hud.track_chosen.connect(choose_track)
	hud.go_pressed.connect(start)
	hud.again_pressed.connect(func() -> void: get_tree().reload_current_scene())
	hud.steered.connect(steer)
	hud.power_pressed.connect(use_power)
	if not favourite in Save.penguins:
		favourite = Save.penguins[0]
	species = favourite
	if not Save.race_open(where):
		where = "mountain"
	_lay_track()


func _on_quality_changed() -> void:
	_sun.shadow_enabled = Game.shadows()


# --- choosing ---

func _lay_track(race_seed := randi()) -> void:
	seed(race_seed)
	for actor in actors:
		actor.queue_free()
	actors.clear()
	_nodes.clear()
	_lamps.clear()
	_next = 0
	if track:
		track.queue_free()
	if climate:
		climate.queue_free()
	track = RaceTrack.new()
	add_child(track)
	track.set_theme(SlideTheme.make(where))
	track.build(race_seed)
	climate = SlideClimate.new()
	add_child(climate)
	climate.set_up(_world, _sun, _sea, track.theme_at(0.0))
	var gate := Transform3D(Basis(Vector3.UP, -track.heading(RaceTrack.LINE)), track.place(RaceTrack.LINE, 0.0, -0.05))
	RaceKit.node("StartGate", track).transform = gate
	for what: String in ["LampRed", "LampYellow", "LampGreen"]:
		var lamp := RaceKit.node(what, track)
		lamp.transform = gate
		lamp.hide()
		_lamps.append(lamp)
	for i in track.islands.size():
		var island := MeshInstance3D.new()
		island.mesh = track.island_mesh(track.islands[i])
		island.visibility_range_end = 260.0
		track.keep(island, track.islands[i] + RaceTrack.ISLAND)
	_gate("Finish", RaceTrack.FINISH)
	for place: Vector2 in [Vector2(24, -1), Vector2(40, 1), Vector2(330, -1), Vector2(610, 1), Vector2(RaceTrack.FINISH - 14, -1), Vector2(RaceTrack.FINISH - 6, 1), Vector2(RaceTrack.FINISH + 14, -1)]:
		var u := place.y * (track.half_at(place.x) + 3.4)
		var stand := RaceKit.node("Stand", self)
		remove_child(stand)
		stand.transform = Transform3D(Basis(Vector3.UP, -track.heading(place.x) - place.y * 1.15), Vector3(track.place(place.x, u).x, track.snow_level(place.x, u) - 0.05, track.place(place.x, u).z))
		track.keep(stand, place.x + 8.0)
	for from: float in track.islands:  # which way round?
		var sign_ := RaceKit.node("SignSnowman", self)
		remove_child(sign_)
		sign_.transform = Transform3D(Basis(Vector3.UP, -track.heading(from + 9.0)), track.place(from + 9.0, 0.0, 0.95))
		track.keep(sign_, from + 12.0)
	for s: float in [250.0, 470.0, 720.0] if where != "mountain" else []:  # the mountains have their own
		if track.islands.all(func(from: float) -> bool: return s < from - 30.0 or s > from + RaceTrack.ISLAND + 30.0):
			_gate("Bridge", s)
	_grid(race_seed)
	hud.show_choice(species, where, Save.penguins.size() > 1)
	camera.global_position = _camera_goal()[0]
	_look = _camera_goal()[1]


func _gate(what: String, s: float) -> void:
	var node := RaceKit.node(what, self)
	remove_child(node)
	node.transform = Transform3D(Basis(Vector3.UP, -track.heading(s)), track.place(s, 0.0, -0.05))
	track.keep(node, s + 6.0)


## Six on the start: the player and five others from the whole album.
func _grid(race_seed: int) -> void:
	for actor in actors:
		actor.queue_free()
	actors.clear()
	var others: Array[String] = []
	for one: String in Catalog.RARITY:
		if one != species:
			others.append(one)
	others.shuffle()
	var who: Array[String] = [species]
	who.append_array(others.slice(0, RaceRound.COUNT - 1))
	race = RaceRound.new(track, who, Save.race.level, race_seed)
	me = race.me
	for racer in race.racers:
		var actor := RaceActor.new()
		actor.stand = true
		actor.shy = true
		add_child(actor)
		actor.set_up(racer, track)
		actors.append(actor)
	race.coin.connect(_on_coin)
	race.opened.connect(_on_opened)
	race.got.connect(_on_got)
	race.used.connect(_on_used)
	race.boosted.connect(_on_boosted)
	race.jumped.connect(_on_jumped)
	race.landed.connect(_on_landed)
	race.crashed.connect(_on_crashed)
	race.hit.connect(_on_hit)
	race.guarded.connect(_on_guarded)
	race.bumped.connect(_on_bumped)
	race.overtook.connect(_on_overtook)
	race.thrown.connect(_on_thrown)
	race.gone.connect(_on_gone)
	race.finished.connect(_on_finished)


func other(step: int) -> void:
	if state != "choose":
		return
	species = Save.penguins[posmod(Save.penguins.find(species) + step, Save.penguins.size())]
	favourite = species
	_grid(randi())
	hud.show_choice(species, where, true)
	Puff.burst(self, actors[0].position, 24)
	actors[0].penguin.trick("hop")
	actors[0].penguin.quack()


func choose_track(id: String) -> void:
	if state != "choose" or id == where:
		return
	where = id
	_lay_track()


# --- the race ---

func start() -> void:
	if state != "choose":
		return
	if not Save.race_open(where):
		if Save.buy_race_track(where):
			Sounds.play(self, "success", -4.0)
			hud.show_choice(species, where, Save.penguins.size() > 1)
			_confetti(RaceTrack.GRID + 1.0)
		else:
			hud.too_poor()
		return
	state = "ready"
	_age = 0.0
	_banked = false
	hud.set_running(actors)
	for actor in actors:
		actor.shy = false
	actors[0].penguin.quack()


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_age += delta
	match state:
		"ready":
			_lamps_go()
		"run", "finish":
			race.step(delta)
			_run(delta)
	if state != "card":
		track.follow(me.s)
		_show_things()
	for actor in actors:
		if state != "card":
			actor.pose(delta)
	_show_shots(delta)
	var view := _camera_goal()
	var quick := 1.0 - exp(-(10.0 if (state == "run" and me.s > 26.0) or state == "finish" else 3.0) * delta)
	camera.global_position = camera.global_position.lerp(view[0], quick)
	_look = _look.lerp(view[1], quick)
	_shake = maxf(0.0, _shake - delta * 2.0)
	camera.look_at(_look + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.12)
	camera.fov = lerpf(camera.fov, 62.0 + clampf(me.speed - 15.0, 0.0, 12.0) * 1.5 if state == "run" else 58.0, 1.0 - exp(-4.0 * delta))
	_sea.position = Vector3(0, _sea.position.y, camera.position.z - 60.0)
	_wind.volume_db = lerpf(_wind.volume_db, -60.0 if me.speed < 1.0 or state == "card" else -13.0, 1.0 - exp(-5.0 * delta))
	_wind.pitch_scale = clampf(0.75 + me.speed / 40.0, 0.7, 1.4)


func _lamps_go() -> void:
	var lit := int((_age - 0.7) / LAMP) + 1 if _age > 0.7 else 0
	if lit == _lit:
		return
	_lit = lit
	if lit <= 3:
		for i in 3:
			_lamps[i].visible = i == lit - 1
		if lit < 3:
			_sound("race_beep", "success", -7.0)
			for actor in actors:
				actor.penguin.trick("hop" if lit == 2 else "flap")
	if lit == 3:
		state = "run"
		_sound("race_go", "fanfare", -4.0)
		hud.shout("RACE_START", Color("#8dff9a"), true)
		hud.hint(true)
		hud.show_way()
		for actor in actors:
			actor.stand = false
		for racer in race.racers:
			racer.speed = 5.0


## A new sound of the race, or one there has been before.
func _sound(clip: String, instead: String, volume: float, pitch := 1.0) -> void:
	Sounds.play(self, clip if ResourceLoader.exists("res://assets/sounds/%s.ogg" % clip) else instead, volume, pitch)


func _run(delta: float) -> void:
	_combo_left -= delta
	if _combo_left <= 0.0:
		_combo = 0
	hud.show_race(race)
	if state != "run":
		return
	var arrows := Input.get_axis("ui_left", "ui_right")
	if arrows != 0.0:
		steer(arrows * 0.5 * delta)
	if Input.is_action_just_pressed("ui_accept"):
		use_power()
	if me.s > 130.0:
		hud.hint(false)
	_noted += delta
	if _noted > NOTE:
		_note()


## by = part of the width of the screen.
func steer(by: float) -> void:
	if state == "run":
		var most := track.half_at(me.s) - 0.5
		me.goal = clampf(me.goal + by * DRAG, -most, most)


func use_power() -> void:
	if state == "run" and not race.use(me):
		hud.refuse()


func _camera_goal() -> Array[Vector3]:
	match state:
		"choose":
			var at := track.place(me.s, me.u)
			var ahead := track.place(me.s + 1.0, me.u) - at
			return [at - ahead * 3.6 + Vector3(0.0, 1.5, 0), at + Vector3(0, 0.35, 0)]
		"ready":
			return [track.place(me.s - 7.4, me.u * 0.4, 2.7), track.place(me.s + 7.0, me.u * 0.2, 2.6)]
		"card":
			var foot := _podium_place()
			return [foot * Vector3(0, 1.3, 7.2), foot * Vector3(0, 1.45, 0)]
		"finish":
			return [track.place(me.s - 4.6, me.u * 0.9, 1.9), track.place(me.s + 4.0, me.u * 0.9, 0.9)]
	return [track.place(me.s - 5.4, me.u * 0.72, 3.0 + me.h * 0.6), track.place(me.s + 6.0, me.u * 0.6, 0.5 + me.h * 0.5)]


# --- what lies on the way ---

func _show_things() -> void:
	while _next < track.things.size() and float(track.things[_next].s) < me.s + 95.0:
		_nodes[_next] = _make(track.things[_next])
		_next += 1
	for i: int in _nodes.keys():
		var thing := track.things[i]
		var node := _nodes[i]
		if float(thing.s) < me.s - 14.0:
			node.queue_free()
			_nodes.erase(i)
			continue
		var there := race.time >= float(thing.back)
		if there and not node.visible and thing.kind in ["gift", "snowman"]:
			node.scale = Vector3.ONE * 0.1
			node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		node.visible = there
		match thing.kind:
			"coin", "great":
				node.rotation.y = 0.75 * sin(_age * 3.2 - float(thing.s) * 0.35)
			"gift":
				node.rotation.y = _age * 1.6 + i
				node.position = track.place(thing.s, thing.u, 0.95 + 0.12 * sin(_age * 2.6 + i))
			"snowman":
				if thing.has("skate"):
					node.position = track.place(thing.s, race.side_of(thing))
					node.rotation.z = -0.16 * cos(race.time * 1.5 + float(thing.phase))


func _make(thing: Dictionary) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var theme := track.theme_at(thing.s)
	match thing.kind:
		"coin", "great":
			node.mesh = theme.mesh("Coin")
			node.scale = Vector3.ONE * (2.0 if thing.kind == "great" else 1.35)
		"gift":
			node.mesh = RaceKit.mesh("Gift")
		_:
			node.mesh = theme.mesh((thing.kind as String).capitalize())
	var floats: bool = thing.kind in ["coin", "great", "gift"]
	node.position = track.place(thing.s, thing.u, float(thing.h) + (0.6 if floats else 0.0))
	node.rotation = Vector3(atan(track.slope(thing.s)) if thing.kind in ["ramp", "boost"] else 0.0, -track.heading(thing.s), 0)
	if thing.kind == "boost":
		node.rotation.z = 2.0 * 0.304 * float(thing.u) / pow(track.half_at(thing.s), 2.0)
	if floats:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	track.add_child(node)
	return node


func _node_of(thing: Dictionary) -> MeshInstance3D:
	return _nodes.get(track.things.find(thing))


# --- snowballs, slime, great balls ---

func _on_thrown(shot: Dictionary) -> void:
	var node := RaceKit.node({"snowball": "Snowball", "slime": "Slime", "ball": "GreatBall"}[shot.kind], track, track.place(shot.s, shot.u, 0.5))
	if shot.kind == "slime":
		node.scale = Vector3.ONE * 0.2
		node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_shots.append({"shot": shot, "node": node})


func _show_shots(delta: float) -> void:
	for one in _shots:
		var shot: Dictionary = one.shot
		var node: MeshInstance3D = one.node
		if not is_instance_valid(node):
			continue
		match shot.kind:
			"slime":
				node.position = track.place(shot.s, shot.u, 0.03)
				node.rotation = Vector3(atan(track.slope(shot.s)), -track.heading(shot.s), 2.0 * 0.304 * float(shot.u) / pow(track.half_at(shot.s), 2.0))
			"ball":
				node.position = track.place(shot.s, shot.u, 1.0)
				node.rotation.x -= delta * float(shot.speed)
			_:
				node.position = track.place(shot.s, shot.u, shot.h)
				node.rotation.x -= delta * 14.0


func _on_gone(shot: Dictionary) -> void:
	for one: Dictionary in _shots.duplicate():
		if is_same(one.shot, shot):
			_shots.erase(one)
			if is_instance_valid(one.node):
				if _near(shot.s):
					Puff.burst(self, (one.node as Node3D).position, 40 if shot.kind == "ball" else 16, 80.0, 5.0 if shot.kind == "ball" else 3.0,
						Color("#7be04a") if shot.kind == "slime" else Color("#f4faff"), 0.14 if shot.kind == "ball" else 0.08, 0.8)
				(one.node as Node).queue_free()


## Close enough to be seen and heard.
func _near(s: float) -> bool:
	return s > me.s - 8.0 and s < me.s + 45.0


# --- what happens ---

func _on_coin(_who: Racer, thing: Dictionary) -> void:
	_combo = _combo + 1 if _combo_left > 0.0 else 0
	_combo_left = 0.7
	Sounds.play(self, "coin", -7.0, 1.0 + 0.06 * mini(_combo, 14))
	if thing.kind == "great":
		Sounds.play(self, "success", -9.0)
	hud.set_coins(me.coins)
	Puff.burst(self, track.place(thing.s, thing.u, 0.6 + float(thing.h)), 7, 80.0, 2.6, Color("#ffd84d"), 0.05, 0.5)


func _on_opened(who: Racer, thing: Dictionary) -> void:
	if _near(thing.s):
		Puff.burst(self, track.place(thing.s, thing.u, 0.9), 26, 90.0, 4.5, Color("#bdf3ff"), 0.10, 0.7)
	if who == me:
		_sound("gift_break", "egg_crack", -5.0)
		if me.rolling > 0.0:
			_sound("gift_roll", "success", -9.0)


func _on_got(who: Racer, what: String) -> void:
	if who == me:
		hud.got(what)


func _on_used(who: Racer, what: String) -> void:
	if who == me:
		actors[0].penguin.quack()
	elif not _near(who.s) and what != "storm":
		return
	var quiet := 0.0 if who == me else -7.0
	match what:
		"rocket":
			Sounds.play(self, "rocket", -7.0 + quiet)
		"bubble":
			Sounds.play(self, "power", -5.0 + quiet)
		"magnet":
			Sounds.play(self, "power", -4.0 + quiet, 1.2)
		"wings":
			_sound("wings_flap", "power", -5.0 + quiet)
		"snowball":
			Sounds.play(self, "jump", -7.0 + quiet, 1.2)
		"slime":
			_sound("slime_drop", "splash", -6.0 + quiet)
		"ball":
			_sound("ball_roll", "snow_boom", -4.0 + quiet)
			_shake = maxf(_shake, 0.5)
		"storm":
			_sound("storm_blow", "glide", -5.0 + quiet)
			if me.slow > 0.0:
				hud.storm()


func _on_boosted(who: Racer, _thing: Dictionary) -> void:
	if who == me:
		Sounds.play(self, "boost", -5.0)
		Puff.burst(self, actors[0].position, 24, 60.0, 4.0, Color("#6ff5ff"), 0.07)


func _on_jumped(who: Racer) -> void:
	if who == me:
		Sounds.play(self, "jump", -6.0, randf_range(0.95, 1.1))
		actors[0].penguin.quack()


func _on_landed(who: Racer) -> void:
	if _near(who.s):
		Puff.burst(self, actors[who.index].position - Vector3(0, 0.3, 0), 18, 70.0, 3.2, Color("#f4fbff"), 0.09)
	if who == me:
		Sounds.play(self, "egg_land", -14.0, 1.4)


func _on_crashed(who: Racer, thing: Dictionary) -> void:
	if not _near(thing.s):
		return
	var at := track.place(thing.s, race.side_of(thing), 0.7)
	Puff.burst(self, at, 50, 75.0, 6.0, track.theme_at(thing.s).crumbs, 0.15, 1.1)
	Sounds.play(self, "snow_boom", -2.0 if who == me else -11.0)
	if who == me:
		_shake = 1.0
		if me.strong():
			hud.shout("SLIDE_BOOM", Color("#ff8a5c"))


func _on_hit(who: Racer, by: String) -> void:
	if not _near(who.s):
		return
	var actor := actors[who.index]
	Puff.burst(self, actor.position, 24, 80.0, 4.0, Color("#8be36b") if by == "slime" else Color("#f4faff"), 0.10, 0.8)
	if by != "snowman":
		_sound("slime_slip" if by == "slime" else "race_bump", "quack_2", -4.0 if who == me else -11.0)
	if who == me:
		_shake = 1.0
		hud.shout("SLIDE_BOOM" if by == "snowman" else "RACE_OPPS", Color("#ff8a5c"))
		actor.penguin.quack()
	elif by == "snowball" or by == "slime":
		actor.penguin.quack()


func _on_guarded(who: Racer, _by: String) -> void:
	if _near(who.s):
		Puff.burst(self, actors[who.index].position, 30, 90.0, 5.0, Color("#8fe8ff"), 0.08, 0.6)
		_sound("bubble_pop", "power", -4.0 if who == me else -10.0)


func _on_bumped(one: Racer, two: Racer) -> void:
	if one == me or two == me:
		_sound("race_bump", "egg_land", -8.0)
		_shake = maxf(_shake, 0.35)
	if _near(one.s):
		Puff.burst(self, (actors[one.index].position + actors[two.index].position) * 0.5, 8, 80.0, 2.5, Color("#f4fbff"), 0.07, 0.5)


func _on_overtook(who: Racer, two: Racer) -> void:
	if state != "run":
		return
	if who == me:
		_sound("race_pass", "success", -13.0, 1.15)
		hud.place_changed(true)
	elif two == me:
		_sound("race_passed", "quack_2", -16.0)
		hud.place_changed(false)


func _on_finished(who: Racer) -> void:
	if who != me:
		return
	state = "finish"
	_age = 0.0
	hud.over()
	_sound("race_finish", "fanfare", -3.0)
	Sounds.play(self, "cheer", -5.0)
	hud.shout(tr("RACE_PLACE") % me.place if me.place > 1 else "RACE_WIN", Color("#ffe14d") if me.place == 1 else Color("#8fe8ff"), me.place == 1)
	_confetti(me.s + 3.0)
	bank()
	get_tree().create_timer(2.6).timeout.connect(_to_podium)


func _confetti(s: float) -> void:
	for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b")]:
		Puff.burst(self, track.place(s, randf_range(-3.0, 3.0), 1.5), 22, 60.0, 8.0, color, 0.09, 1.7)


# --- the podium ---

func _podium_place() -> Transform3D:
	var s := RaceTrack.FINISH + PODIUM
	return Transform3D(Basis(Vector3.UP, -track.heading(s)), track.place(s, 0.0, 0.0))


## The three best stand on the steps, the others clap in front of them.
func _to_podium() -> void:
	if state != "finish":
		return
	race.settle()
	state = "card"
	_age = 0.0
	track.follow(RaceTrack.FINISH + PODIUM - 10.0)
	hud.white()
	var foot := _podium_place()
	RaceKit.node("Podium", track).transform = foot
	var all := race.order()
	for i in all.size():
		var actor := actors[all[i].index]
		actor.stand = true
		actor.pose(0.0)
		for part: Node in actor.get_children():
			if part is CPUParticles3D:
				(part as CPUParticles3D).emitting = false
			elif part is MeshInstance3D:
				(part as MeshInstance3D).hide()
		var at := TOPS[i] if i < 3 else Vector3([-3.2, 3.2, 4.3][i - 3], 0.05, [0.7, 0.9, 0.0][i - 3])
		actor.basis = foot.basis * Basis(Vector3.UP, 0.0 if i < 3 else -0.5 * signf(at.x))
		actor.position = foot * (at + Vector3(0, RaceActor.HEART, 0))
		actor.penguin.eyes = "happy"
		actor.penguin.trick(["signature", "dance", "hop", "flap", "hop", "wave"][i])
	camera.global_position = _camera_goal()[0]
	_look = _camera_goal()[1]
	_confetti(RaceTrack.FINISH + PODIUM - 1.0)
	Sounds.play(self, "confetti", -5.0)
	Sounds.play(self, "cheer", -4.0)
	get_tree().create_timer(1.4).timeout.connect(func() -> void:
		if state == "card":
			hud.show_card(me.place, result, camera.unproject_position(actors[0].position)))


# --- the money box ---

## Whatever happens to the phone, the coins from the ice are the player's.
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
		result = Save.race_over(where, me.place, me.coins)
	else:  # gone in the middle: only what was found
		Save.ride = 0
		Save.add_coins(me.coins)
		Save.progress("coins", me.coins)
		Save.save_game()


func go_back() -> void:
	bank()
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
