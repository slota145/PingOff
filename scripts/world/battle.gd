class_name Battle
extends Node3D
## The snowball battle, three penguins against three: this scene shows what the rules (battle_round.gd) decide and passes on the thumbs.
## First the team is chosen (battle_lobby.gd), then comes a round, then coins, cups, levels and "again".

## The camera looks down at this angle, from so far.
const PITCH := deg_to_rad(53.0)
const FAR := 18.5
const NOTE := 3.0
## A tap that comes a bit too early is remembered so long.
const PATIENCE := 0.35
const SKY_DAY: Array[Color] = [Color(0.45, 0.72, 0.95), Color(0.86, 0.94, 1.0), Color(1, 0.95, 0.87), Color(0.66, 0.79, 1.0)]
const SKY_EVENING: Array[Color] = [Color(0.16, 0.22, 0.52), Color(0.95, 0.66, 0.62), Color(1, 0.86, 0.76), Color(0.60, 0.66, 0.98)]

## Who played last time: comes first again.
static var favourite := ""
## Turns of the arenas.
static var _turn := 0
static var _land_turn := randi() % 5

@onready var camera: Camera3D = %Camera
@onready var _sun: DirectionalLight3D = %Sun
@onready var _world: Environment = ($Env as WorldEnvironment).environment
@onready var hud: BattleHud = %Hud

## choose, show (what the penguin can do), ready (get set), play, over (the winners dance), card.
var state := "choose"
var lobby: BattleLobby
var battle: BattleRound
var demo: BattleDemo
var actors: Array[BattleActor] = []
var team: Array[String] = ["kaniek", "", ""]
var result: Dictionary = {}
var arena_number := 1
## How this round is played (Catalog.BATTLE_MODES).
var mode := "fish"
var _field: Node3D
var _stage: BattleStage
var _flying: BattleFlying
var _sparks: BattleSparks
var _effects: BattleEffects
var _shows: BattleShows
var _aim: BattleAim
var _age := 0.0
var _dust := 0.0
var _hoof := 0
var _noted := 0.0
var _shake := 0.0
var _look := Vector2.ZERO
var _wanted := {}  # a throw waiting for the hand: {star, way, left}
var _pressed := 0.0  # the green button, waiting in the same way
var _ready_for := 0.0
var _moved := false
var _threw := false
var _banked := true
var _bushes := PackedInt32Array()
var _beep := 0
var _walked := 0.0
var _cold := PackedByteArray()
var _yay := 0.0
var _busy := false
var _place := Vector2.ZERO
## Crates, stars and the storm of the last penguin game, or null.
var _royal: BattleRoyalView
## The two safes, or null. warned: for which safe the alarm has rung.
var _heist: BattleHeistView
var _warned: Array[bool] = [false, false]
## The big yeti, or null.
var _boss: BattleBossView


func _ready() -> void:
	Game.quality_changed.connect(_on_quality_changed)
	_on_quality_changed()
	hud.back_pressed.connect(go_back)
	hud.chosen.connect(choose)
	hud.go_pressed.connect(go)
	hud.again_pressed.connect(go)
	hud.change_pressed.connect(func() -> void: hud.curtain(open_lobby))
	hud.upgrade_pressed.connect(upgrade)
	hud.about_pressed.connect(tell)
	hud.about_closed.connect(_told)
	hud.rank_chosen.connect(func(kind: String) -> void:
		if state == "choose" and is_instance_valid(lobby):
			lobby.show_own(kind))
	hud.mode_chosen.connect(func() -> void:
		if state == "choose" and is_instance_valid(lobby):
			lobby.set_team(team, _together()))
	hud.pad.released.connect(func(star: bool, way: Vector2) -> void: _wanted = {"star": star, "way": way, "left": PATIENCE})
	hud.pad.gadget_pressed.connect(func() -> void: _pressed = PATIENCE)
	open_lobby()


func _on_quality_changed() -> void:
	_sun.shadow_enabled = Game.shadows()


func _paint(colors: Array[Color], strong: float) -> void:
	var sky := _world.sky.sky_material as ProceduralSkyMaterial
	sky.sky_top_color = colors[0]
	sky.sky_horizon_color = colors[1]
	sky.ground_bottom_color = colors[1]
	sky.ground_horizon_color = colors[1]
	_sun.light_color = colors[2]
	_sun.light_energy = strong
	_world.ambient_light_color = colors[3]


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST:
		_note()
	elif what == NOTIFICATION_PREDELETE and battle:
		battle.close()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()
		return
	var touch := event as InputEventScreenTouch
	if touch and touch.pressed and state == "choose":
		match lobby.tapped(camera, touch.position):
			0:
				lobby.demo()
				lobby.penguins[0].quack()
			1, 2:
				_new_friends()


func go_back() -> void:
	if hud.close_window():
		return
	if state == "show":
		_told()
		return
	_bank()
	Game.go(Game.ENCLOSURE)


# --- choosing ---

func open_lobby() -> void:
	_bank()
	_clear_field()
	state = "choose"
	_paint(SKY_EVENING, 0.62)
	if not is_instance_valid(lobby):
		lobby = BattleLobby.new()
		add_child(lobby)
	camera.position = Vector3(0, 3.0, 9.6)
	camera.look_at(Vector3(0, 2.15, 0))
	if not favourite in Save.penguins:
		favourite = order()[0]
	choose(favourite)


## The two gamers first, then all the others as in the album.
static func order() -> Array[String]:
	var out: Array[String] = []
	for species in Catalog.BATTLE_STARS:
		if species in Save.penguins:
			out.append(species)
	for species: String in Catalog.RARITY:
		if species in Save.penguins and not species in out:
			out.append(species)
	return out


func choose(species: String) -> void:
	if state != "choose" or not is_instance_valid(lobby):  # a late tap: the round has begun
		return
	favourite = species
	team[0] = species
	if team[1] == "" or team[1] == species or team[2] == species or team[1] == team[2]:
		_pick_friends()
	lobby.set_team(team, _together())
	hud.show_choice(species, order().size() > 1)


## How many are in a team in the way to play that is chosen.
static func _together() -> int:
	return int(Catalog.BATTLE_MODES[Save.battle.mode].get("together", 3))


