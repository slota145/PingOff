class_name Floe
extends Node3D
## "The last one on the floe" (docs/references/floe_scene.jpg): seen from behind the penguin. This scene shows what the rules (floe/floe_round.gd)
## decide and tells them what the thumbs want.

const TURN := 3.0
const SONG := "floe_song"
## Where the two friends stand while one chooses.
const STAGE := Vector2(-19, -31)
## How far away one looks at them.
const EYE := 4.7

static var favourite := ""

@onready var camera: Camera3D = %Camera
@onready var _sun: DirectionalLight3D = %Sun
@onready var _sea: MeshInstance3D = %Sea
@onready var hud: FloeHud = %Hud

## choose, run, watch (one's own pair is out), card.
var state := "choose"
var game: FloeRound
## The fight with the snowman king and its pictures (or null).
var boss: FloeBoss
var _king: FloeBossView
var me: FloeFighter
var actors: Array[FloeActor] = []
var _glow: FloeGlow
var species := "kaniek"
## help, auto or hand (FloeAim).
var aiming := "help"
var friend := ""
## In a team of three (pals == 3) the third one.
var friend_2 := ""
var pals := 2
## last = the big island; team, solo = a small arena (FloeMatch) on this map.
var mode := "last"
var map := ""
var result: Dictionary = {}
## Where the camera looks: 0 = towards +z.
var look := PI
var lift := -0.12
var _age := 0.0
var _ground: FloeGround
var _scenery: FloeScenery
var _fun: FloeFun
var _whale: Node3D
var _sparks: FloeSparks
var _flying: Dictionary[int, MeshInstance3D] = {}
var _chests: Array[MeshInstance3D] = []
var _chest_cells: Array[int] = []
var _loot: Dictionary[int, Node3D] = {}
var _crates: Array[Node3D] = []
var _eye := Vector3.ZERO
var _shake := 0.0
## Kicks, hits, the last hit (FloeFeel).
var feel: FloeFeel
var _hiss: AudioStreamPlayer
var _filled := true
var _hops := 0
## Ice cubes in a row: not more than so many seconds between two.
const ROW := 9.0
var _row := 0
var _row_at := -99.0
var _dinged := -9.0
var _worth := 0
var _shown := 0.0
var _place := ""
var _wind: AudioStreamPlayer
var _blow: AudioStreamPlayer
var _jumped := false
var _steps := 0.0
var _hinted := 0
## The launcher on the snow that one can take now (its number in game.loot).
var _offered := 0
## The sledge one can get on now, or -1.
var _sledge := -1
var _banked := false
## Throws of the player that hit, for the steps on the trail; and when something was counted for a task last.
var _hits := 0
var _counted := -1.0
var _glided := 0.0
var _podium: MeshInstance3D
var _shouted := -9.0
## For tests and pictures: the computer plays for the player.
var robot := false


func _ready() -> void:
	Game.quality_changed.connect(_on_quality_changed)
	_on_quality_changed()
	Game.music.play(SONG if Music.SONGS.has(SONG) else "battle_song")
	_wind = Sounds.loop(self, "glide", -60.0)
	_wind.play()
	_blow = Sounds.loop(self, "floe_dryer", -60.0)
	_blow.play()
	hud.back_pressed.connect(go_back)
	hud.chosen.connect(choose)
	hud.go_pressed.connect(_on_go)
	hud.again_pressed.connect(func() -> void: get_tree().reload_current_scene())
	hud.pad.turned.connect(turn)
	hud.pad.jump_pressed.connect(func() -> void: _jumped = true)
	hud.pad.swap_pressed.connect(_on_swap)
	hud.pad.ride_pressed.connect(_on_ride)
	hud.pad.slide_pressed.connect(_on_slide)
	hud.pad.shout_pressed.connect(shout)
	hud.trail_pressed.connect(func() -> void: Game.go(Game.TRAIL))
	if Save.floe.shout:
		hud.pad.shout = load(Hud.ART % Save.floe.shout)
	hud.pals_chosen.connect(_on_pals)
	hud.status.slot_pressed.connect(func(i: int) -> void: game.change(me, i))
	aiming = Game.floe_aim()
	hud.status.aiming = aiming
	hud.level_chosen.connect(_on_level)
	mode = Save.floe.mode
	hud.mode_chosen.connect(_on_mode)
	hud.look_chosen.connect(_on_look)
	hud.map_chosen.connect(func(id: String) -> void:
		if state == "choose":
			map = id
			start())
	if not favourite in Save.penguins:
		favourite = Save.penguins[0]
	species = favourite
	friend = Save.floe.friend
	if not friend in Save.penguins or friend == species:
		friend = _next(species, 1, [species])
	pals = Save.floe.pals
	friend_2 = Save.floe.friend_2
	if not friend_2 in Save.penguins or friend_2 in [species, friend]:
		friend_2 = _next(friend, 1, [species, friend])
	_make_round(randi())
	_build_world()
	_glow = FloeGlow.new()
	add_child(_glow)
	_sparks = FloeSparks.new()
	add_child(_sparks)
	_sparks.smoke = Save.floe.smoke
	_pose_choice()


## The ground and what stands on it, for the round there is now.
func _build_world() -> void:
	for old: Node in [_ground, _scenery, _fun]:
		if is_instance_valid(old):
			old.queue_free()
	_ground = FloeGround.new()
	add_child(_ground)
	_ground.build(game.land)
	_scenery = FloeScenery.new()
	add_child(_scenery)
	_scenery.build(game.things)
	_scenery.build_far(map != "")
	if map.is_empty():
		_fun = FloeFun.new()
		add_child(_fun)
		_fun.set_up(self, game.things)
	else:
		_fun = null
	if map == "candy":
		_scenery.add_child(FloeSweets.new())


func _on_quality_changed() -> void:
	_sun.shadow_enabled = Game.shadows()


# --- choosing ---

## The next penguin of the album; not = those who are taken already.
func _next(from: String, step: int, not_: Array[String]) -> String:
	var all := Save.penguins
	for i in range(1, all.size() + 1):
		var one: String = all[posmod(all.find(from) + step * i, all.size())]
		if not one in not_:
			return one
	for one: String in Catalog.RARITY:  # only one penguin in the album: a borrowed friend
		if not one in not_:
			return one
	return from


func _make_round(seed_: int) -> void:
	for actor in actors:
		actor.queue_free()
	actors.clear()
	var others: Array[String] = []
	var who: Array[String] = [species, friend]
	if _size() == 3:
		who.append(friend_2)
	for one: String in Catalog.RARITY:
		if not one in who:
			others.append(one)
	others.shuffle()
	who.append_array(others.slice(0, (FloeRound.TEAMS[_size()] * _size() if map.is_empty() else FloeMatch.SOLO) - who.size()))
	if game:
		game.close()
	boss = null
	if mode == "boss" and map:
		boss = FloeBoss.new(who, Catalog.FLOE_HARD[Save.floe.hard], seed_, mode, map)
		game = boss
	elif map:
		game = FloeMatch.new(who, Catalog.FLOE_HARD[Save.floe.hard], seed_, mode, map)
	else:
		game = FloeRound.new(who, Catalog.FLOE_HARD[Save.floe.hard], seed_, "last", "", _size())
	game.wide = FloeAim.WIDE[aiming]
	me = game.me


