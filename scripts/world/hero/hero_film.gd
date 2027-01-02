class_name HeroFilm
extends Node3D
## The films of the heroes: a robot is called (short), or the four friends arrive on the other robots and all five join to the great mech (long). Pictures only, no rules:
## hero.gd stops the game, gives the camera away and takes everything back when the film is over or skipped.

signal said(clip: String, loud: float, pitch: float)
signal titled(word: String, color: Color)
signal shook(strong: int)
signal over

## Which robot brings which part of the mech.
const ORDER: Array[String] = ["spider", "gorilla", "rhino", "shark", "tiger"]
const SEATS: Array[Vector3] = [Vector3(0, 0.31, 0.28), Vector3(-1.3, 0.43, -0.32), Vector3(1.3, 0.43, -0.32), Vector3(-0.72, 0.73, -1.32), Vector3(0.72, 0.73, -1.32)]
const SKY := 96.0

var camera: Camera3D
var view: HeroView
var game: HeroGame
var id := ""
## Where it happens, and which way the street goes.
var spot := Vector3.ZERO
var ahead := Vector3.BACK
var side := Vector3.RIGHT
## Where the eye of the game waits for the end.
var goal := Transform3D.IDENTITY
var goal_fov := 62.0
## The five: [hero, species]; the first is the player.
var crew: Array[Array] = []

var _shots: Array[Dictionary] = []
var _shot := 0
var _time := 0.0
var _all := 0.0
var _friends: Array[Penguin] = []
var _robots: Dictionary[String, HeroRobot] = {}
var _bodies: Dictionary[String, HeroBody] = {}
## Who still has to be made; one each frame, so nothing stops.
var _wanted: Array[Callable] = []
var _mech: HeroRobot
var _cabin: Node3D
var _lamp: OmniLight3D
var _signal: MeshInstance3D
var _once: Dictionary[String, bool] = {}
var _done := false
var _far := 0.0


# --- beginning and end ---

func begin(what: String, view_: HeroView, camera_: Camera3D) -> void:
	id = what
	view = view_
	game = view.game
	camera = camera_
	_far = camera.far
	side = Vector3(ahead.z, 0, -ahead.x)
	_make_signal()
	if id == HeroBook.MECH:
		view.stage = spot
		_plan_mech()
	else:
		_plan_robot()
	_open_shot()


func step(delta: float) -> void:
	if _done:
		return
	if not _wanted.is_empty():
		(_wanted.pop_front() as Callable).call()
	_time += delta
	_all += delta
	game.traffic.step(delta, Vector3.INF)
	while _time >= float(_shots[_shot].long):
		if not _wanted.is_empty():  # nobody may be missing in the next picture
			for make: Callable in _wanted:
				make.call()
			_wanted.clear()
		_time -= float(_shots[_shot].long)
		_shot += 1
		if _shot >= _shots.size():
			skip()
			return
		_open_shot()
	(_shots[_shot].show as Callable).call(_time, _time / float(_shots[_shot].long), delta)


func skip() -> void:
	if not _done:
		_done = true
		view.stage = Vector3.INF
		camera.far = _far
		over.emit()


func length() -> float:
	var out := 0.0
	for one in _shots:
		out += float(one.long)
	return out


func _add(long: float, show_: Callable, open := Callable()) -> void:
	_shots.append({"long": long, "show": show_, "open": open})


func _open_shot() -> void:
	_once.clear()
	for who in _friends:
		who.hide()
	for one: String in _robots:
		_robots[one].hide()
	_signal.hide()
	if _shots[_shot].open.is_valid():
		(_shots[_shot].open as Callable).call()


## True once in every picture, as soon as its time has come.
func _at(name: String, seconds: float) -> bool:
	if _time < seconds or _once.has(name):
		return false
	_once[name] = true
	return true


func _look(from: Vector3, to: Vector3, wide := 60.0) -> void:
	from.y = maxf(from.y, maxf(game.city.ground(from.x, from.z, from.y + 1.0), HeroCity.SEA) + 0.35)
	camera.global_position = from
	camera.look_at(to, Vector3.UP if absf((to - from).normalized().y) < 0.99 else ahead)
	camera.fov = wide


