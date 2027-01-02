extends Node3D
## The secret base of the heroes (docs/references/hero_base.jpg): five boxes for the robots in a half circle, over them a gallery with the suits on dummies, in front
## the stage with the player and the four friends who come along when the robots join. A tap on anything does something. Models: tools/blender/hero_base.py.

## The base is so many times bigger than its models: robots stand in it as they are.
const BIG := 1.25
## As in hero_base.py.
const R := 11.0
const UP := 4.4
const RING := 10.9
const STEP := PI / 5.0
## Between two cases on the gallery.
const CASE := 0.279
const STAGE := Vector3(0, 0, 3.1)
const STAND := Vector3(-8.1, 0, 4.7)
const SCREEN := Vector3(-11.9, 0, 9.6)
const TANK := Vector3(11.4, 0, 9.4)
const SLIDING := 1.9
## Places on the stage: the player and the crew.
const SPOTS: Array[Vector3] = [Vector3(0, 0.36, 0.75), Vector3(-1.15, 0.36, -0.15), Vector3(1.15, 0.36, -0.15), Vector3(-2.2, 0.36, 0.35), Vector3(2.2, 0.36, 0.35)]
const TALL := 1.18
const DUMMY := 1.62
const SLEEPS := Color("#5b6f8c")

@onready var camera: Camera3D = %Camera
@onready var hud: HeroBaseHud = %Hud

## What one looks at: all, suit, robot, mech.
var look := "all"
var index := 0
var fish := 0
var helps := 0
var gems := 0
var team: Array[Penguin] = []
var crew: Array[String] = []
var robots: Array[HeroRobot] = []
var bodies: Array[HeroBody] = []
var mech: HeroRobot
## Robots and the mech baked while nobody looks at them (HeroStill): "number shape".
var _stills: Dictionary[String, MeshInstance3D] = {}
## Seconds a robot still moves.
var _busy := PackedFloat32Array([0, 0, 0, 0, 0, 0])
## Things that can be tapped: [what, number, middle, how big] in the axes of the model.
var goals: Array[Array] = []
var _all: Node3D
var _cases: Array[Node3D] = []
var _dummies: Array[Penguin] = []
var _ring: Node3D
var _fish_ring: Node3D
var _screen: MeshInstance3D
var _glow: StandardMaterial3D
var _from := Transform3D.IDENTITY
var _to := Transform3D.IDENTITY
var _wide := 90.0
var _wide_from := 90.0
var _way := 1.0
var _pan := 0.0
var _pan_goal := 0.0
var _time := 0.0
var _ride := 0.0
var _hop := PackedFloat32Array([0, 0, 0, 0, 0])
var _proud := 0.0
var _rush := 0.0
var _flash := 0.0
var _next_roar := 7.0
var _still := 2
var _hero_at := "slide"


static func _favourite() -> String:
	return (load("res://scripts/world/hero.gd") as GDScript).get("favourite")


static func _set_favourite(species: String) -> void:
	(load("res://scripts/world/hero.gd") as GDScript).set("favourite", species)


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("base_song")
	Game.quality_changed.connect(_on_quality_changed)
	if not _favourite() in Save.penguins:
		_set_favourite(Save.penguins[0] if not Save.penguins.is_empty() else "kaniek")
	(Save.hero as Dictionary).merge({"calls": {}, "films": false, "foes": {}, "crew": [], "fame": 0, "medal": 1, "trail": "", "held": 0})
	fish = Save.hero.found.size()
	helps = Save.hero.helps
	gems = Save.hero.gems.size()
	crew = HeroBook.crew(_favourite(), Save.hero.crew, Save.penguins)
	_all = Node3D.new()
	_all.scale = Vector3.ONE * BIG
	add_child(_all)
	_light()
	_build()
	for n in 5:
		_dress(n)
	hud.back_pressed.connect(go_back)
	hud.return_pressed.connect(show_all)
	hud.tapped.connect(tap)
	hud.dragged.connect(func(by: float) -> void: _pan_goal = clampf(_pan_goal - by * 0.0011, -0.42, 0.42))
	hud.turned.connect(_next)
	hud.shift_pressed.connect(func() -> void:
		if look == "robot":
			shift(index))
	hud.go_pressed.connect(_to_city)
	hud.chosen.connect(choose)
	_eye("all", 0, true)
	_marks()
	var hum := Sounds.loop(self, "base_loop", -14.0)
	hum.play()
	slide()