## Easy, middling or hard: kept for the next time.
func _on_level(hard: int) -> void:
	Save.floe.hard = hard
	game.level = Catalog.FLOE_HARD[hard]
	Save.save_game()


func _on_mode(which: String) -> void:
	mode = which
	Save.floe.mode = which
	Save.save_game()
	_again()


## Two or three in a team.
func _on_pals(count: int) -> void:
	pals = count
	Save.floe.pals = count
	Save.save_game()
	_again()
	for i in _size():
		Puff.burst(self, actors[i].position + Vector3(0, 0.6, 0), 14)
	actors[_size() - 1].penguin.trick("hop")


## Teams of three only on the island.
func _size() -> int:
	return pals if mode == "last" else 2


## Everybody who plays along stands there anew.
func _again() -> void:
	map = ""
	_make_round(randi())
	_pose_choice()


## The island starts at once, the small arenas ask where to play.
func _on_go() -> void:
	if state != "choose":
		return
	if mode in ["last", "boss"]:
		start()
	else:
		hud.open_maps()


## Another penguin for the player (0) or as a friend (1, 2). Who takes another one of the team, changes places with it.
func choose(which: int, one: String) -> void:
	var team: Array[String] = [species, friend, friend_2]
	if state != "choose" or not one in Save.penguins or one == team[which]:
		return
	var other := team.find(one)
	if other >= 0:
		team[other] = team[which]
	team[which] = one
	species = team[0]
	friend = team[1]
	friend_2 = team[2]
	favourite = species
	for i in _size():
		game.fighters[i].species = team[i]
	for actor in actors:
		actor.queue_free()
	actors.clear()
	_pose_choice()
	var changed := actors[mini(which, actors.size() - 1)]
	Puff.burst(self, changed.position + Vector3(0, 0.6, 0), 24)
	changed.penguin.trick("hop")
	changed.penguin.quack()


func _actor(i: int) -> FloeActor:
	var actor := FloeActor.new()
	add_child(actor)
	actor.set_up(game.fighters[i], team_color(game.fighters[i]) if game is FloeMatch else Color.TRANSPARENT)
	if i == 0:
		actor.take_glider(Save.floe.glider)
		actor.outfit = Save.floe.gun
		if state == "choose":
			actor.show_outfit(Save.floe.gun, false)
	return actor


## Something from the wardrobe: the penguin shows it at once.
func _on_look(slot: String, id: String) -> void:
	var actor := actors[0]
	actor.stop_show()
	match slot:
		"gun":
			actor.show_outfit(id)
			actor.penguin.trick("hop")
		"dance":
			actor.show_outfit("")
			actor.penguin.trick(id if id else "dance")
			get_tree().create_timer(5.0).timeout.connect(func() -> void:
				if state == "choose" and is_instance_valid(actor):
					actor.show_outfit(Save.floe.gun, false))
		"smoke":
			_sparks.smoke = id
			_shown_ball = 0.0
		"shout":
			hud.pad.shout = load(Hud.ART % id)
			actor.shout(id)
			actor.penguin.quack()
		"glider":
			_show_glider(id)


func _show_glider(id: String) -> void:
	var actor := actors[0]
	actor.take_glider(id)
	actor.show_glider(game.land.snow(STAGE + Vector2(_stand(0), 0)))
	Sounds.play(self, actor.glider_sound(), -6.0)


## The picture over the head; a friend near by answers.
func shout() -> void:
	if not Save.floe.shout or me.state != "play" or _age - _shouted < 2.2 or state != "run":
		return
	_shouted = _age
	actors[0].shout(Save.floe.shout)
	actors[0].penguin.quack()
	for one in game.mates(me):
		if one.state == "play" and one.at.distance_to(me.at) < 14.0:
			var actor := actors[one.index]
			get_tree().create_timer(0.8).timeout.connect(func() -> void:
				if is_instance_valid(actor) and state == "run" and is_instance_valid(actor.penguin):
					actor.shout(["shout_heart", "shout_five", "shout_laugh"].pick_random())
					actor.penguin.quack())
			break


## Something for one of the three tasks.
func _did(what: String, count := 1) -> void:
	hud.task(Save.floe_did(what, count))


## Throws are counted, not the seven snowballs of the trumpet.
func _count_hit() -> void:
	if _age - _counted > 0.3:
		_counted = _age
		_hits += 1
		_did("hit")


## Blue: oneself and one's own team, orange: the others.
func team_color(who: FloeFighter) -> Color:
	return FloeScenery.TEAMS[0 if who.team == me.team else 1]


## Metres to the right.
func _stand(i: int) -> float:
	if mode == "solo":
		return 0.0 if i == 0 else 3.0
	return -1.35 + 2.7 * i if _size() == 2 else -2.1 + 2.1 * i


func _pose_choice() -> void:
	for i in _size():
		var actor := _actor(i)
		actors.append(actor)
		var at := STAGE + Vector2(_stand(i), 0)
		actor.position = Vector3(at.x, game.land.snow(at), at.y)
		actor._shadow.global_position = actor.position + Vector3(0, 0.05, 0)
	var team: Array[String] = [species, friend, friend_2]
	team.resize(1 if mode == "solo" else _size())
	var places: Array[float] = []
	for i in team.size():  # so many points on the screen are a metre there
		places.append(_stand(i) * 360.0 / tan(deg_to_rad(camera.fov) / 2.0) / EYE)
	hud.show_choice(team, places)
	actors[1].visible = mode != "solo"
	actors[1]._shadow.visible = mode != "solo"
	actors[1].penguin.unseen = mode == "solo"
	_eye = Vector3(STAGE.x, game.land.snow(STAGE) + 1.35, STAGE.y + EYE)
	camera.global_position = _eye
	camera.look_at(Vector3(STAGE.x, game.land.snow(STAGE) + 0.75, STAGE.y))


# --- the round ---

