class_name Slide
extends Node3D
## The belly slide (docs/references/slide.jpg): the penguin slides by itself, a dragged finger moves it left and right.
## The track has no end and gets faster and harder. A snowman goes BOOM, takes one of three hearts and shakes a few coins out;
## without hearts the ride ends with a party.

## How much faster turbo is.
const TURBO := 6.5
const HEARTS := 3
## The great start from the workshop: metres a second, whatever comes; the seconds of its countdown.
const DASH := 51.0
const COUNT := 1.8
## The bought turbo is faster than the one lying on the ice, and smashes everything on a wide way.
const ROCKET := 11.0
## The magnet pulls coins from so many metres.
const PULL := 11.0
const UP := 6.4  # speed of the jump out of an ice hole
## Seconds on the ice after a swim before another hole may come.
const DRY := 28.0
## The coins of the ride are written down so often.
const NOTE := 3.0
## Metres to the side for a finger dragged across the whole screen: a third of it is enough from edge to edge.
const DRAG := 17.0
## High on the bank of a turn it goes so much faster.
const HIGH := 4.0
const LOST := 3
const FRIENDS := 4
const ROCKET_COINS := 18
## Metres from which the audience is drawn: farther away nobody could tell it from a post.
const SEEN := 52.0
const HEART := 0.45  # the height the penguin turns somersaults round

## Who slid last time: comes first again.
static var favourite := "kaniek"
## The climate the next ride begins with: every ride another one, so that also a short ride shows something new.
static var first_climate := 0

@onready var camera: Camera3D = %Camera
@onready var _sun: DirectionalLight3D = %Sun
@onready var _world: Environment = ($Env as WorldEnvironment).environment
@onready var _sea: MeshInstance3D = %Sea
@onready var _hud: SlideHud = %Hud

## choose (who slides?), count (3, 2, 1 before a great start), run, arrive (no more hearts, stopping), card.
var state := "choose"
var track: SlideTrack
var climate: SlideClimate
var runner: Penguin
var coins := 0
var hearts := HEARTS
var level := 0
var new_record := false
var s := 3.0
var u := 0.0
var height := 0.0
var speed := 0.0
## Where the finger has moved the penguin, metres from the middle.
var goal := 0.0
## How high on a bank the penguin rides: 0 = not at all, 1 = at the top.
var high := 0.0
## Seconds since the finger moved last: then the turns carry the penguin outwards.
var _idle := 0.0
var _praised := false
## Not in every turn: metres where the next praise may come.
var _praise_at := 0.0
var _carved := false
var _sway := 0.0
## The camera: how much farther back, and is it in the air (0..1)?
var _back := 0.0
var _air := 0.0
var _climb := 0.0
var _flying := false
## In the air from a ramp, not from anything else.
var _ramped := false
## The last surprise: which piece of the way and which of its two; the shaking of the volcano.
var _surprised := Vector2(-1, -1)
var _quake := 0.0
var _boost := 0.0
## Metres since the last frame: who is fast must not jump over the things on the way.
var _stride := 0.0
## The great start goes on until this place.
var _dash_from := 0.0
var _dash_to := 0.0
var _counted := 0
var _count_time := 0.0
var _jet: AudioStreamPlayer
var _trembled := 0.0
## Seconds left of each power, and how many it had.
var powers: Dictionary[String, float] = {}
## The powers that carry the penguin or go along with it.
var kit: SlidePowers
## The loop, the steep hill and so on.
var moments: SlideMoments
## What it slides on (Save.slide.gear).
var gear: SlideGear
## What one sees and hears of the speed.
var rush: SlideRush
## Speed on top from a great moment or an arrow: it goes away slowly.
var _rush := 0.0
## Hearts at the start of this ride (the workshop gives more).
var most := HEARTS
## The swim ring bounces once after every gate.
var _bounces := 1
## Seconds to the next seed of the melon.
var _seed := 1.0
var _third := 0
var _full: Dictionary[String, float] = {}
## The sea under the ice while the penguin swims there.
var deep: SlideDeep
var _diving := false
## Coins flying to the magnet: {item, from, t}.
var _pulled: Array[Dictionary] = []
var _flames: CPUParticles3D
var _bubbles: CPUParticles3D
var _murmur: AudioStreamPlayer
var _swerve := 0.0
var _rig: Node3D
var _friends: Array[Penguin] = []
## Where each friend stands: a seat of the track.
var _seats: Array[Dictionary] = []
var _safe := 0.0
var _stop_from := 0.0
var _stop_way := 0.0
var _record := 0
var _combo := 0
var _combo_left := 0.0
var _cheered := 0.0
var _time := 0.0
var _arrived := 0.0
var _touched := false
var _banked := false
var _noted := 0.0
var _look := Vector3.ZERO
var _wind: AudioStreamPlayer
var _spray: CPUParticles3D
var _shadow: MeshInstance3D


func _ready() -> void:
	ShaderWarm.run()
	Game.quality_changed.connect(_on_quality_changed)
	_on_quality_changed()
	for what: String in Catalog.POWERS:
		powers[what] = 0.0
	track = SlideTrack.new()
	add_child(track)
	for what: String in Save.powers:
		track.powers.append(what)
	for i in SlideTheme.ORDER.size():
		track.themes.append(SlideTheme.make(SlideTheme.ORDER[(first_climate + i) % SlideTheme.ORDER.size()]))
	track.luck = int(Save.slide_part("luck"))
	track.rich = Save.slide_part("coin")
	track.quick = Save.slide_part("speed")
	track.build(randi())
	climate = SlideClimate.new()
	add_child(climate)
	climate.set_up(_world, _sun, _sea, track.theme_at(0.0))
	_rig = Node3D.new()
	add_child(_rig)
	gear = SlideGear.new()
	_rig.add_child(gear)
	most = HEARTS + int(Save.slide_part("heart"))
	hearts = most
	_spray = CPUParticles3D.new()
	_spray.mesh = Puff.ball(Color("#f4fbff"), 0.075)
	_spray.amount = 60
	_spray.lifetime = 0.55
	_spray.direction = Vector3(0, 0.8, 1)
	_spray.spread = 35.0
	_spray.initial_velocity_min = 1.5
	_spray.initial_velocity_max = 3.6
	_spray.scale_amount_min = 0.4
	_spray.scale_amount_max = 1.6
	_spray.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_spray.emission_box_extents = Vector3(0.38, 0.02, 0.1)
	_spray.emitting = false
	add_child(_spray)
	_shadow = MeshInstance3D.new()
	_shadow.mesh = SlideTrack._shadow_mesh(0.75)
	add_child(_shadow)
	_flames = _trail(Color("#ff9a2e"), 0.15, 44, 0.26)
	_flames.local_coords = true  # a jet behind the penguin, not a trail on the ice
	_flames.initial_velocity_min = 4.0
	_flames.initial_velocity_max = 8.5
	_bubbles = _trail(Color("#d8f6ff"), 0.07, 24, 1.1)
	_bubbles.mesh = SlidePainted.bubble()
	_bubbles.scale_amount_min = 0.10
	_bubbles.scale_amount_max = 0.34
	_bubbles.gravity = Vector3(0, 3.0, 0)
	Game.music.play("slide_song")
	_murmur = Sounds.loop(self, "underwater", -14.0)
	_wind = Sounds.loop(self, "glide", -60.0)
	_wind.play()
	_hud.back_pressed.connect(go_back)
	_hud.powers_bought.connect(func() -> void: get_tree().reload_current_scene())
	_hud.go_pressed.connect(start)
	_hud.rocket_pressed.connect(count_down)
	_jet = Sounds.loop(self, "slide_jet_loop", -9.0)
	_hud.chosen.connect(change_runner)
	_hud.gear_changed.connect(func() -> void:
		if state == "choose":
			gear.wear(Save.slide.gear, favourite)
			runner.transform = Transform3D(Basis.IDENTITY, Vector3(0, -HEART, 0))
			most = HEARTS + int(Save.slide_part("heart"))
			hearts = most
			track.quick = Save.slide_part("speed")
			Puff.burst(self, _rig.position, 24))
	_hud.again_pressed.connect(func() -> void: get_tree().reload_current_scene())
	kit = SlidePowers.new()
	kit.ride = self
	add_child(kit)
	moments = SlideMoments.new()
	moments.ride = self
	add_child(moments)
	rush = SlideRush.new()
	rush.ride = self
	add_child(rush)
	if not favourite in Save.penguins:
		favourite = Save.penguins[0]
	_dress(favourite)
	_look = _camera_goal()[1]
	camera.position = _camera_goal()[0]