func _on_quality_changed() -> void:
	for sun: DirectionalLight3D in find_children("*", "DirectionalLight3D", true, false):
		sun.shadow_enabled = Game.shadows()


func _light() -> void:
	var air := WorldEnvironment.new()
	var sky := Environment.new()
	sky.background_mode = Environment.BG_COLOR
	sky.background_color = Color("#2d5f92")
	sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color = Color("#bcd6f6")
	sky.ambient_light_energy = 0.66
	air.environment = sky
	add_child(air)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.35, 0)
	sun.light_color = Color("#fff0d2")
	sun.light_energy = 0.8
	sun.light_specular = 0.35
	sun.shadow_enabled = Game.shadows()
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 42.0
	add_child(sun)


static func case_turn(k: int) -> float:
	return (k - (HeroBook.ORDER.size() - 1) / 2.0) * CASE


static func round_at(k: int, r: float) -> Vector3:
	return _around((k - 2) * STEP, r)


static func _around(a: float, r: float) -> Vector3:
	return Vector3(sin(a) * r, 0, -cos(a) * r)


func _put(id: String, at: Vector3, turn := 0.0) -> Node3D:
	var out := CityKit.make(id)
	out.position = at
	out.rotation.y = turn
	_all.add_child(out)
	return out


static func _tint(model: Node3D, color: Color) -> void:
	var light := StandardMaterial3D.new()
	light.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	light.albedo_color = color
	for part: MeshInstance3D in model.find_children("Tint*", "MeshInstance3D", true, false):
		part.material_override = light
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _build() -> void:
	var cave := _put("base_room", Vector3.ZERO)
	for part: MeshInstance3D in cave.find_children("*", "MeshInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var hall := HeroHall.new()
	var traffic := HeroTraffic.new()
	traffic.cars.clear()
	for k in 5:
		var id := HeroBook.ROBOT_ORDER[k]
		var awake := gems >= int(HeroBook.ROBOTS[id].crystals)
		var turn := -(k - 2) * STEP
		_tint(_put("base_bay", round_at(k, R), turn), (HeroBook.ROBOTS[id].color as Color).lightened(0.25) if awake else SLEEPS)
		var robot := HeroRobot.make(id)
		add_child(robot)
		var body := HeroBody.new(hall, traffic)
		body.robot = id
		body.at = round_at(k, R) * BIG + Vector3(0, HeroHall.FLOOR, 0)
		body.turn = turn
		body.state = "ground"
		robot.show_at(0.016, body)
		_no_shadow(robot)
		if not awake:
			_darken(robot)
		robots.append(robot)
		bodies.append(body)
		goals.append(["robot", k, round_at(k, R) + Vector3(0, 1.5, 0), 2.6])
	for k in HeroBook.ORDER.size():
		_case(k)
	_put("base_stage", STAGE)
	_put("base_slide", Vector3.ZERO)
	goals.append(["slide", 0, Vector3(11.5, 3.0, 4.0), 2.6])
	_make_screen()
	_make_tank()
	_make_mech()


## All of it in one dark blue: it is still to be found.
static func _darken(what: Node3D) -> void:
	var shade := StandardMaterial3D.new()
	shade.albedo_color = Color("#4d6d98")
	shade.roughness = 0.9
	for part: MeshInstance3D in what.find_children("*", "MeshInstance3D", true, false):
		part.material_override = shade


static func _no_shadow(what: Node3D) -> void:
	for part: MeshInstance3D in what.find_children("*", "MeshInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


# --- the suits ---

func _case(k: int) -> void:
	var id := HeroBook.ORDER[k]
	var got := HeroBook.open(id, fish, helps)
	var at := _around(case_turn(k), RING) + Vector3(0, UP + 0.35, 0)
	var case := _put("base_case", at, -case_turn(k) * 0.9)
	_tint(case, (HeroBook.HEROES[id].color as Color).lightened(0.2) if got else SLEEPS)
	var who := Penguin.new()
	who.species = "kaniek"
	who.playful = false
	who.snow = 0
	case.add_child(who)
	who.position.y = 0.52
	who.scale = Vector3.ONE * DUMMY
	var chalk := StandardMaterial3D.new()
	chalk.albedo_color = Color("#e9e3d6")
	chalk.roughness = 0.75
	for part: MeshInstance3D in who.find_children("*", "MeshInstance3D", true, false):  # a dummy, not a penguin; the suit comes over it
		part.material_override = chalk
	for side: String in ["EyeL", "EyeR", "HappyL", "HappyR"]:
		(who.part(side) as Node3D).hide()
	HeroSuit.wear(who, id)
	for side: String in ["EyeL", "EyeR"]:  # blind eyes of chalk: a plain ball will do
		_plain(who.part(side) as Node3D, chalk)
	who.wings = 0.12
	if not got:
		_darken(who)
	_no_shadow(who)
	_cases.append(case)
	_dummies.append(who)
	goals.append(["suit", k, at + Vector3(0, 2.0, 0), 1.45])


static func _plain(eye: Node3D, look: Material) -> void:
	var parts: Array[MeshInstance3D] = []
	parts.assign(eye.find_children("*", "MeshInstance3D", true, false))
	if eye is MeshInstance3D:
		parts.push_front(eye as MeshInstance3D)
	if parts.is_empty() or parts[0].mesh == null:
		return
	var box := parts[0].mesh.get_aabb()
	var round_ := SphereMesh.new()
	round_.radial_segments = 14
	round_.rings = 7
	round_.radius = 0.5
	round_.height = 1.0
	var ball := MeshInstance3D.new()
	ball.mesh = round_
	ball.material_override = look
	ball.position = box.get_center()
	ball.scale = box.size
	for part in parts.slice(1):
		part.hide()
	parts[0].mesh = null
	parts[0].add_child(ball)


## The player beside a case, in the suit.
func _try_on(k: int) -> void:
	var hero := HeroBook.ORDER[k]
	var case := _cases[k]
	_hero_at = "case"
	team[0].get_parent().remove_child(team[0])
	case.add_child(team[0])
	team[0].position = Vector3(1.55, 0.02, 1.05)
	team[0].rotation = Vector3(0, -0.35, 0)
	team[0].scale = Vector3.ONE * TALL
	team[0].stance = "stand"
	_ride = 0.0
	if HeroBook.open(hero, fish, helps):
		wear(hero)


func wear(hero: String) -> void:
	if Save.hero.hero != hero:
		Save.hero.hero = hero
		Save.save_game()
		for n in 5:  # the friends wear what is left
			_dress(n)
	_hop[0] = 1.0
	_puffs(team[0], HeroBook.HEROES[hero].color)
	team[0].trick("spin")
	Sounds.play(self, "hero_change", -5.0)
	Buzz.go(25)


# --- the team ---

func _suit_of(n: int) -> String:
	if n == 0:
		return Save.hero.hero
	return HeroBook.others(Save.hero.hero, fish, helps)[n - 1]


## A fresh penguin in its suit, where the old one was.
func _dress(n: int) -> void:
	var species: String = _favourite() if n == 0 else crew[n - 1]
	var who := Penguin.new()
	who.species = species
	who.playful = false
	who.snow = 0
	who.pitch = Catalog.PITCH.get(species, 1.0)
	var parent: Node = _all
	var where := Transform3D(Basis.from_scale(Vector3.ONE * TALL), STAGE + SPOTS[n])
	if n < team.size():
		var old := team[n]
		parent = old.get_parent()
		where = old.transform
		who.stance = old.stance
		parent.remove_child(old)
		old.queue_free()
		team[n] = who
	else:
		team.append(who)
		goals.append(["team", n, STAGE + SPOTS[n] + Vector3(0, 0.8, 0), 0.85])
	parent.add_child(who)
	who.transform = where
	HeroSuit.wear(who, _suit_of(n))


## A friend (or the player, 0) is somebody else from now on; who is there already changes places.
func choose(n: int, species: String) -> void:
	if not species in Save.penguins:
		return
	var old: String = _favourite() if n == 0 else crew[n - 1]
	if old == species:
		return
	var other := 0 if species == _favourite() else crew.find(species) + 1 if species in crew else -1
	if n == 0:
		_set_favourite(species)
	else:
		crew[n - 1] = species
	if other == 0:
		_set_favourite(old)
	elif other > 0:
		crew[other - 1] = old
	Save.hero.crew = crew.duplicate()
	Save.save_game()
	for k: int in ([n, other] if other >= 0 else [n]):
		_dress(k)
		_hop[k] = 1.0
		_puffs(team[k], HeroBook.HEROES[_suit_of(k)].color)
	team[n].trick("wave")
	Sounds.play(self, "hero_change", -6.0)
	Sounds.play(self, "quack_1", -6.0, Catalog.PITCH.get(species, 1.0))
	Buzz.go(25)


func _puffs(who: Node3D, color: Color) -> void:
	var at := who.global_position + Vector3(0, 1.0, 0)
	Puff.burst(self, at, 20, 180.0, 5.0, color.lightened(0.3), 0.13, 0.6)
	Puff.burst(self, at, 12, 180.0, 4.0, Color.WHITE, 0.15, 0.5)


## The way of the slide, as in hero_base.py.
static func way(t: float) -> Vector3:
	if t < 0.16:
		var k := t / 0.16
		return Vector3(14.4 - 2.9 * k, 7.2 - 0.9 * k, 1.9)
	if t < 0.84:
		var k := (t - 0.16) / 0.68
		var a := deg_to_rad(-90.0 - 360.0 * k)
		return Vector3(11.5 + 2.1 * cos(a), 6.3 - 5.0 * k, 4.0 + 2.1 * sin(a))
	var k := (t - 0.84) / 0.16
	return Vector3(11.5 - 5.6 * k, 1.3 - 0.75 * sin(k * PI / 2.0), 1.9)


## The player comes down the slide and jumps on the stage.
func slide() -> void:
	if _hero_at == "slide" and _ride > 0.0:
		return
	if team[0].get_parent() != _all:
		team[0].get_parent().remove_child(team[0])
		_all.add_child(team[0])
	team[0].scale = Vector3.ONE * TALL
	team[0].stance = "sit"
	_hero_at = "slide"
	_ride = 0.0001
	Sounds.play(self, "base_slide", -5.0)


func _slide_on(delta: float) -> void:
	_ride += delta
	var k := _ride / SLIDING
	var who := team[0]
	if k < 1.0:
		var t := k * (0.55 + 0.45 * k)
		var at := way(t)
		var ahead := way(minf(t + 0.01, 1.0)) - way(maxf(t - 0.01, 0.0))
		who.position = at + Vector3(0, 0.05, 0)
		who.rotation = Vector3(0, atan2(ahead.x, ahead.z), 0)
		who.wings = 1.4 + 0.5 * sin(_time * 20.0)
		return
	var jump := clampf((_ride - SLIDING) / 0.55, 0.0, 1.0)
	var goal := STAGE + SPOTS[0]
	who.stance = "stand"
	who.position = way(1.0).lerp(goal, jump) + Vector3(0, 1.5 * sin(jump * PI), 0)
	who.rotation = Vector3(0, lerp_angle(-PI / 2.0, TAU, jump), 0)
	if jump >= 1.0:
		_ride = 0.0
		_hero_at = "stage"
		who.rotation = Vector3.ZERO
		who.wings = 0.0
		who.trick("flap")
		_flash = 1.0
		Sounds.play(self, "base_light", -7.0)
		Puff.burst(self, who.global_position, 18, 85.0, 4.0, Color("#fff3c4"), 0.10, 0.6)


# --- the robots ---

func shift(k: int) -> void:
	if not _awake(k):
		return
	bodies[k].machine = not bodies[k].machine
	_busy[k] = 1.5
	Sounds.play(self, "robot_shift", -4.0)
	Puff.burst(self, bodies[k].at + Vector3(0, 1.2, 0), 18, 180.0, 6.0, Color("#aef0ff"), 0.14, 0.5)
	Buzz.go(30)


func roar(k: int) -> void:
	if bodies[k].machine:  # a vehicle shows what it is when it changes
		shift(k)
		return
	var id := HeroBook.ROBOT_ORDER[k]
	Sounds.play(self, {"stomp": "robot_roar", "charge": "robot_snort", "glide": "robot_shark", "prowl": "robot_tiger"}.get(HeroBook.ROBOTS[id].beast_way, "robot_step"), -4.0)
	robots[k].roar()
	robots[k].bite()
	if id == "spider":
		robots[k].twirl()
	Buzz.go(40)


func _awake(k: int) -> bool:
	return gems >= int(HeroBook.ROBOTS[HeroBook.ROBOT_ORDER[k]].crystals)


func _whole() -> bool:
	return gems >= int(HeroBook.ROBOTS[HeroBook.MECH].crystals)


## A small copy of the great one over its stand.
func _make_mech() -> void:
	var stand := _put("base_stand", STAND, 0.5)
	_tint(stand, (HeroBook.ROBOTS[HeroBook.MECH].color as Color).lightened(0.2) if _whole() else SLEEPS)
	_ring = Node3D.new()
	_ring.position = STAND + Vector3(0, 1.12, 0)
	_all.add_child(_ring)
	mech = HeroRobot.make(HeroBook.MECH)
	_ring.add_child(mech)
	mech.scale = Vector3.ONE * 0.13
	mech.pose(0.0)
	_no_shadow(mech)
	if not _whole():
		_darken(mech)
	goals.append(["mech", 0, STAND + Vector3(0, 2.6, 0), 1.9])


func _make_screen() -> void:
	var model := _put("base_screen", SCREEN, PI / 2.0 - 0.35)
	_screen = model.find_child("Screen*", true, false) as MeshInstance3D
	if _screen:
		_glow = StandardMaterial3D.new()
		_glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_glow.albedo_texture = load("res://assets/ui/hero_screen.jpg")
		_screen.material_override = _glow
	goals.append(["screen", 0, SCREEN + Vector3(0.6, 3.0, 0), 2.8])


func _make_tank() -> void:
	_put("base_tank", TANK, -PI / 2.0 + 0.6)
	_fish_ring = Node3D.new()
	_fish_ring.position = TANK + Vector3(0, 2.3, 0)
	_all.add_child(_fish_ring)
	for k in 5:
		var one := MeshInstance3D.new()
		one.mesh = Puff.ball([Color("#ff8f3c"), Color("#3f7fe0"), Color("#ffd24a"), Color("#ff6f9f"), Color("#7be0b0")][k], 0.16)
		one.scale = Vector3(0.5, 0.75, 1.25)
		var tail := MeshInstance3D.new()
		tail.mesh = one.mesh
		tail.scale = Vector3(0.5, 0.8, 0.45)
		tail.position = Vector3(0, 0, -0.19)
		one.add_child(tail)
		for part: MeshInstance3D in [one, tail]:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_fish_ring.add_child(one)
	goals.append(["tank", 0, TANK + Vector3(0, 2.2, 0), 1.7])


# --- looking and tapping ---

## The eye glides to something.
func _eye(what: String, k: int, at_once := false) -> void:
	if look == "robot":  # it finishes what it does
		_busy[index] = maxf(_busy[index], 1.5)
	look = what
	index = k
	var from := Vector3(0, 5.5, 13.6)
	var to := Vector3(0, 3.0, -4.0)
	var wide := 90.0
	match what:
		"suit":
			var a := _cases[k].transform
			from = a * Vector3(0.95, 2.75, 6.0)
			to = a * Vector3(0.95, 1.85, 0)
			wide = 80.0
		"robot":
			from = round_at(k, R - 7.4) + Vector3(0, 2.7, 0)
			to = round_at(k, R) + Vector3(0, 1.35, 0)
			wide = 82.0
		"mech":
			from = STAND + Vector3(3.9, 2.9, 4.6)
			to = STAND + Vector3(0, 2.6, 0)
			wide = 82.0
	_pan_goal = 0.0
	_from = camera.global_transform
	_wide_from = camera.fov
	_to = Transform3D(Basis.looking_at(to - from), from * BIG)
	_wide = wide
	_way = 1.0 if at_once else 0.0
	if at_once:
		camera.global_transform = _to
		camera.fov = wide


func show_all() -> void:
	if look == "all":
		return
	if _hero_at == "case":  # down from the gallery
		slide()
	_eye("all", 0)
	hud.show_close("", "", false, false, false)
	Sounds.play(self, "hero_rope", -14.0, 1.3)


func _next(by: int) -> void:
	if look == "suit":
		_open("suit", posmod(index + by, HeroBook.ORDER.size()))
	elif look == "robot":
		_open("robot", posmod(index + by, 5))


## Close to a suit, a robot or the mech.
func _open(what: String, k: int) -> void:
	_eye(what, k)
	_still = 2
	var got := true
	var key := ""
	match what:
		"suit":
			var id := HeroBook.ORDER[k]
			got = HeroBook.open(id, fish, helps)
			key = "HERO_" + id.to_upper()
			_try_on(k)
		"robot":
			got = _awake(k)
			key = "ROBOT_" + HeroBook.ROBOT_ORDER[k].to_upper()
			if got:
				roar(k)
		"mech":
			got = _whole()
			key = "ROBOT_MECH"
			_proud = 2.6 if got else 0.0
			if got:
				Sounds.play(self, "mech_sword", -8.0)
	hud.show_close(key, "hero" if what == "suit" else what, got, what != "mech", what == "robot" and got)
	if not got:
		Sounds.play(self, "plop", -6.0, 0.7)


## A finger has touched the base.
func tap(at: Vector2) -> void:
	if _way < 0.5:
		return
	var from := camera.project_ray_origin(at) / BIG
	var to := camera.project_ray_normal(at)
	var best: Array = []
	var near := INF
	for goal in goals:
		var middle: Vector3 = goal[2]
		var far := (middle - from).dot(to)
		if far > 0.0 and far < near and (from + to * far).distance_to(middle) < float(goal[3]):
			if goal[0] == "team" and goal[1] == 0 and _hero_at != "stage":
				continue
			near = far
			best = goal
	if look != "all" and (best.is_empty() or best[0] != look or best[1] != index):
		if look == "suit" and _near_hero(at):
			team[0].trick(["hop", "spin", "dance", "wave"].pick_random())
			Sounds.play(self, "quack_1", -8.0, team[0].pitch)
		elif best.is_empty() or best[0] not in ["suit", "robot", "mech"]:
			show_all()
		else:
			_open(best[0], best[1])
		return
	if best.is_empty():
		return
	match best[0]:
		"team":
			_hop[best[1]] = 1.0
			Sounds.play(self, "quack_1", -8.0, team[best[1]].pitch)
			hud.open_list(best[1], _favourite() if best[1] == 0 else crew[best[1] - 1])
		"slide":
			slide()
		"screen":
			_flash_screen()
		"tank":
			_rush = 3.0
			Sounds.play(self, "plop", -5.0, 1.2)
			Puff.burst(self, (TANK + Vector3(0, 2.0, 0.9)) * BIG, 14, 25.0, 2.4, Color("#d8f8ff"), 0.07, 1.0, Vector3.UP, 1.0)
		"robot":
			if look == "all":
				_open("robot", best[1])
			elif _awake(best[1]):
				roar(best[1])
			else:
				hud.refuse()
		"suit":
			if look == "all":
				_open("suit", best[1])
			elif HeroBook.open(HeroBook.ORDER[best[1]], fish, helps):
				wear(HeroBook.ORDER[best[1]])
			else:
				hud.refuse()
		"mech":
			if look == "all":
				_open("mech", 0)
			elif _whole():
				_proud = 2.6
				Sounds.play(self, "mech_sword", -8.0)
			else:
				hud.refuse()


func _near_hero(at: Vector2) -> bool:
	var middle := camera.unproject_position(team[0].global_position + Vector3(0, 1.0, 0))
	return middle.distance_to(at) < get_viewport().get_visible_rect().size.y * 0.16


func _flash_screen() -> void:
	Sounds.play(self, "robot_call", -8.0, 1.2)
	if _glow:
		var blink := _screen.create_tween()
		for k in 3:
			blink.tween_property(_glow, "albedo_color", Color(0.45, 1.0, 0.8), 0.07)
			blink.tween_property(_glow, "albedo_color", Color.WHITE, 0.12)


## What is still missing, over everything that sleeps.
func _marks() -> void:
	for k in HeroBook.ORDER.size():
		var id := HeroBook.ORDER[k]
		if not HeroBook.open(id, fish, helps):
			var by_heart: bool = HeroBook.HEROES[id].has("helps")
			hud.add_mark("suit", k, (goals_at("suit", k) + Vector3(0, -1.0 if k % 2 == 1 else 0.35, 0)) * BIG, "res://assets/ui/hugs_heart.png" if by_heart else "res://assets/ui/hero_fish.png",
				"%d/%d" % [helps if by_heart else fish, int(HeroBook.HEROES[id].get("helps" if by_heart else "fish"))])
	for k in 5:
		if not _awake(k):
			hud.add_mark("robot", k, (goals_at("robot", k) + Vector3(0, -0.5, 0)) * BIG, "res://assets/ui/robot_crystal.png", "%d/%d" % [gems, HeroBook.ROBOTS[HeroBook.ROBOT_ORDER[k]].crystals])
	if not _whole():
		hud.add_mark("mech", 0, (STAND + Vector3(0, 1.6, 0)) * BIG, "res://assets/ui/robot_crystal.png", "%d/%d" % [gems, HeroBook.ROBOTS[HeroBook.MECH].crystals])


func goals_at(what: String, k: int) -> Vector3:
	for goal in goals:
		if goal[0] == what and goal[1] == k:
			return goal[2]
	return Vector3.ZERO


# --- every frame ---

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_time += delta
	if _still > 0:
		_still -= 1
	elif not _dummies.is_empty():  # dummies do not breathe: one mesh is enough
		_still = 2  # one after the other, or the picture would stop
		var who: Penguin = _dummies.pop_back()
		var still := HeroStill.bake(who)
		who.get_parent().add_child(still)
		still.transform = who.transform
		who.queue_free()
	_look_on(delta)
	if _ride > 0.0:
		_slide_on(delta)
	for n in team.size():
		_hop[n] = maxf(0.0, _hop[n] - delta * 2.4)
		if n == 0 and _hero_at == "slide":
			continue
		var floor_: float = STAGE.y + SPOTS[n].y if n > 0 or _hero_at == "stage" else 0.02
		team[n].position.y = floor_ + 0.55 * sin(_hop[n] * PI)
	for k in robots.size():
		_busy[k] = maxf(0.0, _busy[k] - delta)
		if _rest(k, robots[k], look == "robot" and index == k or _busy[k] > 0.0, bodies[k].machine):
			robots[k].show_at(delta, bodies[k])
	_next_roar -= delta
	if _next_roar <= 0.0:
		_next_roar = randf_range(6.0, 11.0)
		_idle()
	_proud = maxf(0.0, _proud - delta)
	_busy[5] = maxf(0.0, _busy[5] - delta)
	if _rest(5, mech, _proud > 0.0 or mech.get("proud") > 0.0, false):
		mech.set("proud", move_toward(mech.get("proud"), 1.0 if _proud > 0.0 else 0.0, delta * 3.5))
		mech.pose(0.0)
	if _whole():
		_ring.rotation.y += delta * (0.35 if look != "mech" else 0.0)
		if look == "mech":
			_ring.rotation.y = lerp_angle(_ring.rotation.y, 0.35, 1.0 - exp(-5.0 * delta))
	_rush = maxf(0.0, _rush - delta)
	for k in _fish_ring.get_child_count():
		var one := _fish_ring.get_child(k) as Node3D
		var a := _time * (0.5 + 0.13 * k) + k * 1.3 + (3.0 - _rush) * (3.0 - _rush) * (0.7 if _rush > 0.0 else 0.0)
		one.position = Vector3(cos(a) * (0.62 - 0.05 * k), -0.8 + 0.42 * k + 0.12 * sin(_time + k), -sin(a) * (0.62 - 0.05 * k))
		one.rotation.y = a + PI
	hud.place_marks(camera, look, index, _way >= 1.0)


## True: this robot moves now. Otherwise it stands there as one baked mesh.
func _rest(k: int, robot: HeroRobot, moves: bool, machine: bool) -> bool:
	if moves and (_awake(k) if k < 5 else _whole()):
		robot.show()
		for key in _stills:
			if key.begins_with(str(k)):
				_stills[key].hide()
		return true
	if robot.visible:
		var key := "%d %s" % [k, machine]
		if not _stills.has(key):
			_stills[key] = HeroStill.bake(robot)
			robot.get_parent().add_child(_stills[key])
		_stills[key].transform = robot.transform
		_stills[key].show()
		robot.hide()
	return false


## Somebody does something by itself.
func _idle() -> void:
	if look == "all":
		var n := randi_range(0, 4)
		if n > 0 or _hero_at == "stage":
			team[n].trick(["wave", "flap", "dance", "hop", "stretch"].pick_random())
		var k := randi_range(0, 4)
		if _awake(k) and not bodies[k].machine:
			_busy[k] = 2.5
			robots[k].roar()


func _look_on(delta: float) -> void:
	_pan = lerpf(_pan, _pan_goal, 1.0 - exp(-8.0 * delta))
	if _way < 1.0:
		_way = minf(1.0, _way + delta / 0.75)
	var k := smoothstep(0.0, 1.0, _way)
	var at := _from.origin.lerp(_to.origin, k)
	at.y += sin(k * PI) * 0.6 * (1.0 if _way < 1.0 else 0.0)
	var turned := Basis(_from.basis.get_rotation_quaternion().slerp(_to.basis.get_rotation_quaternion(), k))
	camera.global_transform = Transform3D(Basis(Vector3.UP, _pan) * turned, at + (Vector3(sin(_pan), 0, 0) * -3.0 if look == "all" else Vector3.ZERO))
	camera.fov = lerpf(_wide_from, _wide, k)


# --- away ---

## To the city: in the suit, or right away with the robot that is looked at.
func _to_city() -> void:
	if look == "robot" and _awake(index):
		_leave(HeroBook.ROBOT_ORDER[index])
	elif look == "mech" and _whole():
		_leave(HeroBook.MECH)
	else:
		_leave("go")


func _leave(with: String) -> void:
	(load("res://scripts/world/hero.gd") as GDScript).set("arrive", with)
	Sounds.play(self, "race_go", -9.0)
	Game.go(Game.HERO)


func go_back() -> void:
	Game.go(Game.HERO)


func _on_back() -> void:
	if not is_inside_tree() or hud.close_window():
		return
	if look != "all":
		show_all()
	else:
		go_back()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_on_back.call_deferred()
