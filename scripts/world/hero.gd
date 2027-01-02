extends Node3D
## The penguin superheroes (docs/references/hero_scene.jpg): an open city where one flies, swings and surfs on ice. The rules are in hero/hero_game.gd and hero_body.gd,
## the city in hero_city.gd, everything drawn in hero_town.gd and hero_view.gd. Nothing can be lost, what has been found is saved at once.

const FAR := 8.2

static var favourite := "kaniek"
## Coming from the base: "go" = straight to the city, a robot = it comes at once with its film.
static var arrive := ""

@onready var camera: Camera3D = %Camera
@onready var hud: HeroHud = %Hud

## choose, play, card (a new hero is shown), film (a robot comes: hero_film.gd)
var state := "choose"
var game: HeroGame
var town: HeroTown
var view: HeroView
## The view: round the hero and up and down.
var around := 0.0
var steep := 0.16
## A swing nods the view by itself.
var _nod := 0.0
## How much steeper the eye looks at the mech to see over the houses.
var _over := 0.0
var _near := FAR
var _focus := Vector3.ZERO
var _wind: AudioStreamPlayer
var _ice: AudioStreamPlayer
var _buzz: AudioStreamPlayer
var _water: AudioStreamPlayer
var _jet: AudioStreamPlayer
var _truck: AudioStreamPlayer
var _tank: AudioStreamPlayer
var _drill: AudioStreamPlayer
var _hover: AudioStreamPlayer
var _bike: AudioStreamPlayer
var _run: AudioStreamPlayer
var _bank := 0
var _bank_time := 0.0
var _calm: Dictionary[String, float] = {}
var _quick := false
var _tune := 0
var _tune_time := 0.0
var _new := ""
var _steps := 0.0
var _rest := 1.0
## Until the next badge may be shown; snowmen smashed.
var _medals := 2.0
var _snow := 0
var _film: HeroFilm
## The robot one wants to leave the base with.
var _with := ""
## A film of a great foe that begins after this step: come or end.
var _foe_film := ""
## How far the eye has gone up because two giants fight.
var _tower := 0.0
## A robot comes with a film the first time and then every so many times.
const FILMS := 7
## So often the power button is held until it stops asking for it.
const HELD := 3
## Seconds of slow motion left; below zero it rests from it.
var _slow := -2.0
const FILMS_MECH := 4


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("hero_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.go_pressed.connect(start)
	hud.base_pressed.connect(func() -> void:
		if state == "choose":
			Game.go(Game.HERO_BASE))
	hud.chosen.connect(_change)
	hud.hero_chosen.connect(_pick_hero)
	hud.card_closed.connect(_on_card_closed)
	hud.pad.move_pressed.connect(func() -> void:
		if state == "play":
			game.body.tap())
	hud.pad.power_pressed.connect(_press_power)
	hud.pad.power_released.connect(_release_power)
	hud.pad.power_dropped.connect(func() -> void:
		if game:
			game.might.drop())
	hud.pad.hero_pressed.connect(change_hero)
	hud.pad.turned.connect(_turn_view)
	hud.pad.robot_pressed.connect(_robot)
	hud.pad.robot_chosen.connect(func(id: String) -> void:
		if state == "play" and game.body.robot == "":
			_call(id))
	hud.pad.films_pressed.connect(func() -> void:
		Save.hero.films = not Save.hero.films
		hud.pad.films = Save.hero.films
		Sounds.play(self, "plop", -4.0, 1.2 if Save.hero.films else 0.9))
	hud.film_skipped.connect(func() -> void:
		if is_instance_valid(_film):
			_film.skip())
	hud.pad.leave_pressed.connect(_leave_robot)
	hud.trail_chosen.connect(func() -> void: view.trail.set_kind(Save.hero.trail))
	if not favourite in Save.penguins:
		favourite = Save.penguins[0] if not Save.penguins.is_empty() else "kaniek"
	(Save.hero as Dictionary).merge({"calls": {}, "films": false, "foes": {}, "crew": [], "fame": 0, "medal": 1, "trail": "", "held": 0})
	game = HeroGame.new(Save.hero.found, randi(), Save.hero.helps, Save.hero.gems)
	game.body.hero = Save.hero.hero
	game.villains.wins = Save.hero.foes
	town = HeroTown.new()
	add_child(town)
	town.build(game.city)
	view = HeroView.new()
	add_child(view)
	view.build(game, favourite)
	view.trail.set_kind(Save.hero.trail)
	_proud()
	_wind = Sounds.loop(self, "hero_wind_loop", -60.0)
	_ice = Sounds.loop(self, "hero_ice_loop", -60.0)
	_buzz = Sounds.loop(self, "hero_buzz_loop", -60.0)
	_water = Sounds.loop(self, "hero_wave_loop", -60.0)
	_jet = Sounds.loop(self, "robot_jet_loop", -60.0)
	_truck = Sounds.loop(self, "robot_truck_loop", -60.0)
	_tank = Sounds.loop(self, "robot_tank_loop", -60.0)
	_drill = Sounds.loop(self, "robot_drill_loop", -60.0)
	_hover = Sounds.loop(self, "robot_hover_loop", -60.0)
	_bike = Sounds.loop(self, "robot_bike_loop", -60.0)
	_run = Sounds.loop(self, "hero_run_loop", -60.0)
	var street := Sounds.loop(self, "hero_city_loop", -19.0)
	for loop: AudioStreamPlayer in [_wind, _ice, _buzz, _water, _jet, _truck, _tank, _drill, _hover, _bike, _run, street]:
		loop.play()
	_listen()
	hud.show_runner(favourite, Save.penguins.size() > 1)
	hud.show_heroes(game.body.hero, game.found.size(), game.deeds.helps)
	around = PI + 0.5
	_see(1.0)
	view.show_at(0.016, camera.global_position)
	_with = arrive if arrive in HeroBook.ROBOTS and (arrive in HeroBook.robots(game.gems.size()) or arrive == HeroBook.MECH and game.gems.size() >= int(HeroBook.ROBOTS[HeroBook.MECH].crystals)) else ""
	if arrive != "":
		arrive = ""
		start.call_deferred()


func _on_quality_changed() -> void:
	if is_instance_valid(town) and town.sun:
		town.sun.shadow_enabled = Game.shadows()


# --- choosing ---

func _change(species: String) -> void:
	if state != "choose" or not species in Save.penguins:
		return
	favourite = species
	view.actor.dress(game.body.hero, species)
	_proud()
	hud.show_runner(species, true)
	Sounds.play(self, "quack_1", -8.0, Catalog.PITCH.get(species, 1.0))


func _pick_hero(hero: String) -> void:
	if state != "choose":
		return
	if not HeroBook.open(hero, game.found.size(), game.deeds.helps):
		hud.refuse(hero)
		return
	change_hero(hero)
	hud.show_heroes(hero, game.found.size(), game.deeds.helps)


func start() -> void:
	if state != "choose":
		return
	state = "play"
	game.villains.awake = true
	view.rings = true
	hud.set_running()
	hud.pad.hero = game.body.hero
	hud.pad.open = _open()
	hud.pad.ask = 1.0
	hud.pad.robots = _awake()
	hud.pad.robot = _own_robot()
	hud.pad.films = Save.hero.films
	hud.show_gems(game.gems.size())
	around = game.body.turn
	Sounds.play(self, "race_go", -9.0)


func _open() -> Array[String]:
	return HeroBook.ORDER.filter(func(hero: String) -> bool: return HeroBook.open(hero, game.found.size(), game.deeds.helps))


# --- robots ---

## The great one joins the list as soon as it has been shown.
func _awake() -> Array[String]:
	var out := HeroBook.robots(game.gems.size())
	if Save.hero.calls.has(HeroBook.MECH) and game.gems.size() >= int(HeroBook.ROBOTS[HeroBook.MECH].crystals):
		out.append(HeroBook.MECH)
	return out


func _own_robot() -> String:
	var awake := _awake()
	return Save.hero.robot if Save.hero.get("robot", "") in awake else awake[-1] if not awake.is_empty() else ""


## The button of the robot: it comes, or it changes its shape.
func _robot() -> void:
	if state != "play":
		return
	if game.body.robot != "":
		game.body.shift()
	elif hud.pad.robots.size() > 1:
		hud.pad.unfold_robots()
	else:
		_call(hud.pad.robot)


## A robot comes: with a film or just so.
func _call(id: String, show_it := false) -> void:
	if state != "play" or id == "" or game.body.robot != "" or game.calling != "":
		return
	var times: int = Save.hero.calls.get(id, 0)
	var due: bool = show_it or Save.hero.films or times % (FILMS_MECH if id == HeroBook.MECH else FILMS) == 0
	if due and id != HeroBook.MECH and (game.body.state != "ground" or _free_way() == Vector3.ZERO):  # no room for a film: the next time
		game.call_robot(id)
		return
	Save.hero.calls[id] = times + 1
	if not due:
		game.call_robot(id)
		return
	_begin_film(id)


## A way with room for the eye and for a robot, or ZERO.
func _free_way() -> Vector3:
	for k in 8:
		var way := Vector3(sin(around + PI + k * PI / 4.0), 0, cos(around + PI + k * PI / 4.0))
		var free := true
		for turned: float in [0.0, 0.3, 0.75]:
			var from := game.body.at + Vector3(0, 1.4, 0)
			free = free and game.city.ray(from, from + way.rotated(Vector3.UP, turned) * 13.0).is_empty() and absf(game.city.ground(from.x + way.x * 10.0, from.z + way.z * 10.0, from.y + 1.0) - game.body.at.y) < 1.5
		if free and game.city.ray(game.body.at + Vector3(0, 2.0, 0), game.body.at + Vector3(0, 60.0, 0)).is_empty():
			return way
	return Vector3.ZERO


## The great mech needs room: the nearest crossing.
func _crossing() -> Vector3:
	var out := Vector3.INF
	for i in range(-4, 5):
		for j in range(-4, 5):
			var at := Vector3(i * HeroCity.PITCH, 0, j * HeroCity.PITCH)
			if absf(at.x) < 60.0 and absf(at.z) < 60.0 or HeroCity.ramp(at.x, at.z) > 0.1 or game.city.inside(at + Vector3(0, 2.0, 0), 6.0):
				continue
			if out == Vector3.INF or at.distance_squared_to(game.body.at) < out.distance_squared_to(game.body.at):
				out = at
	return out


func _begin_film(id: String) -> void:
	var body := game.body
	_film = HeroFilm.new()
	_film.crew = [[body.hero, favourite]]
	if id == HeroBook.MECH:
		_film.spot = _crossing()
		var along := Vector3(0, 0, -signf(_film.spot.z)) if absf(_film.spot.z) > absf(_film.spot.x) else Vector3(-signf(_film.spot.x), 0, 0)
		_film.ahead = along
		var friends := HeroBook.crew(favourite, Save.hero.crew, Save.penguins)
		var suits := HeroBook.others(body.hero, game.found.size(), game.deeds.helps)
		for k in 4:
			_film.crew.append([suits[k], friends[k]])
		body.at = _film.spot
		body.turn = atan2(along.x, along.z)
		body.speed = Vector3.ZERO
		around = body.turn
		steep = MECH_STEEP
	else:
		_film.spot = body.at
		_film.ahead = _free_way()
	hud.pad.robot = id
	Save.hero.robot = id
	if id == HeroBook.MECH:
		body.board(id)
		body.at = _film.spot
		body.machine = false
		body._go("ground")
		_see(1.0)
		_film.goal = camera.global_transform
		_film.goal_fov = 62.0
		Game.music.play("mech_song")
	state = "film"
	_film.said.connect(func(clip: String, loud: float, pitch: float) -> void: Sounds.play(self, clip, loud, pitch))
	_film.titled.connect(hud.film_title)
	_film.shook.connect(func(strong: int) -> void: Buzz.go(strong))
	_film.over.connect(_end_film)
	hud.show_film(true)
	view.rings = false
	view.actor.hide()
	add_child(_film)
	_film.begin(id, view, camera)


func _end_film() -> void:
	if state != "film":
		return
	var id := _film.id
	var body := game.body
	state = "play"
	if id != HeroBook.MECH:
		body.turn = atan2(_film.ahead.x, _film.ahead.z)
		around = body.turn
		body.board(id)
		body.speed = Vector3.ZERO
	else:
		Game.music.play("hero_song")
	view.actor.show()
	view.rings = true
	view.actor.summon(id, 0.01)
	view.actor.boarded()
	hud.show_film(false)
	hud.pad.show()
	hud.pad.inside = true
	hud.pad.robots = _awake()
	_film.queue_free()
	_film = null
	_see(1.0)
	Save.save_game()


func _leave_robot() -> void:
	if state != "play" or game.body.robot == "":
		return
	game.body.leave()
	view.actor.send_home()
	view.actor.whirl()
	hud.pad.inside = false
	_rest = 2.5
	Sounds.play(self, "robot_shift", -7.0, 1.15)
	Sounds.play(self, "hero_up", -8.0)
	view.puff(view.actor.middle(), 16, 6.0, Color.WHITE, 0.2, 0.6, 180.0)


# --- the great foes ---

func _listen_foes() -> void:
	game.villains.came.connect(func(who: HeroVillains.Villain) -> void:
		if game.course < 0 and (who.level == 0 or Save.hero.films):
			_foe_film = "come"
			return
		Sounds.play(self, "foe_comes", -5.0)
		hud.shout("FOE_" + who.id.to_upper(), (HeroVillains.KINDS[who.id].color as Color).lightened(0.35)))
	game.villains.beaten.connect(func(_who: HeroVillains.Villain) -> void: _foe_film = "end")


## It comes, or it is beaten: everything else waits for a few seconds.
func _begin_foe_film() -> void:
	var ending := _foe_film == "end"
	_foe_film = ""
	if state != "play" or game.villains.now == null:
		return
	if not ending:
		Game.music.play("foe_song")
	var film := HeroFoeFilm.new()
	_film = film
	state = "film"
	film.said.connect(func(clip: String, loud: float, pitch: float) -> void: Sounds.play(self, clip, loud, pitch))
	film.titled.connect(hud.film_title)
	film.shook.connect(func(strong: int) -> void: Buzz.go(strong))
	film.over.connect(_end_foe_film)
	hud.show_film(true)
	view.rings = false
	add_child(film)
	film.begin_foe(game.villains.now, ending, view, camera)


func _end_foe_film() -> void:
	if state != "film":
		return
	var ending := (_film as HeroFoeFilm).ending
	state = "play"
	view.rings = true
	hud.show_film(false)
	hud.pad.show()
	_film.queue_free()
	_film = null
	if not ending:
		around = atan2(game.villains.now.at.x - game.body.at.x, game.villains.now.at.z - game.body.at.z)
		steep = 0.02
	_see(1.0)
	if not ending:
		if game.body.robot == "" and not hud.pad.robots.is_empty():
			hud.pad.ask_robot = 1.0  # a good time for something great
		return
	hud.shout("FOE_WON", HeroView.GOLD)
	Sounds.play(self, "fanfare", -4.0)
	view.folk.hearts(view.actor.middle() + Vector3(0, 2.0, 0))
	_earn(HeroBook.FOE_COINS, view.actor.middle())
	_thank(HeroBook.FOE_HELPS)
	_fame("foe")
	bank()


## Quite another music near a great foe.
func _pick_song() -> void:
	var who := game.villains.now
	var far := who.at.distance_to(game.body.at) if who and who.state != "beaten" else INF
	var want := "foe_song" if far < (190.0 if Game.music.song == "foe_song" else 130.0) else "hero_song"
	if Game.music.song != want:
		Game.music.play(want)


func _listen_robots() -> void:
	game.crystal_found.connect(func(name: String) -> void:
		var at := game.crystals[name]
		Save.hero.gems.append(name)
		_fame("gem")
		Sounds.play(self, "robot_crystal", -3.0)
		view.puff(at, 30, 9.0, Color("#8ff4ff"), 0.16, 0.9, 180.0)
		view.puff(at, 14, 7.0, Color("#b79bff"), 0.14, 0.9, 180.0)
		view.wave(at, Vector3.UP, Color("#8ff4ff"), 9.0, 0.5)
		hud.shout("ROBOT_CRYSTAL", Color("#9ff6ff"))
		hud.show_gems(game.gems.size())
		_earn(HeroBook.CRYSTAL_COINS, at)
		Buzz.go(40)
		for id in HeroBook.ROBOT_ORDER:
			if int(HeroBook.ROBOTS[id].crystals) == game.gems.size():
				_new = id
				_rest = 1.2
		bank())
	view.actor.trod.connect(_on_step)
	game.stroke.connect(func(what: String) -> void:
		if view.actor.robot:
			view.actor.robot.call("strike", what)
		if what != "fist":
			Sounds.play(self, "mech_sword", -2.0, randf_range(0.92, 1.05) * (1.0 if what == "cut" else 0.85)))
	game.struck.connect(_on_struck)
	game.fist_home.connect(func() -> void:
		if view.actor.robot and game.body.giant():
			view.actor.robot.call("lend", false)
			Sounds.play(self, "mech_lock", -7.0, 1.3)
			view.puff(view.actor.middle() + game.body.front().cross(Vector3.UP) * -5.5, 14, 9.0, HeroView.GOLD, 0.2, 0.5, 180.0))
	view.actor.noise.connect(func(clip: String) -> void: _say(clip, -5.0, 1.0, 0.5))
	game.splat.connect(func(at: Vector3) -> void:
		_say("hero_smash", -4.0, randf_range(0.85, 1.05), 0.05)
		view.puff(at, 30, 11.0, Color.WHITE, 0.34, 0.8, 180.0)
		view.puff(at, 12, 12.0, Color("#bfe9ff"), 0.16, 0.7, 180.0)
		view.wave(at, camera.global_position - at, Color.WHITE, 7.0, 0.35))
	game.cracked.connect(func(at: Vector3, last: bool) -> void:
		view.heap(at, 1.15 if last else 0.72, 1.3 if last else 0.9)
		view.puff(at + Vector3(0, 0.6, 0), 12 if last else 5, 9.0, Color.WHITE, 0.26, 0.6)
		view.puff(at + Vector3(0, 0.6, 0), 12 if last else 4, 10.0, Color("#b59a80"), 0.2, 0.7)
		if last:
			_say("robot_stomp", -4.0, 1.15, 0.05)
			view.wave(at + Vector3(0, 0.4, 0), Vector3.UP, Color("#ffb35c"), 8.0, 0.4))
	game.rolled.connect(func(at: Vector3, way: Vector3, last: bool) -> void:
		view.puff(at + Vector3(0, 1.6, 0) + way * 1.5, 14 if last else 4, 9.0, Color.WHITE, 0.24, 0.6)
		view.puff(at + Vector3(0, 1.0, 0), 16 if last else 3, 10.0, Color("#7fd0ff"), 0.22, 0.7)
		if last:
			_say("splash", -3.0, 0.8, 0.05)
			view.puff(at + Vector3(0, 1.0, 0), 26, 14.0, Color("#bfeaff"), 0.3, 0.9, 80.0)
			view.wave(at + Vector3(0, 0.4, 0), Vector3.UP, Color("#8fdcff"), 11.0, 0.5))
	game.sliced.connect(func(at: Vector3) -> void:
		_say("robot_slash", -2.0, randf_range(0.94, 1.1), 0.05)
		view.puff(at, 20, 15.0, Color("#ffc35c"), 0.16, 0.5, 180.0)
		view.puff(at, 14, 9.0, Color.WHITE, 0.3, 0.5, 180.0)
		view.wave(at, camera.global_position - at, Color("#ffd98a"), 8.0, 0.3)
		if at.distance_to(game.body.at) < 50.0:
			Buzz.go(30))
	game.boomed.connect(func(at: Vector3) -> void:
		_say("robot_pop", -1.0, 0.72, 0.05)
		for k in 3:
			view.puff(at, 16, 17.0, [Color("#ffd23c"), Color("#ff7a5c"), Color("#fff3c8")][k], 0.24, 0.9, 180.0)
		view.puff(at, 24, 8.0, Color.WHITE, 0.6, 0.8, 180.0)
		view.wave(at, camera.global_position - at, Color("#fff0b0"), 15.0, 0.4)
		view.wave(at, Vector3.UP, Color("#ff9a4c"), 13.0, 0.5)
		if at.y < 3.0:
			view.heap(Vector3(at.x, maxf(HeroCity.land(at.x, at.z), 0.0), at.z), 1.5, 1.4)
		if at.distance_to(game.body.at) < 60.0:
			Buzz.go(50))
	game.car_tossed.connect(func(car: HeroTraffic.Car) -> void:
		if car.at.distance_to(game.body.at) < 60.0:
			_say("robot_hop", -5.0, 0.75 if car.kind in ["bus", "tram", "firetruck"] else randf_range(0.95, 1.2), 0.08)
			view.puff(car.at + Vector3(0, 0.5, 0), 10, 6.0, Color.WHITE, 0.2, 0.5))
	game.robot_called.connect(func(id: String) -> void:
		hud.pad.robot = id
		Save.hero.robot = id
		view.actor.summon(id, HeroGame.CALL)
		view.wave(game.body.at + Vector3(0, 0.4, 0), Vector3.UP, Color("#6fe6ff"), 8.0, 0.6)
		Sounds.play(self, "robot_call", -3.0))
	game.robot_came.connect(func(_id: String) -> void:
		var at := game.body.at
		view.actor.boarded()
		hud.pad.inside = true
		Sounds.play(self, "robot_land", -1.0)
		if game.body.giant():
			Sounds.play(self, "mech_step", -1.0, 0.7)
			Sounds.play(self, "mech_power", -5.0)
			_crater(at, 2.0)
		if game.body.way() == "stomp":
			Sounds.play(self, "robot_roar", -5.0)
		elif game.body.way() == "charge":
			Sounds.play(self, "robot_snort", -3.0)
		elif game.body.way() == "glide":
			Sounds.play(self, "robot_shark", -3.0)
		elif game.body.way() == "prowl":
			Sounds.play(self, "robot_tiger", -2.0)
		view.puff(at, 34, 11.0, Color.WHITE, 0.3, 0.9, 85.0)
		view.puff(at, 14, 9.0, Color("#6fe6ff"), 0.16, 0.7, 80.0)
		view.wave(at + Vector3(0, 0.4, 0), Vector3.UP, Color.WHITE, 13.0, 0.5)
		view.wave(at + Vector3(0, 0.8, 0), Vector3.UP, Color("#6fe6ff"), 9.0, 0.4)
		Buzz.go(70))
	game.burst.connect(func(at: Vector3) -> void:
		_say("robot_pop", -4.0, randf_range(0.92, 1.1), 0.05)
		for k in 3:
			view.puff(at, 12, 13.0, [Color("#ffd23c"), Color("#ff7a5c"), Color("#7fe9ff")][k], 0.18, 0.8, 180.0)
		view.puff(at, 14, 6.0, Color.WHITE, 0.45, 0.6, 180.0)
		view.wave(at, camera.global_position - at, Color("#fff0b0"), 9.0, 0.35)
		if at.distance_to(game.body.at) < 50.0:
			Buzz.go(25))


## Another suit, also in the middle of a flight.
func change_hero(hero: String) -> void:
	if state == "card" or hero == game.body.hero or game.body.robot != "" or not HeroBook.open(hero, game.found.size(), game.deeds.helps):
		return
	game.might.drop()
	game.body.change(hero)
	view.actor.dress(hero)
	view.actor.whirl()
	hud.pad.hero = hero
	Save.hero.hero = hero
	Save.save_game()
	_proud()
	var color: Color = HeroBook.HEROES[hero].color
	view.puff(view.actor.middle(), 22, 7.0, color.lightened(0.3), 0.20, 0.6, 180.0)
	view.puff(view.actor.middle(), 12, 5.0, Color.WHITE, 0.22, 0.5, 180.0)
	view.wave(view.actor.middle(), Vector3.UP, color.lightened(0.4), 4.0, 0.4)
	Sounds.play(self, "hero_change", -6.0)
	Buzz.go(20)
	if state == "play":
		hud.shout("HERO_" + hero.to_upper(), color.lightened(0.55))


func _on_card_closed() -> void:
	if state != "card":
		return
	state = "play"
	hud.pad.open = _open()
	if HeroBook.ROBOTS.has(_new):
		if _new == HeroBook.MECH:
			Save.hero.calls[_new] = 0
		hud.pad.robots = _awake()
		hud.pad.robot = _new
		hud.pad.ask_robot = 1.0
		var one := _new
		_new = ""
		_call(one)
	elif _new != "":
		change_hero(_new)
		_new = ""


# --- the great mech ---

const MECH_STEEP := 0.10


## The street breaks up all round.
func _crater(at: Vector3, big: float) -> void:
	if at.y > 3.0 or HeroCity.land(at.x, at.z) < HeroCity.SEA:
		return
	for k in 7:
		var a := TAU * k / 7.0 + randf()
		view.heap(at + Vector3(sin(a), 0, cos(a)) * 3.2 * big, 0.8 * big, 1.5)


func _on_step(at: Vector3) -> void:
	if state != "play":
		return
	var wet := at.y < HeroCity.SEA
	_say("mech_step", -6.0, randf_range(0.9, 1.05), 0.1)
	if wet:
		at.y = HeroCity.SEA + 0.2
		_say("splash", -12.0, 0.7, 0.2)
	else:
		view.heap(at, 0.9, 0.8)
	view.puff(at, 12, 8.0, Color("#bfeaff") if wet else Color.WHITE, 0.36, 0.7, 85.0)
	view.wave(at + Vector3(0, 0.3, 0), Vector3.UP, Color.WHITE, 7.0, 0.4)
	Buzz.go(28)


func _on_struck(what: String, at: Vector3, way: Vector3) -> void:
	match what:
		"cut":
			view.puff(at, 24, 17.0, HeroView.GOLD, 0.3, 0.5, 60.0, way)
			view.wave(at, way, Color("#ffd98a"), 10.0, 0.35)
			Buzz.go(45)
		"chop":
			Sounds.play(self, "robot_stomp", -1.0, 0.8)
			_crater(at, 1.6)
			view.puff(at, 40, 19.0, Color.WHITE, 0.5, 0.9, 80.0)
			view.puff(at, 24, 16.0, HeroView.GOLD, 0.26, 0.7, 80.0)
			view.wave(at + Vector3(0, 0.5, 0), Vector3.UP, Color("#ffb35c"), 18.0, 0.5)
			Buzz.go(85)
		"fist":
			if view.actor.robot:
				view.actor.robot.call("lend", true)
			Sounds.play(self, "mech_fist", -1.0, randf_range(0.95, 1.05))
			view.puff(at, 26, 12.0, Color.WHITE, 0.6, 0.7, 180.0)
			view.puff(at, 16, 14.0, Color("#ffb35c"), 0.34, 0.5, 180.0)
			view.wave(at, way, Color("#fff0b0"), 8.0, 0.3)
			Buzz.go(60)


# --- what happens ---

## A sound that may come many times at once: only every so often.
func _say(clip: String, loud: float, pitch := 1.0, pause := 0.06) -> void:
	if _calm.get(clip, 0.0) > 0.0:
		return
	_calm[clip] = pause
	Sounds.play(self, clip, loud, pitch)


func _screen(at: Vector3) -> Vector2:
	if camera.is_position_behind(at):
		return hud.pad.get_viewport_rect().size * Vector2(0.5, 0.5)
	return camera.unproject_position(at)


func _earn(count: int, at: Vector3) -> void:
	Save.add_coins(count)  # first, so the number on the screen is true
	hud.coins_from(_screen(at), count)
	_bank += count


func bank() -> void:
	if _bank > 0:
		_bank = 0
		Save.save_game()
	_bank_time = 0.0


func _listen() -> void:
	game.coin.connect(func(number: int) -> void:
		_tune = _tune + 1 if _tune_time > 0.0 else 0
		_tune_time = 1.2
		_say("coin", -7.0, pow(2.0, [0, 2, 4, 7, 9, 12, 14, 16][mini(_tune, 7)] / 12.0), 0.03)
		view.puff(game.coins[number], 6, 4.0, HeroView.GOLD, 0.10, 0.4)
		_earn(1, game.coins[number]))
	game.fish_found.connect(_on_fish)
	game.smashed.connect(func(at: Vector3, how: String) -> void:
		var hard := how in ["dash", "zip", "rocket", "robot"]
		view.puff(at + Vector3(0, 1.2, 0), 30 if hard else 18, 11.0 if hard else 7.0, Color.WHITE, 0.24, 0.9)
		view.puff(at + Vector3(0, 1.8, 0), 6, 9.0, Color("#ff8a2a"), 0.13, 0.9)
		view.wave(at + Vector3(0, 0.4, 0), Vector3.UP, Color.WHITE, 6.0 if hard else 4.0, 0.4)
		_say("hero_smash" if hard else "snow_pop", -3.0 if hard else -5.0, randf_range(0.94, 1.08), 0.08)
		Buzz.go(35 if hard else 15)
		_earn(HeroBook.SNOWMAN_COINS, at + Vector3(0, 1.5, 0))
		_snow += 1
		if _snow % Catalog.HERO_SNOW == 0:
			_fame("snow"))
	game.snowman_came.connect(func(number: int) -> void:
		if game.snowmen[number].at.distance_to(game.body.at) < 50.0:
			_say("plop", -12.0))
	game.course_started.connect(func(_course: int) -> void:
		Sounds.play(self, "race_go", -6.0)
		hud.shout("HERO_RINGS", HeroView.GOLD)
		_ring_shine(0))
	game.ring_passed.connect(func(course: int, number: int) -> void:
		_ring_shine(number)
		_say("hero_ring", -4.0, pow(2.0, [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19][mini(number, 11)] / 12.0), 0.02)
		_earn(1, game.rings[course][number][0])
		Buzz.go(15))
	game.course_over.connect(_on_course_over)
	game.froze.connect(func(_car: HeroTraffic.Car) -> void: _say("ice_freeze", -8.0, 1.0, 0.3))
	game.body.happened.connect(_on_body)
	_listen_throws()
	_listen_might()
	_listen_deeds()
	_listen_robots()
	_listen_foes()
	view.glory.burst.connect(func(at: Vector3, color: int) -> void: game.popped.emit(at, color))


## The pictures and sounds of charged powers are in hero_might_view.gd.
func _listen_might() -> void:
	game.might.let_go.connect(func(charge: float) -> void:
		if charge >= 0.9:
			_breathless(0.13))
	game.might.struck.connect(func(at: Vector3, _r: float) -> void:
		if at.distance_to(game.body.at) < 70.0:
			_slow = 0.16 if _slow <= 0.0 else _slow)
	game.deeds.fell.connect(func(who: HeroDeeds.Rascal) -> void:
		if who.at.distance_to(game.body.at) < 70.0:
			_say("snow_pop", -8.0, 0.75, 0.06)
			view.puff(who.at, 12, 6.0, Color.WHITE, 0.24, 0.6, 85.0))


## All the rascals at once: that is worth a word.
func _gang_near() -> void:
	for deed in game.deeds.deeds:
		if deed.big and deed.state == "wait" and not deed.met and deed.at.distance_to(game.body.at) < 75.0 and not hud.busy():
			deed.met = true
			hud.shout("HERO_BIG_GANG", Color("#ff9a7a"), 0.3)
			Sounds.play(self, "foe_comes", -9.0, 1.3)


## What the later heroes do with their powers.
func _listen_throws() -> void:
	game.zapped.connect(func(points: PackedVector3Array) -> void:
		view.lightning(points)
		_say("hero_zap", -3.0, randf_range(0.95, 1.1), 0.05)
		for k in range(1, points.size()):
			view.puff(points[k], 12, 10.0, Color("#ffe24a"), 0.13, 0.5, 180.0)
			view.wave(points[k], camera.global_position - points[k], Color("#fff3a0"), 4.0, 0.25)
		Buzz.go(20 + 8 * points.size()))
	game.popped.connect(func(at: Vector3, color: int) -> void:
		_say("hero_firework", -5.0, randf_range(0.9, 1.2), 0.07)
		var one := HeroView.SPARKS[color % HeroView.SPARKS.size()]
		view.puff(at, 34, 17.0, one, 0.22, 1.0, 180.0)
		view.puff(at, 16, 9.0, one.lightened(0.6), 0.16, 1.1, 180.0)
		view.wave(at, camera.global_position - at, one.lightened(0.4), 9.0, 0.4)
		if at.distance_to(game.body.at) < 50.0:
			Buzz.go(20))
	game.flopped.connect(func(at: Vector3) -> void:
		_say("belly_flop", -2.0, 0.9, 0.05)
		_say("splash", -6.0, 0.9, 0.05)
		view.puff(at, 34, 13.0, Color("#bfeaff"), 0.28, 0.9, 85.0)
		view.puff(at, 14, 9.0, Color("#ff9af0"), 0.18, 0.7, 180.0)
		view.wave(at, Vector3.UP, Color.WHITE, 11.0, 0.45)
		if at.distance_to(game.body.at) < 60.0:
			Buzz.go(45))


func _listen_deeds() -> void:
	var deeds := game.deeds
	deeds.taken.connect(func(deed: HeroDeeds.Deed) -> void:
		view.folk.hearts(deed.at)
		_say("hero_meow" if deed.kind == "kitten" else "plop", -5.0)
		Buzz.go(20))
	deeds.done.connect(_on_help)
	deeds.flame_out.connect(func(at: Vector3) -> void:
		_say("hero_hiss", -6.0, randf_range(0.9, 1.15), 0.08)
		view.puff(at + Vector3(0, 1.0, 0), 16, 6.0, Color("#eef4f8"), 0.34, 0.9, 40.0))
	deeds.blocked.connect(func(who: HeroDeeds.Rascal) -> void:
		view.folk.drop(who)
		_say("hero_bonk", -7.0, 0.8)
		view.puff(who.middle(), 14, 7.0, Color("#c48b4e"), 0.16, 0.8)
		Buzz.go(25))
	deeds.beaten.connect(func(who: HeroDeeds.Rascal, _how: String) -> void:
		view.folk.drop(who)
		Sounds.play(self, "hero_bonk", -3.0, randf_range(0.95, 1.1))
		view.puff(who.middle(), 24, 9.0, Color.WHITE, 0.2, 0.8)
		view.puff(who.middle(), 12, 8.0, HeroView.GOLD, 0.14, 0.9)
		view.wave(who.middle(), Vector3.UP, Color("#fff0a0"), 6.0, 0.4)
		_earn(HeroBook.RASCAL_COINS, who.middle())
		Buzz.go(35))
	deeds.left.connect(func(who: HeroDeeds.Rascal) -> void:
		view.puff(who.middle(), 12, 5.0, Color.WHITE, 0.22, 0.6))
	deeds.threw.connect(func(from: Vector3) -> void:
		if from.distance_to(game.body.at) < 60.0:
			_say("hugs_throw", -9.0, 1.0, 0.1))
	deeds.splat.connect(func(at: Vector3, on_hero: bool) -> void:
		if at.distance_to(game.body.at) < 60.0:
			view.puff(at, 14 if on_hero else 7, 5.0, Color.WHITE, 0.17, 0.6)
			_say("snow_pop", -8.0 if on_hero else -16.0, 1.1, 0.08))
	game.poured.connect(func(from: Vector3, to: Vector3) -> void:
		view.surf.pour(from, to)
		var tween := create_tween()
		tween.tween_interval(0.12)
		tween.tween_callback(func() -> void:
			view.puff(to, 30, 10.0, Color("#bff3f5"), 0.20, 0.8, 80.0)
			view.wave(to, to - from, Color.WHITE, 5.0, 0.4)))
	game.stung.connect(func(at: Vector3, what: String) -> void:
		if what != "coin":
			view.puff(at, 10, 6.0, Color("#ffd93d"), 0.12, 0.5))


func _on_help(deed: HeroDeeds.Deed) -> void:
	var at := deed.goal if deed.goal != Vector3.INF else view.actor.middle()
	view.folk.hearts(at + Vector3(0, 1.0, 0))
	view.wave(at + Vector3(0, 0.4, 0), Vector3.UP, HeroFolk.LOVE, 9.0, 0.7)
	Sounds.play(self, "hero_help", -3.0)
	if deed.kind == "kitten":
		_say("hero_meow", -6.0, 1.15)
	hud.shout("HERO_HELP" if deed.kind != "gang" else "HERO_GANG", Color("#ffb3cd"), 0.3)
	_earn(HeroBook.HELP_COINS * (3 if deed.big else 1), view.actor.middle())
	Buzz.go(40)
	_thank(0)
	_fame("gang" if deed.kind == "gang" else "help")
	bank()


# --- fame ---

## Stars of fame for something nice, out of the hero.
func _fame(what: String) -> void:
	var count := Save.add_hero_fame(what)
	hud.stars_from(_screen(view.actor.middle()), count)
	_medals = maxf(_medals, 2.4)
	if count > 1:
		view.glory.celebrate(game.body.at, Vector3(sin(around), 0, cos(around)), 7 if what == "foe" else 4)


## The city shows who its hero is.
func _proud() -> void:
	view.glory.refresh(int(Save.hero.medal), game.body.hero, favourite)


## A new badge is shown when nothing else is going on.
func _medal(delta: float) -> void:
	_medals -= delta
	if _medals > 0.0 or _new != "" or _foe_film != "" or hud.busy():
		return
	_medals = 0.5
	var gives := Save.next_hero_medal()
	if gives.is_empty():
		return
	_medals = 6.0
	view.trail.set_kind(Save.hero.trail)
	_proud()
	hud.promote(gives)
	Sounds.play(self, "sea_rank", -2.0)
	Buzz.go(50)
	view.puff(view.actor.middle(), 30, 10.0, HeroView.GOLD, 0.16, 1.0, 180.0)
	view.glory.celebrate(game.body.at, Vector3(sin(around), 0, cos(around)), 6)
	if gives.has("coins"):
		var tween := create_tween()
		tween.tween_interval(2.0)
		tween.tween_callback(func() -> void:
			Save.add_coins(int(gives.coins))
			Save.progress("coins", int(gives.coins))
			hud.coins_from(get_viewport().get_visible_rect().size * Vector2(0.5, 0.28) + Vector2(115, 0), int(gives.coins)))


## So many hearts more; perhaps a new hero comes for them.
func _thank(more: int) -> void:
	var before: int = Save.hero.helps
	game.deeds.helps += more
	Save.hero.helps = game.deeds.helps
	hud.show_helps(game.deeds.helps)
	for hero in HeroBook.ORDER:
		var need := int(HeroBook.HEROES[hero].get("helps", 0))
		if need > before and need <= game.deeds.helps:
			_new = hero
			_rest = 1.6


func _ring_shine(number: int) -> void:
	var course := game.course
	if course < 0:
		return
	var at: Array = game.rings[course][number]
	view.wave(at[0], at[1], Color("#fff0a0"), 11.0, 0.4, 0.1)


func _on_fish(name: String) -> void:
	view.fish_taken(name)
	Save.hero.found.append(name)
	_earn(HeroBook.FISH_COINS, game.fish[name])
	_fame("fish")
	Sounds.play(self, "hero_fish", -4.0)
	Buzz.go(40)
	var found := game.found.size()
	hud.show_fish(found)
	hud.shout("HERO_FISH", HeroView.GOLD)
	for hero in HeroBook.ORDER:
		if int(HeroBook.HEROES[hero].get("fish", 0)) == found:
			_new = hero
			_rest = 1.1
	if found == HeroBook.FISH.size():
		hud.shout("HERO_ALL", HeroView.GOLD)
		Sounds.play(self, "hero_new", -4.0)
		_earn(200, game.fish[name])
	bank()


func _on_course_over(course: int, stars: int, _seconds: float) -> void:
	if stars == 0:
		return
	var id: String = HeroBook.COURSES[course].id
	hud.show_stars(stars)
	Sounds.play(self, "fanfare" if stars == 3 else "success", -6.0)
	_earn(HeroBook.RING_COINS[stars - 1], view.actor.middle())
	_fame("rings")
	Save.hero.stars[id] = maxi(int(Save.hero.stars.get(id, 0)), stars)
	view.puff(view.actor.middle(), 30, 10.0, HeroView.GOLD, 0.16, 1.0, 180.0)
	bank()


func _on_body(what: String, data: Variant) -> void:
	var body := game.body
	var middle := view.actor.middle()
	var color: Color = HeroBook.HEROES[body.hero].trail
	match what:
		"take_off":
			Sounds.play(self, "hero_up", -5.0, 1.0 if body.hero == "captain" else 0.8 if body.hero == "wave" else 1.2)
			view.puff(body.at, 20, 7.0, Color.WHITE, 0.20, 0.7)
			view.wave(body.at + Vector3(0, 0.3, 0), Vector3.UP, Color.WHITE, 6.0)
			Buzz.go(20)
		"shift":
			Sounds.play(self, "robot_shift", -2.0)
			view.puff(middle, 18, 8.0, Color.WHITE, 0.24, 0.6, 180.0)
			view.puff(middle, 12, 9.0, Color("#ffd23c"), 0.10, 0.5, 180.0)
			view.wave(middle, Vector3.UP, Color("#6fe6ff"), 7.0, 0.4)
			if data and body.winged():
				Sounds.play(self, "hero_up", -6.0, 0.8)
			Buzz.go(40)
		"thrust":
			Sounds.play(self, "robot_rocket", -3.0, 0.7)
			view.puff(body.at, 34, 15.0, Color.WHITE, 0.6, 0.9, 85.0)
			view.puff(body.at, 14, 12.0, Color("#8ff4ff"), 0.4, 0.6, 80.0)
			view.wave(body.at + Vector3(0, 0.5, 0), Vector3.UP, Color("#8ff4ff"), 14.0, 0.45)
			Buzz.go(45)
		"beam":
			if view.actor.robot:
				view.actor.robot.call("strike", "beam")
			Sounds.play(self, "mech_beam", -1.0)
			view.wave(body.at + Vector3(0, 15.6, 0) + body.front() * 3.5, body.front(), HeroView.GOLD, 6.0, 0.3)
			Buzz.go(70)
		"jump":
			Sounds.play(self, "hero_up", -8.0, 0.75)
			_say("robot_step", -5.0, 0.8)
			if body.way() == "stomp":
				view.puff(body.at, 16, 10.0, Color.WHITE, 0.28, 0.6)
				view.wave(body.at + Vector3(0, 0.3, 0), Vector3.UP, Color.WHITE, 8.0, 0.4)
			view.puff(body.at, 16, 7.0, Color.WHITE, 0.22, 0.6)
			Buzz.go(20)
		"leap", "dive":
			Sounds.play(self, "robot_roar", -5.0, randf_range(0.95, 1.1))
			if view.actor.robot:
				view.actor.robot.call("roar")
			Buzz.go(25)
		"pound":
			if view.actor.robot:
				view.actor.robot.call("slam")
			Sounds.play(self, "robot_stomp", -1.0 if body.robot != "" else -5.0, randf_range(0.94, 1.06) * (1.0 if body.robot != "" else 1.2))
			var out := body.wall if body.state == "wall" else Vector3.UP
			var from := body.at + out * 0.4 + body.front() * (1.6 if out == Vector3.UP else 0.0)
			view.puff(from, 40, 15.0, Color.WHITE, 0.34, 0.9, 85.0)
			view.puff(from, 16, 12.0, Color("#ffb35c"), 0.16, 0.6, 80.0)
			view.wave(from, out, Color.WHITE, HeroGame.POUND + 4.0, 0.55)
			view.wave(from + out * 0.3, out, Color("#ffb35c"), HeroGame.POUND, 0.42)
			view.wave(from + out * 0.6, out, Color("#ff7a5c"), HeroGame.POUND * 0.6, 0.35)
			if body.giant():
				Sounds.play(self, "mech_step", 0.0, 0.7)
				_crater(body.at, 2.0)
				view.wave(from, out, Color.WHITE, 24.0, 0.6)
			Buzz.go(80)
		"charge":
			if view.actor.robot:
				view.actor.robot.call("roar")
			Sounds.play(self, "robot_snort", -3.0, randf_range(0.95, 1.08))
			view.puff(body.at, 24, 10.0, Color.WHITE, 0.3, 0.7)
			view.puff(body.at, 10, 9.0, Color("#b59a80"), 0.2, 0.7)
			view.wave(body.at + Vector3(0, 1.4, 0) + body.front() * 2.0, body.front(), Color.WHITE, 7.0, 0.35)
			Buzz.go(35)
		"ram":
			Sounds.play(self, "robot_ram", -1.0, randf_range(0.95, 1.08))
			view.puff(middle + body.front() * 1.4, 26, 13.0, Color.WHITE, 0.34, 0.8, 180.0)
			view.puff(middle + body.front() * 1.4, 14, 13.0, Color("#ffd23c"), 0.14, 0.5, 180.0)
			view.wave(middle + body.front() * 1.2, body.front(), Color("#fff0b0"), 11.0, 0.4)
			Buzz.go(70)
		"breach":
			if view.actor.robot:
				view.actor.robot.call("twirl" if not data and body.time > 0.0 and randf() < 0.5 else "roar")
			Sounds.play(self, "hero_up", -6.0, 0.85)
			_say("robot_shark", -8.0, randf_range(1.0, 1.15), 1.2)
			if data:
				_say("splash", -3.0, 0.85)
				view.puff(body.at, 40, 14.0, Color("#bfeaff"), 0.28, 1.0, 55.0)
			view.puff(body.at, 18, 9.0, Color("#bfeaff") if data else Color.WHITE, 0.26, 0.7)
			view.wave(body.at + Vector3(0, 0.3, 0), Vector3.UP, Color("#8ff0ea"), 9.0, 0.45)
			Buzz.go(25)
		"lunge":
			Sounds.play(self, "robot_shark", -4.0, randf_range(1.05, 1.2))
			view.puff(middle - body.front() * 2.0, 18, 9.0, Color.WHITE, 0.26, 0.5, 180.0)
			view.wave(middle, body.speed if body.speed.length() > 1.0 else body.front(), Color("#8ff0ea"), 8.0, 0.35)
			Buzz.go(20)
		"bite":
			if view.actor.robot:
				view.actor.robot.call("bite")
			Sounds.play(self, "robot_chomp", -1.0, randf_range(0.95, 1.08))
			var teeth := middle + body.front() * 3.0
			view.puff(teeth, 22, 13.0, Color.WHITE, 0.3, 0.6, 180.0)
			view.puff(teeth, 12, 13.0, Color("#ffd23c"), 0.14, 0.5, 180.0)
			view.wave(teeth, camera.global_position - teeth, Color("#fff0b0"), 8.0, 0.3)
			Buzz.go(55)
		"cushion":
			if view.actor.robot:
				view.actor.robot.call("land", 14.0)
			Sounds.play(self, "robot_cushion", -2.0, randf_range(0.95, 1.06))
			var under: Vector3 = data
			view.puff(under, 36, 15.0, Color("#bfeaff") if under.y < HeroCity.SEA + 0.5 else Color.WHITE, 0.32, 0.8, 85.0)
			view.wave(under + Vector3(0, 0.4, 0), Vector3.UP, Color.WHITE, 13.0, 0.5)
			view.wave(under + Vector3(0, 0.7, 0), Vector3.UP, Color("#8ff0ea"), 9.0, 0.4)
			Buzz.go(45)
		"tide":
			if view.actor.robot:
				view.actor.robot.fire()
			Sounds.play(self, "robot_surge", -1.0, randf_range(0.95, 1.06))
			view.puff(body.at + body.front() * 3.5 + Vector3(0, 0.6, 0), 30, 13.0, Color("#bfeaff"), 0.3, 0.8, 70.0)
			view.wave(body.at + Vector3(0, 0.5, 0), Vector3.UP, Color("#8fdcff"), 10.0, 0.45)
			Buzz.go(45)
		"pounce":
			if view.actor.robot:
				view.actor.robot.call("roar" if int(data) != 2 else "twirl")
			Sounds.play(self, "hero_up", -6.0, 0.9 + 0.12 * int(data))
			if int(data) != 2:
				_say("robot_tiger", -7.0, randf_range(1.05, 1.2), 0.9)
			view.puff(body.at, 18, 9.0, Color.WHITE, 0.26, 0.6)
			view.puff(middle, 10, 9.0, Color("#ffc35c"), 0.14, 0.4, 180.0)
			view.wave(middle, body.speed, Color("#ffb35c"), 7.0, 0.35)
			Buzz.go(25)
		"flip":
			if view.actor.robot:
				view.actor.robot.call("twirl")
			Sounds.play(self, "robot_bike_jump", -3.0, randf_range(0.95, 1.08))
			view.puff(body.at, 20, 10.0, Color.WHITE, 0.26, 0.6)
			view.wave(body.at + Vector3(0, 0.3, 0), Vector3.UP, Color("#ffb35c"), 8.0, 0.4)
			Buzz.go(30)
		"blades", "slash":
			if view.actor.robot:
				view.actor.robot.fire()
			Sounds.play(self, "robot_blades", -2.0, randf_range(0.95, 1.06) * (1.0 if what == "blades" else 0.85))
			var way: Vector3 = data
			view.puff(middle + way * 2.0, 14, 9.0, Color("#ffc35c"), 0.16, 0.4, 70.0, way)
			view.wave(middle + way * 2.0, way, Color("#ffd98a"), 5.0, 0.3)
			Buzz.go(30)
		"stamp":
			if view.actor.robot:
				view.actor.robot.call("stamp")
			_say("robot_snort", -7.0, 1.25, 0.1)
			get_tree().create_timer(0.16, false).timeout.connect(func() -> void:
				Sounds.play(self, "robot_stomp", -2.0, 1.1)
				view.wave(game.body.at + Vector3(0, 0.4, 0), Vector3.UP, Color.WHITE, 9.0, 0.4)
				Buzz.go(55))
		"dig":
			Sounds.play(self, "robot_erupt", -4.0, 1.2)
			if view.actor.robot:
				view.actor.robot.call("twirl")
			_burst_ground(body.at)
			Buzz.go(45)
		"earth":
			view.heap(body.at - body.front() * 3.0, 0.66, 1.3)
			view.puff(body.at + body.front() * 1.5 + Vector3(0, 0.6, 0), 4, 8.0, Color("#b59a80"), 0.2, 0.6)
			view.puff(body.at + Vector3(0, 0.6, 0), 3, 7.0, Color.WHITE, 0.26, 0.6)
			Buzz.go(8)
		"erupt":
			Sounds.play(self, "robot_erupt", -1.0, randf_range(0.95, 1.05))
			if view.actor.robot:
				view.actor.robot.call("twirl")
			_burst_ground(body.at)
			view.wave(body.at + Vector3(0, 0.5, 0), Vector3.UP, Color("#ffb35c"), 11.0, 0.45)
			Buzz.go(75)
		"cannon":
			if view.actor.robot:
				view.actor.robot.fire()
			Sounds.play(self, "robot_cannon", -1.0, randf_range(0.95, 1.06))
			var muzzle := body.at + Vector3(0, 2.4, 0) + (data as Vector3) * 3.4
			view.puff(muzzle, 14, 9.0, Color("#ffd23c"), 0.24, 0.3, 50.0, data)
			view.puff(muzzle, 16, 6.0, Color.WHITE, 0.4, 0.7, 70.0, data)
			view.wave(muzzle, data, Color("#fff0b0"), 4.5, 0.25)
			Buzz.go(55)
		"nitro":
			if view.actor.robot:
				view.actor.robot.call("twirl")
			Sounds.play(self, "robot_nitro", -3.0)
			view.puff(body.at - body.front() * 3.5 + Vector3(0, 0.6, 0), 22, 9.0, Color("#ffb35c"), 0.24, 0.5, 60.0)
			view.puff(body.at - body.front() * 3.5, 16, 7.0, Color.WHITE, 0.34, 0.7, 60.0)
			Buzz.go(35)
		"snowballs":
			if view.actor.robot:
				view.actor.robot.fire()
			Sounds.play(self, "robot_throw", -3.0)
			view.puff(body.at + Vector3(0, 3.0, 0) - body.front() * 1.5, 14, 6.0, Color.WHITE, 0.24, 0.5)
			Buzz.go(25)
		"roll":
			if view.actor.robot:
				view.actor.robot.call("twirl")
			Sounds.play(self, "hero_up", -5.0, 0.9)
			view.wave(middle, body.speed, Color("#6fe6ff"), 7.0, 0.4)
			Buzz.go(20)
		"rockets":
			if view.actor.robot:
				view.actor.robot.fire()
			Sounds.play(self, "robot_rocket", -3.0)
			Buzz.go(25)
		"swoop":
			_say("hero_up", -9.0, 1.35)
			view.puff(body.at, 12, 5.0, Color.WHITE, 0.16, 0.5)
		"land":
			var hard := float(data)
			view.actor.land(hard)
			if body.robot != "" and view.actor.robot and hard > 6.0:
				view.actor.robot.call("land", hard)
				if not body.way() in ["glide", "hover"]:
					_say("robot_step", -3.0, 0.7, 0.2)
				if hard > 20.0:
					_say("robot_land", -7.0, 1.1, 0.4)
			if hard > 9.0:
				_say("hero_land", clampf(-16.0 + hard * 0.35, -14.0, -3.0), randf_range(0.95, 1.08), 0.15)
				view.puff(body.at, int(clampf(hard * 0.8, 8.0, 30.0)), 4.0 + hard * 0.12, Color.WHITE, 0.18, 0.7)
				if hard > 20.0:
					view.wave(body.at + Vector3(0, 0.25, 0), Vector3.UP, Color.WHITE, clampf(hard * 0.25, 5.0, 11.0))
					Buzz.go(30)
		"bounce":
			_say("boing", -4.0)
			view.wave(body.at + Vector3(0, 0.6, 0), Vector3.UP, Color("#ffd23c"), 6.0)
		"splash":
			_say("splash", -5.0)
			view.puff(body.at, 26, 9.0, Color("#bfeaff"), 0.20, 0.9, 50.0)
			view.wave(Vector3(body.at.x, HeroCity.SEA + 0.15, body.at.z), Vector3.UP, Color.WHITE, 8.0, 0.7)
		"spray":
			view.puff(Vector3(body.at.x, HeroCity.SEA + 0.1, body.at.z), 7, 6.0, Color("#d5f2ff"), 0.15, 0.5)
		"rope":
			_say("hero_rope", -5.0, randf_range(0.95, 1.12), 0.1)
			Buzz.go(12)
		"unrope":
			_say("hero_up", -13.0, 1.5)
			view.actor.flash(1.0)
		"dash":
			Sounds.play(self, "hero_boom", -6.0, 1.15)
			view.wave(middle, body.speed, color, 7.0, 0.4)
			Buzz.go(25)
		"zip":
			Sounds.play(self, "hero_rope", -3.0, 0.9)
			view.wave(middle, body.speed, color, 4.0, 0.35)
			Buzz.go(20)
		"frost":
			Sounds.play(self, "hero_frost", -4.0)
			var to: Vector3 = data
			view.breath(game.aim if game.aim != Vector3.INF else to)
			Buzz.go(25)
		"bees":
			Sounds.play(self, "hero_bees", -3.0)
			view.puff(middle + Vector3(0, 1, 0), 16, 8.0, Color("#ffd93d"), 0.12, 0.5)
			Buzz.go(20)
		"water":
			Sounds.play(self, "hero_jet", -3.0)
			Buzz.go(25)
		"wall":
			_say("snow_step", -6.0, 1.0, 0.2)
			view.puff(middle + body.wall * -0.6, 8, 4.0, Color.WHITE, 0.13, 0.4)
		"bump":
			_say("snow_step", -8.0, 0.8, 0.2)
		"wind":
			_say("rise", -9.0, 1.0, 1.0)
		"zoom":
			Sounds.play(self, "hero_zoom", -4.0, randf_range(0.95, 1.1))
			view.actor.flash(1.6)
			view.puff(body.at, 26, 11.0, Color.WHITE, 0.22, 0.6, 70.0, -body.front() + Vector3.UP * 0.5)
			view.puff(middle, 14, 9.0, Color("#ffe24a"), 0.12, 0.5, 180.0)
			view.wave(middle, body.front(), Color("#ffe24a"), 6.0, 0.35)
			Buzz.go(30)
		"hop":
			_say("hero_up", -9.0, 1.3, 0.1)
			view.puff(body.at, 10, 6.0, Color.WHITE, 0.17, 0.5)
		"spring":
			var strong: float = data
			_say("hero_bounce", -4.0, clampf(1.5 - strong * 0.015, 0.7, 1.1), 0.05)
			if strong > 32.0:
				view.actor.tumble()
			view.actor.land(strong * 0.5)
			view.puff(body.at, 12 + int(strong * 0.4), 5.0 + strong * 0.15, Color.WHITE, 0.24, 0.7)
			view.wave(body.at + Vector3(0, 0.3, 0), Vector3.UP, Color.WHITE, 3.0 + strong * 0.14, 0.4)
			Buzz.go(15 + int(strong * 0.5))
		"flop":
			Sounds.play(self, "hero_up", -7.0, 0.6)
			view.wave(middle, Vector3.UP, Color.WHITE, 5.0, 0.3)
		"burst":
			Sounds.play(self, "robot_rocket", -7.0, 1.25)
			view.actor.whirl()
			view.puff(middle - body.ahead(), 18, 11.0, Color("#8ff4ff"), 0.2, 0.5, 40.0, -body.ahead())
			view.wave(middle, body.ahead(), Color("#8ff4ff"), 6.0, 0.35)
			Buzz.go(25)
		"flap":
			_say("hero_flap", -5.0, randf_range(0.92, 1.1), 0.1)
			view.actor.flap()
			view.puff(middle + Vector3(0, -0.6, 0), 6, 7.0, Color("#dfe9ff"), 0.17, 0.5, 60.0, Vector3.DOWN)
			Buzz.go(10)
		"portal_in":
			_say("hero_portal", -6.0, randf_range(0.95, 1.15), 0.1)
			view.portal(middle, body.target - body.at, 1.9, 0.12)
			view.puff(middle, 12, 7.0, Color("#ff9af0"), 0.14, 0.5, 180.0)
			Buzz.go(15)
		"portal_out":
			view.portal(middle - body.front() * 0.5, body.front(), 1.9, 0.16)
			view.puff(middle, 14, 8.0, Color("#8fe8ff"), 0.14, 0.6, 180.0)
			view.puff(middle, 8, 6.0, HeroView.GOLD, 0.13, 0.6, 180.0)
		"boulder":
			Sounds.play(self, "hero_up", -6.0, 0.7)
			view.puff(middle + Vector3(0, 1.0, 0), 16, 8.0, Color.WHITE, 0.24, 0.5, 180.0)
			Buzz.go(25)
		"fireworks":
			Sounds.play(self, "robot_rocket", -4.0, 1.1)
			view.puff(middle + Vector3(0, 0.6, 0), 14, 6.0, Color("#fff3c0"), 0.09, 0.4, 180.0)
			Buzz.go(25)
		"boomerang":
			Sounds.play(self, "hero_boomerang", -3.0)
			Buzz.go(15)
		"trick":
			_say("hero_portal", -4.0, 0.8, 0.1)
			view.puff(middle + Vector3(0, 1.0, 0), 14, 7.0, Color("#ff9af0"), 0.14, 0.6, 180.0)
			Buzz.go(15)


## Down and up again at once.
func _power() -> void:
	_press_power()
	_release_power()


func _press_power() -> void:
	if state == "play":
		game.might.press(game, _look())


func _release_power() -> void:
	if state != "play":
		game.might.drop()
		return
	var mighty := game.might.streaming or game.might.charge >= HeroMight.LEAST
	game.might.release(game, _look())
	if game.body.robot != "":
		return
	if mighty:
		_learned()
	elif int(Save.hero.held) < HELD and _calm.get("hold", 0.0) <= 0.0:
		_calm["hold"] = 14.0
		hud.shout("HERO_HOLD", HeroView.GOLD, 0.3)


## Who has held the button a few times need not be told any more.
func _learned() -> void:
	if int(Save.hero.held) < HELD:
		Save.hero.held += 1


## For a moment the world holds its breath.
func _breathless(seconds: float) -> void:
	if _slow <= -1.0 and state == "play":
		_slow = seconds


# --- every frame ---

func _look() -> Vector3:
	# a little higher than the line of the camera: one looks over the hero
	return (-camera.global_basis.z + Vector3(0, 0.10, 0)).normalized()


func _turn_view(by: Vector2) -> void:
	around = wrapf(around - by.x * 3.4, -PI, PI)
	var free := game.body.state in ["fly", "slide", "swing", "soar"] or game.body.way() == "portal" or game.body.jets > 0.0  # there the eye is the way one goes
	steep = clampf(steep + by.y * (2.7 if free else 2.2), -1.2 if free else -0.75, 1.2)


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_slow = maxf(-2.0, _slow - delta)
	if _slow > 0.0 and state == "play":
		delta *= 0.22
	for clip in _calm:
		_calm[clip] = maxf(0.0, _calm[clip] - delta)
	_tune_time = maxf(0.0, _tune_time - delta)
	if state == "film" and is_instance_valid(_film):
		_film.step(delta)
	elif state != "card":
		_play(delta)
	if state != "film":
		_see(delta)
	view.show_at(delta, camera.global_position)
	if state != "film":
		view.actor.seen_from(camera.global_position)
	town.follow(camera.global_position)
	_sound(delta)
	if state == "play":
		_screen_things(delta)


func _play(delta: float) -> void:
	var body := game.body
	var pad := hud.pad
	if state == "play":
		# up on the stick = away from the eye
		var way := Vector2(sin(around), cos(around))
		var right := Vector2(-way.y, way.x)
		body.wish = (way * -pad.stick.y + right * pad.stick.x).limit_length(1.0)
		body.hold = pad.holding
		body.down = pad.down
		body.look_along(around, steep)
		game.gaze = _look()
	game.step(delta)
	if state == "play" and _with != "" and body.state == "ground" and hud.pad.visible:
		var id := _with
		_with = ""
		_call(id, true)
		if state == "film":
			return
	if state == "play":
		_pick_song()
		_medal(delta)
		if _foe_film != "":
			_begin_foe_film()
			return
		if body.giant():
			if body.jets > 0.0 and Engine.get_process_frames() % 4 == 0:
				for x: float in [-2.1, 2.1]:
					view.puff(body.at + Vector3(0, 9.5, 0) - body.front() * 2.7 + body.front().cross(Vector3.UP) * x, 2, 4.0, Color.WHITE, 0.6, 0.5, 30.0, Vector3.DOWN)
		elif body.robot != "" and not body.machine:
			_steps += body.fast() * delta if body.state in ["ground", "wall"] else 0.0
			if _steps > (3.6 if body.way() in ["stomp", "charge"] else 2.6):
				_steps = 0.0
				if body.way() == "glide":  # it touches nothing: only the snow flies
					view.puff(body.at + Vector3(0, 0.3, 0), 3, 3.0, Color.WHITE, 0.18, 0.5)
				elif body.way() == "prowl":
					_say("robot_step", -11.0, randf_range(0.95, 1.15), 0.05)
					view.puff(body.at, 4, 4.0, Color.WHITE, 0.18, 0.4)
				elif body.way() in ["stomp", "charge"]:
					_say("robot_step", -8.0, randf_range(0.62, 0.78), 0.05)
					view.puff(body.at, 5, 4.0, Color.WHITE, 0.2, 0.5)
				else:
					_say("robot_step", -13.0, randf_range(0.9, 1.25), 0.05)
		elif body.rolls():
			_steps += body.fast() * delta if body.state == "ground" else 0.0
			if _steps > 2.4:  # snow from under the wheels, a cloud of it in a bend
				_steps = 0.0
				var back := body.at - body.front() * 3.0
				var wet := body.at.y < HeroCity.SEA + 0.5
				view.puff(back, (8 if wet else 4) + int(absf(body.lean) * 8.0), (5.0 if wet else 3.0) + body.fast() * 0.05, Color("#d5f2ff") if wet else Color.WHITE, 0.24, 0.6, 60.0)
				if wet:
					for side: float in [-1.0, 1.0]:
						view.puff(body.at + body.front() * 2.0 + body.front().cross(Vector3.UP) * side * 2.0, 3, 6.0, Color.WHITE, 0.2, 0.5, 40.0, body.front().cross(Vector3.UP) * side + Vector3.UP * 0.6)
		elif body.state == "ground" and body.hero == "bolt" and body.fast() > 22.0:
			_steps += body.fast() * delta
			if _steps > 2.2:
				_steps = 0.0
				var wet := body.at.y < HeroCity.SEA + 0.5
				view.puff(body.at - body.front() * 0.5, 7 if wet else 3, 6.0 if wet else 3.5, Color("#d5f2ff") if wet else Color.WHITE, 0.19, 0.5)
				if randf() < 0.5:
					view.puff(view.actor.middle(), 2, 4.0, Color("#ffe24a"), 0.1, 0.4, 180.0)
		elif body.state == "ground" and body.hero == "magic":  # it touches nothing
			_steps += body.fast() * delta
			if _steps > 2.0:
				_steps = 0.0
				view.puff(body.at + Vector3(0, 0.2, 0), 2, 1.5, [Color("#ff9af0"), HeroView.GOLD][randi() % 2], 0.12, 0.7, 180.0)
		elif body.state == "ground" and body.fast() > 6.0:
			_steps += body.fast() * delta
			if _steps > (3.6 if body.hero == "bugs" else 2.7):
				_steps = 0.0
				_say("snow_step", -17.0, randf_range(0.9, 1.2))
		for car in game.traffic.beeps:
			if car.at.distance_to(body.at) < 40.0:
				_say("hero_beep", -9.0, 0.7 if car.kind in ["bus", "tram", "firetruck"] else randf_range(0.95, 1.15), 0.5)
		if _new == "" and body.robot == "" and body.state == "ground" and game.calling == "" and not Save.hero.calls.has(HeroBook.MECH) and game.gems.size() >= int(HeroBook.ROBOTS[HeroBook.MECH].crystals):
			_new = HeroBook.MECH
			_rest = maxf(_rest, 2.0)
		if _new != "" and state == "play":
			_rest -= delta
			if _rest <= 0.0:
				state = "card"
				body.wish = Vector2.ZERO
				body.hold = false
				hud.show_new(_new)
				Sounds.play(self, "hero_new", -3.0)
				Buzz.go(60)


## The street flies to pieces.
func _burst_ground(at: Vector3) -> void:
	if at.y < 3.0 and HeroCity.land(at.x, at.z) > HeroCity.SEA:
		view.heap(at, 1.25, 1.5)
	view.puff(at + Vector3(0, 0.5, 0), 26, 15.0, Color.WHITE, 0.36, 0.9, 80.0)
	view.puff(at + Vector3(0, 0.5, 0), 22, 16.0, Color("#b59a80"), 0.26, 1.0, 75.0)
	view.puff(at + Vector3(0, 0.5, 0), 12, 13.0, Color("#8792ab"), 0.3, 0.9, 75.0)
	view.wave(at + Vector3(0, 0.3, 0), Vector3.UP, Color.WHITE, 13.0, 0.5)


## A house would stand between the eye and the mech.
func _hidden(slope: float, far: float) -> bool:
	var eye := _focus - Vector3(sin(around) * cos(slope), -sin(slope), cos(around) * cos(slope)) * far
	return not game.city.ray(_focus, eye).is_empty() or not game.city.ray(_focus - Vector3(0, 7.0, 0), eye).is_empty()


func _see(delta: float) -> void:
	var body := game.body
	var fast := body.fast()
	if state == "choose":
		around = lerp_angle(around, body.turn + PI + 0.42, 1.0 - exp(-3.0 * delta))
		steep = 0.10
	elif hud.pad.idle > 1.3 and state == "play":
		var follow := clampf(fast / 22.0, 0.0, 1.0) * (0.5 if body.state == "wall" else 1.0)
		if body.state != "wall":
			around = lerp_angle(around, body.turn, 1.0 - exp(-2.3 * follow * delta))
		if body.state in ["fly", "slide", "soar"] or body.jets > 0.0 or body.way() == "portal" and body.in_air():
			# the way one flies stays as it was set; only low over the ground and under the sky it levels out
			var low := body.at.y - maxf(game.city.ground(body.at.x, body.at.z, body.at.y + 1.0), HeroCity.SEA)
			if low < 2.0 and body.rise < 0.0 and not body.down or body.at.y > HeroBook.ROOF - 2.0 and body.rise > 0.0:
				steep = lerpf(steep, HeroBody.LEVEL, 1.0 - exp(-2.5 * delta))
		elif body.way() == "swing" and body.state in ["swing", "air"]:
			steep = lerpf(steep, HeroBody.LEVEL, 1.0 - exp(-0.35 * delta))
		else:
			var want := 0.17
			var foe := game.villains.now
			if foe and fast < 8.0 and foe.state != "come" and foe.at.distance_to(body.at) < 75.0 and body.state in ["ground", "air"]:
				# who stands still sees the great foe
				around = lerp_angle(around, atan2(foe.at.x - body.at.x, foe.at.z - body.at.z) + (0.2 if body.giant() else 0.0), 1.0 - exp(-1.6 * delta))
				want = 0.02 if not foe.flies() else -0.12
			if body.in_air() and fast > 8.0:
				want = clampf(0.17 - body.speed.y / maxf(fast, 1.0) * 0.42, -0.25, 0.55)
			steep = lerpf(steep, want, 1.0 - exp(-1.9 * maxf(follow, 0.25) * delta))
	var nod := clampf(-body.speed.y / maxf(fast, 12.0) * 0.28, -0.2, 0.25) if body.way() == "swing" and body.state in ["swing", "air"] and state == "play" else 0.0
	_nod = lerpf(_nod, nod, 1.0 - exp(-4.0 * delta))
	var steep := clampf(self.steep + _nod, -1.25, 1.25)
	var dir := Vector3(sin(around) * cos(steep), -sin(steep), cos(around) * cos(steep))
	var far := (FAR + (1.6 if body.hero in ["bugs", "wave", "bolt", "puff", "night"] else 0.0)) if state != "choose" else 6.4 if body.hero == "bugs" else 4.6
	if body.robot != "":
		far = 34.0 if body.giant() else 12.5 if body.machine else 11.0
	far += smoothstep(24.0, 60.0, fast) * (6.0 if body.giant() else 1.8)
	var focus := body.at + Vector3(0, 18.0 if body.giant() else 3.0 if body.robot != "" else 1.75 if state != "choose" else 1.05, 0)
	if body.giant() and _tower > 0.0:  # over its shoulder: the other giant stands beside it in the picture
		focus += Vector3(-cos(around) * 8.0, 3.0, sin(around) * 8.0) * smoothstep(0.0, 1.0, _tower)
	_focus = focus if delta >= 0.5 or _focus.distance_to(focus) > 30.0 else Vector3(focus.x, lerpf(_focus.y, focus.y, 1.0 - exp(-16.0 * delta)), focus.z)
	# under the houses the eye goes through them as well
	if body.giant():  # among the houses the eye goes up over them, and over its own head when it fights something as great
		var rival := game.villains.now
		var fights := rival != null and not rival.flies() and rival.state != "come" and rival.at.distance_to(body.at) < 110.0 and state == "play"
		_tower = move_toward(_tower, 1.0 if fights else 0.0, delta * 0.8)
		var more := 0.34 * smoothstep(0.0, 1.0, _tower)
		while more < 1.0 and _hidden(steep + more, far + 1.0):
			more += 0.1
		_over = more if delta >= 0.5 else lerpf(_over, more, 1.0 - exp(-5.0 * delta))
		dir = Vector3(sin(around) * cos(steep + _over), -sin(steep + _over), cos(around) * cos(steep + _over))
	var hit: Array = game.city.ray(_focus, _focus - dir * (far + 0.6)) if body.state != "dig" else []
	var room := far
	if hit:
		room = maxf(13.0 if body.giant() else 1.6, (far + 0.6) * float(hit[0]) - 0.6)
	_near = room if delta >= 0.5 else minf(room, lerpf(_near, room, 1.0 - exp(-4.0 * delta)))
	var eye := _focus - dir * _near
	var low := maxf(game.city.ground(eye.x, eye.z, eye.y + 2.0), HeroCity.SEA) + 0.45
	eye.y = maxf(eye.y, low)
	camera.global_position = eye
	camera.look_at(_focus + dir * 5.0 + Vector3(0, 0.25, 0))
	var wide := lerpf(62.0, 82.0, smoothstep(12.0, 62.0, fast)) if state != "choose" else 46.0
	camera.fov = lerpf(camera.fov, wide, 1.0 - exp(-5.0 * delta))
	hud.rush(clampf((fast - (66.0 if body.robot != "" else 34.0)) / 26.0, 0.0, 1.0) if state == "play" else 0.0)


func _sound(delta: float) -> void:
	var fast := game.body.fast() if state == "play" and game.body.in_air() else 0.0
	_wind.volume_db = lerpf(_wind.volume_db, lerpf(-44.0, -12.0, smoothstep(6.0, 55.0, fast)), 1.0 - exp(-6.0 * delta))
	_wind.pitch_scale = lerpf(0.8, 1.35, smoothstep(10.0, 70.0, fast))
	_ice.volume_db = lerpf(_ice.volume_db, -11.0 if game.body.state == "slide" and state == "play" else -60.0, 1.0 - exp(-7.0 * delta))
	var me := game.body
	var hum := state == "play" and me.hero == "bugs" and me.state in ["fly", "air"]
	_buzz.volume_db = lerpf(_buzz.volume_db, -12.0 if hum else -60.0, 1.0 - exp(-(9.0 if hum else 3.0) * delta))
	_buzz.pitch_scale = lerpf(0.9, 1.25, smoothstep(0.0, 36.0, fast))
	var wet := state == "play" and me.state == "surf"
	_water.volume_db = lerpf(_water.volume_db, lerpf(-19.0, -9.0, smoothstep(4.0, 34.0, fast)) if wet else -60.0, 1.0 - exp(-(7.0 if wet else 3.0) * delta))
	var feet := state == "play" and me.way() == "run" and me.state in ["ground", "wall"] and me.fast() > 16.0
	_run.volume_db = lerpf(_run.volume_db, lerpf(-15.0, -7.0, smoothstep(16.0, 62.0, me.fast())) if feet else -60.0, 1.0 - exp(-(9.0 if feet else 5.0) * delta))
	_run.pitch_scale = lerpf(0.8, 1.35, smoothstep(16.0, 66.0, me.fast()))
	var engine := state == "play" and (me.way() == "jet" or me.jets > 0.0 or me.way() == "boost" and me.state == "fly" and me.hold)
	_jet.volume_db = lerpf(_jet.volume_db, lerpf(-17.0, -7.0, smoothstep(10.0, 90.0, fast)) if engine else -60.0, 1.0 - exp(-(7.0 if engine else 4.0) * delta))
	_jet.pitch_scale = lerpf(0.75, 1.3, smoothstep(0.0, 95.0, fast))
	var tracks := state == "play" and me.way() == "drill" and me.state != "dig"
	_tank.volume_db = lerpf(_tank.volume_db, lerpf(-15.0, -8.0, smoothstep(2.0, 50.0, me.fast())) if tracks else -60.0, 1.0 - exp(-(7.0 if tracks else 5.0) * delta))
	_tank.pitch_scale = lerpf(0.8, 1.5, smoothstep(0.0, 76.0, me.fast()))
	var drills := state == "play" and (me.state == "dig" or me.charging() or me.way() == "drill" and (me.hold or me.pound))
	_drill.volume_db = lerpf(_drill.volume_db, (-5.0 if me.state == "dig" else -13.0) if drills else -60.0, 1.0 - exp(-(10.0 if drills else 4.0) * delta))
	_drill.pitch_scale = 0.9 if me.state == "dig" else 1.2
	var floats := state == "play" and me.way() == "hover"
	_hover.volume_db = lerpf(_hover.volume_db, lerpf(-15.0, -8.0, smoothstep(2.0, 60.0, me.fast())) if floats else -60.0, 1.0 - exp(-(7.0 if floats else 4.0) * delta))
	_hover.pitch_scale = lerpf(0.8, 1.4, smoothstep(0.0, 76.0, me.fast()))
	var bikes := state == "play" and me.way() == "ride"
	_bike.volume_db = lerpf(_bike.volume_db, lerpf(-16.0, -8.0, smoothstep(2.0, 70.0, me.fast())) if bikes else -60.0, 1.0 - exp(-(7.0 if bikes else 4.0) * delta))
	_bike.pitch_scale = lerpf(0.65, 1.55, smoothstep(0.0, 90.0, me.fast()))
	var drives := state == "play" and me.way() == "drive"
	_truck.volume_db = lerpf(_truck.volume_db, lerpf(-16.0, -8.0, smoothstep(2.0, 60.0, me.fast())) if drives else -60.0, 1.0 - exp(-(7.0 if drives else 4.0) * delta))
	_truck.pitch_scale = lerpf(0.7, 1.7, smoothstep(0.0, 80.0, me.fast()))
	var limit := 76.0 if me.robot != "" else 50.0
	if me.way() == "run" and state == "play":
		fast = me.fast()
		limit = 58.0
	var quick := (me.state in ["fly", "soar"] or me.way() == "run") and fast > limit
	if quick and not _quick:
		_say("hero_boom", -5.0, 1.0, 1.5)
		view.wave(view.actor.middle(), game.body.speed, Color.WHITE, 9.0, 0.5)
		Buzz.go(30)
	if quick or fast < limit - 6.0:
		_quick = quick


func _screen_things(delta: float) -> void:
	game.look_for(_look())
	var pad := hud.pad
	pad.rest = clampf(game.body.rest, 0.0, 1.0)
	pad.aimed = game.aim != Vector3.INF
	pad.charge = game.might.charge
	pad.streaming = game.might.streaming
	pad.ask_hold = int(Save.hero.held) < HELD
	_gang_near()
	pad.high = game.body.flying()
	pad.inside = game.body.robot != ""
	pad.machine = game.body.machine
	pad.rest_third = clampf(game.body.beam_rest / 4.0, 0.0, 1.0) if game.body.giant() else 0.0
	pad.spot = Vector2.INF
	if game.body.way() == "portal":  # right there the portal opens
		var there := game.body.portal_goal() + Vector3(0, 0.9, 0)
		if game.body.state != "blink" and not camera.is_position_behind(there):
			pad.spot = pad.get_global_transform_with_canvas().affine_inverse() * camera.unproject_position(there)
	elif game.body.state in ["fly", "slide", "soar"] or game.body.jets > 0.0:
		var far := game.body.at + Vector3(0, 0.9, 0) + game.body.ahead() * 70.0
		if not camera.is_position_behind(far):
			pad.spot = pad.get_global_transform_with_canvas().affine_inverse() * camera.unproject_position(far)
	if not pad.high:
		pad.down = false
	hud.show_marks(camera, game.nearest_fish() if game.course < 0 else Vector3.INF, game.deeds, game.nearest_crystal() if game.course < 0 else Vector3.INF)
	hud.show_foe(camera, game.villains.now, game.course < 0)
	if game.course >= 0:
		hud.show_clock(true, "%d/%d" % [game.ring, game.rings[game.course].size()], HeroGame.stars(game.course, game.clock))
	else:
		hud.show_clock(false)
	_bank_time += delta
	if _bank_time > 8.0:
		bank()


func go_back() -> void:
	bank()
	Game.go(Game.ENCLOSURE)


func _on_back() -> void:
	if is_inside_tree() and not hud.close_window():
		go_back()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_on_back.call_deferred()  # closing a card may begin a film, and now nothing may be added to the tree
	elif what == NOTIFICATION_APPLICATION_PAUSED and state != "choose":
		bank()