func start(seed_ := -1) -> void:
	if state != "choose":
		return
	state = "run"
	_age = 0.0
	if mode == "last":  # chosen while the window with the maps was open
		map = ""
	elif mode == "boss":
		map = FloeArena.BOSS
	actors[0].stop_show()
	Save.floe.friend = friend
	Save.floe.friend_2 = friend_2
	if seed_ >= 0 or map:
		_make_round(seed_ if seed_ >= 0 else randi())
		if map:
			_build_world()
			lift = -0.12
			look = me.yaw
	else:
		for actor in actors:
			actor.queue_free()
		actors.clear()
	for i in game.fighters.size():
		actors.append(_actor(i))
		var one := game.fighters[i]
		if one != me:
			actors[i].glow(FloeGlow.FRIEND if one.team == me.team else FloeGlow.FOE)
	game.jumped_out.connect(_on_jumped_out)
	game.opened.connect(func(who: FloeFighter) -> void: _sound_at(actors[who.index].glider_sound(), who.at, -7.0 if who == me else -13.0))
	game.landed.connect(_on_landed)
	game.bounced.connect(_on_bounced)
	game.splashed.connect(_on_splashed)
	game.shot.connect(_on_shot)
	game.burst.connect(_on_burst)
	game.hurt.connect(_on_hurt)
	game.downed.connect(_on_downed)
	game.helped.connect(_on_helped)
	game.gone.connect(_on_gone)
	game.chest_opened.connect(_on_chest)
	game.got.connect(_on_got)
	game.cracking.connect(_on_cracking)
	game.warned.connect(_on_warned)
	game.crate_coming.connect(_on_crate)
	game.finished.connect(_on_finished)
	game.returned.connect(_on_returned)
	game.lifted.connect(_on_lifted)
	game.spouted.connect(_on_spouted)
	game.rode.connect(_on_rode)
	game.rocket_started.connect(_on_rocket)
	game.slid.connect(_on_slid)
	game.bowled.connect(_on_bowled)
	game.cube_kicked.connect(_on_cube_kicked)
	game.cube_bumped.connect(func(who: FloeFighter) -> void: _sound_at("floe_kick", who.at, -6.0, 1.5))
	game.dinged.connect(_on_dinged)
	if not feel:
		feel = FloeFeel.new()
		add_child(feel)
		_hiss = Sounds.loop(self, "floe_slide_run", -60.0)
		_hiss.play()
	for chest in game.chests:
		var node := MeshInstance3D.new()
		node.mesh = FloeKit.mesh("chest")
		node.position = chest.at
		node.rotation.y = randf() * TAU
		node.visibility_range_end = 46.0
		add_child(node)
		_chests.append(node)
		_chest_cells.append(FloeLand.cell_index(Vector2(chest.at.x, chest.at.z)))
	_sparks.mine = me
	hud.set_running(game, camera)
	if boss:
		Game.music.play("boss_song" if Music.SONGS.has("boss_song") else SONG)
		_king = FloeBossView.new()
		add_child(_king)
		_king.set_up(self, boss)
		boss.imp_gone.connect(func(imp: FloeFighter, by: FloeFighter) -> void:
			if by == me:
				_reward(imp, 0.4)
				_series())
		boss.king_hit.connect(func(by: FloeFighter, _weak: bool, _at: Vector3, _much: float) -> void:
			if by == me:
				_count_hit())
	if map:
		hud.shout("FLOE_BOSS" if boss else "FLOE_START", Color("#ffe14d"), true)
		Sounds.play(self, "whistle", -8.0)
		Sounds.play(self, actors[0].glider_sound(), -7.0)
		_camera(1.0)
		return
	_whale = Node3D.new()
	add_child(_whale)
	var body := MeshInstance3D.new()
	body.mesh = FloeKit.mesh("whale")
	_whale.add_child(body)
	_whale.rotation.y = atan2(game.whale_way.x, game.whale_way.y)
	look = _whale.rotation.y
	hud.hint("jump")
	Sounds.play(self, "whale_call", -6.0)
	_camera(1.0)


## by = parts of the height of the screen.
func turn(by: Vector2) -> void:
	if aiming == "help" and is_instance_valid(me) and me.target:  # easier to stay on somebody
		by *= FloeAim.SLOW
	look -= by.x * TURN
	lift = clampf(lift - by.y * TURN * 0.6, -0.9, 0.55)


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_age += delta
	if feel:
		delta = feel.time(delta)
	if state == "choose":
		actors[0].fly_shown(delta)
		_show_smoke(delta)
		_stage_camera(delta)
		if _fun:
			_fun.pose(delta)
		return
	_thumbs(delta)
	game.wish = "catfish" if Save.floe_tasks().any(func(one: Dictionary) -> bool: return one.id == "catfish" and one.have < one.goal) else ""
	game.step(delta)
	if me.glides:
		_glided += delta
		if _glided >= 5.0:
			_glided -= 5.0
			_did("glide", 5)
	if _podium:
		_dance()
	_show(delta)
	_camera(delta)


var _shown_ball := 9.0


## A new smoke: three snowballs fly past with it.
func _show_smoke(delta: float) -> void:
	_shown_ball += delta
	_sparks.show_off(_shown_ball, Vector3(STAGE.x, game.land.snow(STAGE) + 1.5, STAGE.y + 0.9), camera.global_position, delta)


## On the podium, again and again.
func _dance() -> void:
	var one := actors[0]
	if is_instance_valid(one.penguin) and not one.penguin.busy:
		one.penguin.trick(Save.floe.dance if Save.floe.dance else "dance")


## Steps back while a glider is shown, so that all of it is seen.
func _stage_camera(delta: float) -> void:
	var up := actors[0].shows()
	_shown = move_toward(_shown, 1.0 if up else 0.0, delta * 2.4)
	hud.names_shown(_shown < 0.05)
	var t := smoothstep(0.0, 1.0, _shown)
	var ground := game.land.snow(STAGE)
	camera.global_position = Vector3(STAGE.x, ground + 1.35 + 0.5 * t, STAGE.y + EYE + (7.5 - EYE) * t)
	camera.look_at(Vector3(STAGE.x, ground + 0.75 + 0.85 * t, STAGE.y))