func _trail(color: Color, size: float, amount: int, time: float) -> CPUParticles3D:
	var trail := CPUParticles3D.new()
	trail.mesh = Puff.ball(color, size)
	trail.amount = amount
	trail.lifetime = time
	trail.direction = Vector3(0, 0.15, 1)
	trail.spread = 14.0
	trail.gravity = Vector3.ZERO
	trail.initial_velocity_min = 1.0
	trail.initial_velocity_max = 4.0
	trail.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	trail.emission_sphere_radius = 0.22
	trail.scale_amount_min = 0.5
	trail.scale_amount_max = 1.4
	var fade := Curve.new()
	fade.add_point(Vector2(0, 1))
	fade.add_point(Vector2(1, 0.1))
	trail.scale_amount_curve = fade
	trail.emitting = false
	add_child(trail)
	return trail


## Puts the chosen penguin on the start, and its friends in the audience.
func _dress(species: String) -> void:
	if runner:
		runner.queue_free()
	runner = _penguin(species)
	_rig.add_child(runner)
	runner.position.y = -HEART
	gear.wear(Save.slide.gear, species)
	_hud.show_runner(species, Save.penguins.size() > 1)
	for friend in _friends:
		friend.queue_free()
	_friends.clear()
	_seats.clear()
	var others := Save.penguins.filter(func(who: String) -> bool: return who != species)
	others.shuffle()
	for who: String in others.slice(0, FRIENDS):
		var friend := _penguin(who)
		add_child(friend)
		_friends.append(friend)
		_seats.append({})
		_sit(_friends.size() - 1)
	_move_runner(0.0)


static func _penguin(species: String) -> Penguin:
	var who := Penguin.new()
	who.species = species
	who.playful = false
	who.pitch = Catalog.PITCH.get(species, 1.0)
	who.snow = Save.snow(species)
	who.ready.connect(func() -> void: Wear.dress(who, Save.worn(species)))
	return who


func change_runner(species: String) -> void:
	if state != "choose" or not species in Save.penguins:
		return
	favourite = species
	_dress(favourite)
	Puff.burst(self, _rig.position, 24)
	runner.trick("hop")
	runner.quack()


## Three, two, one: the great start from the workshop. The penguin gets ready and the rocket warms up.
func count_down() -> void:
	if state != "choose" or Save.slide_part("start") <= 0.0:
		return
	state = "count"
	_count_time = 0.0
	_counted = 0
	_hud.set_running(hearts)
	runner.eyes = "happy"
	runner.quack()


func _count_on(delta: float) -> void:
	# the next climate has to be there before the rocket: it comes very soon
	if _counted == 3 and _count_time < 5.0 and track.themes.size() > 1 and track.themes[1].loading():
		_count_time = minf(_count_time, COUNT - 0.1)
	_count_time += delta
	_quake = maxf(_quake, 0.12 + 0.3 * _count_time / COUNT)
	var now := mini(3, 1 + int(_count_time / COUNT * 3.0))
	if now > _counted:
		_counted = now
		_hud.shout(str(4 - now), [Color("#ffffff"), Color("#ffe14d"), Color("#ff9a4d")][now - 1], true)
		Sounds.play(self, "race_beep", -4.0, 0.9 + 0.1 * now)
		Puff.burst(self, _rig.position - Vector3(0, 0.3, -0.5), 10 + 8 * now, 70.0, 3.0, Color("#ffffff"), 0.16, 0.8)
		Buzz.go(30 + 15 * now)
	if _count_time >= COUNT:
		start(true)


## Is the great start still on? Until _dash_over(), not only until the last metre: whoever stands just there must not hurt either.
func dashing() -> bool:
	return state == "run" and _dash_to > 0.0


## Nothing can stop the penguin now.
func mighty() -> bool:
	return dashing() or powers.turbo > 0.0 or kit.smashes()


func _dash(delta: float) -> void:
	if _dash_to <= 0.0:
		return
	if s >= _dash_to:
		_dash_over()
		return
	_hud.show_dash((_dash_to - s) / (_dash_to - _dash_from), int(ceilf(_dash_to - s)))
	_quake = maxf(_quake, 0.16)
	_trembled -= delta
	if _trembled <= 0.0:
		_trembled = 0.25
		Buzz.go(40, 0.3)


## The fire goes out with a wave of snow: it sweeps away whoever stands just ahead, so that nobody runs into anything while slowing down.
func _dash_over() -> void:
	_dash_to = 0.0
	_hud.show_dash(0.0, 0)
	_jet.stop()
	_safe = maxf(_safe, 2.5)
	runner.eyes = "open"
	Sounds.play(self, "slide_wave", -3.0)
	Buzz.go(70)
	for k in 5:
		Puff.burst(self, track.place(s + 3.0 + k * 3.0, (k - 2) * 1.3, 0.4), 16, 80.0, 5.0, Color("#ffffff"), 0.20, 0.9)
	for item in track.items:
		if item.kind == "snowman" and not item.has("met") and float(item.s) > s and float(item.s) < s + 110.0:
			item["met"] = true
			if is_instance_valid(item.node):
				Puff.burst(self, (item.node as Node3D).position + Vector3(0, 0.8, 0), 24, 80.0, 5.0, track.theme_at(item.s).crumbs, 0.15, 1.0)
				(item.node as Node3D).hide()


## Off we go: a hop round, onto the belly and down.
func start(rocket := false) -> void:
	if state != "choose" and state != "count":
		return
	state = "run"
	first_climate = (first_climate + 1) % SlideTheme.ORDER.size()
	speed = 24.0 if rocket else 3.0
	_hud.set_running(hearts)
	_bounces = 1
	_record = Save.records.get("slide", 0)
	runner.quack()
	Sounds.play(self, "jump", -8.0)
	if track.theme_at(s).wet:
		_murmur.play()
	_climb = 4.0
	_flying = true
	_hud.hint(true)
	if rocket:
		_dash_from = s
		_dash_to = s + Save.slide_part("start")
		Sounds.play(self, "slide_dash", -1.0)
		_jet.play()
		_hud.shout("SLIDE_ROCKET", Color("#ffb14d"), true)
		_quake = 0.9
		Buzz.go(160)
		for color: Color in [Color("#ffffff"), Color("#ffb14d"), Color("#ff7a3c")]:
			Puff.burst(self, _rig.position - Vector3(0, 0.2, -0.6), 34, 75.0, 7.0, color, 0.22, 1.0)
		runner.eyes = "happy"


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_time += delta
	match state:
		"count":
			_count_on(delta)
		"run":
			_slide(delta)
		"arrive", "card":
			_brake(delta)
	track.follow(s)
	_move_runner(delta)
	rush.step(delta)
	_watch_friends(delta)
	if state == "run":
		_watch_surprises(delta)
	_animate()
	var slow := 1.0 - exp(-3.5 * delta)
	_air = lerpf(_air, float(kit.flying()), slow)
	_back = lerpf(_back, (2.4 if kit.carry in ["whale", "roller"] else 2.0 if kit.flying() else kit.train.size() * 0.95) if state == "run" and deep == null else 0.0, slow)
	var view := _camera_goal()
	var quick := 1.0 - exp(-(clampf(speed * 0.45, 9.0, 27.0) if state == "run" and s > 14.0 else 2.6) * delta)  # not left behind
	camera.position = camera.position.lerp(view[0], quick)
	_look = _look.lerp(view[1], quick)
	_sway = lerpf(_sway, moments.now.sway(moments.q, u) if moments.now else track.lean(s + 4.0) * 0.17 if state == "run" and deep == null else 0.0, 1.0 - exp(-3.0 * delta))
	camera.look_at(_look)
	_hud.set_speed(moments.shown() if state != "card" else 0.0, dashing() or rush.tier == 3)
	if rush.tier >= 2:  # only a little: nobody should feel sick
		camera.rotation += Vector3(sin(_time * 61.0), cos(_time * 47.0), 0) * (0.0012 if rush.tier == 2 else 0.0022)
	if _quake > 0.0:  # the volcano
		_quake = maxf(0.0, _quake - delta * 0.7)
		camera.rotation += Vector3(sin(_time * 50.0), cos(_time * 50.0 * 1.3), 0) * 0.012 * _quake
	camera.rotate_object_local(Vector3.BACK, _sway)
	camera.fov = lerpf(camera.fov, _lens(), 1.0 - exp(-5.0 * delta))
	_sea.position = Vector3(0, _sea.position.y, camera.position.z - 60.0)
	_wind.volume_db = lerpf(_wind.volume_db, -60.0 if speed < 1.0 else (-16.0 if _flying else -9.0) + 3.0 * SlideRush.wild(speed), 1.0 - exp(-6.0 * delta))
	_wind.pitch_scale = clampf(0.75 + speed / 40.0, 0.7, 1.4)