## Two of the player's own; sometimes one of the two gamers comes as a guest.
func _pick_friends() -> void:
	var own := order()
	own.erase(team[0])
	own.shuffle()
	var guests := Catalog.BATTLE_STARS.filter(func(species: String) -> bool: return not species in Save.penguins and species != team[0])
	if not guests.is_empty() and (own.size() < 2 or randf() < 0.4):
		own.push_front(guests.pick_random())
	for species: String in Catalog.STARTERS + ["gentoo", "blue"]:
		if own.size() < 2 and species != team[0] and not species in own:
			own.append(species)
	team[1] = own[0]
	team[2] = own[1]
	if randf() < 0.5:
		team[1] = own[1]
		team[2] = own[0]


func _new_friends() -> void:
	if state != "choose" or not is_instance_valid(lobby):  # a late tap: the round has begun
		return
	if _together() < 2:
		return
	_pick_friends()
	lobby.set_team(team, _together())
	Sounds.play(self, "jump", -10.0, 1.2)


func upgrade() -> void:
	if state != "choose" or not is_instance_valid(lobby):  # a late tap: the round has begun
		return
	if not Save.buy_battle_level(team[0]):
		if Save.battle_price(team[0]) > 0:
			hud.too_poor()
		return
	Sounds.play(self, "egg_upgrade", -4.0)
	Sounds.play(self, "power", -8.0)
	Puff.burst(self, BattleLobby.PODIUMS[0] + Vector3(0, 0.9, 0.3), 40, 80.0, 4.5, Color("#ffe14d"), 0.07, 1.0)
	hud.show_choice(team[0], order().size() > 1)
	hud.upgraded(int(Save.battle_of(team[0])[2]))
	lobby._turn = 1  # shows the star
	lobby.demo()


# --- what the penguin can do ---

## A small show instead of a round: the penguin does it again and again, the text stands beside it.
func tell(kind: String) -> void:
	if _busy or state != "choose":
		return
	_busy = true
	Sounds.play(self, "click", -8.0)
	hud.curtain(func() -> void:
		_busy = false
		start(7, 1)
		_banked = true  # nothing counts here
		state = "show"
		demo = BattleDemo.new(battle, kind)
		_look = demo.look()
		hud.show_about(team[0], kind, func(other: String) -> void:
			if demo:
				demo.show(other))
		_move_camera(1.0))


func _told() -> void:
	if _busy or state != "show":
		return
	_busy = true
	hud.curtain(func() -> void:
		_busy = false
		open_lobby())


# --- the round ---

func go() -> void:
	if _busy:
		return
	_busy = true
	hud.curtain(func() -> void:
		_busy = false
		start())


## Everything is for tests and pictures; arena 11..15 = the big maps.
func start(seed_ := randi(), arena := 0, mode_ := "") -> void:
	hud.close_window()
	_bank()
	_clear_field()
	if is_instance_valid(lobby):
		lobby.queue_free()
		lobby = null
	mode = mode_ if mode_ != "" else Save.battle.mode if arena == 0 else "fish"
	if not Catalog.BATTLE_MODES[mode].has("teams"):
		var arenas := Save.battle_arenas()
		var own: int = Catalog.BATTLE_MODES[mode].get("arena", 0)
		arena_number = own if own > 0 else arena if arena > 0 else arenas[_turn % arenas.size()]
		_turn += int(arena == 0 and own == 0)
	else:
		var lands := BattleArena.lands()
		var wished := BattleArena.FIRST_LAND + BattleArena.LANDS.find(Save.battle.land)
		arena_number = arena if arena > 0 else wished if wished in lands else lands[_land_turn % lands.size()]
		_land_turn += 1
	_field = Node3D.new()
	add_child(_field)
	_stage = BattleStage.new()
	_field.add_child(_stage)
	_stage.build(arena_number)
	if _stage.arena.data.has("theme"):
		var theme: Dictionary = _stage.arena.data.theme
		_paint([Color(theme.sky[0] as String), Color(theme.sky[1] as String), Color(theme.sun as String), Color(theme.light as String)], 0.8)
	else:
		_paint(SKY_DAY, 0.8)
	var how: Dictionary = Catalog.BATTLE_MODES[mode]
	var together: int = how.get("together", 0)
	var mine: Array[String] = team.slice(0, together if together > 0 else 3)
	var orange: Array[String] = []
	var all: Array = Catalog.THROWS.keys().filter(func(species: String) -> bool: return not species in mine)
	all.shuffle()
	orange.assign(all.slice(0, (int(how.teams) - 1) * together if together > 0 else 0 if how.has("arena") else 3))
	var levels: Array[int] = []
	for species in mine:
		levels.append(int(Save.battle_of(species)[2]))
	battle = BattleRound.new(_stage.arena, mine, orange, Catalog.battle_skill(Save.battle.hunt if together > 0 else Save.battle.yeti if how.has("arena") else Save.battle.level), Catalog.BATTLE_FRIENDS, true, seed_, levels, together, how.get("goal", BattleRound.GOAL))
	battle.fighters[0].golden = Save.battle.gold
	battle.thrown.connect(_on_thrown)
	battle.gadget_used.connect(_on_gadget)
	battle.golden_star.connect(_on_golden)
	battle.star_used.connect(_on_star)
	battle.block_done.connect(_on_block)
	battle.hit.connect(_on_hit)
	battle.splat.connect(_on_splat)
	battle.bounced.connect(_on_bounced)
	battle.turned_back.connect(_on_turned_back)
	battle.became_snowman.connect(_on_snowman)
	battle.woke.connect(_on_woke)
	battle.fish_out.connect(_on_fish_out)
	battle.fish_taken.connect(_on_fish_taken)
	battle.healed.connect(_on_healed)
	battle.hopped.connect(_on_hopped)
	battle.got_hot.connect(_on_got_hot)
	battle.guarded.connect(_on_guarded)
	battle.overtime_began.connect(_on_overtime)
	battle.finished.connect(_on_finished)
	battle.scored.connect(_on_scored)
	battle.crowned.connect(_on_crowned)
	battle.launched.connect(_on_launched)
	actors.clear()
	_bushes.clear()
	for who in battle.fighters:
		var actor := BattleActor.new()
		_field.add_child(actor)
		var own := who.team == 0 and who.species in Save.penguins
		actor.setup(who, Save.worn(who.species) if own else [], Save.snow(who.species) if own else 0, who.index == 0)
		actors.append(actor)
		_bushes.append(who.bush)
	_effects = BattleEffects.new()
	_field.add_child(_effects)
	_flying = BattleFlying.new()
	_flying.my_look = Save.battle.look
	_field.add_child(_flying)
	_flying.show_round(battle)
	_sparks = BattleSparks.new()
	_sparks.battle = battle
	_field.add_child(_sparks)
	_sparks.smoke = Save.battle_worn(team[0], "spark")
	_shows = BattleShows.new()
	_field.add_child(_shows)
	_shows.ready_for(battle.fighters)
	_shows.phone_won.connect(_on_phone_won)
	for who in battle.fighters:
		if who.kit:
			who.kit.field = _shows
			who.kit.actor = actors[who.index]
			who.kit.actors = actors
			who.kit.effects = _effects
			_effects.learn(who.kit.own("CLIPS", []))
			who.kit.ready()
	_royal = null
	if battle.royal:
		_royal = BattleRoyalView.new()
		_field.add_child(_royal)
		_royal.setup(battle.royal, _effects)
		battle.royal.storm_began.connect(_on_storm)
		battle.royal.gone.connect(_on_gone)
	_heist = null
	_warned = [false, false]
	if battle.heist:
		_heist = BattleHeistView.new()
		_field.add_child(_heist)
		_heist.setup(battle.heist, _effects)
		battle.heist.safe_hit.connect(_on_safe_hit)
	_boss = null
	if battle.boss:
		_boss = BattleBossView.new()
		_field.add_child(_boss)
		_boss.setup(battle.boss, _effects)
		_boss.shaken.connect(func(strong: float) -> void: _shake = maxf(_shake, strong))
		battle.boss.got_dizzy.connect(func() -> void: hud.shout("BATTLE_TWICE", Color("#ffe14d")))
	_effects.learn(["gadget_pop", "golden_star", "battle_crown", "battle_point", "bubble_lift", "pad_cannon"])
	for who in battle.fighters:
		who.gadget.field = _shows
		who.gadget.actor = actors[who.index]
		who.gadget.actors = actors
		who.gadget.effects = _effects
		who.gadget.ready()
	_aim = BattleAim.new()
	_field.add_child(_aim)
	_banked = false
	_wanted = {}
	_pressed = 0.0
	_ready_for = 0.0
	_moved = false
	_threw = false
	_age = 0.0
	_noted = 0.0
	_look = battle.fighters[0].at
	_cold.resize(battle.fighters.size())
	_cold.fill(0)
	_yay = 0.0
	state = "ready"
	hud.show_round(battle, actors, camera)
	_move_camera(1.0)
	for actor in actors:
		if actor.fighter.level >= 5:  # an entrance of its own
			actor.star()
			_effects.puff(actor.position + Vector3(0, 1.0, 0), BattleFlying.tail_color(actor.fighter), 0.1, 5.0, 0.9, true, 90.0)
	Sounds.play(self, "whistle", -10.0, 1.1)