# --- who plays ---

func _make_friend(n: int) -> void:
	var who := Penguin.new()
	who.species = crew[n][1]
	who.playful = false
	who.snow = 0
	add_child(who)
	HeroSuit.wear(who, crew[n][0])
	who.hide()
	_friends.append(who)


func _make_robot(which: String) -> void:
	var robot := HeroRobot.make(which)
	robot.top_level = true
	add_child(robot)
	robot.hide()
	robot.shape = 1.0
	_robots[which] = robot
	var body := HeroBody.new(game.city, game.traffic)
	body.robot = which
	body.machine = true
	_bodies[which] = body


func _make_mech() -> void:
	_mech = HeroRobot.make(HeroBook.MECH)
	_mech.top_level = true
	add_child(_mech)
	for group: String in _mech.get("joined"):
		_mech.get("joined")[group] = 0.0
	_mech.call("act_out", 0.0, 1.0)
	_mech.hide()
	_cabin = CityKit.make("mech_cabin")
	(_mech.call("chest") as Node3D).add_child(_cabin)
	_cabin.position = Vector3(0, 1.0, 0.1)
	_lamp = OmniLight3D.new()
	_lamp.light_color = Color("#fff0d0")
	_lamp.omni_range = 5.0
	_lamp.light_energy = 1.6
	_lamp.position = Vector3(0, 2.3, 0.6)
	_cabin.add_child(_lamp)
	_cabin.hide()


func _make_signal() -> void:
	_signal = MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 1.4
	mesh.bottom_radius = 0.12
	mesh.height = 120.0
	mesh.radial_segments = 10
	mesh.rings = 0
	mesh.cap_top = false
	mesh.cap_bottom = false
	var light := StandardMaterial3D.new()
	light.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	light.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	light.cull_mode = BaseMaterial3D.CULL_DISABLED
	light.disable_fog = true
	light.albedo_color = Color((HeroBook.ROBOTS[id].color as Color).lightened(0.35), 0.6)
	mesh.material = light
	_signal.mesh = mesh
	_signal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_signal.hide()
	add_child(_signal)


## A friend stands, sits or rides somewhere.
func _seat(n: int, where: Transform3D, size: float, stance := "sit", wings := 0.2) -> void:
	var who := _friends[n]
	who.show()
	who.stance = stance
	who.wings = wings
	who.global_transform = where.scaled_local(Vector3.ONE * size)


## A robot drives, runs or flies from where it was to a new place.
func _move(which: String, to: Vector3, face: Vector3, state: String, delta: float) -> void:
	var body := _bodies[which]
	if delta > 0.0 and _robots[which].visible:
		body.speed = (to - body.at) / delta
	elif delta > 0.0:
		_robots[which].fresh()
		_robots[which].set("_fresh", true)
		body.speed = face * 20.0
	body.at = to
	body.turn = atan2(face.x, face.z)
	body.state = state
	_robots[which].show()
	_robots[which].show_at(delta, body)


## Its pilot: under the glass, on the saddle, or up on the roof with a wing in the air.
func _ride(which: String, n: int) -> void:
	var robot := _robots[which]
	var place := robot.pilot()
	var seen := place != Vector3.INF
	if not seen:
		place = robot.passenger()
	_seat(n, robot.global_transform * Transform3D(Basis.IDENTITY, place), HeroActor.SIZE * (0.62 if seen else 0.8), "sit", 0.25 if seen else 0.9 + 0.35 * sin(_all * 14.0))


# --- a robot is called ---

func _plan_robot() -> void:
	_wanted = [_make_friend.bind(0), _make_robot.bind(id)]
	_add(1.15, _show_call, func() -> void: said.emit("robot_call", -2.0, 1.0))
	_add(1.25, _show_coming, func() -> void: said.emit("robot_rocket", -6.0, 0.7))
	_add(2.0, _show_landed)