## The faster, the wider: the edges of the picture fly past.
func _lens() -> float:
	if state != "run":
		return 58.0
	if deep:
		return minf(58.0 + (speed - 10.0) * 0.7, 80.0)
	var wide := 58.0 + (speed - 10.0) * 0.72
	if moments.now:
		return clampf(wide, 58.0, 84.0)
	if _boost > 0.0 or powers.turbo > 0.0:
		wide = maxf(wide + 4.0, 76.0)
	return clampf(wide, 58.0, 91.0)


# --- sliding ---

func _slide(delta: float) -> void:
	_steer(delta)
	_dash(delta)
	if moments.step(delta):
		kit.step_aside(delta)
		_attract(delta)
		_count(delta)
		return
	if _boost > 0.0 and _boost <= delta:
		_rush = maxf(_rush, TURBO)
	_boost = maxf(0.0, _boost - delta)
	_rush = maxf(0.0, _rush - 2.4 * delta)
	_safe = maxf(0.0, _safe - delta)
	for what in powers:
		if powers[what] > 0.0 and not _diving:
			powers[what] = maxf(0.0, powers[what] - delta)
			if what == "hole" and track.under_moment(s):  # never up into the middle of a loop
				powers[what] = maxf(powers[what], 0.1)
			if powers[what] == 0.0:
				_power_ends(what)
		_hud.show_power(what, powers[what] / _full.get(what, 1.0))
	var wanted := track.pace(s) + (ROCKET if powers.turbo > 0.0 else maxf(TURBO, _rush) if _boost > 0.0 else _rush)
	_ride_bank(delta)
	wanted = maxf(6.0, wanted + HIGH * high + kit.faster() + (gear.faster() if kit.carry == "" else 0.0))
	if dashing():
		wanted = maxf(DASH, wanted + 4.0)
	speed = move_toward(speed, wanted, (45.0 if dashing() else 20.0 if speed > wanted + 2.0 else 22.0 if _boost > 0.0 or kit.carry != "" else 9.0 + 0.5 * maxf(0.0, wanted - speed)) * delta)
	_stride = speed * delta
	s += _stride
	if deep:
		height = lerpf(height, 0.55 + 0.25 * sin(_time * 1.7), 1.0 - exp(-4.0 * delta))
		deep.follow(s, _time)
		for coin in deep.take(s, u, 5.0 if powers.magnet > 0.0 else 0.0):
			_pull(coin)
	elif not _diving:
		_fly(delta)
		_meet()
	if gear.id == "melon" and deep == null and not _diving and kit.carry == "":
		_shoot(delta)
	kit.step(delta)
	_attract(delta)
	_count(delta)


## The finger (or the arrows) says where to, and the penguin follows.
func _steer(delta: float) -> void:
	var arrows := Input.get_axis("ui_left", "ui_right")
	if arrows != 0.0:
		_touched = true
		_idle = 0.0
		goal = clampf(goal + arrows * 9.0 * delta, -_limit(), _limit())
	var before := u
	u = move_toward(u, lerpf(u, goal, 1.0 - exp(-16.0 * delta)), 14.0 * delta)
	_swerve = lerpf(_swerve, (u - before) / maxf(delta, 0.001), 1.0 - exp(-10.0 * delta))
	if _touched or s > 90.0:
		_hud.hint(false)


func _count(delta: float) -> void:
	_combo_left -= delta
	if _combo_left <= 0.0:
		_combo = 0
	_hud.set_metres(metres())
	_noted += delta
	if _noted > NOTE:
		_note()
	if SlideTrack.level(s) > level:
		_next_level()
	if _record > 0 and not new_record and metres() > _record:
		new_record = true
		_hud.shout("SLIDE_RECORD", Color("#ffe14d"))
		Sounds.play(self, "success", -4.0)
		_confetti(s + 7.0)


## In a turn: the ice carries the penguin up the bank when nobody steers, and up there it is fast.
func _ride_bank(delta: float) -> void:
	_idle += delta
	var turn := track.lean(s) if deep == null and not _diving else 0.0
	if absf(turn) > 0.3 and _idle > 0.35:
		goal = clampf(goal + turn * 1.5 * delta, -_limit(), _limit())
	var up := smoothstep(0.35, 0.85, u * signf(turn) / track.half) * smoothstep(0.3, 0.8, absf(turn)) if not _flying else 0.0
	high = lerpf(high, up, 1.0 - exp(-6.0 * delta))
	if absf(turn) > 0.6 and not _carved:
		_carved = true
		Sounds.play(self, "slide_carve", -9.0, randf_range(0.92, 1.08))
	elif absf(turn) < 0.2:
		_carved = false
		_praised = false
	if high > 0.7 and not _praised and s > _praise_at and kit.carry == "" and not _flying:
		_praised = true
		_praise_at = s + 180.0
		runner.eyes = "happy"
		runner.quack()
		Sounds.play(self, "slide_high", -7.0)
		_hud.shout("SLIDE_HIGH", Color("#8dff9a"))
		get_tree().create_timer(1.6).timeout.connect(func() -> void:
			if is_instance_valid(runner) and state == "run" and not _flying and powers.magnet <= 0.0 and powers.turbo <= 0.0:
				runner.eyes = "open")


func metres() -> int:
	return maxi(0, int((_stop_from if state in ["arrive", "card"] else s) - 3.0))


## Through an ice gate: coins for bravery, another light and a harder way.
func _next_level() -> void:
	level += 1
	_bounces = 1
	climate.go(track.theme_at(s), level / track.themes.size())
	_wet(track.theme_at(s).wet)
	coins += 5
	_hud.set_coins(coins)
	_hud.shout(tr("SLIDE_LEVEL") % (level + 1), Color("#8dff9a"))
	Sounds.play(self, "fanfare", -9.0, 1.1)
	Sounds.play(self, "cheer", -8.0)
	_confetti(s + 6.0)


## Into the sea through the wall of water, or out of it.
func _wet(now: bool) -> void:
	if now == _murmur.playing:
		return
	Sounds.play(self, "slide_dive", -3.0, 1.0 if now else 1.2)
	for i in 3:
		Puff.burst(self, track.place(s + 1.5 + i, (i - 1) * 1.6, 0.8), 26, 80.0, 6.5, Color("#c9f4ff"), 0.13, 1.0)
	if now:
		_murmur.play()
	else:
		_murmur.stop()


func _confetti(at: float) -> void:
	for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b")]:
		Puff.burst(self, track.place(at, randf_range(-2.0, 2.0), 1.5), 22, 60.0, 8.0, color, 0.08, 1.6)


static func _limit() -> float:
	return SlideTrack.ROAD - 0.4


## Up the ramp, off its end, and down again.
func _fly(delta: float) -> void:
	if kit.flying():
		_flying = false
		_climb = 0.0
		height = lerpf(height, kit.height_at(s), 1.0 - exp(-3.2 * delta))
		return
	var ground := track.ramp_height(s, u)
	if _flying:
		_climb -= track.gravity(s) * delta * (SlideGear.FALL.get(gear.id, 1.0) if _climb < 1.5 and kit.carry == "" else 1.0)
		height += _climb * delta
		if height <= ground and _climb < 0.0:
			_flying = false
			height = ground
			Puff.burst(self, _rig.position - Vector3(0, 0.3, 0), 26, 70.0, 3.2, Color("#f4fbff"), 0.09)
			Sounds.play(self, "egg_land", -14.0, 1.4)
			runner.eyes = "open"
			if gear.id == "surf" and state == "run" and _ramped:
				coins += SlideGear.JUMP_COINS
				_hud.set_coins(coins)
				_hud.shout("+%d" % SlideGear.JUMP_COINS, Color("#ffd23c"))
				Sounds.play(self, "floe_coins", -8.0)
			_ramped = false
	elif ground < height - 0.25:  # the end of a ramp
		_flying = true
		_climb = SlideTrack.LAUNCH * (SlideGear.JUMP.get(gear.id, 1.0) if kit.carry == "" else 1.0)
		_ramped = true
		runner.eyes = "happy"
		runner.quack()
		Sounds.play(self, "slide_moon_jump" if track.theme_at(s).floats else "jump", -6.0, randf_range(0.95, 1.1))
		var roll := create_tween()
		var side := -1.0 if randf() < 0.5 else 1.0
		roll.tween_method(func(t: float) -> void: _rig.set_meta("roll", t * TAU * side), 0.0, 1.0, 0.85).set_trans(Tween.TRANS_SINE)
		if kit.carry == "" and not dashing():  # too many words at once
			_hud.shout("SLIDE_JUMP", Color("#7fe9ff"))
	else:
		height = lerpf(height, ground, 1.0 - exp(-25.0 * delta))