func _clear_field() -> void:
	actors.clear()
	demo = null
	_royal = null
	_heist = null
	_boss = null
	if is_instance_valid(_field):
		_field.queue_free()
	_field = null
	if battle:
		battle.close()
	battle = null


func _process(delta: float) -> void:
	var song := "battle_song" if state in ["ready", "play"] else "lobby_song"
	if Game.music.song != song:
		Game.music.play(song)
	if state == "choose" or battle == null:
		return
	_age += delta
	var step := minf(delta, 0.06)
	match state:
		"ready":
			if _age > 1.5:
				state = "play"
				for actor in actors:
					actor.penguin.calm()
				hud.shout("BATTLE_START", Color("#ffe14d"))
				_effects.sound("whistle", -6.0, 1.3)
		"play":
			_play(step)
		"show":
			demo.step(step)
			battle.step(step)
	var runs := state in ["play", "show"]
	if state in ["over", "card"]:
		_dance(delta)
	else:
		for i in actors.size():
			actors[i].move(step, runs)
			if battle.fighters[i].bush != _bushes[i]:
				_bushes[i] = battle.fighters[i].bush
				if _bushes[i] >= 0 or battle.fighters[i].velocity.length_squared() > 0.5:
					_stage.rustle(battle.fighters[i].at)
					if state == "play":
						_effects.sound("bush_rustle", (-14.0 if i == 0 else -20.0) + _near(battle.fighters[i].at), randf_range(0.9, 1.15), 150)
	var seen := PackedVector2Array()
	for actor in actors:
		if actor.visible:
			seen.append(Vector2(actor.position.x, actor.position.z))
	_stage.uncover(seen)
	_stage.see_through(battle.fighters[0].bush if runs else -1)
	_shows.move(step, battle.fighters)
	hud.marks.storm = _royal.deep if _royal else 0.0
	for who in battle.fighters:
		if who.kit:
			who.kit.show(step)
		who.gadget.show(step)
	if runs:
		_quiet_sounds(step)
	else:
		_effects.rolling = 0.0
	_shake = maxf(0.0, _shake - delta * 2.6)
	_move_camera(delta)