func _thumbs(delta: float) -> void:
	var pad := hud.pad
	me.asks = not robot
	_offer(pad)
	_sledge = game.near_sledge(me) if me.asks else -1
	pad.ride = 2 if me.sledge >= 0 else 1 if _sledge >= 0 else 0
	if robot:
		me.brain.think(delta)
		pad.plain = not map and me.state in ["fly", "fall"]
		pad.firing = me.fire
		pad.picture = hud.status.picture_of(me.launcher())
		var where := me.aim if me.fire or me.target else Vector3(sin(me.yaw), 0, cos(me.yaw))
		look = lerp_angle(look, atan2(where.x, where.z), 1.0 - exp(-3.0 * delta))
		return
	var stick := pad.stick
	if stick == Vector2.ZERO:
		stick = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	var ahead := Vector2(sin(look), cos(look))
	me.want = Vector2(-ahead.y, ahead.x) * stick.x - ahead * stick.y
	me.jump = me.jump or _jumped or Input.is_action_just_pressed("ui_accept")
	_jumped = false
	if Input.is_key_pressed(KEY_SHIFT):
		_on_slide()
	pad.rest = maxf(me.rest / FloeRound.SLIDE_REST, 0.0) if me.slide <= 0.0 else 1.0
	pad.plain = not map and me.state in ["fly", "fall"]
	if me.state != "play":
		me.fire = false
		return
	# the view follows the walk by itself while the right thumb rests
	if pad.idle > 0.6 and stick.length() > 0.3 and (aiming == "auto" or not pad.firing):
		look -= stick.x * 1.5 * delta * (1.0 if stick.y < 0.5 else 0.4)
		lift = lerpf(lift, -0.12, 1.0 - exp(-1.5 * delta))
	var way := Vector3(sin(look) * cos(lift), sin(lift), cos(look) * cos(lift))
	if aiming != "auto":
		var seen := -camera.global_basis.z
		var head := false
		me.target = FloeAim.under(game, me, camera.global_position, seen, aiming)
		if aiming == "help" and me.target:
			head = FloeAim.on_head(camera.global_position, seen, me.target)
			me.aim = game.lead(me, me.target, me.target.head + 0.18 - me.target.core.y if head else 0.0)
			if pad.firing or pad.idle < 0.12:
				var to := me.target.middle() - camera.global_position
				look += clampf(angle_difference(look, atan2(to.x, to.z)), -FloeAim.PULL * delta, FloeAim.PULL * delta)
		else:
			me.aim = FloeAim.towards(game, me, FloeAim.place(game, me, camera.global_position, seen))
			head = me.target != null and FloeAim.on_head(camera.global_position, seen, me.target)
		hud.status.head = head
	else:
		me.target = game.find_target(me, way, 0.42 if pad.firing else 0.34)
	if aiming != "auto":
		pass
	elif me.target:
		me.aim = game.lead(me, me.target)
		if pad.firing and pad.idle > 0.12:
			var to := me.target.ground_at() - me.ground_at()
			var off := angle_difference(look, atan2(to.x, to.y))
			look += clampf(off, -1.9 * delta, 1.9 * delta)
	else:
		me.aim = (way + Vector3(0, 0.10, 0)).normalized()
	me.fire = pad.firing or Input.is_key_pressed(KEY_F)
	pad.locked = me.target != null
	var kind := me.launcher()
	pad.picture = hud.status.picture_of(kind)
	var most := float(FloeGuns.KINDS[kind].load)
	pad.filling = me.reload > 0.0
	if me.reload > 0.0:
		pad.load_ = 1.0 - me.reload / float(FloeGuns.KINDS[kind].fill)
	elif most > 0.0:
		pad.load_ = float(me.bag[me.hand].load) / most
	else:
		pad.load_ = 1.0 - me.wait / float(FloeGuns.KINDS[kind].wait)


## A launcher lies here and both hands are full: a button shows it.
func _offer(pad: FloePad) -> void:
	_offered = game.offer(me) if me.asks else 0
	if _offered == 0:
		pad.offer = null
		return
	var one := game.loot[_offered]
	pad.offer_color = Catalog.COLORS[one.rarity]
	pad.mine = hud.status.picture_of(me.launcher())
	pad.mine_color = Catalog.COLORS[me.rarity()]
	pad.offer = hud.status.picture_of(one.kind)


func _on_swap() -> void:
	if game.swap(me, game.offer(me)) and not Save.floe.swapped:
		Save.floe.swapped = true
		Save.save_game()


## The button with the penguin on its belly; pressed in the air it counts until the landing.
func _on_slide() -> void:
	if me.state == "play" and me.sledge < 0:
		me.slip = 0.45


func _on_ride() -> void:
	if me.sledge >= 0:
		game.leave_sledge(me)
	elif game.ride(me, game.near_sledge(me)) and not Save.floe.rode:
		Save.floe.rode = true
		Save.save_game()


func _show(delta: float) -> void:
	if game.turned != 0.0:  # on the carousel one looks along with it
		look -= game.turned
		game.turned = 0.0
	if _fun:
		_fun.pose(delta)
	_ground.material.set_shader_parameter("ring", move_toward(float(_ground.material.get_shader_parameter("ring")), game.ring, delta * 14.0) if game.ring < 100.0 else 200.0)
	_ground.material.set_shader_parameter("heart", game.heart)
	if game.stage > 0:
		_ground.show_ice(game)
	_scenery.sink(game.land, game.sinking)
	if not game.sinking.is_empty():
		for i in _chests.size():
			if not _chest_cells[i] in game.sinking:
				continue
			var chest := _chests[i]
			if chest.visible:
				chest.position.y = game.land.snow(Vector2(chest.position.x, chest.position.z))
				chest.visible = chest.position.y > -1.5
	for actor in actors:
		actor.pose(delta, camera.global_position, game.land)
	if _king:
		_king.pose(delta)
	_show_shots()
	_show_loot()
	if _whale:
		_whale.position = game.whale_at() + Vector3(0, 0.6 * sin(_age * 0.9), 0)
		if game.whale > game.whale_long + 41.0:
			_whale.queue_free()
			_whale = null
	for i in _crates.size():
		if is_instance_valid(_crates[i]):
			var crate := game.crates[i]
			_crates[i].position.y = float(crate.ground) + float(crate.high) + (0.12 * sin(_age * 2.0) if crate.high > 0.0 else 0.0)
			(_crates[i].get_child(1) as Node3D).visible = crate.high > 0.0
			if crate.open:
				Puff.burst(self, _crates[i].position + Vector3(0, 0.6, 0), 40, 80.0, 6.0, Color("#ffd84d"), 0.10, 1.0)
				Sounds.play(self, "fanfare", -7.0)
				_crates[i].queue_free()
	# steps, wind
	var flat := Vector2(me.move.x, me.move.z).length()
	_wind.volume_db = lerpf(_wind.volume_db, -14.0 if me.belly or me.state == "fall" else -60.0, 1.0 - exp(-5.0 * delta))
	_blow.volume_db = lerpf(_blow.volume_db, -10.0 if me.fire and me.launcher() == "dryer" and me.reload <= 0.0 else -60.0, 1.0 - exp(-12.0 * delta))
	if me.floor and not me.belly and me.state == "play" and me.sledge < 0:
		_steps += flat * delta
		if _steps > 1.5:
			_steps = 0.0
			Sounds.play(self, "snow_step", lerpf(-20.0, -15.0, me.pace), randf_range(0.9, 1.1) * lerpf(1.0, 1.15, me.pace))
			if me.pace > 0.4:  # snow from under the feet
				Puff.burst(self, me.at + Vector3(0, 0.08, 0), 5, 40.0, 2.4, Color("#f4fbff"), 0.07, 0.4, Vector3(-me.move.x, 4.0, -me.move.z).normalized())
	if me.jumps != _hops:
		if me.jumps > _hops and me.move.y > 4.0 and me.move.y <= FloeRound.JUMP:  # higher ones have their own sounds
			Sounds.play(self, "floe_hop", -8.0, randf_range(0.95, 1.08))
		_hops = me.jumps
	var slides := me.belly and me.floor and me.state == "play"
	_hiss.volume_db = lerpf(_hiss.volume_db, -9.0 if slides else -60.0, 1.0 - exp(-(16.0 if slides else 7.0) * delta))
	_hiss.pitch_scale = clampf(0.7 + flat * 0.04, 0.7, 1.35)
	if fmod(_age, 0.08) < delta:
		for who in game.fighters:
			if who.belly and who.floor and who.state == "play" and (who == me or _near(who.at) < 22.0):
				_plume(who)
	if me.state == "play":
		if me.reload > 0.0:
			_filled = false
		elif not _filled:
			_filled = true
			Sounds.play(self, "floe_full", -12.0)
			actors[0].pop_gun()
	for i in feel.fly_coins(delta, me.at + Vector3(0, 0.8, 0)):
		hud.status.coin()
	var place := game.land.place(me.ground_at())
	if map.is_empty() and me.state == "play" and place != _place:
		_place = place
		if _age > 6.0:
			hud.shout("FLOE_" + place.to_upper(), Color("#bfeaff"))
	_hints()