func _meet() -> void:
	var dash := dashing()
	for item in track.items:
		var ahead: float = float(item.s) - s
		if ahead > (2.2 if dash else 1.2):  # (the others may have been passed in this very frame: _stride)
			break
		if item.has("met"):
			continue
		var aside: float = absf(float(item.u) - u)
		if dash and (item.kind in track.powers or item.kind == "boost"):  # far too fast to pick it up: it bursts into coins
			if item.kind != "boost" and item.kind != "hole" and ahead < 1.0:
				item["met"] = true
				(item.node as Node3D).hide()
				Puff.burst(self, (item.node as Node3D).position, 26, 80.0, 4.5, Color("#ffd84d"), 0.09, 0.7)
				coins += 5
				_hud.set_coins(coins)
				Sounds.play(self, "floe_coins", -9.0)
			continue
		match item.kind:
			"coin":  # generous: small fingers are not exact
				if ahead > -1.0 - _stride and aside < kit.reach(true) + SlideGear.REACH.get(gear.id, 0.0) and absf(float(item.h) - height) < (2.2 if kit.smashes() else 1.3):
					item["met"] = true
					_collect(item)
			"magnet", "turbo", "friends", "goldfish":
				if ahead > -1.0 - _stride and aside < 1.25 and height < 1.6:
					item["met"] = true
					_power(item)
			"heli", "balloons", "whale", "roller", "ufo":  # one ride at a time
				if ahead > -1.0 - _stride and aside < 1.25 and height < 1.6 and kit.carry == "":
					item["met"] = true
					_power(item)
			"hole":
				if ahead < 0.5 and ahead > -0.9 - _stride * 0.7 and aside < 1.15 and height < 0.6 and kit.carry == "":
					item["met"] = true
					_dive()
					return
			"heart":
				if ahead > -1.0 - _stride and (dash or aside < 1.0 and height < 1.3):
					item["met"] = true
					_heal(item)
			"boost":
				if kit.carry == "" and ahead < 0.9 and ahead > -0.9 - _stride * 0.7 and aside < 1.35 and height < 0.4:
					item["met"] = true
					_boost = maxf(1.5, 22.0 / speed)
					runner.eyes = "happy"
					Sounds.play(self, "boost", -5.0)
					Puff.burst(self, _rig.position, 30, 60.0, 4.0, Color("#6ff5ff"), 0.07)
					_hud.shout("SLIDE_FAST", Color("#ffe14d"))
			"snowman":
				var strong := dash or kit.smashes() or powers.turbo > 0.0 and not kit.flying()
				if ahead < (2.2 if dash else 1.3 if kit.smashes() else 0.7) and ahead > -0.7 - _stride * 0.6 and aside < maxf(kit.reach(false), 1.7 if strong and not kit.smashes() else 0.0) and height < (3.0 if strong else 1.0) and (_safe <= 0.0 or strong):
					item["met"] = true
					_crash(item)
					if state != "run":
						return
	if powers.magnet > 0.0 or dash:
		for item in track.items:
			if float(item.s) - s > (PULL * 1.6 if dash else PULL):
				break
			if item.kind == "coin" and not item.has("met") and float(item.s) > s - 1.0:
				item["met"] = true
				_pull(item)


# --- powers ---

func _power(item: Dictionary) -> void:
	var what: String = item.kind
	(item.node as Node3D).hide()
	Puff.burst(self, (item.node as Node3D).position, 26, 80.0, 4.5, Color("#bdf3ff"), 0.08, 0.7)
	Puff.burst(self, (item.node as Node3D).position, 12, 80.0, 3.5, Color("#ffd84d"), 0.07, 0.7)
	_switch_on(what)
	runner.eyes = "happy"
	runner.quack()
	if what in SlidePowers.NEW:
		kit.begin(what, powers[what])
	if what == "turbo":
		Sounds.play(self, "rocket", -7.0)


func _switch_on(what: String) -> void:
	_full[what] = maxf(Save.power_seconds(what), 1.0) * SlideGear.LONGER.get(gear.id, 1.0)
	powers[what] = _full[what]
	Sounds.play(self, "power", -4.0)
	_hud.shout("POWER_" + what.to_upper(), {"magnet": Color("#ff8c8c"), "turbo": Color("#ffe14d"), "hole": Color("#7fe9ff")}.get(what, SlidePowers.COLORS.get(what, Color.WHITE)))


func _power_ends(what: String) -> void:
	match what:
		"hole":
			_surface()
		"turbo":  # nobody should hit a snowman just because the rocket went out
			_safe = maxf(_safe, 1.2)
			Puff.burst(self, _rig.position, 14, 60.0, 2.0, Color("#c9d3dc"), 0.12)
	if what != "hole":
		runner.eyes = "open"
	if what in SlidePowers.NEW:
		kit.finish(what)


## A coin on its way to the magnet (or straight into the beak).
func _pull(item: Dictionary) -> void:
	_pulled.append({"item": item, "from": (item.node as Node3D).position, "t": 0.0})


func _attract(delta: float) -> void:
	var fast := moments.now != null and moments.now.turbo  # so many: they may not hide the penguin
	for one in _pulled.duplicate():
		one.t = float(one.t) + delta * (7.0 if fast else 3.6)
		var t := minf(one.t, 1.0)
		if not is_instance_valid(one.item.node):  # never touch what is gone: on a phone the whole game would close
			_pulled.erase(one)
			coins += int(one.item.worth)
			_hud.set_coins(coins)
			continue
		(one.item.node as Node3D).position = (one.from as Vector3).lerp(_rig.position + Vector3(0, 0.3, 0), t * t)
		if fast:
			(one.item.node as Node3D).scale = Vector3.ONE * lerpf(1.3, 0.3, t)
		if t >= 1.0:
			_pulled.erase(one)
			_collect(one.item)


## Coins that have not arrived yet are the player's anyway.
func _all_arrive() -> void:
	for one in _pulled:
		coins += int(one.item.worth)
		if is_instance_valid(one.item.node):
			(one.item.node as Node3D).hide()
	if not _pulled.is_empty():
		_hud.set_coins(coins)
	_pulled.clear()


## Splash! Into the ice hole; the picture changes behind a curtain of bubbles.
func _dive() -> void:
	_diving = true
	_switch_on("hole")
	Sounds.play(self, "splash", -3.0)
	Puff.burst(self, _rig.position, 46, 40.0, 6.5, Color("#bfeaff"), 0.10, 0.9)
	create_tween().tween_property(self, "height", -1.6, 0.22)
	_hud.curtain(_go_under)


func _go_under() -> void:
	_diving = false
	if state != "run":
		return
	_boost = 0.0
	_flying = false
	height = 0.0
	deep = SlideDeep.new()
	add_child(deep)
	var fast := track.pace(s) + (ROCKET * 0.5 if powers.turbo > 0.0 else 0.0)
	deep.build(track, s, s + fast * powers.hole)
	_show_top(false)
	climate.paused = true
	var sky := (_world.sky.sky_material as ProceduralSkyMaterial)
	for what: String in ["sky_top_color", "sky_horizon_color", "ground_bottom_color", "ground_horizon_color"]:
		sky.set(what, SlideDeep.DEEP)
	_world.fog_light_color = SlideDeep.DEEP
	_world.fog_depth_begin = 7.0
	_world.fog_depth_end = 62.0
	_world.ambient_light_color = Color(0.62, 0.86, 1.0)
	_sun.light_color = Color(0.75, 0.95, 1.0)
	_sun.light_energy = 0.7
	_murmur.play()
	Game.music.under_water(true)
	runner.eyes = "happy"


## Out through another hole, high into the air.
func _surface() -> void:
	_diving = true
	_hud.curtain(func() -> void:
		_diving = false
		if deep == null:
			return
		_top_again()
		track.clear(s - 6.0, s + 20.0)
		track.no_holes(s + track.pace(s) * DRY)
		var hole := MeshInstance3D.new()
		hole.mesh = track.model("Hole")
		hole.position = track.place(s, u)
		hole.basis = track.leaning(s, u)
		track.add_child(hole)
		get_tree().create_timer(6.0).timeout.connect(hole.queue_free)
		height = 0.0
		_flying = true
		_climb = UP
		_safe = 1.5
		runner.quack()
		Sounds.play(self, "splash", -3.0, 1.15)
		Sounds.play(self, "jump", -6.0)
		Puff.burst(self, _rig.position, 50, 30.0, 7.5, Color("#bfeaff"), 0.10, 1.0)
		_hud.shout("SLIDE_JUMP", Color("#7fe9ff")))