func _show_call(t: float, k: float, _delta: float) -> void:
	if _friends.is_empty():
		return
	var n := 0
	_seat(n, Transform3D(Basis(Vector3.UP, atan2(ahead.x, ahead.z)), spot), HeroActor.SIZE, "stand", lerpf(0.2, 2.2, smoothstep(0.15, 0.4, t)))
	_look(spot + ahead * lerpf(4.6, 3.6, k) + side * 1.3 + Vector3(0, 0.9, 0), spot + Vector3(0, lerpf(1.1, 2.4, smoothstep(0.4, 1.0, k)), 0), 62.0)
	if t > 0.35:
		_signal.show()
		_signal.global_position = spot + side * 0.1 + Vector3(0, 61.6, 0)
		_signal.scale = Vector3(1, 1, 1) * Vector3(0.7 + 0.3 * sin(t * 40.0), 1, 0.7 + 0.3 * sin(t * 40.0))
	if _at("light", 0.35):
		view.wave(spot + Vector3(0, 1.8, 0), Vector3.UP, HeroBook.ROBOTS[id].color, 1.8, 0.4)
		view.puff(spot + Vector3(0, 2.0, 0), 16, 7.0, (HeroBook.ROBOTS[id].color as Color).lightened(0.4), 0.14, 0.6)
		shook.emit(25)


## Out of the sky, straight at the eye; on the way down it changes its shape.
func _show_coming(t: float, k: float, delta: float) -> void:
	var fall := 1.0 - (1.0 - k) * (1.0 - k) * 0.5 - k * 0.5
	var at := spot + Vector3(0, lerpf(34.0, 11.0, fall), 0) - ahead * lerpf(26.0, 2.0, fall) + side * 4.0 * sin(k * PI)
	var body := _bodies[id]
	body.machine = k < 0.42
	_move(id, at, ahead, "fly" if body.machine and body.winged() else "air", delta)
	if _at("shift", 0.42 * 1.25):
		said.emit("robot_shift", -2.0, 1.0)
		view.wave(at, camera.global_position - at, Color("#6fe6ff"), 8.0, 0.4)
		view.puff(at, 20, 9.0, HeroView.GOLD, 0.2, 0.5, 180.0)
	if fmod(t, 0.06) < delta:
		view.puff(at - ahead * 2.0 + Vector3(0, 2.0, 0), 4, 2.0, Color.WHITE, 0.4, 0.6, 180.0)
	_look(spot + ahead * 11.0 + side * 3.0 + Vector3(0, 1.2, 0), at, lerpf(24.0, 42.0, k))


func _show_landed(t: float, k: float, delta: float) -> void:
	var down := smoothstep(0.0, 0.22, t)
	_bodies[id].machine = false
	_move(id, spot + Vector3(0, 12.0 * (1.0 - down * down), 0), ahead, "air" if t < 0.2 else "ground", delta)
	if _at("land", 0.2):
		_boom(spot, 1.0)
		_robots[id].land(40.0)
		_robots[id].slam()
	if _at("roar", 0.62):
		said.emit({"stomp": "robot_roar", "charge": "robot_snort", "glide": "robot_shark", "prowl": "robot_tiger"}.get(HeroBook.ROBOTS[id].beast_way, "robot_step"), -1.0, 1.0)
		_robots[id].roar()
		_robots[id].twirl() if id == "spider" else _robots[id].bite()
		titled.emit("ROBOT_" + id.to_upper(), HeroBook.ROBOTS[id].color)
	_look(spot + ahead.rotated(Vector3.UP, lerpf(0.75, 0.25, k)) * lerpf(9.5, 7.6, k) + Vector3(0, 1.1, 0), spot + Vector3(0, 1.9, 0), 58.0)


func _boom(at: Vector3, big: float) -> void:
	said.emit("robot_land", -1.0, 1.0 if big < 1.5 else 0.7)
	view.puff(at, 36, 11.0 * minf(big, 1.6), Color.WHITE, 0.32 * minf(big, 2.0), 0.9, 85.0)
	view.puff(at, 16, 9.0 * minf(big, 1.6), HeroView.GOLD, 0.16 * big, 0.7, 80.0)
	view.wave(at + Vector3(0, 0.4, 0), Vector3.UP, Color.WHITE, 13.0 * big, 0.5)
	view.wave(at + Vector3(0, 0.8, 0), Vector3.UP, Color("#6fe6ff"), 9.0 * big, 0.4)
	game.traffic.toss(at, 6.0 * big)
	shook.emit(70)


