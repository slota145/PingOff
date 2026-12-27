extends Node3D
## The penguin crowd (docs/references/flock_run.jpg): one penguin sets out, a finger moves it left and right, and through gates, eggs and meetings it becomes a
## crowd that runs through four lands to the finish. The rules are in flock/flock_run.gd.

## Metres to the side for a finger dragged across the whole screen.
const DRAG := 15.0

## Who led last time, and where the next run begins: another land every time.
static var favourite := "kaniek"
static var first_land := 0

@onready var camera: Camera3D = %Camera
@onready var hud: FlockHud = %Hud

## choose, run, finale, card
var state := "choose"
var run: FlockRun
var world: FlockWorld
var view: FlockView
var finale: FlockFinale
## The computer plays (tests and pictures).
var robot := false
var brain := FlockBrain.new(1.0)
var new_record := false
var won := 0
var _touched := false
var _idle := 0.0
var _shake := 0.0
var _look := Vector3.ZERO
var _banked := false
var _steps: AudioStreamPlayer
var _coin_pitch := 0.0
var _coin_calm := 0.0
var _fall_calm := 0.0


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("flock_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.go_pressed.connect(start)
	hud.chosen.connect(change_leader)
	hud.again_pressed.connect(func() -> void: Game.go(Game.FLOCK))
	if not favourite in Save.penguins:
		favourite = Save.penguins[0] if not Save.penguins.is_empty() else "kaniek"
	_steps = Sounds.loop(self, "flock_feet", -60.0)
	_steps.play()
	view = FlockView.new()
	add_child(view)
	finale = FlockFinale.new()
	add_child(finale)
	world = FlockWorld.new()
	add_child(world)
	run = FlockRun.new(FlockRoad.new(randi(), first_land, Save.penguins.filter(func(who: String) -> bool: return who != favourite)), favourite)
	run.gate_passed.connect(_on_gate)
	run.joined.connect(func(_who: String, at: Vector2) -> void:
		Sounds.play(self, "quack_1" if randf() < 0.5 else "quack_2", -9.0, randf_range(1.0, 1.4))
		hud.fly("+1", _screen(Vector3(at.x, 1.8, -at.y)), Color("#9dffb0")))
	run.fell.connect(func(_who: String, _at: Vector2, item: FlockItem) -> void:
		if _fall_calm <= 0.0 and item.kind != "gates":
			_fall_calm = 0.12
			Sounds.play(self, "glove_boing" if item.kind in ["glove", "ring", "ring_blue", "springman"] else "plop" if item.kind == "hole" else "snow_flop", -8.0, randf_range(0.95, 1.25)))
	run.coins_came.connect(_on_coins)
	run.egg_opened.connect(func(item: FlockItem) -> void:
		Sounds.play(self, "egg_burst", -7.0)
		Sounds.play(self, "flock_more", -9.0)
		hud.fly("+%d" % FlockRun.EGG, _screen(Vector3(item.x, 2.2, -item.s)), Color("#9dffb0"), true))
	run.power_came.connect(func(_what: String) -> void: Sounds.play(self, "power", -7.0))
	run.saved_by_shield.connect(func(_item: FlockItem) -> void: Sounds.play(self, "shield_dong", -9.0))
	run.land_came.connect(_on_land)
	run.arrived.connect(_on_arrived)
	view.build(run)
	view.dress(Slide._penguin(favourite))
	finale.build(FlockFinale.KINDS[int(Save.flock.runs) % FlockFinale.KINDS.size()], view)
	finale.shook.connect(func(how: float) -> void: _shake = maxf(_shake, how))
	finale.finished.connect(_on_finished)
	hud.set_lands(run.road.lands, finale.kind)
	hud.show_runner(favourite, Save.penguins.size() > 1)
	world.build(run.road, camera)
	_see(1.0)


func _on_quality_changed() -> void:
	if is_instance_valid(world) and world.sun:
		world.sun.shadow_enabled = Game.shadows()


func change_leader(species: String) -> void:
	if state != "choose" or not species in Save.penguins:
		return
	favourite = species
	run.birds[0].who = species
	view.dress(Slide._penguin(species))
	hud.show_runner(species, true)
	Sounds.play(self, "quack_1", -8.0, Catalog.PITCH[species])


func start() -> void:
	if state != "choose":
		return
	state = "run"
	first_land = (first_land + 1) % FlockRoad.LANDS.size()
	hud.set_running()
	hud.hint(not robot)
	Sounds.play(self, "race_go", -8.0)
	Save.flock.seen = true


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_fall_calm -= delta
	_coin_calm -= delta
	if _coin_calm < 0.0:
		_coin_pitch = 0.0
	match state:
		"run":
			if robot:
				brain.lead(run, delta)
			run.step(delta)
		"finale", "card":
			finale.frame(delta)
			if robot and state == "finale" and Engine.get_process_frames() % 9 == 0:
				finale.tap()
	view.frame(delta)
	world.frame(run.s, delta)
	_see(1.0 - exp(-5.0 * delta))
	finale.visible = run.s > run.road.length - FlockWorld.AHEAD
	if state == "run":
		hud.set_count(run.count(), _screen(view.leader_at() + Vector3(0, 2.0, 0)), view.gate_near())
		hud.set_way(run.s / run.road.length)
		for what in run.powers:
			hud.show_power(what, run.powers[what] / FlockRun.POWER)
		_idle = 0.0 if _touched else _idle + delta
		if _idle > 7.0 and not robot:
			hud.hint(true)
	elif state == "finale" and finale.kind == "walrus":
		hud.show_tickle(finale.tickle, finale.time > 1.0 and finale.tickle < 1.0)
	_steps.volume_db = lerpf(_steps.volume_db, minf(-14.0, -30.0 + 2.0 * sqrt(run.count())) if state == "run" else -60.0, 1.0 - exp(-4.0 * delta))


## Behind and above the crowd; a bigger crowd is seen from farther away.
func _see(part: float) -> void:
	var eye: Vector3
	var at: Vector3
	if state in ["finale", "card"]:
		eye = finale.eye
		at = finale.look + Vector3(0, 3.4 if state == "card" else 0.0, 0)  # the card above must not cover the walrus
		part *= 0.55
	elif state == "choose":
		eye = Vector3(0, 2.5, -run.s + 5.6)
		at = Vector3(0, 1.0, -run.s - 3.0)
	else:
		var r := run.radius()
		eye = Vector3(run.x * 0.45, 6.6 + r * 0.75, -run.s + 8.4 + r * 1.25)
		at = Vector3(run.x * 0.45, 0.6, -run.s - 6.5 - r * 0.2)
	if state == "run":  # forward it goes along exactly, or the crowd would tremble
		var smooth := camera.position.lerp(eye, part * 0.6)
		var off := _off
		_off = lerpf(_off, eye.z + run.s, part * 0.5)
		camera.position = Vector3(smooth.x, smooth.y, -run.s + _off if off != INF else eye.z)
		_look = Vector3(lerpf(_look.x, at.x, part), lerpf(_look.y, at.y, part), at.z)
	else:
		camera.position = camera.position.lerp(eye, part)
		_look = _look.lerp(at, part)
		_off = camera.position.z + run.s
	_shake = maxf(0.0, _shake - get_process_delta_time() * 1.4)
	var jolt := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * _shake * 0.35
	camera.look_at_from_position(camera.position + jolt, _look, Vector3.UP)
	camera.position -= jolt


var _off := INF


func _screen(at: Vector3) -> Vector2:
	return camera.unproject_position(at) if not camera.is_position_behind(at) else Vector2(-500, -500)


func _unhandled_input(event: InputEvent) -> void:
	var press := event as InputEventMouseButton
	if press and press.pressed and state == "finale":
		finale.tap()
		if finale.kind == "walrus" and finale.time > 1.0 and finale.tickle < 1.0:
			Sounds.play(self, "giggle", -14.0, randf_range(0.7, 0.9))
			hud.poke(press.position)
	var drag := event as InputEventMouseMotion
	if state != "run" or drag == null or not drag.button_mask & MOUSE_BUTTON_MASK_LEFT:
		return
	if not _touched:
		_touched = true
	hud.hint(false)
	_idle = 0.0
	run.goal = clampf(run.goal + drag.relative.x / get_viewport().get_visible_rect().size.x * DRAG, -run.room(), run.room())


func _on_gate(row: FlockItem, which: int, gained: int) -> void:
	var gate := row.gates[which]
	var at := _screen(view.leader_at() + Vector3(0, 3.4, 0))
	match gate.kind:
		"plus", "more", "twice":
			Sounds.play(self, "flock_more", -7.0, 1.0 if gained < 10 else 1.12)
			hud.fly("+%d" % gained, at, Color("#9dffb0"), true)
			if gained >= 10:
				Sounds.play(self, "cheer", -12.0)
				_shake = maxf(_shake, 0.25)
		"minus":
			Sounds.play(self, "flock_less", -10.0)
			hud.fly("−%d" % -gained, at, Color("#ffaaa2"), true)
		"gold":
			Sounds.play(self, "success", -9.0)
		"rainbow":
			Sounds.play(self, "rainbow_beam", -9.0)
			Sounds.play(self, "flock_more", -9.0)
			hud.fly("+%d" % gained, at, Color("#f3c4ff"), true)


func _on_coins(count: int, _at: Vector2) -> void:
	hud.set_coins(run.coins)
	_coin_calm = 0.7
	_coin_pitch = minf(_coin_pitch + 0.05, 0.7)
	Sounds.play(self, "coin", -12.0, 0.95 + _coin_pitch)
	if count > 1:
		hud.fly("+%d" % count, _screen(view.leader_at() + Vector3(0, 2.8, 0)), Color("#ffe14d"), true)


func _on_land(which: int) -> void:
	world.go(run.road.lands[which])
	Sounds.play(self, "rainbow_bridge", -10.0)
	Sounds.play(self, "cheer", -12.0)
	hud.land(which)


func _on_arrived() -> void:
	state = "finale"
	won = Catalog.FLOCK_COINS[FlockRun.prize_step(run.count()) - 1]
	new_record = run.count() > int(Save.flock.best)
	Save.flock.runs = int(Save.flock.runs) + 1
	Save.flock.best = maxi(int(Save.flock.best), run.count())
	bank()
	view.clear_road()
	finale.begin()
	finale.frame(0.0)  # it knows at once where to look from: the camera flies there
	world.party()
	hud.set_finale(finale.kind)
	Sounds.play(self, "race_finish", -8.0)


func _on_finished() -> void:
	state = "card"
	hud.show_card(run.count(), run.coins + won, FlockRun.prize_step(run.count()), new_record, get_viewport().get_visible_rect().size * Vector2(0.5, 0.45))


## The coins go to the money box: also when the player leaves in the middle of the way.
func bank() -> void:
	if _banked:
		return
	_banked = true
	hud.hold_bank()
	if run.coins + won > 0:
		Save.add_coins(run.coins + won)
		Save.progress("coins", run.coins + won)
	Save.save_game()


func go_back() -> void:
	bank()
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and not hud.close_window():
		go_back()