func _top_again() -> void:
	_all_arrive()  # coins still flying to the magnet would go away with the sea
	deep.queue_free()
	deep = null
	_murmur.stop()
	Game.music.under_water(false)
	_show_top(true)
	climate.paused = false
	climate.paint()


func _show_top(on: bool) -> void:
	kit.visible = on
	track.visible = on
	_sea.visible = on and not track.theme_at(s).floats
	_shadow.visible = on
	for friend in _friends:
		friend.visible = on


func _collect(item: Dictionary) -> void:
	coins += int(item.worth)
	kit.coin_taken()
	if gear.id == "sledge":  # every third one counts double
		_third += 1
		if _third % 3 == 0:
			coins += int(item.worth)
			Sounds.play(self, "gold_ting", -13.0, randf_range(0.95, 1.1))
			Puff.burst(self, _rig.position + Vector3(0, 0.9, 0), 8, 80.0, 3.0, Color("#ffe98a"), 0.06, 0.6)
	_combo = _combo + 1 if _combo_left > 0.0 else 0
	_combo_left = 0.7
	Sounds.play(self, "coin", -7.0, 1.0 + 0.06 * mini(_combo, 14))
	var great := int(item.worth) > 1
	if great:
		Sounds.play(self, "success", -8.0)
		if moments.now == null or not moments.now.turbo:  # there are so many of them then
			_hud.shout("+%d" % item.worth, Color("#ffd23c"))
	_hud.set_coins(coins)
	var node: Node3D = item.node
	if moments.now == null or not moments.now.turbo:
		Puff.burst(self, node.position, 14 if great else 7, 80.0, 2.6, Color("#ffd84d"), 0.05, 0.5)
	var from := node.position
	var jump := node.create_tween().set_parallel()  # its own: it ends together with the coin when the sea goes away
	# along with the penguin, up and away
	jump.tween_method(func(t: float) -> void: node.position = from.lerp(_rig.position + Vector3(0, 1.5, 0), t), 0.0, 1.0, 0.22)
	jump.tween_property(node, "scale", Vector3.ONE * 0.05, 0.10).set_delay(0.14)
	jump.chain().tween_callback(node.queue_free)


func _heal(item: Dictionary) -> void:
	(item.node as Node3D).hide()
	Puff.burst(self, (item.node as Node3D).position, 16, 80.0, 3.2, Color("#ff6f8a"), 0.07, 0.6)
	Sounds.play(self, "success", -6.0, 1.15)
	runner.quack()
	if hearts < most:
		hearts += 1
		_hud.set_hearts(hearts)
	else:
		coins += 5
		_hud.set_coins(coins)
		_hud.shout("+5", Color("#ffd23c"))


func _crash(item: Dictionary) -> void:
	var node: Node3D = item.node
	Puff.burst(self, node.position + Vector3(0, 0.6, 0), 60, 75.0, 6.0, track.theme_at(s).crumbs, 0.15, 1.1)
	Puff.burst(self, node.position + Vector3(0, 1.0, 0), 14, 60.0, 5.0, Color("#d5e8f8"), 0.26, 1.0)
	node.hide()
	Sounds.play(self, "snow_boom", -2.0)
	_hatch(node)
	if (gear.id != "ring" or _bounces <= 0) and not dashing():
		_hud.shout("SLIDE_BOOM", Color("#ff8a5c"), true)
	if _boost > 0.0 or mighty():  # turbo goes right through, and the snowman had coins in the belly
		coins += 3
		kit.grow()
		_hud.set_coins(coins)
		return
	if gear.id == "ring" and _bounces > 0:  # boing! The duck takes it
		_bounces -= 1
		_safe = 1.8
		_climb = 5.4
		_flying = true
		runner.eyes = "happy"
		runner.quack()
		Sounds.play(self, "belly_boing", -3.0)
		_hud.shout("SLIDE_BOING", Color("#ffe14d"))
		return
	_safe = 1.6
	speed = 3.2
	_rush = 0.0
	runner.quack()
	runner.trick("wobble")
	hearts -= 1
	_hud.set_hearts(hearts)
	var lost := mini(coins, LOST)
	coins -= lost
	_hud.set_coins(coins)
	for i in lost:
		var coin := MeshInstance3D.new()
		coin.mesh = track.model("Coin")
		add_child(coin)
		var from := _rig.position
		var away := Vector3((i - (lost - 1) / 2.0) * 1.3, 0, randf_range(-3.5, -1.5))
		var fall := create_tween()
		fall.tween_method(func(t: float) -> void:
			coin.position = from + away * t + Vector3.UP * (sin(t * PI) * 2.4 - 0.6 * t)
			coin.rotation.y = t * 14.0
			coin.scale = Vector3.ONE * clampf((1.0 - t) * 4.0, 0.05, 1.0), 0.0, 1.0, 0.9)
		fall.tween_callback(coin.queue_free)
	if hearts <= 0:
		_finish()


## In the valley of the dinosaurs a baby sat in the egg: it hops away, glad to be out. In space the visitor flies home on its saucer (SlideTheme.visitor).
func _hatch(egg: Node3D) -> void:
	var theme := track.theme_at(s)
	if not theme.has("Hatchling"):
		return
	var baby := MeshInstance3D.new()
	baby.mesh = theme.mesh("Hatchling")
	add_child(baby)
	var from := egg.position
	var side := -1.0 if track.shore(s, -1.0) > 0.0 and randf() < 0.5 else 1.0
	var to := from + egg.global_basis.orthonormalized() * Vector3(side * 6.5, 0.0, -9.0)
	baby.rotation.y = atan2(to.x - from.x, to.z - from.z)
	if theme.visitor != "hop" and theme.visitor != "fly":
		_goes_home(theme, baby, from, side, to)
		return
	var away := baby.create_tween()
	if theme.visitor == "fly":
		baby.rotation.y = 0.0
		Sounds.play(self, "slide_ufo_bye", -5.0)
		away.tween_method(func(t: float) -> void:
			baby.position = from + Vector3(side * (3.2 * sin(t * 3.0) + 16.0 * t * t * t), 0.8 + 2.2 * minf(t * 3.0, 1.0) + 24.0 * t * t * t, -7.0 * t - 34.0 * t * t)
			baby.rotation = Vector3(0, sin(t * 9.0) * 0.5, 0.32 * sin(t * 12.0))
			baby.scale = Vector3.ONE * 1.1 * clampf((1.0 - t) * 5.0, 0.05, 1.0), 0.0, 1.0, 2.0)
		away.tween_callback(baby.queue_free)
		return
	Sounds.play(self, "chick_march", -8.0, 1.25)
	away.tween_method(func(t: float) -> void:
		var step := absf(sin(t * PI * 5.0))
		baby.position = from.lerp(to, t) + Vector3(0, 1.0 * step + 0.4, 0)
		baby.scale = Vector3(1.1, 0.95 + 0.25 * step, 1.1) * clampf((1.0 - t) * 6.0, 0.05, 1.0), 0.0, 1.0, 1.7)
	away.tween_callback(baby.queue_free)