# --- the five join ---

func _plan_mech() -> void:
	for n in 5:
		_wanted.append(_make_friend.bind(n))
		_wanted.append(_make_robot.bind(ORDER[n]))
	_wanted.append(_make_mech)
	_add(1.7, _show_call, func() -> void: said.emit("robot_call", -2.0, 0.9))
	_add(1.35, _come_jet, func() -> void: said.emit("robot_rocket", -4.0, 0.8))
	_add(1.35, _come_truck, func() -> void: said.emit("robot_nitro", -4.0, 0.9))
	_add(1.45, _come_tank, func() -> void: said.emit("robot_erupt", -2.0, 1.0))
	_add(1.35, _come_hover, func() -> void: said.emit("robot_surge", -4.0, 1.0))
	_add(1.35, _come_bike, func() -> void: said.emit("robot_bike_jump", -2.0, 1.0))
	_add(1.75, _line_up, func() -> void:
		for one: String in ORDER:
			_bodies[one].machine = true
			_robots[one].shape = 1.0)
	_add(1.0, _leap)
	_add(1.55, _join_body)
	_add(1.15, _join.bind("rhino", "legA", Vector3(-9.0, -5.0, 16.0)))
	_add(1.15, _join.bind("shark", "legB", Vector3(9.0, -5.0, 16.0)))
	_add(1.45, _join.bind("spider", "back", Vector3(12.0, 7.0, -27.0)))
	_add(1.9, _join_head)
	_add(1.5, _wake)
	_add(3.1, _touch_down)
	_add(1.0, _doors, _no_shadows)
	_add(2.0, _crew, func() -> void: camera.far = 14.0)  # nothing of the city behind the walls
	_add(2.9, _pull_back, func() -> void: camera.far = _far)


## Everyone drives up; the first is the player on the motorcycle.
func _come_jet(t: float, k: float, delta: float) -> void:
	var at := spot + ahead * lerpf(95.0, -26.0, k) + Vector3(0, 22.0 - 17.5 * sin(k * PI * 0.72), 0)
	_move("spider", at, -ahead, "fly", delta)
	_bodies["spider"].lean = sin(k * 5.0) * 0.7
	_ride("spider", 1)
	_look(spot + ahead * 12.0 + side * 3.0 + Vector3(0, 2.0, 0), at, lerpf(26.0, 62.0, smoothstep(0.1, 0.75, k)))
	if _at("boom", 0.92):
		said.emit("hero_boom", -3.0, 1.0)
		view.wave(at, ahead, Color.WHITE, 12.0, 0.4)
	if fmod(t, 0.05) < delta:
		view.puff(at + ahead * 4.0, 3, 1.0, Color("#aef0ff"), 0.3, 0.4, 180.0)


func _come_truck(t: float, k: float, delta: float) -> void:
	var way := 1.0 - (1.0 - k) * (1.0 - k)
	var at := spot + ahead * lerpf(50.0, 11.0, way) + side * 1.2
	_move("gorilla", at, (-ahead).rotated(Vector3.UP, 1.1 * smoothstep(0.6, 1.0, k)), "ground", delta)
	_ride("gorilla", 2)
	game.traffic.toss(at - ahead * 2.0, 4.0)
	_look(spot + ahead * 4.0 - side * 3.0 + Vector3(0, 1.0, 0), at + Vector3(0, 1.9, 0), lerpf(34.0, 56.0, way))
	if fmod(t, 0.05) < delta:
		view.puff(at + ahead * 3.0, 5, 6.0, Color.WHITE, 0.32, 0.6)