## A hand for the first rounds: jump, walk, throw.
func _hints() -> void:
	var want := ""
	if boss and me.state == "play" and boss.wave_in(me) < 1.1 and me.floor:
		want = "jump"
	elif _offered and not Save.floe.swapped:
		want = "swap"
	elif _sledge >= 0 and not Save.floe.rode:
		want = "ride"
	elif me.state == "fly" and game.whale > 22.0:
		want = "jump"
	elif Save.floe.rounds < 2 and me.state == "play":
		if me.walked < 4.0:
			want = "stick"
		elif me.target and me.hits < 3 and not hud.pad.firing:
			want = "throw"
	if want == "" and not Save.floe.slid and me.state == "play" and me.walked > 22.0 and not me.target and me.sledge < 0 and me.want.length() > 0.5:
		want = "slide"
	if want != hud._hinting:
		hud.hint(want)


func _show_shots() -> void:
	_glow.show_all(actors, camera.global_position)
	var seen := {}
	_sparks.show_shots(game, me.team, camera.global_position, get_process_delta_time())
	for one in game.shots:
		var kind: String = one.kind
		if kind in ["fish", "melon", "rod", "catfish"]:
			var id: int = one.id
			seen[id] = true
			if not _flying.has(id):
				var node := MeshInstance3D.new()
				node.mesh = FloeKit.mesh("shot_" + kind)
				node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				add_child(node)
				_flying[id] = node
			_flying[id].position = FloeSparks.seen_at(one)
			var way: Vector3 = one.move
			if way.length() > 0.1 and absf(way.normalized().y) < 0.99:
				_flying[id].basis = Basis.looking_at(-way.normalized())
				if kind == "catfish":  # it wriggles, and is big enough to be seen
					_flying[id].rotate_object_local(Vector3.FORWARD, 0.25 * sin(_age * 11.0 + id))
					_flying[id].rotate_object_local(Vector3.UP, 0.45 * sin(_age * 16.0 + id))
					_flying[id].scale = Vector3.ONE * 1.8
				if kind == "melon":
					_flying[id].rotate_object_local(Vector3.RIGHT, _age * 9.0)
	for id: int in _flying.keys():
		if not seen.has(id):
			_flying[id].queue_free()
			_flying.erase(id)


func _show_loot() -> void:
	for id in game.loot:
		if not _loot.has(id):
			var one := game.loot[id]
			var node := Node3D.new()
			node.position = one.at
			var plate := MeshInstance3D.new()
			plate.mesh = FloeKit.disc(one.rarity if one.what == "gun" else 4)
			var thing := MeshInstance3D.new()
			thing.mesh = FloeKit.mesh(one.kind if one.what == "gun" else one.what)
			for part: MeshInstance3D in [plate, thing]:
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				part.visibility_range_end = 34.0
				node.add_child(part)
			add_child(node)
			_loot[id] = node
			node.scale = Vector3.ONE * 0.2
			node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for id: int in _loot.keys():
		var node := _loot[id]
		if not game.loot.has(id):
			node.queue_free()
			_loot.erase(id)
		elif node.position.distance_squared_to(camera.position) < 1800.0:
			var thing := node.get_child(1) as Node3D
			thing.position.y = 0.55 + 0.10 * sin(_age * 2.6 + id)
			thing.rotation.y = _age * 1.4 + id
			var big := 1.0
			if id == _offered:  # this one!
				big = 1.55 + 0.12 * sin(_age * 7.0)
				thing.position.y += 0.25
			thing.scale = thing.scale.lerp(Vector3.ONE * big, 0.2)


# --- the camera ---

var _lens := 62.0


func _camera(delta: float) -> void:
	var whom := _watched()
	var at := whom.at
	var far := 4.7
	var high := 1.6
	var up := lift
	var spin := look
	match whom.state:
		"fly":
			at = game.whale_at()
			far = 21.0
			high = 4.0
			up = -0.42
			spin = look + 0.5 * sin(_age * 0.25)
		"fall":
			far = 6.5
			high = 1.6
			up = clampf(lift - 0.42, -0.95, 0.1)
		"play":
			if whom.belly:
				far = 5.8
			if whom.sledge >= 0:
				far = 7.2
				high = 2.7
		"down":
			far = 5.5
	if state == "card" or me.place == 1:  # the winner from the front
		far = 4.4
		high = 0.95
		up = -0.12
		spin = whom.yaw + PI
		if boss and me.place == 1:  # both of them, from the side
			spin = me.yaw + PI * 0.5
			far = 5.5
			high = 1.25
			at = (me.at + boss.king.at) / 2.0
	var way := Vector3(sin(spin) * cos(up), sin(up), cos(spin) * cos(up))
	var side := Vector3(-cos(spin), 0, sin(spin)) * (1.1 if whom.state == "play" and state == "run" and me.place != 1 else 0.0)
	var head := at + Vector3(0, high, 0) + side
	var free := far
	if whom.state != "fly":
		for i in range(1, 11):
			var back := far * i / 10.0
			if game.land.blocked(head - way * back + Vector3(0, -0.25, 0), true):
				free = maxf(0.3, back - far / 10.0)
				break
	var goal := head - way * free
	var over := goal + Vector3(0, 0.8 * (1.0 - free / far), 0)  # over the head in a tight corner
	if not game.land.blocked(over + Vector3(0, 0.3, 0), true):
		goal = over
	goal.y = maxf(goal.y, 0.6)
	_eye = goal if delta >= 1.0 else _eye.lerp(goal, 1.0 - exp(-14.0 * delta))
	if whom.state == "play" and whom.index < actors.size() and actors[whom.index].visible:  # with the back to a wall one looks over the head, not into it
		actors[whom.index].body_shown(_eye.distance_to(head) > 1.35)
	_shake = maxf(0.0, _shake - delta * 2.5)
	camera.global_position = _eye + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.08
	var aim := head + way * 12.0
	if whom.state == "fly":
		aim = at + Vector3(0, -4, 0)
	camera.look_at(aim)
	if feel:  # straight back and around its own axis: the cross stays on the same spot
		camera.global_position -= way * feel.back
		camera.rotate_object_local(Vector3.BACK, feel.roll)
	_lens = lerpf(_lens, 46.0 if whom == me and me.fire and me.launcher() == "straw" else 77.0 if whom.slide > 0.0 else 72.0 if whom.belly or whom.sledge >= 0 or whom.state == "fall" else 62.0 + 4.0 * whom.pace, 1.0 - exp(-6.0 * delta))
	camera.fov = _lens + (feel.wide if feel else 0.0)
	_sea.position = Vector3(camera.position.x, 0, camera.position.z)