func _play(delta: float) -> void:
	var me := battle.fighters[0]
	var pad := hud.pad
	me.want = pad.stick
	me.drawing = me.numbers.has("draw") and pad.aiming and not pad.aims_star and me.can_throw()
	if me.drawing and pad.aim != Vector2.ZERO:
		me.facing = pad.aim.normalized()
	_moved = _moved or pad.stick != Vector2.ZERO
	if not _wanted.is_empty():
		_wanted.left -= delta
		if _throw(me, _wanted.star, _wanted.way):
			_wanted = {}
			_threw = true
		elif _wanted.left <= 0.0:
			if me.playing() and not _wanted.star:
				pad.refuse()
			_wanted = {}
	if _pressed > 0.0:
		_pressed -= delta
		if battle.use_gadget(me):
			_pressed = 0.0
		elif _pressed <= 0.0:
			pad.refuse_gadget()
	battle.step(delta)
	if state != "play":
		return
	# the finger is aiming
	if pad.aiming and pad.aim != Vector2.ZERO and me.playing():
		var how := BattleStyles.star_aim(me.species) if pad.aims_star else str(me.numbers.aim)
		var reach := 8.5 if pad.aims_star else me.far()
		if pad.aims_star and how in ["around", "dash"]:
			reach = me.star_reach if how == "around" else 6.0
		_aim.draw(how, me.at, pad.aim, clampf(pad.aim.length() * reach, 1.2, reach), reach, pad.aims_star)
	else:
		_aim.hide()
	pad.ammo = me.ammo
	pad.golden = me.golden
	pad.set_star(me.star)
	pad.set_gadget(me.gadget.charge)
	_show_score()
	# the green button is shown when the first two are known and somebody is near
	_ready_for = _ready_for + delta if Save.battle.seen and not Save.battle.pressed and me.can_gadget() and battle.target(me, me.reach + 1.5) else 0.0
	hud.hint(not Save.battle.seen, _moved, _threw, _ready_for > 0.0 and _threw)
	if _moved and _threw and not Save.battle.seen:
		Save.battle.seen = true
	_dust += delta
	if _dust > 0.045:  # snow under the hooves
		_dust = 0.0
		for i in BattleRound.SHOTS:
			_hoof = (_hoof + 1) % BattleRound.SHOTS
			var deer := battle.shots[_hoof]
			if deer.alive and deer.look == "deer":
				_effects.puff(Vector3(deer.at.x, 0.1, deer.at.y), Color("#f4faff"), 0.10, 3.0, 0.5, false, 50.0, Vector3(-deer.velocity.x, 7.0, -deer.velocity.y))
				break
	_noted += delta
	if _noted > NOTE:
		_note()
	var left := ceili(battle.left())
	if left <= 5 and left > 0 and left != _beep:
		_effects.sound("clock_tick", -9.0, 1.0 + 0.09 * (5 - left))
	_beep = left


## Fish of both teams, or the snowmen of the player's team and of the best other one.
func _show_score() -> void:
	if battle.royal:
		hud.score.show_royal(battle.royal.left(), ceili(BattleRoyal.CALM - battle.time))
		return
	if battle.heist:
		hud.score.show_safes(battle.heist.safes[0].part(), battle.heist.safes[1].part(), ceili(battle.left()))
		return
	if battle.boss:
		hud.score.show_yeti(battle.boss.part(), battle.boss.dizzy(), ceili(battle.left()))
		return
	if battle.together == 0:
		hud.score.show_state(battle.team_fish(0), battle.team_fish(1), ceili(battle.left()))
		return
	var most := 0
	for number in range(1, battle.teams()):
		most = maxi(most, battle.team_points(number))
	hud.score.show_state(battle.team_points(0), most, ceili(battle.left()))


## way: from the finger; zero = the game chooses.
func _throw(me: BattleFighter, star: bool, way: Vector2) -> bool:
	if way == Vector2.ZERO:
		var to := battle.easy_aim(me, star)
		return battle.use_star(me, to, to.length()) if star else battle.throw(me, to, to.length())
	var reach := 8.5 if star else me.reach
	return battle.use_star(me, way, way.length() * reach) if star else battle.throw(me, way, way.length() * reach)


## Follows the player softly, never far over the edge of the arena.
func _move_camera(delta: float) -> void:
	var size := battle.arena.size
	var me := battle.fighters[0]
	var goal := me.at + me.velocity * 0.25 + Vector2(0.7, 0.9)  # the thumbs cover the lower corners
	var far := FAR
	if state == "show":  # the text covers the left side
		far = 14.0
		var view := get_viewport().get_visible_rect().size
		var wide := 2.0 * far * tan(deg_to_rad(camera.fov) / 2.0) * view.x / view.y
		goal = demo.look() - Vector2(wide * (BattleAbout.WIDE + 20.0) / view.x / 2.0, 0.4)
	elif state == "over" and _heist and _heist.burst and _age < 1.9:  # look at all the coins
		goal = _heist.burst.at * Vector2(0.86, 1.0) + Vector2(0, 0.6)
		far = 10.0
	elif state in ["over", "card"] and _boss:
		goal = _winners_place() - Vector2(0, 3.3 if state == "over" else 2.3)
		far = 13.5 if state == "over" else 15.5
	elif state in ["over", "card"]:
		goal = _winners_place() - Vector2(0, 1.5)  # the card is above them
		far = 9.5
	elif battle.together > 0:
		goal = Vector2(clampf(goal.x, 9.0 - size.x, size.x - 9.0), clampf(goal.y, 6.6 - size.y, size.y - 5.4))
	elif battle.boss and battle.boss.act == "rise" and battle.boss.age < 0.9:  # first his cave
		far = 12.5
		goal = battle.boss._home - Vector2(0, 1.6)
	elif battle.boss:  # both of them
		far = 21.0
		goal = goal.lerp(battle.boss.at, 0.38) - Vector2(0, 1.3)
		goal = Vector2(clampf(goal.x, -size.x * 0.36, size.x * 0.36), clampf(goal.y, -size.y * 0.5, size.y * 0.2))
	else:
		goal = Vector2(clampf(goal.x, -size.x * 0.36, size.x * 0.36), clampf(goal.y, -size.y * 0.30, size.y * 0.22))
	_look = _look.lerp(goal, 1.0 - exp(-(4.0 if state in ["play", "show"] else 2.6) * delta))
	var now := camera.position.distance_to(Vector3(_look.x, 0, _look.y)) if delta < 1.0 else far
	far = lerpf(now, far, 1.0 - exp(-2.6 * delta))
	camera.rotation = Vector3(-PITCH, 0, 0)
	camera.position = Vector3(_look.x, 0, _look.y) + Vector3(0, sin(PITCH), cos(PITCH)) * far
	if _shake > 0.0:
		camera.position += Vector3(sin(_age * 71.0), cos(_age * 83.0), 0) * 0.10 * _shake * _shake


# --- what one hears and sees ---

func _near(at: Vector2) -> float:
	return -minf(9.0, at.distance_to(battle.fighters[0].at) * 0.7)


static func _color(who: BattleFighter) -> Color:
	return BattleFlying.TEAM[who.side()]