func _come_tank(t: float, k: float, delta: float) -> void:
	var at := spot + ahead * lerpf(26.0, 7.0, k) - side * 1.0
	var high := 6.0 * sin(clampf((t - 0.5) / 0.75, 0.0, 1.0) * PI)
	if t < 0.5:
		_robots["rhino"].hide()
		if fmod(t, 0.06) < delta:
			view.heap(at, 1.0, 0.9)
			view.puff(at + Vector3(0, 0.5, 0), 6, 9.0, Color("#b59a80"), 0.26, 0.6)
			view.puff(at + Vector3(0, 0.5, 0), 4, 9.0, Color.WHITE, 0.3, 0.6)
	else:
		_move("rhino", at + Vector3(0, high, 0), -ahead, "air" if t < 1.2 else "ground", delta)
		_ride("rhino", 3)
		if _at("out", 0.5):
			_robots["rhino"].twirl()
			said.emit("robot_erupt", -1.0, 1.1)
			view.heap(at, 1.7, 1.2)
			view.puff(at, 40, 15.0, Color.WHITE, 0.4, 0.9, 70.0)
			view.puff(at, 26, 15.0, Color("#b59a80"), 0.3, 0.9, 70.0)
			shook.emit(50)
	game.traffic.toss(at, 4.0)
	_look(spot - ahead * 1.5 + side * 2.6 + Vector3(0, 1.0, 0), at + Vector3(0, 1.6 + high * 0.8, 0), 52.0)


func _come_hover(t: float, k: float, delta: float) -> void:
	var at := spot + ahead * lerpf(46.0, 9.0, 1.0 - (1.0 - k) * (1.0 - k)) + side * lerpf(-3.5, 2.5, k)
	_move("shark", at, (-ahead).rotated(Vector3.UP, -1.3 * sin(k * PI)), "ground", delta)
	_ride("shark", 4)
	game.traffic.toss(at, 4.0)
	_look(spot + ahead * lerpf(20.0, 3.0, k) - side * 5.0 + Vector3(0, 1.3, 0), at + Vector3(0, 1.4, 0), 54.0)
	if fmod(t, 0.05) < delta:
		view.puff(at + ahead * 2.5, 6, 6.0, Color("#bfeaff"), 0.3, 0.6)


func _come_bike(t: float, k: float, delta: float) -> void:
	var high := 7.5 * sin(clampf((t - 0.25) / 0.95, 0.0, 1.0) * PI)
	var at := spot + ahead * lerpf(36.0, -10.0, k) + Vector3(0, high, 0)
	_move("tiger", at, -ahead, "air" if high > 0.2 else "ground", delta)
	_ride("tiger", 0)
	if _at("flip", 0.3):
		_robots["tiger"].twirl()
		view.puff(at, 20, 9.0, HeroView.GOLD, 0.2, 0.6)
	game.traffic.toss(at, 4.0)
	_look(spot + ahead * 9.0 + side * 2.6 + Vector3(0, 0.9, 0), at + Vector3(0, 0.8, 0), lerpf(44.0, 70.0, k))
	if fmod(t, 0.05) < delta:
		view.puff(at + ahead * 2.0, 3, 2.0, Color("#ffb35c"), 0.24, 0.4, 180.0)


## Side by side; out of the vehicles come the animals.
func _line_up(t: float, k: float, delta: float) -> void:
	for n in 5:
		var one := ORDER[n]
		var place := spot + side * (n - 2) * 4.9 - ahead * absf(n - 2) * 1.2
		place.y = maxf(HeroCity.land(place.x, place.z), 0.0)
		var flies := one == "spider" and _bodies[one].machine
		_move(one, place + Vector3(0, 1.2 if flies else 0.0, 0), ahead, "fly" if flies else "ground", delta)
		_bodies[one].speed = Vector3.ZERO
		if _robots[one].pilot() != Vector3.INF and _robots[one].shape > 0.9:
			_ride(one, [1, 2, 3, 4, 0][n])
		else:
			_friends[[1, 2, 3, 4, 0][n]].hide()
		if t > 0.35:
			_bodies[one].machine = false
	if _at("shift", 0.35):
		said.emit("robot_shift", 0.0, 0.9)
		for n in 5:
			view.puff(spot + side * (n - 2) * 4.9 + Vector3(0, 1.5, 0), 12, 7.0, HeroBook.ROBOTS[ORDER[n]].color, 0.2, 0.5, 180.0)
		shook.emit(40)
	if _at("roar", 1.05):
		said.emit("robot_roar", -2.0, 1.0)
		said.emit("robot_tiger", -4.0, 1.0)
		for one: String in ORDER:
			_robots[one].roar()
	_look(spot + ahead * lerpf(10.0, 8.0, k) + side * lerpf(-4.0, 3.0, k) + Vector3(0, 1.0, 0), spot + Vector3(0, 2.1, 0), 76.0)


