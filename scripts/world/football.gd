extends Node3D
## Penguin football (docs/references/football_scene.jpg): the picture, the sounds and the thumbs. The rules are in FootballRound.

static var team_now: Array[String] = []
static var field_now := "snow"

@onready var camera: Camera3D = %Camera
@onready var hud: FootballHud = %Hud

## choose, run, card
var state := "choose"
var team: Array[String] = []
var field := "snow"
var game: FootballRound
var actors: Array[FootballActor] = []
var keepers: Array[FootballKeeper] = []
var stadium: FootballStadium
var ball: FootballBall
var result: Dictionary = {}
## The computer plays for the player, too (tests and pictures).
var robot := false
var _stage: Node3D
var _gifts: Dictionary[int, Node3D] = {}
var _puddles: Array[MeshInstance3D] = []
var _bumpers: Array[Node3D] = []
var _crowd: AudioStreamPlayer
var _eye := Vector3.ZERO
var _look := Vector3.ZERO
var _seen := Vector3.ZERO
var _fov := 40.0
var _shake := 0.0
var _age := 0.0
var _banked := false
var _hero: FootballActor
var _goal_x := 0.0
var _held: Array[bool] = [false, false]
var _kicks := 0
var _walked := 0.0
var _passes := 0


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("football_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.go_pressed.connect(start)
	hud.chosen.connect(choose)
	hud.field_chosen.connect(choose_field)
	hud.again_pressed.connect(func() -> void: Game.go(Game.FOOTBALL))
	hud.pad.big_pressed.connect(press_big)
	hud.pad.small_pressed.connect(press_small)
	_crowd = Sounds.loop(self, "crowd", -30.0)
	_crowd.play()
	team = _known_team()
	field = field_now if Save.football_open(field_now) else "snow"
	ball = FootballBall.new()
	add_child(ball)
	_build()
	_line_up()
	var shots: Array[String] = []
	for who in game.players:
		shots.append(FootballShots.of(who.species))
	ball.warm_up(shots)


func _on_quality_changed() -> void:
	stadium.shadows = Game.shadows()


## The team of the last match, filled up with penguins from the album and, if there are too few, with borrowed ones.
func _known_team() -> Array[String]:
	var out: Array[String] = []
	var wanted: Array = team_now if not team_now.is_empty() else [Save.penguins[0]] + (Save.football.mates as Array)
	for one: String in wanted + Save.penguins + Catalog.STARTERS:
		if not one in out and (one in Save.penguins or out.size() >= Save.penguins.size()):
			out.append(one)
		if out.size() == 3:
			break
	return out


# --- choosing ---

func _build() -> void:
	if stadium:
		stadium.queue_free()
	if _stage:
		_stage.queue_free()
	stadium = FootballStadium.new()
	stadium.shadows = Game.shadows()
	add_child(stadium)
	stadium.build(field)
	_stage = Node3D.new()
	add_child(_stage)
	_bumpers.clear()
	for one: Array in FootballRound.THINGS[field].bumpers:
		_bumpers.append(_thing("bumper", Vector3(one[0], 0, one[1])))
	for one: Array in FootballRound.THINGS[field].strips:
		var strip := _thing("strip", Vector3(one[0], 0.02, one[1]))
		strip.rotation.y = 0.0 if one[2] > 0.0 else PI
	for keeper in keepers:
		keeper.queue_free()
	keepers.clear()
	var kinds: Array[String] = ["walrus", "bear", "octopus"]
	var first := randi() % 3
	for side in 2:
		var keeper := FootballKeeper.make(kinds[(first + side * (1 + randi() % 2)) % 3])
		keeper.rotation.y = PI / 2.0 if side == 0 else -PI / 2.0
		keeper.position = Vector3((FootballPitch.LONG - 0.6) * (-1.0 if side == 0 else 1.0), 0, 0)
		add_child(keeper)
		keepers.append(keeper)


func _thing(what: String, at: Vector3) -> Node3D:
	var node: Node3D = (load("res://assets/models/football/%s.glb" % what) as PackedScene).instantiate()
	FootballStadium.painted(node)
	node.position = at
	_stage.add_child(node)
	return node


## Our three look at the camera; the opponents come only with the match.
func _line_up() -> void:
	for actor in actors:
		actor.queue_free()
	actors.clear()
	var others: Array[String] = []
	for one: String in Catalog.RARITY:
		if not one in team:
			others.append(one)
	others.shuffle()
	game = FootballRound.new()
	game.set_up(team, [others[0], others[1], others[2]], field, Save.football.level, randi())
	for who in game.players:
		var actor := FootballActor.new()
		actor.free = true
		add_child(actor)
		actor.set_up(who)
		actors.append(actor)
		if who.team == 0:
			actor.position = Vector3([0.0, -2.75, 2.75][who.index], 0, 1.6)
		else:
			actor.hide()
	ball.show_at(Vector3(-1.2, FootballPitch.BALL, 2.5), Vector3.ZERO, 0.0)
	for bumper in _bumpers:
		bumper.hide()
	_eye = Vector3(0, 1.75, 10.6)
	_look = Vector3(0, 0.98, 0)
	_fov = 30.0
	hud.show_choice(team, field)


func choose(number: int, species: String) -> void:
	if state != "choose" or not species in Save.penguins:
		return
	var other := team.find(species)
	if other >= 0:
		team[other] = team[number]
	team[number] = species
	team_now = team
	_line_up()
	var actor := actors[number]
	Puff.burst(self, actor.position + Vector3(0, 0.8, 0), 24)
	actor.penguin.trick("kick")
	actor.penguin.quack()


func choose_field(id: String) -> void:
	if state != "choose" or id == field:
		return
	field = id
	_build()
	_line_up()


func start(seed_ := randi()) -> void:
	if state != "choose":
		return
	if not Save.football_open(field):
		if Save.buy_football_field(field):
			Sounds.play(self, "success", -4.0)
			stadium.confetti(true)
			stadium.confetti(false)
			hud.show_choice(team, field)
		else:
			hud.too_poor()
		return
	state = "run"
	field_now = field
	team_now = team
	Save.football.mates = team.slice(1)
	seed(seed_)
	game.random.seed = seed_
	hud.set_running()
	for actor in actors:
		actor.free = false
		actor.show()
	for bumper in _bumpers:
		bumper.show()
	game.kicked.connect(_on_kicked)
	game.scored.connect(_on_scored)
	game.saved.connect(_on_saved)
	game.thrown.connect(_on_thrown)
	game.bounced.connect(_on_bounced)
	game.bumped.connect(_on_bumped)
	game.stolen.connect(_on_stolen)
	game.tumbled.connect(_on_tumbled)
	game.froze.connect(_on_froze)
	game.picked.connect(_on_picked)
	game.charged.connect(_on_charged)
	game.turned.connect(_on_turned)
	game.golden.connect(func() -> void:
		hud.shout("FOOTBALL_GOLDEN", Color("#ffd84d"), false, 1.3)
		Sounds.play(self, "referee", -6.0))
	Sounds.play(self, "referee", -7.0)
	stadium.wave()


# --- the match ---

func press_big() -> void:
	var me := game.me()
	if state != "run" or game.phase != "play":
		return
	if game.owner == me and game.charge[0] >= 1.0:
		me.star = true
	else:
		me.kick = true
	_kicks += int(game.owner == me)


func press_small() -> void:
	if state == "run" and game.phase == "play":
		game.me().give = true
		_passes += 1


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_age += delta
	match state:
		"run":
			_thumbs(delta)
			game.step(delta)
			hud.show_match(game)
			_show(delta)
	for actor in actors:
		actor.pose(delta, game)
	if state != "run":
		ball.show_at(Vector3(ball.position.x, FootballPitch.BALL, ball.position.z), Vector3.ZERO, delta)
	_camera(delta)
	_crowd.volume_db = lerpf(_crowd.volume_db, -11.0 if state == "run" else -22.0, 1.0 - exp(-2.0 * delta))


func _thumbs(delta: float) -> void:
	var me := game.me()
	var pad := hud.pad
	var mine := game.owner == me
	pad.charge = game.charge[0]
	pad.big = "super" if mine and game.charge[0] >= 1.0 else "shot" if mine else "slide"
	pad.small = mine
	if game.phase != "play":
		return
	if robot:
		me.brain.think(delta)
		return
	var stick := pad.stick
	if stick == Vector2.ZERO:
		stick = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	me.want = stick
	if Input.is_action_just_pressed("ui_accept"):
		press_big()
	if Input.is_action_just_pressed("ui_focus_next"):
		press_small()
	_walked += stick.length() * delta
	if Save.football.seen:
		return
	# the first match: the hand shows the stick, then the big button near the goal
	if _walked < 1.5:
		hud.hint("stick")
	elif mine and _kicks < 2 and me.at.x > 1.5:
		hud.hint("big")
	elif mine and _passes < 1 and _kicks >= 2 and me.safe <= 0.3:
		hud.hint("small")
	else:
		hud.hint("")


func _show(delta: float) -> void:
	var at := Vector3(game.ball.x, game.high + FootballPitch.BALL, game.ball.y)
	var move := Vector3(game.roll.x, game.rise, game.roll.y)
	if game.keeper_holds >= 0:
		at = keepers[game.keeper_holds].hands()
		move = Vector3.ZERO
	ball.big = 2.1 if game.big > 0.0 and game.phase != "windup" else 1.0
	if game.phase != "goal" or absf(game.ball.x) > FootballPitch.LONG:
		ball.look = game.flight.kind if not game.flight.is_empty() else ""
	ball.show_at(at, move, delta)
	for side in 2:
		var keeper := keepers[side]
		var to := game.keeper[side]
		keeper.walk = clampf(absf(to.y - keeper.position.z) / maxf(delta, 0.001) / 2.0, 0.0, 1.0)
		keeper.position = Vector3(to.x, 0, to.y)
		keeper.alert = clampf(1.4 - game.ball.distance_to(to) / 6.0, 0.0, 1.0)
		keeper.asleep = game.asleep
		keeper.process_mode = Node.PROCESS_MODE_DISABLED if game.keeper_frozen[side] > 0.0 else Node.PROCESS_MODE_INHERIT
	var seen := {}
	for one in game.gifts:
		seen[one.id] = true
		if not _gifts.has(one.id):
			var gift := _thing("gift", Vector3(one.at.x, 6.0, one.at.y))
			gift.create_tween().tween_property(gift, "position:y", 0.25, 0.7).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			_gifts[one.id] = gift
			_sound("bell", -14.0)
		_gifts[one.id].rotation.y = _age * 1.4
		_gifts[one.id].visible = one.left > 3.0 or fmod(one.left, 0.4) > 0.15
	for id: int in _gifts.keys():
		if not seen.has(id):
			_gifts[id].queue_free()
			_gifts.erase(id)
	while _puddles.size() < game.puddles.size():
		_puddles.append(_puddle())
	for i in _puddles.size():
		var there := i < game.puddles.size()
		_puddles[i].visible = there
		if there:
			var one := game.puddles[i]
			_puddles[i].position = Vector3(one.at.x, 0.04, one.at.y)
			_puddles[i].scale = Vector3.ONE * minf(1.0, one.left * 1.5)


## A fish on a shining puddle, painted flat.
func _puddle() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(1.9, 1.9)
	var look := StandardMaterial3D.new()
	look.albedo_texture = load("res://assets/ui/football_fish.png")
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mesh.material = look
	node.mesh = mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_stage.add_child(node)
	return node


func _camera(delta: float) -> void:
	var eye := _eye
	var look := _look
	var fov := _fov
	var quick := 3.0
	var close: FootballActor = null
	if state == "run":
		var x := game.ball.x * 0.62
		eye = Vector3(x, 11.2, 13.6)
		look = Vector3(x, 0, -0.35)
		fov = 40.0
		quick = 4.5
		match game.phase:
			"windup":
				var star := game.star_player()
				eye = Vector3(star.at.x + star.forward() * 2.4, 1.6, star.at.y + 5.2)
				look = Vector3(star.at.x, 1.15, star.at.y)
				close = actors[star.index]
				quick = 7.0
			"goal":
				if game.age > 0.9 and is_instance_valid(_hero) and _hero.who.team == 0:
					close = _hero
					var at := _hero.position
					eye = at + Vector3(-signf(_goal_x) * 1.2, 1.7, 5.4)
					look = at + Vector3(0, 0.95, 0)
					quick = 5.0
				elif absf(_goal_x) > 0.0:
					eye = Vector3(_goal_x * 0.62, 6.0, 9.5)
					look = Vector3(_goal_x * 0.95, 0.6, 0)
			"over":
				eye = Vector3(0, 1.9, 9.8)
				look = Vector3(0, 1.0, 0)
				fov = 34.0
	elif state == "card":
		eye = Vector3(0, 1.9, 9.8)
		look = Vector3(0, 1.0, 0)
		fov = 34.0
	_clear_view(close)
	var t := 1.0 - exp(-quick * delta)
	camera.global_position = camera.global_position.lerp(eye, t) if _age > 0.2 else eye
	_seen = _seen.lerp(look, t) if _age > 0.2 else look
	_shake = maxf(0.0, _shake - delta * 2.4)
	camera.look_at(_seen + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.14)
	camera.fov = lerpf(camera.fov, fov, t)


## In a close picture of one penguin nobody stands in front of it.
func _clear_view(one: FootballActor) -> void:
	if state != "run" or game.phase == "over":
		return
	for actor in actors:
		actor.visible = one == null or actor == one or actor.position.z < one.position.z - 0.5 or absf(actor.position.x - one.position.x) > 3.2


# --- what happens ---

func _sound(clip: String, volume: float, pitch := 1.0) -> void:
	Sounds.play(self, clip, volume, pitch)


func _ground(at: Vector2, high := 0.3) -> Vector3:
	return Vector3(at.x, high, at.y)


func _on_kicked(who: FootballPlayer, what: String) -> void:
	var actor := actors[who.index]
	match what:
		"shot":
			actor.penguin.trick("kick")
			_sound("ball_kick", -3.0, randf_range(0.92, 1.0))
			ball.pop(FootballActor.TEAM[who.team])
		"pass":
			actor.penguin.trick("kick")
			_sound("ball_kick", -8.0, randf_range(1.15, 1.3))
		"slide":
			_sound("jump", -13.0, 0.8)
		"windup":
			hud.calm(true)
			hud.shout("FOOTBALL_SUPER", Color("#ffd84d") if who.team == 0 else Color("#ff8a7a"), false, 0.7)
			actor.penguin.trick("overhead")
			actor.penguin.quack()
			_sound("super_charge", -5.0)
			Puff.burst(self, actor.position + Vector3(0, 0.6, 0), 40, 90.0, 5.0, Color("#ffd84d"), 0.09, 1.0)
		"super":
			hud.calm(false)
			_sound("super_kick", -2.0)
			var shot := FootballShots.of(who.species)
			if FootballBall.THINGS.has(shot):
				_sound(FootballBall.THINGS[shot].sound, -4.0)
			ball.pop(Color("#ffd84d"))
			_shake = 1.0


func _on_scored(by_team: int, by: FootballPlayer, shot: String) -> void:
	hud.calm(true)
	_goal_x = FootballPitch.LONG if by_team == 0 else -FootballPitch.LONG
	_hero = null
	if by:
		_hero = actors[by.index]
	stadium.bulge(by_team == 1, Vector3(game.ball.x, game.high, game.ball.y), 1.6 if shot != "" else 1.0)
	_sound("referee", -10.0)
	var keeper := keepers[1 - by_team]
	if shot != "":
		keeper.bonk()
		_shake = 1.2
	else:
		keeper.dive(signf(game.ball.y - game.keeper[1 - by_team].y) * (-1.0 if by_team == 1 else 1.0), clampf(game.high / 2.0, 0.0, 1.0))
	keepers[by_team].cheer()
	if by_team == 0:
		hud.shout("FOOTBALL_GOAL", Color("#ffe14d"), true, 1.3)
		_sound("crowd_goal", -2.0)
		_sound("cheer", -9.0)
		stadium.joy = 1.0
		stadium.confetti(false)
	else:
		hud.shout("FOOTBALL_THEIRS", Color("#ffb0a6"), false, 0.8)
		_sound("crowd_ooh", -6.0)
	for actor in actors:
		if actor.who.team == by_team:
			actor.face = true
			actor.penguin.trick("dance" if actor == _hero else "hop")
	if is_instance_valid(_hero):
		_hero.create_tween().tween_callback(_hero.penguin.trick.bind("signature")).set_delay(1.3)


func _on_saved(by_team: int, caught: bool, shot: String) -> void:
	var keeper := keepers[by_team]
	if caught:
		keeper.catch_ball()
		_sound("ball_catch", -3.0)
	else:
		var side := signf(game.ball.y - game.keeper[by_team].y)
		keeper.dive(side * (-1.0 if by_team == 0 else 1.0), clampf(game.high / 2.0, 0.0, 1.0))
		_sound("ball_kick", -4.0, 0.8)
		Puff.burst(self, _ground(game.ball, 0.8), 18, 90.0, 4.0, Color("#ffffff"), 0.09, 0.6)
	if by_team == 0:
		hud.shout("FOOTBALL_SAVE", Color("#9dffa0"), false, 0.5)
		stadium.joy = maxf(stadium.joy, 0.6)
	else:
		_sound("crowd_ooh", -8.0, 1.05)
	if shot != "":
		_shake = 0.8


func _on_thrown(by_team: int) -> void:
	keepers[by_team].throw_ball()
	_sound("jump", -10.0, 0.9)


func _on_bounced(at: Vector3, power: float) -> void:
	if power < 1.5:
		return
	_sound("ball_kick", clampf(-22.0 + power, -20.0, -9.0), 1.35)
	if power > 5.0 and at.y < FootballPitch.WALL + 0.3 and absf(at.x) < FootballPitch.LONG:
		Puff.burst(self, at, 10, 70.0, 3.0, Color("#ffffff"), 0.08, 0.5)


func _on_bumped(number: int) -> void:
	_sound("bumper", -5.0, randf_range(0.95, 1.1))
	var bumper := _bumpers[number]
	bumper.create_tween().tween_property(bumper, "scale", Vector3.ONE, 0.45).from(Vector3(1.3, 0.75, 1.3)).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


func _on_stolen(by: FootballPlayer, _from: FootballPlayer) -> void:
	if by.team == 0:
		_sound("coin", -12.0, 1.3)
	_sound("ball_kick", -12.0, 1.1)
	Puff.burst(self, _ground(by.at), 8, 80.0, 3.0, FootballActor.TEAM[by.team], 0.07, 0.4)


func _on_tumbled(who: FootballPlayer) -> void:
	_sound("quack_2", -10.0, 1.1)
	Puff.burst(self, _ground(who.at), 14, 80.0, 3.6, Color("#ffffff"), 0.10, 0.7)


func _on_froze(who: FootballPlayer) -> void:
	_sound("ice_freeze", -8.0)
	Puff.burst(self, _ground(who.at, 0.8), 16, 90.0, 3.6, Color("#9fe6ff"), 0.09, 0.6)


func _on_picked(who: FootballPlayer, what: String) -> void:
	var at := _ground(who.at, 1.6)
	hud.picked(what, camera.unproject_position(at))
	_sound("gift_break", -7.0)
	_sound("power" if who.team == 0 else "slime_drop", -8.0)
	Puff.burst(self, at, 26, 90.0, 5.0, Color("#bdf3ff"), 0.10, 0.7)


func _on_charged(by_team: int) -> void:
	if by_team == 0:
		_sound("gold_ting", -6.0)


func _on_turned(phase: String) -> void:
	match phase:
		"kickoff":
			hud.calm(false)
			ball.look = ""
			ball.clear()
			for actor in actors:
				actor.penguin.calm()
				actor.face = false
		"play":
			if game.age <= 0.01 and game.owner == null and game.flight.is_empty() and game.time > 0.5:
				_sound("referee", -9.0, 1.1)
				hud.shout("FOOTBALL_START", Color("#8dff9a"), false, 0.4)
		"over":
			_over()


# --- the end ---

func _over() -> void:
	hud.calm(true)
	bank()
	var won := game.goals[0] > game.goals[1]
	_sound("referee", -6.0, 0.9)
	hud.shout("FOOTBALL_CUP" if result.cup else "FOOTBALL_WIN" if won else "FOOTBALL_LOST", Color("#ffe14d") if won else Color("#8fe8ff"), true, 1.6)
	if won:
		_sound("battle_won", -4.0)
		_sound("crowd_goal", -3.0)
		stadium.joy = 1.0
		stadium.wave()
		stadium.confetti(true)
		stadium.confetti(false)
	else:
		_sound("cheer", -10.0)
	ball.hide()
	for side in 2:
		if won == (side == 0):
			keepers[side].cheer()
		else:
			keepers[side].sad()
	for id: int in _gifts.keys():
		_gifts[id].queue_free()
	_gifts.clear()
	for puddle in _puddles:
		puddle.hide()
	for bumper in _bumpers:
		bumper.hide()
	for actor in actors:
		var who := actor.who
		actor.show()
		actor.free = true
		who.frozen = 0.0
		who.down = 0.0
		actor.penguin.calm()
		if who.team == 0:
			actor.position = Vector3([0.0, -2.1, 2.1][who.index], 0, 1.8)
			actor.rotation.y = 0.0
			actor.penguin.trick(["signature", "dance", "hop"][who.index] if won else "wave")
		else:
			actor.position = Vector3([-5.2, -4.0, 4.6][who.index - 3], 0, -1.6)
			actor.rotation.y = 0.0
			actor.penguin.trick("wave" if won else "dance")
	if result.cup:
		var cup := _thing("cup", Vector3(1.05, 0.0, 2.7))
		cup.scale = Vector3.ONE * 0.1
		cup.create_tween().tween_property(cup, "scale", Vector3.ONE * 0.62, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		cup.create_tween().set_loops().tween_property(cup, "rotation:y", TAU, 3.0).as_relative()
	get_tree().create_timer(2.6).timeout.connect(_card)


func _card() -> void:
	if state == "card":
		return
	state = "card"
	hud.show_card(game.goals, result, camera.unproject_position(Vector3(0, 1.0, 1.8)))


func bank() -> void:
	if _banked:
		return
	_banked = true
	result = Save.football_over(game.goals[0] > game.goals[1], game.goals[0])


func go_back() -> void:
	if hud.close_window():
		return
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()