func _on_thrown(who: BattleFighter) -> void:
	actors[who.index].thrown()
	if who.kit and who.kit.own("THROW_SOUND"):
		var own: Array = who.kit.own("THROW_SOUND")
		_effects.sound(own[0], float(own[1]) - (0.0 if who.index == 0 else 7.0) + _near(who.at), float(own[2]) * randf_range(0.94, 1.08))
		return
	var pitch := {"cannon": 0.7, "rocket": 0.9, "mop": 0.9, "drone": 1.6, "roller": 0.75, "antlers": 1.0, "bow": 1.0, "stardust": 1.0, "winged": 1.0, "bash": 1.0, "pepper": 1.0, "bat": 1.0, "disc": 1.0, "honey": 0.9}.get(who.style, 1.15) as float
	var clip: String = {"cannon": "cannon", "rocket": "boost", "mop": "scrub", "drone": "beep", "frost": "glide", "antlers": "scoop", "bow": "bow_shot", "stardust": "star_dust",
		"winged": "wing_heart", "bash": "visor", "pepper": "pepper_hop", "bat": "bat_throw", "disc": "disc"}.get(who.style, "throw")
	_effects.sound(clip, (-12.0 if who.index == 0 else -19.0) + _near(who.at), pitch * randf_range(0.94, 1.08))


func _on_star(who: BattleFighter) -> void:
	actors[who.index].star()
	_shows.begin(who)
	_effects.ring(who.at, 2.6, Color("#ffd23c"), 0.6)
	_effects.puff(Vector3(who.at.x, 0.8, who.at.y), Color("#ffe14d"), 0.08, 5.0, 0.7, true, 90.0)
	if who.kit and who.kit.own("STAR_SOUND"):
		var own: Array = who.kit.own("STAR_SOUND")
		_effects.sound(own[0], float(own[1]) - (0.0 if who.index == 0 else 6.0) + _near(who.at), own[2])
	else:
		_effects.sound({"olek": "star_olek", "ola": "star_ola", "daniel": "horn", "angel": "angel_choir", "devil": "kettle", "knight": "fanfare"}.get(who.species, "power"), (-5.0 if who.index == 0 else -12.0) + _near(who.at))
	if who.index == 0:
		_shake = maxf(_shake, 0.5)
		_sparks.burst(Vector3(who.at.x, 0.9, who.at.y), 26)
		if state != "show":
			Save.battle.gold = who.golden


func _on_gadget(who: BattleFighter) -> void:
	who.gadget.used()
	_effects.sound("gadget_pop", (-9.0 if who.index == 0 else -17.0) + _near(who.at), randf_range(0.95, 1.08))
	if who.index == 0 and state != "show":
		Buzz.go(20)
		if not Save.battle.pressed:
			Save.battle.pressed = true


## Every third star: a golden wave runs over the snow, stars fly everywhere.
func _on_golden(who: BattleFighter) -> void:
	for i in 3:
		_effects.ring(who.at, BattleRound.GOLD_WIDE - 0.9 * i, [Color("#ffd23c"), Color("#fff3a8"), Color("#ff9ecb")][i], 0.55 + 0.15 * i)
	for color: Color in [Color("#ffd23c"), Color("#7fe3ff"), Color("#ff8fc4")]:
		_effects.puff(Vector3(who.at.x, 1.0, who.at.y), color, 0.10, 7.0, 0.9, true, 85.0)
	_effects.sound("golden_star", (-4.0 if who.index == 0 else -11.0) + _near(who.at))
	_shake = maxf(_shake, 0.7)
	if who.index == 0:
		Buzz.go(45)


## The gamer throws up his wings: win!
func _on_phone_won() -> void:
	for actor in actors:
		if actor.fighter.species == "olek" and actor.fighter.playing():
			actor.penguin.trick("flap")
			_effects.puff(actor.position + Vector3(0, 1.4, 0), Color("#ffe14d"), 0.08, 5.0, 0.8, true, 60.0)
			_effects.sound("success", -8.0 + _near(actor.fighter.at), 1.2)


func _on_block(who: BattleFighter, block: Dictionary, at: Vector2) -> void:
	var color := _color(who)
	if who.kit:
		who.kit.block(block, at)
	match block.do:
		"leap":
			_shows.lay_rainbow(who)
			_effects.sound("rainbow_gallop", -5.0 + _near(who.at))
		"zone":
			if block.get("look", "") == "grove":
				_shows.grow_tree(who, at, block.seconds)
				_effects.ring(at, block.radius, Color("#8fdcff"), 0.7)
				_effects.sound("tree_light", -7.0 + _near(at))
		"boom":
			_effects.ring(who.at, block.radius, Color("#bfeaff") if block.has("freeze") else color.lightened(0.3), 0.4)
			_effects.puff(Vector3(who.at.x, 0.2, who.at.y), Color("#eaf6ff"), 0.13, 6.0, 0.6, true, 88.0)
			_effects.sound("ice_freeze" if block.has("freeze") else "roar" if who.species == "dino" else "snow_boom", -6.0 + _near(who.at), 0.8)
			_shake = maxf(_shake, 0.7)
		"heal":
			_effects.ring(who.at, minf(block.radius, 4.0), Color("#ff8fb0"), 0.6)
			_effects.sound("crystal", -14.0 + _near(who.at), 1.3, 250)
		"shield":
			_effects.ring(who.at, minf(block.radius + 1.0, 5.0), Color("#9fdcff"), 0.6)
			_effects.sound("crystal", -13.0 + _near(who.at), 1.1, 250)
		"sweep":
			_effects.puff(Vector3(who.at.x, 0.3, who.at.y) + Vector3(who.show_way.x, 0, who.show_way.y) * 1.2, Color("#f2fbff"), 0.10, 6.0, 0.4, true, 55.0, Vector3(who.show_way.x, 0.35, who.show_way.y))
		"dash":
			_effects.sound("scrub" if block.has("clean") else "hobby_horse" if block.has("ride") else "viking_boat" if block.has("boat") else "bats" if block.has("over") else "glide", -8.0 + _near(who.at), 1.1)
			if block.has("clean"):
				_effects.sound("bubbles", -6.0 + _near(who.at))
		"guard":
			_effects.puff(Vector3(who.at.x, 0.9, who.at.y) + Vector3(who.show_way.x, 0, who.show_way.y) * 0.7, Color("#ffe14d"), 0.05, 2.6, 0.35)
		"fast", "hide":
			_effects.puff(Vector3(who.at.x, 0.7, who.at.y), Color("#dfe9f5"), 0.12, 2.6, 0.6, true, 180.0, Vector3.UP, 1.0)
			_effects.sound("boost", -10.0 + _near(who.at))
		"magnet":
			_effects.ring(who.at, minf(block.radius, 5.0), Color("#ffc63a"), 0.7)
		"rain":
			if who.species == "olek":
				_effects.sound("coin", -11.0 + _near(at), 0.8 + 0.05 * (who.show_done[0] % 12), 30)
			else:
				_effects.sound("jump", -17.0 + _near(at), 1.3, 90)
		"shots":
			if block.has("herd"):
				_effects.sound("herd", -5.0 + _near(who.at))
				_shake = maxf(_shake, 0.6)
			if who.species == "bee":
				_effects.sound("swarm", -6.0 + _near(who.at), 1.0, 1500)
			elif block.has("times"):
				_effects.sound({"lava": "roar", "dragon": "roar", "firefighter": "shower", "pirate": "cannon"}.get(who.species, "jump"), -14.0 + _near(who.at), randf_range(1.0, 1.4), 110)