func _leap(t: float, k: float, delta: float) -> void:
	for n in 5:
		var one := ORDER[n]
		var late := maxf(0.0, t - 0.04 * absf(n - 2))
		var place := spot + side * (n - 2) * 4.9 * (1.0 - 0.5 * k) - ahead * absf(n - 2) * 1.2
		_move(one, place + Vector3(0, 90.0 * late * late + 6.0 * late, 0), ahead, "air", delta)
		if fmod(t, 0.06) < delta:
			view.puff(_bodies[one].at - Vector3(0, 1.0, 0), 3, 3.0, (HeroBook.ROBOTS[one].color as Color).lightened(0.35), 0.4, 0.6, 180.0)
	if _at("up", 0.0):
		said.emit("hero_up", -1.0, 0.7)
		said.emit("robot_erupt", -4.0, 1.2)
		for n in 5:
			view.puff(spot + side * (n - 2) * 4.9, 18, 11.0, Color.WHITE, 0.34, 0.8)
		view.wave(spot + Vector3(0, 0.5, 0), Vector3.UP, Color.WHITE, 24.0, 0.5)
		titled.emit("MECH_JOIN", HeroView.GOLD)
		shook.emit(60)
	_look(spot + ahead * 11.0 + Vector3(0, 0.8, 0), spot + Vector3(0, 3.0 + 70.0 * k * k, 0), 72.0)


func _mech_at(high := SKY, turn := 0.0) -> Vector3:
	var at := spot + Vector3(0, high, 0)
	_mech.show()
	_mech.global_transform = Transform3D(Basis(Vector3.UP, atan2(ahead.x, ahead.z) + turn), at)
	return at


func _join_set(group: String, k: float) -> void:
	(_mech.get("joined") as Dictionary)[group] = clampf(k, 0.0, 1.0)


## The eye in the axes of the mech.
func _mech_look(from: Vector3, to: Vector3, wide: float) -> void:
	camera.global_position = _mech.global_transform * from
	camera.look_at(_mech.global_transform * to)
	camera.fov = wide


## A robot flies into its place and becomes a part, with a clang.
func _dock(which: String, groups: Array, t: float, late: float, from: Vector3, delta: float) -> void:
	var to: Vector3 = _mech.call("place", groups[0])
	var k := clampf((t - late) / 0.42, 0.0, 1.0)
	var robot := _robots[which]
	if k < 1.0 and t >= late:
		robot.show()
		robot.pose(1.0 if which == "spider" else 0.0, true)
		var at := _mech.global_transform * from.lerp(to, k * k)
		var way := (_mech.global_basis * (to - from)).normalized()
		robot.global_transform = Transform3D(HeroRobot._along(way, Vector3.UP if absf(way.y) < 0.9 else ahead) * Basis(Vector3.BACK, k * 3.0), at).scaled_local(Vector3.ONE * lerpf(1.5, 0.9, k))
		if fmod(t, 0.05) < delta:
			view.puff(at, 5, 2.0, (HeroBook.ROBOTS[which].color as Color).lightened(0.3), 0.5, 0.5, 180.0)
	elif k >= 1.0:
		robot.hide()
		for n in groups.size():
			_join_set(groups[n], (t - late - 0.42 - 0.38 * n) / 0.5)
			if _at("lock%s" % groups[n], late + 0.42 + 0.38 * n):
				_clang(_mech.call("place", groups[n]), HeroBook.ROBOTS[which].color, 0.9 + 0.1 * n)
			if _at("click%s" % groups[n], late + 0.84 + 0.38 * n):
				said.emit("robot_gears", -6.0, 1.2)