## Oneself, or the friend when oneself has flown away.
func _watched() -> FloeFighter:
	if me.state == "out" and game.friend(me).state != "out":
		return game.friend(me)
	return me


# --- what happens ---

func _near(at: Vector3) -> float:
	return camera.global_position.distance_to(at)


## A sound from somewhere: quieter with the distance.
func _sound_at(clip: String, at: Vector3, volume := -6.0, pitch := 1.0) -> void:
	var far := _near(at)
	if far < 42.0:
		Sounds.play(self, clip, volume - far * 0.45, pitch)


func _on_jumped_out(who: FloeFighter) -> void:
	if who == me:
		Sounds.play(self, "jump", -4.0)
		actors[0].penguin.quack()
		_eye = me.at - Vector3(sin(look), 0, cos(look)) * 6.0 + Vector3(0, 3, 0)


func _on_slid(who: FloeFighter) -> void:
	if _near(who.at) < 35.0:
		Puff.burst(self, who.at + Vector3(0, 0.15, 0), 20, 70.0, 5.0, Color("#f8fdff"), 0.11, 0.6)
	if who == me:
		Sounds.play(self, "floe_slide_go", -3.0, randf_range(0.96, 1.06))
		Buzz.go(18, 0.4)
		if not robot and not Save.floe.slid:
			Save.floe.slid = true
			Save.save_game()
	else:
		_sound_at("floe_slide_go", who.at, -12.0, randf_range(1.0, 1.2))


## A skittle: up it goes, head over heels.
func _on_bowled(who: FloeFighter, by: FloeFighter, count: int, cube: bool) -> void:
	if who.index < actors.size():
		actors[who.index].somersault()
	var mine := by == me
	_sound_at("floe_bump", who.at, -2.0 if mine else -10.0, 1.0 + 0.12 * (count - 1))
	if _near(who.at) < 35.0:
		Puff.burst(self, who.at + Vector3(0, 0.6, 0), 18, 80.0, 6.0, Color("#ffffff"), 0.13, 0.7)
		Puff.burst(self, who.at + Vector3(0, 0.9, 0), 12, 80.0, 6.5, Color("#ffd23c"), 0.09, 0.8)
	if not mine:
		return
	_shake = maxf(_shake, 0.35)
	Buzz.go(55)
	if cube or count > 1:
		Sounds.play(self, "floe_strike", -5.0, 1.0 + 0.08 * (count - 1))
		hud.shout("FLOE_BOWLED", Color("#ffd23c"))


func _on_cube_kicked(who: FloeFighter, by: FloeFighter) -> void:
	_sound_at("floe_ice_kick", who.at, -2.0)
	Puff.burst(self, who.at + Vector3(0, 0.4, 0), 18, 80.0, 5.5, Color("#bdf0ff"), 0.10, 0.7)
	if by == me:
		_shake = maxf(_shake, 0.25)
		Buzz.go(45)


## On the head!
func _on_dinged(who: FloeFighter, at: Vector3) -> void:
	if _age - _dinged < 0.12:  # many small ones at once
		return
	_dinged = _age
	Sounds.play(self, "floe_ding", -4.0, randf_range(0.98, 1.04))
	Puff.burst(self, at, 12, 180.0, 6.0, Color("#ffd23c"), 0.09, 0.6)
	hud.status.ding(who.at + Vector3(0, who.head + 0.75, 0))
	Buzz.go(30, 0.6)


## One ice cube after another: louder and more colourful every time.
func _series() -> void:
	_row = _row + 1 if _age - _row_at < ROW else 1
	_row_at = _age
	if _row < 2:
		return
	Sounds.play(self, "floe_combo" if _row == 2 else "floe_combo_big", -4.0, 1.0 + 0.06 * mini(_row - 2, 4))
	hud.shout(["FLOE_TWO", "FLOE_THREE", "FLOE_MANY"][mini(_row, 4) - 2], [Color("#ffe14d"), Color("#ffab3d"), Color("#ff8ad8")][mini(_row, 4) - 2])
	var ahead := Vector3(sin(look), 0, cos(look))
	for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b")]:
		for side: float in [-1.0, 1.0]:
			Puff.burst(self, me.at + ahead * 2.0 + ahead.cross(Vector3.UP) * side * 2.4, 6 + 3 * mini(_row, 4), 26.0, 9.0, color, 0.09, 1.5)


## Snow to both sides of the belly.
func _plume(who: FloeFighter) -> void:
	var way := Vector3(who.move.x, 0.0, who.move.z)
	if way.length() < 3.0:
		return
	way = way.normalized()
	var side := Vector3(way.z, 0.0, -way.x)
	for k: float in [-1.0, 1.0]:
		Puff.burst(self, who.at + way * 0.25 + side * 0.32 * k + Vector3(0, 0.08, 0), 5 if who == me else 3, 24.0, 4.6, Color("#f8fdff"), 0.10, 0.5, (side * k + Vector3(0, 0.9, 0) - way * 0.2).normalized())


func _on_landed(who: FloeFighter, hard: float) -> void:
	if who.index < actors.size():
		actors[who.index].land(hard)
	if _near(who.at) < 35.0:
		Puff.burst(self, who.at + Vector3(0, 0.1, 0), 14, 75.0, 2.0 + hard * 0.2, Color("#f4fbff"), 0.09, 0.6)
	if who == me:
		Sounds.play(self, "floe_land", clampf(-14.0 + hard * 0.6, -12.0, -5.0), randf_range(0.95, 1.08))
		Buzz.go(12, 0.3)


func _on_bounced(who: FloeFighter) -> void:
	_sound_at("boing", who.at, -5.0)
	if who == me:
		actors[0].penguin.quack()


func _on_splashed(who: FloeFighter) -> void:
	_sound_at("splash", who.at, -7.0)
	if _near(who.at) < 35.0:
		Puff.burst(self, Vector3(who.at.x, 0.1, who.at.z), 22, 40.0, 5.0, Color("#bfeaff"), 0.09, 0.8)


func _on_shot(who: FloeFighter, kind: String) -> void:
	var strong := clampf(float(FloeFeel.KICKS.get(kind, FloeFeel.KICKS["hand"]).back) / 0.36, 0.2, 1.1)
	if who.index < actors.size():
		actors[who.index].kick(strong)
	if who == me:
		feel.shot(kind)
		if strong > 0.6:  # a cloud of snow at the mouth of the big ones
			Puff.burst(self, game.muzzle(who) + FloeSparks.beside(who) + who.aim * 0.4, 12, 28.0, 5.0, Color("#f8fdff"), 0.12, 0.45, who.aim, -2.0)
	_sound_at("throw" if kind == "hand" else "floe_" + kind, who.at, -9.0 if who == me else -12.0, randf_range(0.94, 1.07))
	if _near(who.at) > 45.0:
		return
	var tint := FloeSparks.color(kind, who.team == me.team)
	_sparks.flash(game.muzzle(who) + FloeSparks.beside(who) + who.aim * 0.35, tint, 0.24 if kind == "crank" else 0.75 if kind in ["fish", "melon", "trumpet"] else 0.42, 0.16)
	if kind == "trumpet":
		Puff.burst(self, game.muzzle(who), 14, 22.0, 9.0, tint.lerp(Color.WHITE, 0.35), 0.16, 0.4, who.aim, 0.0)