func _on_hit(who: BattleFighter, damage: float, by: BattleFighter) -> void:
	actors[who.index].hit(damage)
	_effects.puff(Vector3(who.at.x, 0.85, who.at.y), Color("#f2f9ff"), 0.09, 4.2, 0.5, damage >= 2.0, 80.0)
	var mine := who.index == 0 or by.index == 0
	_effects.sound("snow_hit", (-6.0 if mine else -15.0) + _near(who.at), 0.9 if who.index == 0 else 1.1)
	if who.index == 0:
		_shake = maxf(_shake, 0.35 + 0.1 * damage)
	elif by.index == 0:
		_effects.puff(Vector3(who.at.x, 1.5, who.at.y), Color("#ffe14d"), 0.05, 3.4, 0.45)


func _on_splat(shot: BattleShot, big: float) -> void:
	var color := Color("#f2f9ff")
	var own: Dictionary = shot.owner.kit.own("SPLATS", {}) if shot.owner.kit else {}
	if own.has(shot.look):
		var how: Array = own[shot.look]
		color = how[0]
		if how[1] != "":
			_effects.sound(how[1], float(how[2]) + _near(shot.at), float(how[3]) * randf_range(0.92, 1.1), 60)
	match shot.look:
		"melon", "seed":
			color = Color("#ff6f7c")
		"fire":
			color = Color("#ffb03a")
		"gold", "coin":
			color = Color("#ffd84d")
		"bottle":
			color = Color("#b58bff")
		"honey", "bee":
			color = Color("#ffbe3a")
			if shot.look == "honey":
				_effects.sound("honey", -9.0 + _near(shot.at), 1.0, 60)
		"bat":
			color = Color("#c3b5f2")
		"pixel":
			color = [Color("#7fe3ff"), Color("#ff9ecb"), Color("#ffe27a")][shot.born % 3]
		"heartwing":
			color = Color("#ffa6c9")
		"chili":
			color = Color("#ff6a3c")
			_effects.sound("poof", -15.0 + _near(shot.at), 1.5, 60)
		"rainbow", "arc", "party":
			color = Color.from_hsv(fmod(shot.born * 0.17, 1.0), 0.45, 1.0)
		"icearrow":
			color = Color("#a8e6ff")
		"comet":
			color = [Color("#ff9dbd"), Color("#ffd54f"), Color("#7fe0ae"), Color("#7fbcff"), Color("#c39bff")][shot.born % 5]
	if shot.owner.level >= 5 and shot.look == "snow":
		color = BattleFlying.tail_color(shot.owner).lightened(0.4)
	_effects.puff(Vector3(shot.at.x, shot.height * 0.6 + 0.1, shot.at.y), color, 0.06 + 0.02 * big, 2.6 + big, 0.45, big > 0.9, 75.0)
	if shot.splash > 0.0:
		_effects.ring(shot.at, shot.splash, Color(1, 1, 1, 0.9), 0.3)
	if big > 0.9:
		_effects.sound("snow_boom", -15.0 + _near(shot.at), randf_range(1.2, 1.6), 60)
	elif shot.marks == 0:  # onto a wall or the ground; whoever is hit has a sound of its own
		_effects.sound("snow_flop", -17.0 + _near(shot.at), randf_range(0.9, 1.25), 60)


func _on_bounced(at: Vector2) -> void:
	_effects.puff(Vector3(at.x, 0.5, at.y), Color.WHITE, 0.05, 2.0, 0.3)
	_effects.sound("boing", -17.0 + _near(at), randf_range(1.2, 1.5), 90)


func _on_turned_back(shot: BattleShot) -> void:
	_effects.puff(Vector3(shot.at.x, 0.7, shot.at.y), Color("#ffe14d"), 0.07, 3.0, 0.4)
	_effects.sound("boing", -8.0 + _near(shot.at), 1.5)


func _on_snowman(who: BattleFighter, by: BattleFighter) -> void:
	actors[who.index].become_snowman()
	_effects.puff(Vector3(who.at.x, 0.6, who.at.y), Color("#f6fbff"), 0.16, 5.5, 0.8, true, 85.0)
	_effects.ring(who.at, 2.0, Color.WHITE, 0.4)
	_effects.sound("snowman", -4.0 + _near(who.at))
	if battle.royal and who.index == 0 and not who.out:  # it gets up again
		hud.shout("BATTLE_AGAIN_UP", Color("#8fd8ff"), true)
	elif by.index == 0 and who != by:
		hud.shout("BATTLE_SNOWMAN", Color("#8fd8ff"), false, camera.unproject_position(Vector3(who.at.x, 2.3, who.at.y)))
		_cheer(-12.0, 1.0)
	if who.index == 0 or by.index == 0:
		_shake = maxf(_shake, 0.8)


## A snowman counts: it flies up to the counter of the player's team.
func _on_scored(by: BattleFighter, who: BattleFighter, points: int) -> void:
	if by.team != 0 or battle.royal:
		return
	for i in points:
		hud.fish_flies(camera.unproject_position(Vector3(who.at.x, 1.2 + 0.5 * i, who.at.y)), 0, BattleScore.SNOWMAN)
	_effects.sound("battle_point", -7.0 if by.index == 0 else -12.0, 1.0 + 0.04 * battle.team_points(0), 60)