## The puffer fish loses its air and whizzes about like a balloon, the ghost flies up out of its pumpkin, the robot marches off.
func _goes_home(theme: SlideTheme, who: MeshInstance3D, from: Vector3, side: float, to: Vector3) -> void:
	var go := who.create_tween()
	match theme.visitor:
		"puff":
			Sounds.play(self, "slide_puffer", -3.0)
			var last := [from]
			go.tween_method(func(t: float) -> void:
				var a := t * 21.0
				var wide := 2.6 * sin(minf(t * 1.3, 1.0) * PI * 0.5)
				var at := from + Vector3(side * 5.0 * t + wide * sin(a), 1.2 + 6.5 * t + wide * 0.8 * cos(a * 0.8), -16.0 * t - 10.0 * t * t)
				var way: Vector3 = at - last[0]
				last[0] = at
				who.position = at
				if way.length() > 0.001:
					who.basis = Basis.looking_at(way, Vector3.UP if absf(way.normalized().y) < 0.95 else Vector3.RIGHT, true) * Basis(Vector3.BACK, a * 1.5)
				who.scale = Vector3.ONE * (1.35 - 0.95 * t) * clampf((1.0 - t) * 6.0, 0.05, 1.0)
				if int(t * 40.0) % 3 == 0:
					Puff.burst(self, at, 2, 60.0, 1.2, Color("#d8f8ff"), 0.10, 0.7), 0.0, 1.0, 2.0)
		"ghost":
			Sounds.play(self, "slide_ghost", -3.0)
			go.tween_method(func(t: float) -> void:
				who.position = from + Vector3(side * 1.6 * sin(t * 9.0), 0.2 + 7.5 * t * t + 1.6 * minf(t * 4.0, 1.0), -19.0 * t)
				who.basis = Basis(Vector3.UP, TAU * smoothstep(0.05, 0.4, t) + 0.4 * sin(t * 9.0)) * Basis(Vector3.BACK, 0.35 * sin(t * 12.0))
				who.scale = Vector3.ONE * clampf(t * 8.0, 0.05, 1.0) * clampf((1.0 - t) * 4.0, 0.05, 1.0), 0.0, 1.0, 2.1)
		"robot":
			Sounds.play(self, "slide_robot", -4.0)
			var turn := who.rotation.y
			go.tween_method(func(t: float) -> void:
				var steps := t * 22.0
				who.position = from.lerp(to, smoothstep(0.12, 1.0, t)) + Vector3(0, 1.5 * sin(PI * clampf(t * 4.0, 0.0, 1.0)) + 0.16 * absf(sin(steps)), 0)
				who.basis = Basis(Vector3.UP, turn + TAU * 2.0 * (1.0 - smoothstep(0.0, 0.3, t))) * Basis(Vector3.BACK, 0.16 * sin(steps))
				who.scale = Vector3.ONE * clampf((1.0 - t) * 7.0, 0.05, 1.0), 0.0, 1.0, 1.9)
	go.tween_callback(who.queue_free)


# --- surprises ---

## Twice in some climates something great happens: the volcano bursts, a rocket pours coins (SlideTheme.surprises).
func _watch_surprises(delta: float) -> void:
	var here := track.theme_at(s)
	if here.id == "dino":
		here.burst += delta
	var gone := s - (track.border(s) - SlideTrack.LEVEL)
	for i in here.surprises.size():
		var mark := Vector2(level, i)
		if gone > here.surprises[i] and gone < here.surprises[i] + 30.0 and mark != _surprised and deep == null and not _diving:
			_surprised = mark
			match here.surprise:
				"volcano":
					_erupt(here)
				"ghosts":
					_haunt(here)
				"dominoes":
					_dominoes(here)
				_:
					_rocket(here)


## A free place for a coin at so many metres: never in a snowman.
func _clear_way(there: Array, at: float, side: float) -> float:
	for item: Dictionary in there:
		if item.kind in ["snowman", "ramp", "hole"] and absf(float(item.s) - at) < 3.0 and absf(float(item.u) - side) < 1.6:
			side = float(item.u) - 2.2 if float(item.u) > 0.0 else float(item.u) + 2.2
	return side


## Two rows of dominoes drop down beside the way, fall one after another as fast as the penguin rides, and each throws a coin on the ice.
func _dominoes(theme: SlideTheme) -> void:
	Sounds.play(self, "slide_dominoes", -2.0)
	Buzz.go(80)
	_hud.shout("SLIDE_DOMINO", Color("#ffe14d"))
	var there := track.items.duplicate()
	var count := 20
	var gap := 1.55
	var begin := s + speed * 0.75 + 6.0
	var step := gap / maxf(speed * 1.12, 8.0)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = theme.mesh("Domino")
	many.instance_count = count * 2
	var stands: Array[Transform3D] = []
	var bend := randf() * TAU
	for k in count:
		var at := begin + k * gap
		for side: float in [-1.0, 1.0]:
			stands.append(Transform3D(Basis(Vector3.UP, -track.heading(at)), track.beside(at, side * (track.half_at(at) + 0.75), 1.0, 0.0).origin))
			many.set_instance_color(stands.size() - 1, [Color("#ff6f64"), Color("#ffd44f"), Color("#6fd86a"), Color("#66b0ff"), Color("#b684ff")][(k + int(side > 0.0) * 2) % 5].srgb_to_linear())
			many.set_instance_transform(stands.size() - 1, Transform3D(Basis.from_scale(Vector3.ONE * 0.01), stands[-1].origin))
		var place := at + 6.0
		var node: Node3D = track._add("coin", place, _clear_way(there, place, 1.9 * sin(bend + place * 0.2)), 0.0, 5 if k == count - 1 else 1).node
		var low := node.position
		var from := stands[-1 - k % 2].origin + Vector3(0, 1.9, 0)
		var size := node.scale
		node.position = from
		node.scale = size * 0.02
		var fall := node.create_tween()
		fall.tween_interval(0.80 + k * step)
		fall.tween_method(func(t: float) -> void:
			node.position = from.lerp(low, t) + Vector3(0, 2.0 * sin(PI * t), 0)
			node.scale = size * minf(1.0, 0.1 + t * 3.0), 0.0, 1.0, 0.45)
	many.custom_aabb = AABB(track.place(begin + count * gap * 0.5, 0.0) - Vector3.ONE * 60.0, Vector3.ONE * 120.0)
	var rows := MultiMeshInstance3D.new()
	rows.multimesh = many
	add_child(rows)
	var long := 0.75 + count * step + 1.2
	var go := rows.create_tween()
	go.tween_method(func(t: float) -> void:
		for i in stands.size():
			var k := i >> 1
			var drop := clampf((t - k * 0.02) / 0.28, 0.0, 1.0)
			var down := clampf((t - 0.75 - k * step) / 0.30, 0.0, 1.0)
			var lean := 1.36 * down * down + (0.10 * sin(PI * clampf((t - 1.05 - k * step) / 0.16, 0.0, 1.0)) if down >= 1.0 else 0.0) * -1.0
			var gone := clampf((long - t) / 0.3, 0.02, 1.0)
			many.set_instance_transform(i, Transform3D(stands[i].basis * Basis(Vector3.RIGHT, -lean) * Basis.from_scale(Vector3.ONE * maxf(0.02, minf(drop * 3.0, 1.0)) * gone), stands[i].origin + Vector3(0, 5.0 * (1.0 - drop) * (1.0 - drop), 0))), 0.0, long, long)
	go.tween_callback(rows.queue_free)


## A rocket (at the bottom of the sea a yellow submarine) comes from behind, flies on over the way in waves and pours coins on it.
func _rocket(theme: SlideTheme) -> void:
	var sub := theme.surprise == "submarine"
	Sounds.play(self, "slide_submarine" if sub else "slide_rocket", -3.0)
	Buzz.go(80)
	_hud.shout("SLIDE_SUBMARINE" if sub else "SLIDE_ROCKET_BY", Color("#ffe14d") if sub else Color("#7fe9ff"))
	var there := track.items.duplicate()
	var rocket := MeshInstance3D.new()
	rocket.mesh = theme.mesh("SubFly" if sub else "RocketFly")
	rocket.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(rocket)
	var screw := MeshInstance3D.new()
	if sub:
		screw.mesh = theme.mesh("SubScrew")
		screw.position.z = -1.22
		screw.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	rocket.add_child(screw)
	var from := s
	var bend := randf() * TAU
	var laid := [0]
	var fly := rocket.create_tween()
	fly.tween_method(func(t: float) -> void:
		var at := s - 9.0 + 17.0 * smoothstep(0.0, 0.22, t) + 11.0 * t  # stays in sight, a little ahead
		var side := sin(bend + at * 0.17) * 2.1
		var up := 3.4 + 26.0 * pow(maxf(0.0, t - 0.78) / 0.22, 2.0) + 2.0 * pow(1.0 - minf(t * 4.0, 1.0), 2.0)
		var next := track.place(at + 1.0, sin(bend + (at + 1.0) * 0.17) * 2.1, up + maxf(0.0, t - 0.78) * 9.0)
		rocket.position = track.place(at, side, up)
		rocket.basis = Basis.looking_at(next - rocket.position, Vector3.UP, true) * Basis(Vector3.BACK, 0.22 * sin(t * 20.0) if sub else t * 9.0) * Basis.from_scale(Vector3.ONE * (1.5 if sub else 1.75 + 0.05 * sin(t * 200.0)))
		screw.rotation.z = t * 90.0
		while laid[0] < ROCKET_COINS and at > from + 14.0 + laid[0] * 2.1:
			var k: int = laid[0]
			laid[0] += 1
			var place := from + 14.0 + k * 2.1
			if place < s + 5.0 or state != "run":
				continue
			var node: Node3D = track._add("coin", place, _clear_way(there, place, side), 0.0, 5 if k == ROCKET_COINS - 1 else 1).node
			var low := node.position
			node.position = rocket.position
			var fall := node.create_tween()
			if sub:
				_in_bubble(node, fall, low)
				continue
			fall.tween_property(node, "position", low, 0.55).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			if k % 2 == 0:
				Puff.burst(self, rocket.position, 5, 80.0, 2.2, Color("#ffe27a"), 0.08, 0.6), 0.0, 1.0, 4.2)
	fly.tween_callback(rocket.queue_free)