func _clang(local: Vector3, color: Color, pitch: float) -> void:
	var at := _mech.global_transform * local
	said.emit("mech_lock", 0.0, pitch)
	view.puff(at, 30, 20.0, HeroView.GOLD, 0.3, 0.6, 180.0)
	view.puff(at, 20, 13.0, color.lightened(0.3), 0.4, 0.6, 180.0)
	view.puff(at, 10, 7.0, Color.WHITE, 0.9, 0.4, 180.0)
	view.wave(at, camera.global_position - at, Color("#fff3b8"), 13.0, 0.35)
	shook.emit(55)


func _join_body(t: float, k: float, delta: float) -> void:
	_mech_at()
	_dock("gorilla", ["body", "arms"], t, 0.0, Vector3(4.0, -12.0, 42.0), delta)
	_mech.call("act_out", delta, 1.0)
	_mech_look(Vector3(lerpf(-16.0, 10.0, k), 12.0, lerpf(30.0, 24.0, k)), Vector3(0, 15.5, 0), 60.0)


func _join(t: float, k: float, delta: float, which: String, group: String, eye: Vector3) -> void:
	_mech_at()
	var to: Vector3 = _mech.call("place", group)
	_dock(which, [group], t, 0.0, to + Vector3(signf(eye.x) * -12.0, -24.0, 26.0) if group != "back" else Vector3(-8.0, 30.0, -60.0), delta)
	_mech.call("act_out", delta, 1.0)
	_mech_look(to + eye.rotated(Vector3.UP, 0.35 * (k - 0.5) * signf(eye.x)) * (1.25 if group != "back" else 1.0), to.lerp(Vector3(0, 13, 0), 0.35), 62.0)


func _join_head(t: float, k: float, delta: float) -> void:
	_mech_at()
	_dock("tiger", ["head", "sword"], t, 0.0, Vector3(6.0, 34.0, 40.0), delta)
	_mech.call("act_out", delta, 1.0)
	if _at("blade", 1.25):
		said.emit("mech_sword", -1.0, 0.9)
	var low := smoothstep(0.42, 0.62, k)
	_mech_look(Vector3(5.0, 21.5, 15.0).lerp(Vector3(-17.0, 8.0, 27.0), low), Vector3(0, 21.5, 0).lerp(Vector3(-3.0, 12.5, 3.0), low), 58.0)


## The visor lights up; the eye flies out until all of it is to be seen.
func _wake(t: float, k: float, delta: float) -> void:
	_mech_at()
	_mech.set("fire_up", smoothstep(0.3, 0.7, t))
	_mech.call("act_out", delta, 1.0)
	if _at("light", 0.05):
		said.emit("mech_power", 0.0, 1.0)
	if _at("eyes", 0.45):
		_mech.roar()
		var eyes := _mech.global_transform * Vector3(0, 22.0, 1.6)
		view.wave(eyes, camera.global_position - eyes, Color("#8ff4ff"), 7.0, 0.5)
		view.puff(eyes, 20, 9.0, Color("#8ff4ff"), 0.14, 0.6, 180.0)
		shook.emit(40)
	var out := smoothstep(0.45, 1.0, k)
	_mech_look(Vector3(2.2, 21.4, 7.5).lerp(Vector3(12.0, 6.0, 36.0), out), Vector3(0, 22.0, 0).lerp(Vector3(0, 12.0, 0), out), 55.0)