func _on_crowned(who: BattleFighter) -> void:
	if who == null:
		return
	_effects.puff(Vector3(who.at.x, 1.9, who.at.y), Color("#ffd23c"), 0.07, 4.0, 0.8, true, 90.0)
	if who.index == 0:
		hud.shout("BATTLE_CROWN", Color("#ffe14d"))
		_effects.sound("battle_crown", -5.0)
		Buzz.go(35)
	else:
		_effects.sound("battle_crown", -14.0 + _near(who.at) * 0.6, 0.8, 900)


func _on_launched(who: BattleFighter) -> void:
	var pad: Array = _stage.arena.data.pads.filter(func(one: Dictionary) -> bool: return Vector2(one.at[0], one.at[1]).distance_to(who.leap_from) < 2.0)
	var bubbles: bool = not pad.is_empty() and pad[0].look == "bubbles"
	_effects.puff(Vector3(who.at.x, 0.3, who.at.y), Color("#c8f4ff") if bubbles else Color("#fff2d8"), 0.13, 6.0, 0.7, true, 40.0)
	_effects.ring(who.leap_to, 1.3, _color(who), BattleRound.FLIGHT)
	_effects.sound("bubble_lift" if bubbles else "pad_cannon", (-5.0 if who.index == 0 else -13.0) + _near(who.at))
	if who.index == 0:
		_shake = maxf(_shake, 0.5)
		Buzz.go(30)


func _on_woke(who: BattleFighter) -> void:
	_effects.puff(Vector3(who.at.x, 0.8, who.at.y), Color("#f6fbff"), 0.12, 5.0, 0.7, true, 90.0)
	_effects.sound("shake", -10.0 + _near(who.at))
	actors[who.index].wake.call_deferred()


func _on_fish_out(one: BattleRound.Fish) -> void:
	if one.high > 2.0:
		_effects.puff(Vector3(one.from.x, 0.1, one.from.y), Color("#8fdcf5"), 0.07, 5.0, 0.6, true, 35.0)
		_effects.sound("splash", -13.0, 1.4, 200)


func _on_fish_taken(one: BattleRound.Fish, who: BattleFighter) -> void:
	_effects.puff(Vector3(one.at.x, 0.4, one.at.y), Color("#ffc63a"), 0.05, 3.2, 0.4)
	if who.index == 0:
		_effects.sound("fish", -5.0, 1.0 + 0.05 * who.fish)
	elif who.team == 0:
		_effects.sound("fish", -15.0, 1.2)
	if battle.heist or battle.boss:
		return
	if who.team == 0 and battle.team_fish(0) in [4, 7, 9]:  # the audience counts, too
		_cheer(-17.0, 6.0)
	if battle.together == 0 and state != "show":
		hud.fish_flies(camera.unproject_position(Vector3(one.at.x, 0.6, one.at.y)), who.team)


## The penguins around the arena are happy, but not all the time: gap in seconds.
func _cheer(volume: float, gap: float) -> void:
	if _age - _yay > gap:
		_yay = _age
		_effects.sound("crowd_yay", volume, randf_range(0.95, 1.08))


## Steps of the player's penguin, somebody freezes or gets free, a snowball rolls.
func _quiet_sounds(delta: float) -> void:
	var me := battle.fighters[0]
	if me.playing() and me.dash <= 0.0 and me.leap <= 0.0 and me.frozen <= 0.0 and not battle.arena.slippery(me.at):
		_walked += me.velocity.length() * delta
	if _walked > 1.7:
		_walked = 0.0
		_effects.sound("snow_step", -21.0, randf_range(0.9, 1.15), 200)
	for i in actors.size():
		var cold := int(actors[i]._ice.visible and battle.fighters[i].playing())
		if cold != _cold[i]:
			_cold[i] = cold
			_effects.sound("ice_freeze" if cold == 1 else "ice_thaw", -10.0 + _near(battle.fighters[i].at), 1.0, 120)
	var rolls := 0.0
	for shot in battle.shots:
		if shot.alive and shot.roll and shot.radius > 0.4:
			rolls = maxf(rolls, 1.0 + _near(shot.at) / 10.0)
	_effects.rolling = rolls


func _on_healed(who: BattleFighter) -> void:
	if who.index == 0:
		_effects.sound("heart_back", -13.0, 1.0, 500)
	_effects.puff(Vector3(who.at.x, 1.2, who.at.y), Color("#ff7f9f"), 0.05, 1.8, 0.7, false, 40.0, Vector3.UP, 0.5)


func _on_hopped(shot: BattleShot) -> void:
	_effects.puff(Vector3(shot.at.x, 0.1, shot.at.y), Color("#ffd9c4"), 0.04, 1.8, 0.3)
	_effects.sound("jump", -22.0 + _near(shot.at), randf_range(1.5, 1.9), 70)


func _on_got_hot(who: BattleFighter) -> void:
	_effects.puff(Vector3(who.at.x, 1.3, who.at.y), Color("#ff7a3c"), 0.08, 3.6, 0.6, false, 50.0, Vector3.UP, 1.0)
	_effects.sound("hot_hot", -9.0 + _near(who.at))


func _on_guarded(who: BattleFighter) -> void:
	_effects.puff(Vector3(who.at.x, 0.9, who.at.y) + Vector3(who.sweep_way.x, 0, who.sweep_way.y) * 0.6, Color("#ffe14d"), 0.06, 3.4, 0.4)
	_effects.sound("shield_dong", -11.0 + _near(who.at), 1.3, 120)


## Coins of the player's hits fly up to the counter; a word when a safe is nearly broken.
func _on_safe_hit(safe: BattleHeist.Safe, by: BattleFighter) -> void:
	_show_score()
	if by.index == 0:
		_shake = maxf(_shake, 0.25)
	if safe.team == 0:
		hud.marks.alarm = 1.6
	if safe.in_danger() and not _warned[safe.team]:
		_warned[safe.team] = true
		hud.shout("BATTLE_SAFE_OURS" if safe.team == 0 else "BATTLE_SAFE_THEIRS", Color("#8fd8ff") if safe.team == 0 else Color("#ffe14d"), true)
		_effects.sound("safe_alarm" if safe.team == 0 else "battle_point", -7.0)


func _on_storm() -> void:
	hud.shout("BATTLE_STORM", Color("#d8f1ff"), true)
	_effects.sound("storm_comes", -3.0)
	Buzz.go(40)