## A coin sinks slowly in a bubble, and the bubble bursts.
func _in_bubble(coin: Node3D, fall: Tween, low: Vector3) -> void:
	var bubble := MeshInstance3D.new()
	bubble.mesh = SlidePainted.bubble()
	bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(bubble)
	bubble.position = coin.position
	var from := coin.position
	var sink := bubble.create_tween()
	sink.tween_method(func(t: float) -> void:
		bubble.position = from.lerp(low, t) + Vector3(0.35 * sin(t * 9.0) * (1.0 - t), 0, 0)
		bubble.scale = Vector3.ONE * 1.5 * minf(1.0, 0.3 + t * 3.0), 0.0, 1.0, 0.75)
	sink.tween_callback(func() -> void:
		Puff.burst(self, low, 6, 80.0, 2.2, Color("#d8f8ff"), 0.05, 0.4)
		bubble.queue_free())
	fall.tween_property(coin, "position", low, 0.75)


## Merry ghosts rise on both sides of the way, one after another, and throw coins on it.
func _haunt(theme: SlideTheme) -> void:
	Sounds.play(self, "slide_ghost_choir", -3.0)
	Buzz.go(80)
	_hud.shout("SLIDE_GHOSTS", Color("#d9c4ff"))
	var there := track.items.duplicate()
	var bend := randf() * TAU
	for k in 10:
		var at := s + 15.0 + k * 3.6
		var side := 1.0 if k % 2 else -1.0
		var ghost := MeshInstance3D.new()
		ghost.mesh = theme.mesh("Ghost")
		ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ghost.scale = Vector3.ONE * 0.02
		add_child(ghost)
		var stand := track.place(at, side * (track.half_at(at) + 0.9), 0.4)
		var turn := -track.heading(at) - side * 0.75
		var fly := ghost.create_tween()
		fly.tween_interval(k * 0.17)
		fly.tween_method(func(t: float) -> void:
			var up := minf(t * 5.0, 1.0)
			var away := maxf(0.0, t - 0.72) / 0.28
			ghost.position = stand + Vector3(0, -1.6 + 1.9 * sin(up * PI * 0.62) + 0.3 * sin(t * 16.0) + 12.0 * away * away, -8.0 * away * away)
			ghost.basis = Basis(Vector3.UP, turn + 0.35 * sin(t * 11.0)) * Basis(Vector3.BACK, 0.25 * sin(t * 14.0)) * Basis.from_scale(Vector3.ONE * 0.95 * clampf(up * 1.2, 0.02, 1.0) * (1.0 - 0.9 * away)), 0.0, 1.0, 3.4)
		fly.tween_callback(ghost.queue_free)
		for i in 2:
			var place := at + 0.6 + i * 1.8
			var u_ := _clear_way(there, place, 1.9 * sin(bend + place * 0.21))
			var node: Node3D = track._add("coin", place, u_, 0.0, 5 if k == 9 and i == 1 else 1).node
			var low := node.position
			var hand := stand + Vector3(-side * 0.6, 1.9, 0)
			node.position = hand
			node.scale = node.scale * 0.02
			var great := node.scale * 50.0
			var fall := node.create_tween()
			fall.tween_interval(k * 0.17 + 0.42 + i * 0.12)
			fall.tween_method(func(t: float) -> void:
				node.position = hand.lerp(low, t) + Vector3(0, 2.2 * sin(PI * t), 0)
				node.scale = great * minf(1.0, 0.1 + t * 3.0), 0.0, 1.0, 0.55)