func _on_burst(at: Vector3, blast: float, shot: Dictionary) -> void:
	var far := _near(at)
	if far > 45.0:
		return
	if shot.by == me:
		_sparks.splash(at, 1.6 if blast > 0.0 else 1.0)
	var tint := FloeSparks.color(shot.kind, (shot.by as FloeFighter).team == me.team)
	_sparks.flash(at, tint, blast * 0.8 if blast > 0.0 else 0.6, 0.5 if blast > 0.0 else 0.28)
	if blast > 0.0:
		Puff.burst(self, at, 30, 90.0, 7.5, Color("#f4faff"), 0.17, 1.0)
		Puff.burst(self, at, 24, 90.0, 6.5, tint, 0.15, 0.9)
		_sound_at("snow_boom", at, -3.0)
		_shake = maxf(_shake, clampf(1.3 - far / 14.0, 0.0, 1.0))
	elif far < 30.0:
		Puff.burst(self, at, 9, 80.0, 3.4, tint.lerp(Color.WHITE, 0.3), 0.09, 0.45)


func _on_hurt(who: FloeFighter, by: FloeFighter, much: float) -> void:
	if who.index >= actors.size():  # a small helper of the king
		if _king:
			_king.hit_imp(who)
	else:
		actors[who.index].hit(who.at - by.at if by else Vector3.ZERO, clampf(much / 40.0, 0.1, 1.0))
		if by and much > 4.0 and _near(who.at) < 30.0:  # lumps fly on past it
			Puff.burst(self, who.at + Vector3(0, 0.9, 0), clampi(roundi(much * 0.5), 5, 16), 50.0, 5.0, Color("#ffffff"), 0.10, 0.55, ((who.at - by.at).normalized() + Vector3(0, 0.7, 0)).normalized())
	if who == me:
		hud.status.hurt()
		_shake = maxf(_shake, 0.5)
		Sounds.play(self, "snow_hit", -8.0, randf_range(0.9, 1.1))
		Buzz.go(35, 0.6)
	elif by == me:
		_count_hit()
		hud.status.hit()
		feel.hit(who, much)


func _on_downed(who: FloeFighter, by: FloeFighter) -> void:
	if by != me:
		_sound_at("ice_freeze", who.at, -4.0)
	if who.index < actors.size() and who.state == "down":
		actors[who.index].toss()
		actors[who.index].tossed = func() -> void:
			_sound_at("floe_land", who.at, -2.0, 0.85)
			if _near(who.at) < 35.0:
				Puff.burst(self, who.at + Vector3(0, 0.1, 0), 16, 80.0, 4.0, Color("#f4fbff"), 0.11, 0.6)
	if _near(who.at) < 40.0:
		Puff.burst(self, who.at + Vector3(0, 0.7, 0), 30, 90.0, 4.0, Color("#bdf0ff"), 0.10, 0.8)
	if by == me:
		_did("cube")
		shout()
		hud.shout("FLOE_CUBE", Color("#8fe8ff"))
		_series()
		_reward(who, 2.0 if (game as FloeMatch).points[me.team] >= (game as FloeMatch).goal() if game is FloeMatch and not boss else game.teams_left() <= 1 and not boss else 1.0)
	elif who in game.mates(me) and me.active():
		hud.shout("FLOE_HELP", Color("#ff8f9c"))
	if who == me:
		actors[0].penguin.quack()
	if game is FloeMatch and not boss:
		hud.status.point(who, by)
		var points := (game as FloeMatch).points
		if by and not game.over and points[by.team] == (game as FloeMatch).goal() - 1:
			hud.shout("FLOE_LAST_ONE", team_color(by).lightened(0.35))


## The coins of one more ice cube fly over; slow = how long time nearly stands still.
func _reward(who: FloeFighter, slow: float) -> void:
	var worth := roundi(me.knocked * int(Catalog.FLOE_CUBE[mode if map else "last"]) * Catalog.FLOE_MORE[Save.floe.hard])
	feel.finale(who.at, worth - _worth, slow)
	_worth = worth


func _on_returned(who: FloeFighter) -> void:
	_sound_at(actors[who.index].glider_sound() if who == me else "rise", who.at, -9.0)
	Puff.burst(self, who.at + Vector3(0, 0.6, 0), 24, 80.0, 4.0, Color("#bdf0ff"), 0.10, 0.7)
	if who == me:
		look = me.yaw
		lift = -0.12


func _on_helped(who: FloeFighter, by: FloeFighter) -> void:
	if by == me:
		_did("help")
	_sound_at("ice_thaw", who.at, -3.0)
	Puff.burst(self, who.at + Vector3(0, 0.7, 0), 40, 90.0, 5.0, Color("#c9f4ff"), 0.10, 0.9)
	actors[who.index].penguin.trick("hop")
	if who.team == me.team:
		hud.shout("FLOE_SAVED", Color("#9dffa0"))
		Sounds.play(self, "heart_back", -6.0)


func _on_gone(who: FloeFighter) -> void:
	actors[who.index].fly_away(self)
	_sound_at("rise", who.at, -8.0)
	if state == "run" and me.state == "out" and not game.mates(me).any(func(one: FloeFighter) -> bool: return one.state != "out"):
		state = "watch"
		if not game.over:
			_lose()


func _on_lifted(who: FloeFighter) -> void:
	_sound_at("lift_up", who.at, -5.0)
	Puff.burst(self, who.at + Vector3(0, 0.6, 0), 20, 80.0, 3.5, Color("#ffe14d"), 0.09, 0.7)
	if who == me:
		look = PI / 2.0
		lift = -0.25
		_eye = me.at + Vector3(-3, 2.0, 0)


func _on_spouted(who: FloeFighter, hot: bool) -> void:
	_sound_at("floe_spout", who.at, -3.0)
	if _fun:
		_fun.spout(who.at)
	if _near(who.at) < 45.0:
		for color: Color in [Color("#ffffff"), Color("#ff8a2a") if hot else Color("#7fe3f5")]:
			Puff.burst(self, who.at + Vector3(0, 0.4, 0), 26, 24.0, 15.0, color, 0.17, 1.1)
	if who == me:
		_did("geyser")
		_shake = 0.8
		actors[0].penguin.quack()
		if me.sledge < 0:
			hud.shout("FLOE_UP", Color("#8fe8ff"))