## One less: the counter jumps.
func _on_gone(who: BattleFighter) -> void:
	_show_score()
	if who.team != 0 and battle.royal and battle.royal.left() in [5, 3]:
		_effects.sound("battle_point", -9.0, 1.3)


func _on_overtime() -> void:
	hud.score.golden = true
	hud.shout("BATTLE_GOLDEN", Color("#ffd23c"), true)
	_effects.sound("golden_time", -6.0)


# --- the end ---

func _on_finished(winner: int) -> void:
	state = "over"
	_age = 0.0
	_aim.hide()
	hud.pad.let_go()
	battle.clear_air()
	var me := battle.fighters[0]
	_show_score()
	_banked = true
	var good := winner == 0 and (battle.boss == null or battle.boss.beaten)
	if battle.together > 0:
		result = Save.hunt_over(team[0], mode, battle.ranking().find(0), me.points, me.taken)
		good = result.cup
	elif battle.boss:
		result = Save.yeti_over(team[0], good, me.taken, me.cracks, battle.boss.stage)
		_boss.ended()
	else:
		result = Save.battle_over(team[0], good, me.taken, me.cracks)
	var text := "BATTLE_PODIUM" if good and winner != 0 else ""
	if battle.royal and winner != 0:
		text = tr("BATTLE_PLACE") % (int(result.place) + 1)
	if battle.boss:
		text = "BATTLE_YETI_SLEEPS" if good else "BATTLE_YETI_BED"
	hud.end_round(good, text)
	_place = _free_place()
	Game.music.make_room(2.6)
	_effects.sound("battle_won" if good else "battle_lost", -4.0)
	if good:
		_effects.sound("cheer", -8.0)
	for actor in actors:
		if not actor.fighter.playing():
			_effects.puff(actor.position + Vector3(0, 0.8, 0), Color("#f6fbff"), 0.12, 4.0, 0.6, true, 90.0)
			actor.wake()
		actor.visible = true
		actor._ice.hide()
		actor._shield.hide()
		actor.penguin.show()
		actor.penguin.stance = "stand"
		actor.penguin.waddle = 0.0


## On a big map: the free ground nearest to the middle, a bit towards the camera.
func _free_place() -> Vector2:
	var best := Vector2(0, 4)
	if battle.together == 0:
		return best
	var most := -INF
	for x in range(-10, 11):
		for y in range(-5, 7):
			var at := Vector2(x, y) * 1.4
			var room := 0
			for i in 12:
				var point := at + Vector2.from_angle(i * TAU / 12.0) * (1.4 if i % 2 == 0 else 2.7)
				room += int(battle.arena.roomy(point, 0.5)) - 2 * int(battle.arena.bush_at(point) >= 0)
			var good := room * 2.0 - at.distance_to(Vector2(0, 3)) * 0.35
			if good > most:
				most = good
				best = at
	return best


func _winners_place() -> Vector2:
	if battle.together > 0:
		return _place
	if battle.boss:
		return battle.arena.keep(battle.boss.at + Vector2(0, 2.7), 0.6)
	return battle.arena.keep(Vector2(0, battle.arena.hole.y + battle.arena.hole_radius + 2.0), 0.5)


## The winners (the player's team, if it has lost: it is praised all the same) dance in front, the others clap behind them.
func _dance(delta: float) -> void:
	var place := _winners_place()
	for actor in actors:
		var who := actor.fighter
		var front := who.team == battle.winner
		if battle.together > 0:
			front = who.team in [battle.winner, 0]
			actor.visible = front or _age < 0.5
			if not front:
				continue
		var goal := place + Vector2(([0.0, -1.7, 1.7][who.index % 3]) * (1.0 if front else 1.25), 0.0 if front else -1.6)
		if battle.together > 0:  # the best team in the middle, the player's beside it
			var mine := who.team == 0 and battle.winner != 0
			goal = place + Vector2(([0.0, -1.35, 1.35][who.index % battle.together]) + (float(battle.together) * 0.5 + 1.2) * (1.0 if mine else 0.0) - (0.0 if battle.winner == 0 else float(battle.together) * 0.3 + 0.4), 0.6 if mine else 0.0)
		elif not front:
			goal.x += 0.9
		var to := goal - Vector2(actor.position.x, actor.position.z)
		var p := actor.penguin
		p.lean = Vector2.ZERO
		if to.length() > 0.12 and _age < 2.2:
			var step := to.limit_length(delta * maxf(6.0, to.length() * 3.0))
			actor.position += Vector3(step.x, 0, step.y)
			p.rotation.y = lerp_angle(p.rotation.y, atan2(to.x, to.y), 0.25)
			p.walked += step.length() / actor._size
			p.waddle = 1.0
		else:
			p.waddle = move_toward(p.waddle, 0.0, delta * 6.0)
			p.rotation.y = lerp_angle(p.rotation.y, 0.0, 1.0 - exp(-9.0 * delta))
			if not p.busy:
				var own := Save.battle_worn(team[0], "dance") if who.index == 0 else ""
				if own != "":  # its own dance, in its own sparks
					_sparks.burst(actor.position + Vector3(0, 1.0, 0), 14)
				p.trick(own if own != "" else "dance" if front else "hop")
	if state == "over" and _age > (3.0 if _heist and _heist.burst or _boss else 1.7):
		state = "card"
		hud.show_card(result, battle, Save.battle_of(team[0]), camera.unproject_position(actors[0].position + Vector3(0, 0.9, 0)))
		if result.cup:
			hud.confetti()
			_effects.sound("confetti", -8.0)


# --- coins ---

## The fish caught so far are written down, so that they are paid even if the game is closed now.
func _note() -> void:
	_noted = 0.0
	if state == "play" and battle and not _banked:
		var count := _earned()
		if count != Save.ride:
			Save.ride = count
			Save.save_game()


func _earned() -> int:
	var me := battle.fighters[0]
	return Catalog.battle_hunted(me.points, me.taken) if battle.together > 0 else Catalog.battle_fish(me.taken) + mini(me.cracks, Catalog.BATTLE_CRACKS)


## Leaving in the middle: the fish are paid.
func _bank() -> void:
	if _banked:
		return
	_banked = true
	Save.ride = 0
	if battle and not battle.over and battle.fighters.size() > 0:
		Save.add_coins(_earned())
	Save.save_game()