func _erupt(theme: SlideTheme) -> void:
	theme.burst = 0.0
	_quake = 1.0
	Sounds.play(self, "volcano", -2.0)
	Sounds.play(self, "rumble", -8.0)
	Buzz.go(120)
	_hud.shout("SLIDE_VOLCANO", Color("#ffb14d"))
	var there := track.items.duplicate()
	var bend := randf() * TAU
	for k in 11:
		var at := s + 17.0 + k * 2.1
		var side := sin(bend + k * 0.55) * 2.0
		side = _clear_way(there, at, side)
		var node: Node3D = track._add("coin", at, side, 0.0, 5 if k == 10 else 1).node
		var low := node.position
		var high := low + Vector3(randf_range(-3.0, 3.0), 16.0, -10.0)
		node.position = high
		var fall := node.create_tween()
		fall.tween_interval(0.06 * k)
		fall.tween_property(node, "position", low, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		fall.tween_callback(func() -> void:
			Puff.burst(self, low, 6, 70.0, 2.6, Color("#ffb14d"), 0.07, 0.5))


## The melon spits a seed at the next snowman in front of it.
func _shoot(delta: float) -> void:
	_seed -= delta
	if _seed > 0.0:
		return
	for item in track.items:
		var ahead := float(item.s) - s
		if ahead > SlideGear.SEED_FAR:
			return
		if ahead < 5.0 or item.kind != "snowman" or item.has("met") or item.has("aimed") or absf(float(item.u) - u) > 1.7:
			continue
		_seed = SlideGear.SEED_TIME
		item["aimed"] = true
		Sounds.play(self, "site_spit", -4.0, 1.15)
		var seed_ := MeshInstance3D.new()
		seed_.mesh = SlideGear.mesh("Seed")
		seed_.scale = Vector3.ONE * 2.4
		add_child(seed_)
		var from := _rig.position + Vector3(0, 0.4, 0)
		seed_.position = from
		var fly := seed_.create_tween()
		fly.tween_method(func(t: float) -> void:
			seed_.position = from.lerp(track.place(item.s, item.u, 0.8), t) + Vector3(0, sin(t * PI) * 0.7, 0)
			seed_.rotation.x = -t * 14.0, 0.0, 1.0, 0.30)
		fly.tween_callback(func() -> void:
			seed_.queue_free()
			if item.has("met") or not is_instance_valid(item.node) or state != "run":
				return
			item["met"] = true
			var node: Node3D = item.node
			node.hide()
			_hatch(node)
			Puff.burst(self, node.position + Vector3(0, 0.6, 0), 40, 75.0, 5.0, track.theme_at(item.s).crumbs, 0.13, 0.9)
			Sounds.play(self, "floe_splat", -5.0)
			for k in 2:
				track._add("coin", item.s, item.u, k * 0.62))
		return


## Coins and hearts turn, some snowmen skate.
func _animate() -> void:
	for item in track.items:
		if float(item.s) > s + 60.0:
			break
		if item.has("met"):
			continue
		if float(item.h) > 1.2 and float(item.s) < s - 1.0:  # missed in the air: it would fly right through the camera
			(item.node as Node3D).hide()
			continue
		if item.has("skate"):
			track.skate(item, _time)
		elif item.kind in ["coin", "heart", "magnet", "turbo"] or item.kind in SlidePowers.NEW:
			(item.node as Node3D).rotation.y = 0.75 * sin(_time * 3.2 - float(item.s) * 0.35)  # the fish stays in sight


# --- the end ---

func _finish() -> void:
	state = "arrive"
	_arrived = 0.0
	_boost = 0.0
	for what: String in SlidePowers.NEW:
		if powers[what] > 0.0:
			powers[what] = 0.0
			kit.finish(what)
	_stop_from = s
	_stop_way = 7.0
	track.clear(s - 4.0, s + 24.0)
	_hud.hint(false)
	bank()


## Writes the coins of this ride down: whatever happens to the phone, they are the player's (Save.load_game).
func _note() -> void:
	_noted = 0.0
	if state == "run" and coins != Save.ride:
		Save.ride = coins
		Save.save_game()


## The coins go to the money box: also when the player leaves in the middle of the way.
func bank() -> void:
	if _banked:
		return
	_banked = true
	kit._settle()
	_all_arrive()
	_hud.hold_bank()
	Save.ride = 0
	Save.add_coins(coins)
	Save.progress("coins", coins)
	Save.progress("metres", metres())
	new_record = metres() > int(Save.records.get("slide", 0)) and state != "choose"
	if new_record:
		Save.records["slide"] = metres()
	Save.save_game()


func _brake(delta: float) -> void:
	var before := _arrived
	_arrived += delta
	var time := 1.5
	var t := clampf(_arrived / time, 0.0, 1.0)
	s = _stop_from + _stop_way * (1.0 - (1.0 - t) * (1.0 - t))
	speed = 2.0 * _stop_way / time * (1.0 - t)
	u = lerpf(u, 0.0, 1.0 - exp(-3.0 * delta))
	_swerve = lerpf(_swerve, 0.0, 1.0 - exp(-6.0 * delta))
	_fly(delta)
	if before < time and _arrived >= time:
		_party()
	if state == "arrive" and _arrived >= time + 1.7:
		state = "card"
		_hud.show_card(coins, stars(), metres(), new_record, camera.unproject_position(_rig.position + Vector3(0, 1.0, 0)))


## The friends come running and everybody is proud.
func _party() -> void:
	runner.eyes = "happy"
	runner.quack()
	runner.trick("signature")
	Sounds.play(self, "cheer", -4.0)
	Sounds.play(self, "confetti", -6.0)
	if new_record:
		Sounds.play(self, "fanfare", -5.0)
	_confetti(s - 1.0)
	for i in _friends.size():
		var side := -1.0 if i % 2 == 0 else 1.0
		_seats[i] = {"s": s + 0.4 + i * 0.75, "u": side * (1.75 + i * 0.12)}
		_friends[i].position = track.seat(_seats[i])
		_friends[i].eyes = "happy"
		_friends[i].trick(["hop", "dance", "flap"].pick_random())
		Puff.burst(self, _friends[i].position + Vector3(0, 0.5, 0), 18, 70.0, 3.0)


## One star for the ride, one more for each of the first two gates.
func stars() -> int:
	return mini(3, 1 + level)


# --- everything that moves ---

func _move_runner(delta: float) -> void:
	if moments and moments.now:
		moments.pose(delta)
		return
	var sliding := state == "run" and not (s < 5.0 and _climb > 0.0) or state == "arrive" and speed > 2.0
	runner.stance = "swim" if deep else "stand" if kit.carry != "" else gear.stance() if sliding or gear.has_gear() and state in ["choose", "run"] else "stand"
	_rig.position = track.place(s, u, height + HEART)
	var turned := PI if state != "choose" else 0.35
	if state in ["arrive", "card"] and speed <= 2.0:
		turned = 0.0
	var facing := turned - track.heading(s) - (_swerve * 0.06 if sliding else 0.0)
	var yaw := lerp_angle(_rig.get_meta("yaw", facing), facing, 1.0 - exp(-8.0 * delta))
	_rig.set_meta("yaw", yaw)
	var tilt := atan(track.slope(s))
	if kit.carry != "":
		tilt = 0.0
	elif _flying:
		tilt = clampf(_climb * 0.05, -0.35, 0.35)
	elif track.ramp_height(s, u) > 0.05:
		tilt += 0.32
	tilt = lerpf(_rig.get_meta("tilt", 0.0), tilt if sliding else 0.0, 1.0 - exp(-12.0 * delta))
	_rig.set_meta("tilt", tilt)
	var roll: float = _rig.get_meta("roll", 0.0) if sliding else 0.0
	# around the way of travel: first the roll, then up or down the hill, then the direction
	_rig.basis = (track.leaning(s, u) if deep == null and height < 1.0 and state != "card" else Basis.IDENTITY) * Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -tilt) * Basis(Vector3.BACK, -roll + (clampf(_swerve * 0.055, -0.4, 0.4) if sliding and kit.carry == "" else 0.0))
	var on := deep == null and not _diving and kit.carry == ""
	if gear.has_gear() and (on or deep):
		var spin: float = roll / TAU if gear.id in ["tray", "surf"] else 0.0  # these two turn round like a top
		if spin != 0.0:
			_rig.basis = _rig.basis * Basis(Vector3.BACK, roll)
		if on:
			gear.step(delta, runner, -HEART, true, state in ["arrive", "card"] and speed <= 2.0, spin, _swerve)
		else:
			runner.transform = Transform3D(Basis.IDENTITY, Vector3(0, -HEART, 0))
	if not on:
		gear.hide()
	if sliding and kit.carry == "":
		runner.wings = lerpf(runner.wings, 0.95 if _flying else 0.10 + 0.05 * sin(_time * 30.0) if rush.tier > 0 else 0.55 + 0.12 * sin(_time * 9.0), 1.0 - exp(-8.0 * delta))
	var wet := track.theme_at(s).wet
	_shadow.visible = state != "choose" and deep == null
	_shadow.position = track.place(s, u, track.ramp_height(s, u) + 0.05)
	_shadow.basis = track.leaning(s, u)
	_spray.emitting = sliding and not kit.flying() and not _flying and speed > 2.0 and deep == null and not wet
	_flames.emitting = powers.turbo > 0.0 and state == "run" or dashing() or rush.tier == 3
	_flames.scale = Vector3.ONE * (1.15 if dashing() else 1.0)
	_flames.position = track.place(s - 0.7, u, height + (0.22 if dashing() else HEART))
	_bubbles.emitting = deep != null or wet and sliding
	_bubbles.position = track.place(s - 0.2, u, height + HEART + 0.2)
	_spray.position = track.place(s - 0.45, u, 0.08)
	_spray.direction = Vector3(-_swerve * 0.25 - high * signf(u) * 0.8, 0.8, 1).normalized()
	_spray.speed_scale = 1.0 + 0.5 * high


func _camera_goal() -> Array[Vector3]:
	if moments and moments.now:
		return moments.now.view(moments.q, u, height)
	if state == "choose":
		return [track.place(s - 4.6, 0.7, 2.0), track.place(s, 0.0, 0.85)]
	if state in ["arrive", "card"]:
		return [track.place(s - 5.2, 0.0, 2.1), track.place(s, 0.0, 0.95)]
	# farther back when there is more to see, and higher in the air
	var wild := SlideRush.wild(speed) * (1.0 - _air)  # lower down everything flies past faster
	return [track.place(s - 5.0 - _back, u * 0.72, 2.95 - 0.45 * wild + _back * 0.35 + height * lerpf(0.5, 0.78, _air)), track.place(s + 5.5, u * 0.55, 0.6 + height * lerpf(0.35, 0.80, _air))]


## The audience: penguins the player has passed run ahead to the next free places.
func _watch_friends(delta: float) -> void:
	_cheered -= delta
	for i in _friends.size():
		var friend := _friends[i]
		if friend in kit.train:
			continue
		var there: float = _seats[i].s
		if there < s - 7.0:
			_sit(i)
			continue
		if deep == null:
			friend.visible = there - s < SEEN or state in ["choose", "card"]
		var to := _rig.position - friend.position
		friend.rotation.y = lerp_angle(friend.rotation.y, atan2(to.x, to.z), 1.0 - exp(-5.0 * delta))
		if state != "choose" and there - s < 24.0:
			friend.eyes = "happy"
			if not friend.busy:
				friend.trick("hop" if rush.tier == 3 else ["hop", "flap", "hop", "dance"].pick_random())
			if there - s < 9.0 and _cheered <= 0.0 and state == "run":
				_cheered = 7.0
				Sounds.play(self, "cheer", -10.0, randf_range(0.95, 1.1))
		else:
			friend.eyes = "open"


func _sit(i: int) -> void:
	while track.seats.size() > 1 and float(track.seats[0].s) < s + 12.0:
		track.seats.pop_front()
	_seats[i] = track.seats.pop_front() if track.seats.size() > 1 else track.seats[0]
	_friends[i].position = track.seat(_seats[i])
	_friends[i].rotation.y = 0.0


# --- the player ---

## Dragging: the penguin moves as far as the finger does, wherever on the screen it is.
func _unhandled_input(event: InputEvent) -> void:
	var drag := event as InputEventMouseMotion
	if state != "run" or drag == null or not drag.button_mask & MOUSE_BUTTON_MASK_LEFT:
		return
	_touched = true
	if absf(drag.relative.x) > 0.0:
		_idle = 0.0
	goal = clampf(goal + drag.relative.x / get_viewport().get_visible_rect().size.x * DRAG, -_limit(), _limit())


func go_back() -> void:
	bank()
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and not _hud.close_window():
		go_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED:
		_note()


func _on_quality_changed() -> void:
	_sun.shadow_enabled = Game.shadows()