func _on_rode(who: FloeFighter, on: bool) -> void:
	if who == me and on:
		_did("sledge")
	_sound_at("boing" if on else "jump", who.at, -9.0)
	if who == me and on:
		look = me.yaw
		lift = -0.16


func _on_rocket() -> void:
	if state == "run":
		hud.shout("FLOE_ROCKET", Color("#ffe14d"))
	var far := camera.global_position.distance_to(Vector3(FloeRound.ROCKET.x, 5, FloeRound.ROCKET.y))
	Sounds.play(self, "rocket_start", -4.0 - minf(18.0, far * 0.12))


func _on_chest(i: int) -> void:
	var node := _chests[i]
	if (game.chests[i].at as Vector3).distance_to(me.at) < 1.6 and me.state == "play":
		_did("chest")
	node.mesh = FloeKit.mesh("chest_open")
	_sound_at("chest", node.position, -4.0)
	if _near(node.position) < 35.0:
		Puff.burst(self, node.position + Vector3(0, 0.6, 0), 24, 50.0, 4.5, Color("#ffd84d"), 0.07, 0.9)
	node.scale = Vector3.ONE * 1.25
	node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_got(who: FloeFighter, what: Dictionary) -> void:
	if who != me:
		return
	match what.what:
		"gun":
			Sounds.play(self, "power", -7.0, 1.0 + 0.1 * int(what.rarity))
			if what.rarity == 3:
				Sounds.play(self, "gold_ting", -7.0)
			if what.kind == "catfish":
				_did("catfish")
				hud.shout("FLOE_CATFISH", Color("#ffb03a"))
				Sounds.play(self, "floe_catfish", -5.0)
		"cocoa":
			Sounds.play(self, "munch", -7.0)
		"shield":
			Sounds.play(self, "bubble_blow", -6.0)
		"basket":
			Sounds.play(self, "scoop", -6.0)
	Puff.burst(self, me.at + Vector3(0, 0.8, 0), 14, 90.0, 3.0, Catalog.COLORS[what.rarity] if what.what == "gun" else Color("#8ff0c0"), 0.07, 0.6)


func _on_cracking(cell: int) -> void:
	var p := FloeLand.cell_middle(cell)
	if game.land.data.heights[clampi(int(p.y - FloeLand.FROM.y), 0, FloeLand.LONG - 1) * FloeLand.WIDE + clampi(int(p.x - FloeLand.FROM.x), 0, FloeLand.WIDE - 1)] > 0.0:
		_sound_at("floe_crack", Vector3(p.x, 1, p.y), -3.0, randf_range(0.85, 1.2))


func _on_warned(_stage: int) -> void:
	if state == "run":
		hud.shout("FLOE_CRACK", Color("#ffb070"))
		Sounds.play(self, "rumble", -8.0)
		Sounds.play(self, "floe_crack", -5.0, 0.8)


func _on_crate(at: Vector2) -> void:
	var node := Node3D.new()
	for what: String in ["crate_gift", "balloon_big"]:
		var part := MeshInstance3D.new()
		part.mesh = FloeKit.mesh(what)
		node.add_child(part)
		if what == "balloon_big":
			part.position.y = 1.15
	node.position = Vector3(at.x, 40.0, at.y)
	add_child(node)
	_crates.append(node)
	if state == "run":
		hud.shout("FLOE_CRATE", Color("#ffe14d"))
		Sounds.play(self, "bell", -8.0)


# --- the end ---

func _lose() -> void:
	bank()
	hud.shout(tr("FLOE_PLACE") % me.place, Color("#8fe8ff"), true)
	Sounds.play(self, "battle_lost", -5.0)
	get_tree().create_timer(2.6).timeout.connect(_card)


func _on_finished() -> void:
	if state == "card" or _banked:
		return
	bank()
	if me.place == 1:
		hud.shout("FLOE_HUGGED" if boss else "FLOE_WIN", Color("#ffe14d"), true)
		Sounds.play(self, "battle_won", -3.0)
		Sounds.play(self, "cheer", -5.0)
		for who: FloeFighter in game.fighters.filter(func(one: FloeFighter) -> bool: return one.team == me.team):
			if who.state == "down":
				who.state = "play"
				actors[who.index].penguin.trick("hop")
			for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b")]:
				Puff.burst(self, who.at + Vector3(0, 1.5, 0), 22, 60.0, 8.0, color, 0.09, 1.7)
			if who != me:
				actors[who.index].penguin.trick("dance")
		_on_podium()
		if boss:
			_together()
	elif boss:
		look = atan2(boss.king.at.x - me.at.x, boss.king.at.z - me.at.z)
		lift = -0.05
		hud.shout("FLOE_SLEEPS", Color("#8fe8ff"), true)
		Sounds.play(self, "success", -6.0)
	elif mode == "team" and map:
		hud.shout("FLOE_LOST", Color("#8fe8ff"), true)
		Sounds.play(self, "battle_lost", -5.0)
	else:
		hud.shout(tr("FLOE_PLACE") % me.place, Color("#8fe8ff"), true)
	get_tree().create_timer(4.2 if boss else 3.0).timeout.connect(_card)


## Everybody stands round the hug, on the side away from the camera.
## The winner climbs a round of ice and dances.
func _on_podium() -> void:
	hud.pad.hide()
	hud.status.hide()
	hud.hint("")
	_podium = MeshInstance3D.new()
	_podium.mesh = Trail.mesh("podium")
	_podium.position = me.at
	add_child(_podium)
	_podium.scale = Vector3(0.2, 0.2, 0.2)
	_podium.create_tween().tween_property(_podium, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	actors[0].podium = 0.3
	me.belly = false
	me.swims = false


func _together() -> void:
	hud.pad.hide()
	hud.status.hide()
	hud.hint("")
	var middle := (me.ground_at() + boss.king.ground_at()) / 2.0
	var n := 0
	for who in game.fighters:
		if who == me:
			continue
		var at := middle + Vector2.from_angle(-me.yaw + (n - 4.1) * 0.42) * (3.1 + 0.5 * (n % 2))
		n += 1
		if not game.walkable(at):
			continue
		who.at = Vector3(at.x, game.land.ground(at, FloeBoss.COURT_FEET), at.y)
		who.yaw = atan2(middle.x - at.x, middle.y - at.y)
		who.move = Vector3.ZERO
		who.belly = false
	_camera(1.0)


func _card() -> void:
	if state == "card":
		return
	state = "card"
	var points: Array[int] = []
	if map and mode == "team":
		points.assign((game as FloeMatch).points)
	hud.sleeps = boss != null
	hud.show_card(me.place, result, points, camera.unproject_position(_watched().middle()) if not camera.is_position_behind(_watched().middle()) else get_viewport().get_visible_rect().size / 2.0)


func bank() -> void:
	if _banked:
		return
	_banked = true
	result = Save.floe_over(maxi(1, me.place), me.knocked, mode if map else "last", _hits)


func go_back() -> void:
	if hud.close_window():
		return
	Game.go(Game.ENCLOSURE)


func _exit_tree() -> void:
	game.close()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()