func _touch_down(t: float, k: float, delta: float) -> void:
	var down := clampf(t / 0.75, 0.0, 1.0)
	_mech_at(SKY * (1.0 - down * down))
	_mech.set("fire_up", 1.0 - smoothstep(0.6, 0.9, t))
	_mech.call("act_out", delta, 1.0 - smoothstep(0.62, 0.8, t))
	if _at("land", 0.75):
		_boom(spot, 2.6)
		said.emit("mech_step", 0.0, 0.7)
		_mech.land(45.0)
		for n in 9:
			var a := TAU * n / 9.0
			view.heap(spot + Vector3(sin(a), 0, cos(a)) * 7.0, 1.7, 1.8)
		shook.emit(90)
	_mech.set("proud", smoothstep(1.35, 1.75, t))
	if _at("proud", 1.4):
		said.emit("mech_sword", -1.0, 0.8)
		titled.emit("ROBOT_MECH", HeroView.GOLD)
	if _at("flash", 1.75):
		var tip := _mech.global_transform * Vector3(-4.0, 38.0, 1.0)
		view.wave(tip, camera.global_position - tip, HeroView.GOLD, 16.0, 0.6)
		view.puff(tip, 30, 16.0, HeroView.GOLD, 0.3, 0.9, 180.0)
		said.emit("robot_cannon", -3.0, 1.2)
	var eye := spot + ahead * lerpf(29.0, 24.0, k) + side * lerpf(4.5, -3.5, k) + Vector3(0, 1.0, 0)
	_look(eye, Vector3(spot.x, maxf(_mech.global_position.y, 0.0) + 14.0, spot.z), 78.0)


func _doors(_t: float, k: float, delta: float) -> void:
	_mech_at(0.0)
	_cabin.show()
	_mech.set("proud", 1.0 - smoothstep(0.0, 0.5, k))
	_mech.set("doors", smoothstep(0.1, 0.75, k))
	_mech.call("act_out", delta, 0.0)
	_sit()
	if _at("open", 0.05):
		said.emit("robot_shift", -3.0, 0.8)
	_mech_look(Vector3(1.5, 17.0, lerpf(17.0, 5.2, k * k)), Vector3(0, 17.7, 0), 56.0)


## In the cabin nobody throws a shadow on the city.
func _no_shadows() -> void:
	for who in _friends:
		for part: GeometryInstance3D in who.find_children("*", "GeometryInstance3D", true, false):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _sit() -> void:
	for n in 5:
		_seat(n, _cabin.global_transform * Transform3D(Basis.IDENTITY, SEATS[n]), HeroActor.SIZE * 0.62, "sit", 0.25 + maxf(0.0, sin(_all * 9.0 + n * 1.3)) * 1.1)


## Inside: the five in their seats, with lights all round.
func _crew(_t: float, k: float, delta: float) -> void:
	_mech_at(0.0)
	_mech.set("doors", 1.0)
	_mech.call("act_out", delta, 0.0)
	_sit()
	if _at("yes", 0.35):
		said.emit("quack_1", -5.0, 1.0)
	if _at("yes2", 0.75):
		said.emit("quack_1", -7.0, 1.3)
	var at := _cabin.global_transform
	camera.global_position = at * Vector3(lerpf(0.75, -0.75, smoothstep(0.0, 1.0, k)), 1.62, 1.62)
	camera.look_at(at * Vector3(0, 0.95, -0.7))
	camera.fov = 78.0


## From behind the crew, out through the back of the mech to where the player looks from.
func _pull_back(_t: float, k: float, delta: float) -> void:
	_mech_at(0.0)
	_mech.set("doors", 1.0)
	_mech.call("act_out", delta, 0.0)
	var at := _cabin.global_transform
	var out := smoothstep(0.30, 1.0, k)
	if out >= 0.02:  # straight to behind its back, not through the iron
		out = lerpf(0.2, 1.0, (out - 0.02) / 0.98)
	if out < 0.12:
		_sit()
		_friends[3].hide()  # behind the eye
		_friends[4].hide()
	else:
		for who in _friends:
			who.hide()
	_cabin.visible = out < 0.12
	if out >= 0.12:
		_mech.set("doors", 0.0)
	if _at("whoosh", 0.95):
		said.emit("hero_up", -3.0, 0.7)
	var from := Transform3D(Basis.IDENTITY, at * Vector3(0, 1.95, lerpf(-0.85, -1.15, k))).looking_at(at * Vector3(0, 1.3, 6.0))
	camera.global_transform = from.interpolate_with(goal, out)
	camera.fov = lerpf(76.0, goal_fov, out)
