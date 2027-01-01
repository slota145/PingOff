extends Node3D
## The open sea (docs/references/sea_voyage.jpg): a pirate galleon with a crew of penguins. The picture, the sounds and the thumbs; the rules are in
## sea/sea_voyage.gd. The player may leave the wheel at any time and walk round the ship.

const NOTE := 8.0
const SEE := 330.0
const ROD := Vector3(-0.1, 1.0, 1.05)
const FRIENDS: Dictionary[String, String] = {"gull": "gull", "walrus": "walrus", "crab": "crab", "fox": "fox", "bear": "bear", "octopus": "gull",
	"cake": "mouse", "tub": "hippo", "pumpkin": "raccoon", "turtle": "frog", "ghost": "ghost", "shark": "mole"}

@onready var camera: Camera3D = %Camera
@onready var hud: SeaHud = %Hud

## choose (which ship, who sails), sail (at the wheel), deck (walking), nest (up in the crow's nest), rod (fishing), shake (hands after a battle), land (ashore on an island), below (in the rooms under the deck),
## five (the Kraken gives a high five), gun (aiming a gun by hand), fly (the captain is the cannonball), board (on the deck of another ship)
var state := "choose"
var world: SeaWorld
var voyage: SeaVoyage
var animals: SeaAnimals
var mine: SeaShipActor
var actors: Dictionary[SeaShip, SeaShipActor] = {}
var ship := "boat"
var crew: Array[String] = []
var course := Vector2.INF
## The computer plays (tests and pictures).
var robot := false
var _things: Dictionary[int, Node3D] = {}
var _crosses: Dictionary[int, Node3D] = {}
var _floes: Dictionary[int, Node3D] = {}
var _balls: Dictionary[int, Node3D] = {}
var _guest: Node3D
var _cargo: Node3D
var _age := 0.0
var _noted := 0.0
var _look := Vector2.ZERO
var _eye := Vector3.ZERO
var _aim := Vector3.ZERO
var _view := 0.0
var _jump := true
var _walk_yaw := 0.0
var _going_back := false
var _waves: AudioStreamPlayer
var _bite := 0.0
var _hooked := false
var _friend: Node3D
var _step: Node3D
var _met: SeaShip
var _met_won := false
## The beaten one sails along afterwards.
var _joins := false
var _wide := 1.0
var _near := 0.0
var _rod_node: Node3D
var _bobber: Node3D
var _line: MeshInstance3D
var _shore: SeaLandView
var _aboard := -20.0
var _below: SeaBelow
var _hatch: Node3D
var _gale: AudioStreamPlayer
var _blasts: SeaBlasts
var _flight: SeaFlight
var _board: SeaBoardingView
## The gun in hand: which spot, where it looks (angle in the world) and how far.
var _gun: Array = []
var _gun_yaw := 0.0
var _gun_far := 36.0
var _gun_rest := 0.0
var _gold := 0
var _beast: SeaKrakenActor
var _show: SeaWondersView
var _foam: SeaFoam
## Until the next medal may be shown.
var _medals := 2.0
## Where its arm comes when it is called, and how long we look there.
var _called := Vector3.ZERO
var _call_waits := 0.0
var _gold_at := 0.0


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("sea_song")
	Game.quality_changed.connect(_on_quality_changed)
	hud.back_pressed.connect(go_back)
	hud.go_pressed.connect(start)
	hud.ship_chosen.connect(choose_ship)
	hud.sailor_chosen.connect(choose_sailor)
	hud.yard_opened.connect(open_yard)
	hud.map_opened.connect(open_map)
	hud.course_chosen.connect(set_course)
	hud.pad.pressed.connect(press)
	hud.pad.turned.connect(func(by: Vector2) -> void:
		if state == "land":
			_shore.look(by)
			return
		if state == "below":
			_below.look(by)
			return
		if state == "board":
			_board.look(by)
			return
		if state == "gun":
			_turn_gun(-by.x * 2.2, -by.y * 70.0)
			return
		_look.x -= by.x * 3.2
		_look.y = clampf(_look.y + by.y * 1.6, -0.45, 0.6))
	hud.foam_chosen.connect(func() -> void: _foam.set_kind(Save.sea_foam()))
	hud.marks.camera = camera
	_waves = Sounds.loop(self, "sea_waves", -20.0)
	_waves.play()
	_gale = Sounds.loop(self, "sea_storm_loop", -50.0)
	world = SeaWorld.new()
	world.shadows = Game.shadows()
	add_child(world)
	world.build()
	world.gale.thundered.connect(func(far: float) -> void:
		if state != "below":
			Sounds.play(self, "sea_thunder", lerpf(-3.0, -12.0, far), randf_range(0.9, 1.1)))
	_blasts = SeaBlasts.new()
	_blasts.world = world
	add_child(_blasts)
	_foam = SeaFoam.new()
	add_child(_foam)
	_foam.set_kind(Save.sea_foam())
	animals = SeaAnimals.new()
	add_child(animals)
	animals.set_up(world)
	ship = Save.sea.ship
	_launch()


func _on_quality_changed() -> void:
	world.shadows = Game.shadows()


# --- before the voyage ---

## The saved crew, filled up with others who are at home, as many as this ship takes.
func _muster() -> void:
	crew.clear()
	for one: String in (Save.sea.crew as Array) + Save.penguins:
		if one in Save.penguins and not one in crew and crew.size() < int(SeaShip.OWN[ship].crew):
			crew.append(one)


func _launch() -> void:
	_muster()
	var memory: Dictionary = voyage.memory() if voyage else Save.sea.voyage
	for actor: SeaShipActor in actors.values():
		actor.queue_free()
	actors.clear()
	world.forget_cloths()
	for id: String in SeaChart.PLACES:  # broken ice is whole again
		if id.begins_with("berg") and world.has_node(id):
			world.get_node(id).show()
	for nodes: Dictionary in [_things, _crosses, _floes, _balls]:
		for node: Node in nodes.values():
			node.queue_free()
		nodes.clear()
	if is_instance_valid(_beast):
		_beast.queue_free()
	if is_instance_valid(_show):
		_show.queue_free()
	_guest = null
	_cargo = null
	_rod_node = null  # it went with the ship
	for node: Node3D in [_bobber, _line]:
		if is_instance_valid(node):
			node.queue_free()
	voyage = SeaVoyage.new(ship, crew, memory, 0, Save.sea.stars, Save.sea_parts())
	voyage.fired.connect(_on_fired)
	voyage.fell.connect(_on_fell)
	voyage.fight_began.connect(_on_fight_began)
	voyage.fight_over.connect(_on_fight_over)
	voyage.won.connect(_on_met.bind(true))
	voyage.lost.connect(_on_met.bind(false))
	voyage.small_won.connect(_on_small_won)
	voyage.picked.connect(_on_picked)
	voyage.quest_step.connect(_on_quest_step)
	voyage.whale_met.connect(_on_whale_met)
	voyage.bumped.connect(func() -> void: Sounds.play(self, "creak", -8.0))
	voyage.arrived.connect(func() -> void:
		course = Vector2.INF
		if state == "below":
			Sounds.play(self, "bell", -8.0)
			hud.shout("SEA_THERE", Color("#8dff9a")))
	voyage.marks_changed.connect(_on_marks_changed)
	voyage.rammed.connect(_on_rammed)
	voyage.boomed.connect(_on_boomed)
	voyage.popped.connect(_on_popped)
	voyage.joined.connect(_on_joined)
	voyage.cracked.connect(_on_cracked)
	voyage.healed.connect(func(id: String) -> void: world.get_node(id).show())
	voyage.hid.connect(_on_hid)
	voyage.shown.connect(_on_shown)
	voyage.rose.connect(_on_rose)
	voyage.parted.connect(_on_parted)
	voyage.kraken.wins = Save.sea.kraken
	voyage.kraken.den = int(Save.sea.kraken) % SeaKraken.DENS.size()
	voyage.kraken.at = SeaKraken.DENS[voyage.kraken.den]
	voyage.kraken.happened.connect(_on_kraken)
	_beast = SeaKrakenActor.new()
	add_child(_beast)
	_beast.set_up(voyage.kraken, world)
	voyage.wonders.happened.connect(_on_wonder)
	_show = SeaWondersView.new()
	add_child(_show)
	_show.set_up(voyage.wonders, world)
	voyage.me.ammo = Save.sea.ammo
	voyage.storm.seen.connect(_on_storm_seen)
	voyage.storm.came.connect(_on_storm_came)
	voyage.storm.gone.connect(_on_storm_gone)
	voyage.storm.slammed.connect(_on_slammed)
	voyage.storm.surfed.connect(func() -> void: Sounds.play(self, "sea_surf", -7.0, randf_range(0.95, 1.1)))
	mine = _actor(voyage.me)
	_cut_hatch()
	mine.board(crew)
	mine.show_trophies(Save.sea.flags)
	for rival in voyage.rivals:
		var actor := _actor(rival)
		if FRIENDS.has(rival.kind):
			actor.man(FRIENDS[rival.kind])
	for quest in voyage.quests:
		if quest.have:
			_load(quest)
	course = Vector2.INF
	_jump = true
	_age = 0.0
	_aboard = -20.0
	hud.show_choice(ship, crew)
	world.show_weather(voyage.me.at)
	for actor: SeaShipActor in actors.values():
		actor.pose(0.0, actor == mine or actor.ship.at.distance_to(voyage.me.at) < SEE)
	_camera(0.0)


func _actor(one: SeaShip) -> SeaShipActor:
	var actor := SeaShipActor.new()
	add_child(actor)
	actor.set_up(one, world, Save.sea.wear.get(ship, {}) if one.human else {})
	actors[one] = actor
	return actor


func open_yard() -> void:
	if state == "choose":
		Sounds.play(self, "click", -6.0)
		hud.open_yard(ship if Save.has_ship(ship) else Save.sea.ship, crew[0], func(id: String) -> void:
			ship = id
			Save.sea.ship = id
			Save.save_game()
			_launch())


func choose_ship(id: String) -> void:
	if state != "choose" or id == ship:
		return
	ship = id
	if Save.has_ship(id):
		Save.sea.ship = id
		Save.save_game()
	_launch()
	Sounds.play(self, "sea_sail", -8.0)
	_splash(voyage.me.at, 40)


func choose_sailor(slot: int, species: String) -> void:
	if state != "choose" or not species in Save.penguins or slot >= crew.size():
		return
	var other := crew.find(species)
	if other >= 0:
		crew[other] = crew[slot]
	crew[slot] = species
	Save.sea.crew = crew.duplicate()
	Save.save_game()
	_launch()
	var who: Penguin = mine.crew[slot].who
	who.trick("wave")
	who.quack()
	Puff.burst(self, who.global_position + Vector3.UP, 20)


func start() -> void:
	if state != "choose":
		return
	if not Save.has_ship(ship):
		if Save.buy_ship(ship):
			Sounds.play(self, "success", -4.0)
			Sounds.play(self, "sea_hooray", -6.0)
			hud.show_choice(ship, crew)
			_confetti(mine.position + Vector3(0, 4, 0))
			mine.cheer()
		else:
			hud.too_poor()
		return
	Save.sea.ship = ship
	Save.sea.crew = crew.duplicate()
	Save.save_game()
	state = "sail"
	_age = 0.0
	_aboard = -20.0
	hud.sail()
	voyage.me.sail = 1.0
	Sounds.play(self, "ship_horn", -12.0)
	Sounds.play(self, "sea_sail", -6.0)
	mine.cheer("wave")
	if not Save.sea.seen:  # the gull leads to the first treasure
		var near := Vector2.INF
		for one in voyage.crosses:
			if voyage.treasure_at(one).distance_to(voyage.me.at) < near.distance_to(voyage.me.at) or near == Vector2.INF:
				near = voyage.treasure_at(one)
		course = near


# --- thumbs ---

func press(what: String) -> void:
	if state == "land":
		_shore.press(what)
		return
	if state == "below":
		_below.press(what)
		return
	if state == "board":
		_board.press(what)
		return
	if what.begins_with("ammo"):
		_change_ammo()
		return
	match what:
		"cannon":
			if state == "sail":
				voyage.fire()
			elif state == "gun":
				_fire_gun()
			elif state == "deck":
				_take_gun()
		"fly":
			_fly()
		"board":
			_go_boarding()
		"sail":
			voyage.me.sail = 1.0
			Sounds.play(self, "sea_sail", -6.0)
		"anchor":
			voyage.me.sail = 0.0
			Sounds.play(self, "creak", -8.0)
		"steps":
			_leave_wheel()
		"wheel":
			_back_to_wheel()
		"pier":
			if not voyage.wonders.riding():
				_go_ashore()
		"ladder":
			_climb()
		"below":
			_go_below()
		"rod":
			_rod()


# --- a gun in hand ---

func _change_ammo() -> void:
	Save.sea.ammo = voyage.change_ammo()
	Save.save_game()
	Sounds.play(self, "click", -4.0)
	Sounds.play(self, {"ball": "snow_hit", "triple": "snow_hit", "giant": "hugs_chest_land", "rocket": "slide_fuse", "bubble": "bubble_blow", "kraken": "kraken_giggle"}[voyage.me.ammo], -11.0)
	hud.shout("SEA_AMMO_" + voyage.me.ammo.to_upper(), Color("#ffe14d"), false, 0.35)


func _take_gun() -> void:
	var here: Vector2 = mine.captain().at
	var best := INF
	for row: String in ["guns_l", "guns_r"]:
		for spot in mine.spots(row):
			var far := here.distance_to(Vector2(spot[0], spot[2]))
			if far < best:
				best = far
				_gun = [row, spot]
	if best == INF:
		return
	state = "gun"
	_going_back = false
	_gun_yaw = voyage.me.yaw + (PI * 0.5 if _gun[0] == "guns_l" else -PI * 0.5)
	_gun_far = 36.0
	if voyage.busy():
		var off := (voyage.foe.at if voyage.foe else voyage.kraken.at) - voyage.me.at
		_gun_yaw = atan2(off.x, off.y)
		_gun_far = off.length()
	mine.captain().free = false
	hud.pad.let_go()
	Sounds.play(self, "creak", -8.0, 1.2)
	_stand_at_gun()


func _leave_gun() -> void:
	if state != "gun":
		return
	state = "deck"
	_blasts.hide_aim()
	var captain := mine.captain()
	captain.at = mine.deck.nearest(captain.at)
	_walk_yaw = 0.0
	_look = Vector2(wrapf(_gun_yaw - voyage.me.yaw, -PI, PI), 0.0)
	hud.pad.let_go()


func _turn_gun(by: float, farther: float) -> void:
	_gun_rest = 0.5
	_gun_yaw = wrapf(_gun_yaw + by, -PI, PI)
	_gun_far = clampf(_gun_far + farther, 12.0, SeaShip.RANGE)


func gun_goal() -> Vector2:
	return voyage.me.at + Vector2(sin(_gun_yaw), cos(_gun_yaw)) * _gun_far


## The captain runs to the nearest gun on the side where the ring is.
func _stand_at_gun() -> void:
	var left := sin(_gun_yaw - voyage.me.yaw) >= 0.0
	var row := "guns_l" if left else "guns_r"
	var all := mine.spots(row)
	if _gun[0] != row and not all.is_empty():
		var old: Array = _gun[1]
		var best := INF
		for spot in all:
			if absf(float(spot[2]) - float(old[2])) < best:
				best = absf(float(spot[2]) - float(old[2]))
				_gun = [row, spot]
		Sounds.play(self, "snow_step", -8.0)
	var captain := mine.captain()
	captain.at = Vector2(_gun[1][0], _gun[1][2])
	captain.yaw = PI * 0.5 if _gun[0] == "guns_l" else -PI * 0.5


func _at_gun(delta: float) -> void:
	var stick := hud.pad.stick
	if stick == Vector2.ZERO:
		stick = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if stick != Vector2.ZERO:
		_turn_gun(-stick.x * delta * 1.25, -stick.y * delta * 26.0)
	_gun_rest -= delta
	var foe := voyage.foe
	if foe and _gun_rest <= 0.0:  # a little help: the ring stays on a ship it has found
		var time := voyage.time_to(foe)
		var goal := foe.at + foe.ahead() * foe.speed * time - voyage.me.at
		if gun_goal().distance_to(voyage.me.at + goal) < 15.0:
			_gun_yaw = lerp_angle(_gun_yaw, atan2(goal.x, goal.y), 1.0 - exp(-4.0 * delta))
			_gun_far = lerpf(_gun_far, clampf(goal.length(), 12.0, SeaShip.RANGE), 1.0 - exp(-4.0 * delta))
	var beast := voyage.kraken
	if beast.open() and _gun_rest <= 0.0:
		var far := voyage.me.at.distance_to(beast.at)
		var goal := beast.aim(voyage) + beast.drift * (0.45 + far / 38.0) * float(SeaAmmo.KINDS[voyage.me.ammo].slow) - voyage.me.at
		if gun_goal().distance_to(voyage.me.at + goal) < 11.0:
			_gun_yaw = lerp_angle(_gun_yaw, atan2(goal.x, goal.y), 1.0 - exp(-4.0 * delta))
			_gun_far = lerpf(_gun_far, clampf(goal.length(), 12.0, SeaShip.RANGE), 1.0 - exp(-4.0 * delta))
	_stand_at_gun()
	if hud.pad.held == "cannon" or Input.is_action_pressed("ui_accept") or robot:
		_fire_gun()
	var at := gun_goal()
	var hot := beast.meets(at, 1.5)
	for rival in voyage.rivals:
		hot = hot or rival.state in ["sail", "fight"] and rival.touches(at, 2.5)
	for thing in voyage.things:
		hot = hot or (thing.at as Vector2).distance_to(at) < 3.6
	_blasts.show_aim(mine.muzzle(0, _gun[0] == "guns_l"), Vector3(at.x, maxf(0.0, SeaWaves.height(at, world.clock)), at.y), hot, SeaAmmo.KINDS[voyage.me.ammo].high)


func _fire_gun() -> void:
	voyage.fire(gun_goal())


# --- the captain flies ---

func _fly() -> void:
	if not state in ["gun", "nest"]:
		return
	var dive := state == "nest"
	var goal := gun_goal()
	if not dive and voyage.can_board() and voyage.foe.touches(goal, 9.0):
		_go_boarding()
		return
	if not dive and voyage.kraken.busy() and goal.distance_to(voyage.kraken.at) < 10.0:  # beside its head, not in it
		goal = voyage.kraken.at + (voyage.me.at - voyage.kraken.at).normalized() * 9.0
	var from := mine.muzzle(0, _gun[0] == "guns_l") if not dive else (mine.captain().who as Node3D).global_position + Vector3.UP * 0.5
	if dive:
		var turn := voyage.me.yaw + _look.x
		var side := 1.0 if sin(_look.x) >= 0.0 else -1.0
		goal = voyage.me.at + Vector2(sin(turn), cos(turn)) * 10.0 + voyage.me.left() * side * (float(voyage.me.numbers.wide) * 0.5 + 5.0)
		_climb()
	else:
		_leave_gun()
		Sounds.play(self, "sea_cannon", -2.0, 0.85)
		var out := Vector3(goal.x - from.x, 4.0, goal.y - from.z).normalized()
		Puff.burst(_blasts, from, 40, 40.0, 9.0, Color("#f4fbff"), 0.34, 1.1, out, -2.0)
		mine.rock(-1.0 if _gun[0] == "guns_l" else 1.0, 1.0)
	state = "fly"
	var helm := _helm()
	_flight = SeaFlight.new()
	add_child(_flight)
	_flight.set_up(crew[0], from, goal, dive, mine, world, Vector3(helm[0], helm[1], helm[2]))
	_flight.landed.connect(func(at: Vector2) -> void:
		if voyage.kraken.meets(at, 3.0) or voyage.things.any(func(thing: Dictionary) -> bool: return (thing.at as Vector2).distance_to(at) < 5.0) or voyage.shore.off(at, 1.0).far < -1.0:
			voyage.land_on(at)
		else:
			_earn(1, Vector3(at.x, 2.0, at.y)))
	_flight.back.connect(func() -> void:
		if state != "fly":
			return
		_end_flight()
		state = "sail"
		mine.cheer("hop")
		Sounds.play(self, "snow_step", -4.0))
	hud.pad.let_go()
	Sounds.play(self, "sea_arrr", -9.0, 1.25)


func _end_flight() -> void:
	if is_instance_valid(_flight):
		_flight.queue_free()
	_flight = null
	_jump = true
	_look = Vector2.ZERO
	var helm := _helm()
	mine.captain().at = Vector2(helm[0], helm[2])
	mine.captain().yaw = float(helm[3])


# --- boarding ---

func _go_boarding() -> void:
	if not state in ["sail", "deck", "gun"] or not voyage.can_board():
		return
	_leave_gun()
	state = "board"
	_going_back = false
	var foe := voyage.foe
	_board = SeaBoardingView.new()
	add_child(_board)
	_board.robot = robot
	_board.earned.connect(_earn)
	_board.word.connect(func(key: String, color: Color, big: bool) -> void: hud.shout(key, color, big))
	_board.finished.connect(_end_boarding)
	_board.set_up(voyage.board(), voyage, mine, actors[foe], world, crew, camera)
	hud.pad.let_go()


func _end_boarding(win: bool) -> void:
	var rival := _board.play.ship
	_board.clear()
	_board.queue_free()
	_board = null
	state = "sail"
	_look = Vector2.ZERO
	_jump = true
	hud.pad.let_go()
	hud.flash()
	var helm := _helm()
	mine.captain().at = Vector2(helm[0], helm[2])
	mine.captain().yaw = float(helm[3])
	mine.captain().up = NAN
	if win:
		if not rival.kind in Save.sea.flags:
			Save.sea.flags.append(rival.kind)
		mine.show_trophies(Save.sea.flags)
		_fame("flag")
	voyage.unboard(rival, win)


func _on_rammed(rival: SeaShip) -> void:
	var at := (voyage.me.at + voyage.me.ahead() * float(voyage.me.numbers.long) * 0.5)
	var there := Vector3(at.x, 2.0, at.y)
	Sounds.play(self, "sea_ram", -2.0)
	Buzz.go(60, 0.7)
	actors[rival].hit(1.6)
	actors[rival].rock(1.0 if (rival.at - voyage.me.at).dot(rival.left()) > 0.0 else -1.0, 1.9)
	mine.hit(0.6)
	_splash(at, 50)
	Puff.burst(_blasts, there, 40, 80.0, 10.0, Color("#f7fcff"), 0.34, 1.1)
	_blasts.wave(there, 9.0, Color("#ffe9a8"))
	hud.shout("SEA_RAM", Color("#ffb347"), true, 0.4)


## The icebreaker goes straight through an iceberg.
func _on_cracked(id: String, at: Vector2) -> void:
	var there := Vector3(at.x, 3.0, at.y)
	world.get_node(id).hide()
	Sounds.play(self, "sea_ice_crack", -2.0)
	Sounds.play(self, "sea_ram", -7.0)
	Buzz.go(80, 0.8)
	mine.hit(0.5)
	mine.cheer("hop")
	_splash(at, 60)
	Puff.burst(_blasts, there, 50, 80.0, 15.0, Color("#dff4ff"), 0.55, 1.5)
	Puff.burst(_blasts, there + Vector3.UP * 4.0, 40, 70.0, 11.0, Color("#9fdcff"), 0.8, 1.6)
	_blasts.wave(there, 14.0, Color("#bff0ff"))
	hud.shout("SEA_CRACK", Color("#a8ecff"), true, 0.5)


func _on_hid(rival: SeaShip) -> void:
	var there := Vector3(rival.at.x, 3.0, rival.at.y)
	if rival.kind == "shark":
		Sounds.play(self, "sea_dive", -4.0)
		_splash(rival.at, 60)
	else:
		Sounds.play(self, "slide_ghost", -5.0)
		Puff.burst(_blasts, there, 40, 80.0, 7.0, Color("#aef0e4"), 0.5, 1.2)


func _on_shown(rival: SeaShip) -> void:
	_on_hid(rival)
	actors[rival].hop()


func _on_rose(up: bool) -> void:
	Sounds.play(self, "sea_balloon" if up else "splash", -6.0)
	if up:
		mine.cheer("wave")
	else:
		_splash(voyage.me.at, 30)


func _on_boomed(at: Vector2, hop: bool) -> void:
	_blasts.barrel(Vector3(at.x, SeaWaves.height(at, world.clock) + 0.5, at.y))
	if hop:
		mine.hop()
		mine.cheer("hop")
		Buzz.go(50, 0.5)
	for one in actors:
		if one != voyage.me and one.at.distance_to(at) < SeaVoyage.BOOM_FAR:
			actors[one].hop()


func _on_popped(rival: SeaShip) -> void:
	Sounds.play(self, "bubble_pop", -3.0)
	Puff.burst(_blasts, actors[rival].position + Vector3(0, 4, 0), 40, 180.0, 9.0, Color("#ffc4f2"), 0.18, 0.8)
	get_tree().create_timer(0.28).timeout.connect(func() -> void:
		if not actors.has(rival):
			return
		Sounds.play(self, "sea_crash", -4.0)
		for side: float in [-1.0, 1.0]:
			_splash(rival.at + rival.left() * side * float(rival.numbers.wide) * 0.6, 46)
		actors[rival].hit(1.4))


func _on_joined(rival: SeaShip) -> void:
	hud.shout("SEA_FRIEND", Color("#8fd0ff"), true, 1.0)
	Sounds.play(self, "ship_horn", -10.0, 1.2)
	for one in actors[rival].mates:
		one.act("joy")


func _on_parted(rival: SeaShip) -> void:
	if actors.has(rival) and rival.at.distance_to(voyage.me.at) < 120.0:
		Sounds.play(self, "ship_horn", -14.0, 1.2)


func _leave_wheel() -> void:
	if state != "sail":
		return
	state = "deck"
	_going_back = false
	_look = Vector2(0, 0)
	_walk_yaw = 0.0
	var captain := mine.captain()
	captain.free = false
	(captain.who as Penguin).quack()
	Sounds.play(self, "snow_step", -8.0)


func _back_to_wheel() -> void:
	if state == "nest":
		_climb()
	if state == "rod":
		_stop_fishing()
	if state == "gun":
		_leave_gun()
	if state != "deck" or _going_back:
		return
	_going_back = true
	mine.send(mine.captain(), _helm())


func _helm() -> Array:
	var all := mine.spots("helm")
	return all[0] if not all.is_empty() else [0.0, 1.0, -2.0, 0.0]


# --- below the deck ---

## A hatch with a ladder on the player's deck.
func _cut_hatch() -> void:
	var there: Vector3 = SeaRooms.HATCH[ship]
	var at := Vector2(there.x, there.y)
	_hatch = SeaKit.light("hatch")
	mine.model.add_child(_hatch)
	_hatch.position = Vector3(at.x, mine.deck.height(at), at.y)
	_hatch.rotation.y = there.z
	mine.deck.block(at, 0.75)


## Where one stands to climb down.
func _hatch_foot() -> Vector2:
	var there: Vector3 = SeaRooms.HATCH[ship]
	return mine.deck.nearest(Vector2(there.x, there.y) + Vector2(sin(there.z), cos(there.z)) * 0.95)


func _go_below() -> void:
	if state != "deck" or voyage.foe or not voyage.shots.is_empty():
		return
	state = "below"
	_going_back = false
	_below = SeaBelow.new()
	add_child(_below)
	_below.earned.connect(_earn)
	_below.word.connect(func(key: String, color: Color) -> void: hud.shout(key, color))
	_below.left.connect(_come_up)
	_below.chart.connect(open_map)
	_below.wished.connect(func() -> void:
		var goal := voyage.surprise()
		if goal != Vector2.INF:
			course = goal
			if _below.robot:
				return
			hud.open_map(voyage.marks(), voyage.me.at, voyage.me.yaw, course))
	_below.fed.connect(voyage.feast)
	var whole := (Save.sea.stars as Dictionary).values().filter(func(got: int) -> bool: return got == 7).size()
	_below.set_up(SeaRooms.new(ship, voyage.treats), world, crew, voyage.found, whole)
	_below.robot = robot
	camera.environment = _below.air
	world.hide()
	hud.pad.let_go()
	hud.flash()
	_jump = true
	Game.music.play("home_song")
	Sounds.play(self, "jump", -8.0)
	Sounds.play(self, "creak", -8.0)


func _leave_below() -> void:
	if is_instance_valid(_below):
		_below.queue_free()
	_below = null
	camera.environment = null
	world.show()
	Game.music.play("sea_song")
	hud.pad.let_go()
	hud.flash()
	_look = Vector2.ZERO
	_jump = true


func _come_up() -> void:
	if state != "below":
		return
	_leave_below()
	state = "deck"
	var captain := mine.captain()
	captain.at = _hatch_foot()
	captain.yaw = float(SeaRooms.HATCH[ship].z)
	captain.free = false
	Sounds.play(self, "sea_gull", -12.0)


func _climb() -> void:
	var captain := mine.captain()
	var nest := mine.spots("nest")
	if nest.is_empty():
		return
	if state == "deck":
		state = "nest"
		_look = Vector2.ZERO
		captain.at = Vector2(nest[0][0], nest[0][2])
		captain.up = float(nest[0][1])
		captain.yaw = 0.0
		for one in mine.crew:  # there is room for one only
			if one.get("nest", false):
				_come_down(one)
		_jump = true
		hud.flash()
		Sounds.play(self, "jump", -8.0)
	elif state == "nest":
		state = "deck"
		_come_down(captain)
		captain.free = false
		_jump = true
		hud.flash()
		Sounds.play(self, "snow_step", -6.0)


func _come_down(one: Dictionary) -> void:
	var foot := mine.spots("nest_foot")
	one.at = mine.deck.nearest(Vector2(foot[0][0], foot[0][2]) if not foot.is_empty() else Vector2(one.at))
	one.up = NAN
	one.erase("nest")
	one.free = true


func _rod() -> void:
	if state == "deck":
		var fish := mine.spots("fish")
		state = "rod"
		var captain := mine.captain()
		if not fish.is_empty():
			captain.at = Vector2(fish[0][0], fish[0][2])
			captain.up = float(fish[0][1])
			captain.yaw = float(fish[0][3])
		_cast()
	elif state == "rod":
		if _hooked:
			_hooked = false
			Sounds.play(self, "sea_reel", -5.0)
			Sounds.play(self, "fish", -6.0)
			var captain := mine.captain()
			(captain.who as Penguin).trick("overhead")
			_earn(3, (captain.who as Node3D).global_position + Vector3.UP * 1.8)
			hud.shout("SEA_FISH", Color("#8dff9a"))
			_fame("fish")
			_fly_fish()
			_cast()
			_bite += 1.2
		else:
			_stop_fishing()


static func _part(mesh: Mesh) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## Rod, line and float.
func _tackle(on: bool) -> void:
	if on and _rod_node == null:
		_rod_node = _part(FloeKit.mesh("rod"))
		_bobber = SeaKit.light("buoy")
		_bobber.scale = Vector3.ONE * 0.28
		_line = MeshInstance3D.new()
		var thread := BoxMesh.new()
		thread.size = Vector3(0.025, 0.025, 1.0)
		var look := StandardMaterial3D.new()
		look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		look.albedo_color = Color("#f4fbff")
		thread.material = look
		_line.mesh = thread
		_line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mine.model.add_child(_rod_node)
		add_child(_bobber)
		add_child(_line)
	for node: Node3D in [_rod_node, _bobber, _line]:
		if is_instance_valid(node):
			node.visible = on


func _hold_tackle() -> void:
	var captain := mine.captain()
	var who: Node3D = captain.who
	var way := Vector3(sin(captain.yaw), 0, cos(captain.yaw))
	var side := Vector3(way.z, 0, -way.x)
	_rod_node.position = who.position + way * 0.45 - side * 0.35 + Vector3(0, 0.75, 0)
	_rod_node.rotation = Vector3(-0.45 - (0.25 + 0.1 * sin(_age * 22.0)) * float(_hooked), captain.yaw, 0)
	var tip := _rod_node.global_transform * ROD
	var there := mine.global_transform * (who.position + way * 5.5)
	var at := Vector2(there.x, there.z)
	there.y = SeaWaves.height(at, world.clock) - (0.35 + 0.25 * sin(_age * 18.0) if _hooked else 0.0)
	_bobber.position = there
	var end := there + Vector3.UP * 0.4
	_line.position = (tip + end) / 2.0
	_line.look_at(end, Vector3.UP if absf((end - tip).normalized().y) < 0.98 else Vector3.RIGHT)
	_line.scale = Vector3(1, 1, tip.distance_to(end))


func _cast() -> void:
	_tackle(true)
	_hooked = false
	_bite = randf_range(2.0, 4.5)
	Sounds.play(self, "throw", -10.0)


func _stop_fishing() -> void:
	state = "deck"
	_hooked = false
	_tackle(false)
	var captain := mine.captain()
	captain.up = NAN
	captain.at = mine.deck.nearest(captain.at)
	(captain.who as Penguin).carry = 0.0


func _fly_fish() -> void:
	var fish := _part(FloeKit.mesh("fish"))
	add_child(fish)
	var who: Penguin = mine.captain().who
	var from := who.global_position + who.global_basis.z.normalized() * 5.0
	fish.position = from
	var fly := fish.create_tween()
	fly.tween_method(func(t: float) -> void:
		fish.position = from.lerp(who.global_position + Vector3.UP, t) + Vector3.UP * sin(t * PI) * 2.5
		fish.rotation.x = t * 9.0, 0.0, 1.0, 0.8)
	fly.tween_callback(fish.queue_free)


# --- ashore ---

func _go_ashore() -> void:
	var id := voyage.at_pier()
	if state != "sail" or id == "":
		return
	var pier := SeaChart.pier(id)
	if course != Vector2.INF and course.distance_to(Vector2(pier.x, pier.y)) < 3.0:
		course = Vector2.INF
	var rules := voyage.land(id)
	state = "land"
	_shore = SeaLandView.new()
	world.get_node(id).add_child(_shore)
	_shore.earned.connect(_earn)
	_shore.word.connect(func(key: String, color: Color, big: bool) -> void: hud.shout(key, color, big))
	_shore.starred.connect(_on_star)
	_shore.unearthed.connect(func() -> void:
		voyage.unearthed(id)
		_keep())
	_shore.thanked.connect(func() -> void:
		voyage.thanked()
		_keep())
	_shore.left.connect(_go_aboard)
	_shore.ships.connect(_harbour)
	_shore.set_up(rules, world, crew)
	_shore.robot = robot
	world.near_shadows(true)
	hud.pad.let_go()
	hud.show_stars(int(Save.sea.stars.get(id, 0)))
	hud.flash()
	_jump = true
	Game.music.play("island_song")
	Sounds.play(self, "bell", -9.0)
	Sounds.play(self, "sea_gull", -10.0)
	_keep()


func _leave_shore() -> void:
	if is_instance_valid(_shore):
		_shore.queue_free()
	_shore = null
	hud.show_stars(-1)
	world.near_shadows(false)
	hud.pad.let_go()
	voyage.leave_land()
	Game.music.play("sea_song")
	hud.flash()
	_look = Vector2.ZERO
	_jump = true


func _go_aboard() -> void:
	if state != "land":
		return
	_leave_shore()
	state = "sail"
	_aboard = _age
	Sounds.play(self, "sea_sail", -6.0)
	mine.cheer("wave")
	_keep()


func _on_star(which: int) -> void:
	var id := _shore.land.id
	var had := int(Save.sea.stars.get(id, 0))
	var whole := voyage.star(id, which)
	hud.show_stars(int(Save.sea.stars[id]), which if had & which == 0 else 0)
	if had & which == 0:
		_fame("star")
	if whole:
		_fame("island")
		get_tree().create_timer(1.5).timeout.connect(func() -> void:
			hud.shout("SEA_ISLAND", Color("#ffe14d"), true, 1.2)
			Sounds.play(self, "battle_won", -5.0)
			_earn(SeaLand.ALL_COINS, mine.position + Vector3(0, 4, 0)))
	Save.save_game()


## In the harbour: another ship, another crew.
func _harbour() -> void:
	if state != "land":
		return
	_leave_shore()
	state = "choose"
	voyage.me.speed = 0.0
	_keep()
	hud.show_choice(ship, crew)
	_age = 0.0
	_jump = true
	hud.flash()
	Sounds.play(self, "bell", -8.0)




func open_map() -> void:
	if state in ["sail", "deck", "nest", "rod", "land", "below"]:
		Sounds.play(self, "click", -6.0)
		hud.open_map(voyage.marks(), voyage.me.at, voyage.me.yaw, course)


func set_course(mark: Dictionary) -> void:
	course = mark.at
	Sounds.play(self, "sea_gull", -6.0)


func _on_marks_changed() -> void:
	if voyage == null or course == Vector2.INF:
		return
	for mark in voyage.marks():
		if mark.kind != "ship" and course.distance_to(mark.at) < 3.0:
			return
	course = Vector2.INF


# --- every frame ---

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_age += delta
	var me := voyage.me
	var still := hud.window_open() or state == "choose"
	if state == "land" and not still:
		var stick := hud.pad.stick if hud.pad.stick != Vector2.ZERO else Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
		_shore.move(delta, stick)
	elif state == "below" and not still:
		var stick := hud.pad.stick if hud.pad.stick != Vector2.ZERO else Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
		voyage.mate = true
		voyage.course = course
		_below.move(delta, stick)
	elif state == "board" and not still:
		var stick := hud.pad.stick if hud.pad.stick != Vector2.ZERO else Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
		if Input.is_action_just_pressed("ui_accept") or hud.pad.held == "sword":
			_board.press("sword")
		_board.move(delta, stick)
	elif state not in ["choose", "land"] and not still:
		_thumbs(delta)
	voyage.storm.clock = world.clock + delta  # as the waves will be drawn
	if state != "choose" and not still:
		voyage.kraken.calm = state == "below"
		voyage.wonders.calm = state in ["below", "gun", "fly", "rod"]
		voyage.step(delta)
		_noted += delta
		if _noted > NOTE:
			_note()
	elif state == "choose":
		me.speed = move_toward(me.speed, 0.0, delta * 6.0)
	world.move(delta, camera.position)
	world.show_weather(me.at)
	for one in actors:
		var actor := actors[one]
		actor.pose(delta, state != "below" and (one == me or one.at.distance_to(me.at) < SEE))
	_show.pose(delta, me, state not in ["below", "choose"])
	_foam.move(delta, me, mine, camera.global_basis, state not in ["below", "choose", "land", "board", "shake"] and not voyage.wonders.riding() or voyage.wonders.riding() and voyage.wonders.kind == "rainbow")
	_medal(delta)
	_beast.pose(delta, me, state not in ["below", "choose"] and voyage.kraken.at.distance_to(me.at) < SEE)
	animals.whale_at = voyage.whale
	animals.move(delta, me, course if state not in ["shake", "land", "board"] else Vector2.INF, not still)
	_show_things()
	_show_balls()
	if state in ["deck", "rod"] and not still:
		_on_deck(delta)
	elif state == "gun" and not still:
		_at_gun(delta)
	elif state == "fly" and is_instance_valid(_flight):
		_flight.move(delta)
	elif state == "shake":
		_shake_hands(delta)
	_camera(delta)
	_show_hud()
	_hear_storm(delta)
	_waves.volume_db = lerpf(_waves.volume_db, -17.0 if me.speed > 3.0 else -21.0, 1.0 - exp(-delta))


func _thumbs(delta: float) -> void:
	var me := voyage.me
	var pad := hud.pad
	voyage.mate = state in ["deck", "nest", "rod", "gun", "fly"] or robot
	voyage.course = course
	if state == "sail":
		var keys := Input.get_axis("ui_left", "ui_right")
		me.steer = pad.steer if keys == 0.0 else keys
		if Input.is_action_just_pressed("ui_accept") or pad.held == "cannon":
			voyage.fire()
	if robot:
		var who := voyage.target()
		if who and me.loaded >= 1.0 and state in ["sail", "deck"]:
			voyage.fire()
		if voyage.kraken.open():
			voyage.course = voyage.kraken.at + (me.at - voyage.kraken.at).normalized().rotated(0.6) * 30.0
			if me.loaded >= 1.0 and state in ["sail", "deck"]:
				voyage.fire()
		if voyage.foe:
			voyage.course = voyage.foe.at + (me.at - voyage.foe.at).normalized().rotated(0.6) * 25.0
	if course != Vector2.INF and me.at.distance_to(course) < 8.0:
		course = Vector2.INF


func _show_hud() -> void:
	if state == "choose":
		return
	var pad := hud.pad
	var me := voyage.me
	pad.wheel = state == "sail"
	pad.ring = me.loaded
	pad.calls = ""
	pad.visible = state not in ["fly", "shake", "five"] and not (state == "board" and _board.phase != "play")
	var at_pier := voyage.at_pier() if state == "sail" else ""
	match state:
		"below":
			pad.ring = 1.0
			pad.buttons.assign(_below.buttons())
			pad.calls = pad.buttons[0]
		"land":
			pad.ring = 1.0
			pad.buttons.assign(_shore.buttons())
			pad.calls = pad.buttons[0]
		"sail":
			pad.buttons.assign(["cannon", "anchor" if me.sail > 0.5 else "sail", "steps", "pier" if at_pier != "" else "board" if voyage.can_board() else "", "ammo_" + me.ammo])
			if at_pier != "" and _age > _aboard + 14.0 and fmod(_age, 9.0) < 5.0:
				pad.calls = "pier"
			elif me.sail < 0.5:
				pad.calls = "sail"
			elif voyage.can_board() and (voyage.foe.covered() > 0.25 or robot) and fmod(_age, 7.0) < 3.0:
				pad.calls = "board"
			elif voyage.kraken.open() and me.loaded >= 1.0 and me.at.distance_to(voyage.kraken.at) < SeaShip.RANGE:
				pad.calls = "cannon"
			elif voyage.foe and me.loaded >= 1.0 and me.at.distance_to(voyage.foe.at) < SeaShip.RANGE:
				pad.calls = "cannon"
		"deck":
			var near := _near_what()
			pad.ring = 1.0
			pad.buttons.assign([near, "" if near == "wheel" else "wheel", "", "board" if voyage.can_board() else ""])
			pad.calls = near
		"gun":
			pad.buttons.assign(["cannon", "wheel", "", "fly", "ammo_" + me.ammo])
			pad.calls = "cannon" if voyage.busy() and me.loaded >= 1.0 else ""
		"board":
			pad.ring = 1.0
			pad.buttons.assign(_board.buttons())
			pad.calls = _board.calls()
		"nest":
			pad.buttons.assign(["ladder", "wheel", "", "fly"])
		"rod":
			pad.ring = 1.0
			pad.buttons.assign(["rod", "wheel", "", ""])
			pad.calls = "rod" if _hooked else ""
		_:
			pad.buttons.assign(["", "", "", ""])
	if state in ["land", "below"]:
		hud.marks.marks = _shore.marks() if state == "land" else _below.marks()
		hud.marks.bars = []
		return
	if state == "board":
		hud.marks.marks = _board.marks()
		hud.marks.bars = _board.bars()
		return
	var marks: Array[Dictionary] = []
	var far := 420.0 if state == "nest" else 150.0
	for mark in voyage.marks():
		var chosen := course != Vector2.INF and course.distance_to(mark.at) < 12.0
		if mark.kind == "ship" and course != Vector2.INF and chosen:
			course = mark.at  # it sails
		if chosen or me.at.distance_to(mark.at) < far:
			var up := 9.0 if mark.kind != "ship" else 13.0
			marks.append({"kind": mark.kind, "at": Vector3(mark.at.x, up, mark.at.y), "chosen": chosen})
			if SeaWonders.KINDS.has(mark.kind):
				marks[-1]["edge"] = true
	if state == "deck" and not voyage.busy() and _near_what() != "below" and is_instance_valid(_hatch):
		marks.append({"kind": "below", "at": _hatch.global_position + Vector3(0, 1.7, 0), "chosen": false})
	for friend in voyage.friends():
		marks.append({"kind": "friend", "at": actors[friend].position + Vector3(0, 11, 0), "chosen": false})
	hud.marks.marks = marks
	var bars: Array[Dictionary] = []
	if state not in ["shake", "five"]:
		if voyage.kraken.open() or voyage.kraken.state == "sink":
			bars.append({"at": _beast.top(), "part": voyage.kraken.covered(), "mine": false})
		if voyage.foe:
			bars.append({"at": actors[voyage.foe].position + Vector3(0, 10.5, 0), "part": voyage.foe.covered(), "mine": false})
		if voyage.busy() or me.snow > 0.5:
			bars.append({"at": mine.position + Vector3(0, float(mine.written.get("height", 9.0)) * 0.55 if state == "sail" else 4.5, 0), "part": me.covered(), "mine": true})
	hud.marks.bars = bars


# --- walking on the ship ---

func _near_what() -> String:
	var here: Vector2 = mine.captain().at
	var best := ""
	var least := 1.7
	for one: Array in [["helm", "wheel"], ["nest_foot", "ladder"], ["fish", "rod"], ["guns_l", "cannon"], ["guns_r", "cannon"]]:
		for spot in mine.spots(one[0]):
			var far := here.distance_to(Vector2(spot[0], spot[2]))
			if far < least:
				least = far
				best = one[1]
	if here.distance_to(_hatch_foot()) < minf(least + 0.5, 1.4) and not voyage.busy():
		best = "below"
	return best


func _on_deck(delta: float) -> void:
	var captain := mine.captain()
	var who: Penguin = captain.who
	if state == "rod":
		who.carry = lerpf(who.carry, 1.0, 1.0 - exp(-6.0 * delta))
		_hold_tackle()
		_bite -= delta
		if _bite <= 0.0:
			_hooked = not _hooked
			_bite = 2.2 if _hooked else randf_range(1.5, 3.5)
			if _hooked:
				Sounds.play(self, "bell", -8.0, 1.3)
				who.quack()
				var there := who.global_position + who.global_basis.z.normalized() * 5.0
				_splash(Vector2(there.x, there.z), 16)
		return
	var stick := hud.pad.stick
	if stick == Vector2.ZERO:
		stick = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if stick != Vector2.ZERO:
		_going_back = false
		captain.way = PackedVector2Array()
	var goes := false
	if _going_back:
		var path: PackedVector2Array = captain.way
		if path.is_empty():
			_going_back = false
			captain.yaw = float(_helm()[3])
			captain.at = Vector2(_helm()[0], _helm()[2])
			state = "sail"
			_look = Vector2.ZERO
			who.waddle = 0.0
			Sounds.play(self, "creak", -12.0)
			return
		var to := path[0] - (captain.at as Vector2)
		var step := 5.0 * delta
		if to.length() <= step:
			captain.at = path[0]
			path.remove_at(0)
			captain.way = path
		else:
			captain.at += to.normalized() * step
			captain.yaw = atan2(to.x, to.y)
		captain.walks += step
		goes = true
	elif stick != Vector2.ZERO:
		# up = away from the camera
		var turn := _walk_yaw + _look.x
		var way := Vector2(sin(turn), cos(turn)) * -stick.y + Vector2(-cos(turn), sin(turn)) * stick.x
		var next := mine.deck.stroll(captain.at, way * 3.4 * delta)
		captain.walks += (captain.at as Vector2).distance_to(next)
		captain.at = next
		captain.yaw = atan2(way.x, way.y)
		goes = true
	who.waddle = lerpf(who.waddle, 1.0 if goes else 0.0, 1.0 - exp(-10.0 * delta))
	who.walked = captain.walks


# --- the camera ---

func _camera(delta: float) -> void:
	var me := voyage.me
	var long: float = me.numbers.long
	var tall := float(mine.written.get("height", long * 0.7))
	var at := Vector3(me.at.x, 0.4 + (mine.position.y * 0.8 * minf(1.0, me.rough * 3.0)), me.at.y)
	var eye := Vector3.ZERO
	var aim := Vector3.ZERO
	var quick := 1.0 - exp(-4.0 * delta)
	if hud.pad.idle > 2.5 and state == "sail":
		_look = _look.lerp(Vector2.ZERO, 1.0 - exp(-2.0 * delta))
	match state:
		"choose":
			var turn := me.yaw + 0.75 + 0.10 * sin(_age * 0.3)
			var aside := Vector3(cos(turn), 0, -sin(turn)) * -long * 0.13  # the cards are on the left side
			eye = at + aside + Vector3(sin(turn), 0, cos(turn)) * (maxf(long, tall) * 1.02 + 7.5) + Vector3(0, tall * 0.45 + 1.2, 0)
			aim = at + aside + Vector3(0, tall * 0.45, 0)
			camera.fov = 50.0
		"sail":
			var to := 0.0
			var other := Vector3.INF
			_call_waits -= delta
			if _call_waits > 0.0:
				other = _called
			elif voyage.foe:
				other = Vector3(voyage.foe.at.x, 2.5, voyage.foe.at.y)
			elif voyage.kraken.busy():
				other = Vector3(voyage.kraken.at.x, 5.5, voyage.kraken.at.y)
			if other != Vector3.INF:
				var off := Vector2(other.x, other.z) - me.at
				to = wrapf(atan2(off.x, off.y) - me.yaw, -PI, PI)
				to = signf(to) * maxf(absf(to) * 0.75, absf(to) - 0.55)  # both ships in the picture, even with one behind
			_view = lerp_angle(_view, me.yaw + to, 1.0 - exp(-(2.2 if _call_waits <= 0.0 else 4.0) * delta)) if not _jump else me.yaw
			var turn := _view + _look.x
			_near = lerpf(_near, 1.0 if other != Vector3.INF and (hud.pad.idle > 1.5 or _call_waits > 0.0) else 0.0, 1.0 - exp(-2.0 * delta))
			_wide = lerpf(_wide, 1.18 if other != Vector3.INF else 1.34 if voyage.wonders.leading() else 1.2 if voyage.wonders.riding() else 1.0 + 0.10 * me.rough, 1.0 - exp(-1.5 * delta))
			var back := (long * 1.12 + 9.5) * _wide
			eye = at + Vector3(-sin(turn), 0, -cos(turn)) * back + Vector3(0, (long * 0.42 + 5.0) * _wide * (1.0 - 0.32 * me.rough) * (1.0 + _look.y), 0)
			aim = at + Vector3(sin(turn), 0, cos(turn)) * 9.0 + Vector3(0, tall * 0.18, 0)
			if other != Vector3.INF:  # between both ships, and closer with the eye: one sees who is hit
				aim = aim.lerp(Vector3((at.x + other.x) * 0.5, other.y, (at.z + other.z) * 0.5), 0.5 * _near)
			var land := float(voyage.shore.off(Vector2(eye.x, eye.z), 9.0).far)
			eye.y += me.lift * 0.75
			aim.y += me.lift * 0.8
			if me.aloft():
				land = 99.0
			if voyage.wonders.riding() and not is_nan(me.high):  # up with it, never under the water
				var up := maxf(mine.position.y, 0.0)
				eye.y += up * 0.85
				aim.y += up * 0.95
				land = 99.0
				if voyage.wonders.kind == "rainbow":  # over the road behind the ship
					var far := (Vector2(eye.x, eye.z) - voyage.wonders.at).dot(voyage.wonders.way)
					eye.y = maxf(eye.y, SeaWonders.road(far) + 9.0 + long * 0.28)
			eye.y += clampf(9.0 - land, 0.0, 12.0) * 0.9  # over the trees of an island
			if me.rough > 0.01:  # never into a wave
				eye.y = maxf(eye.y, SeaWaves.height(Vector2(eye.x, eye.z), world.clock) + 3.5)
			camera.fov = lerpf(camera.fov, 58.0 - 11.0 * _near + clampf(me.surf, 0.0, 9.0) * 1.1, 1.0 - exp(-3.0 * delta)) if not _jump else 58.0
		"deck", "rod":
			var captain := mine.captain()
			var local := Vector3(captain.at.x, (captain.who as Node3D).position.y, captain.at.y)
			var turn := _walk_yaw + _look.x if state == "deck" else float(captain.yaw) - 0.75 * signf(sin(float(captain.yaw)) + 0.01)
			var way := Vector3(sin(turn), 0, cos(turn))
			var from := local - way * 5.2 + Vector3(0, 2.9 + _look.y * 3.0, 0)
			from.y = maxf(from.y, mine.deck.height(Vector2(from.x, from.z)) + 2.4)  # over the stairs
			if me.kind == "viking" and from.z < -5.5:  # beside the curl of the stern
				from += Vector3(1.1, 1.7, 1.2)
			from = _past_houses(local + Vector3(0, 1.3, 0), from)
			eye = mine.global_transform * from
			aim = mine.global_transform * (local + way * 2.0 + Vector3(0, 0.9, 0))
			camera.fov = 62.0
			quick = 1.0 - exp(-9.0 * delta)
		"nest":
			var captain := mine.captain()
			var local := (captain.who as Node3D).position
			var turn := _look.x
			var way := Vector3(sin(turn), 0, cos(turn))
			eye = mine.global_transform * (local - way * 4.2 + Vector3(0, 2.7, 0))
			aim = mine.global_transform * (local + way * 6.0 + Vector3(0, 0.3 - _look.y * 6.0, 0))
			camera.fov = 66.0
			quick = 1.0 - exp(-9.0 * delta)
		"shake":
			if _friend == null:  # first a look at the other ship
				var off := (_met.at - me.at).normalized()
				var near := _met.at - off.rotated(0.7) * (float(_met.numbers.long) * 0.85 + 7.0)
				eye = Vector3(near.x, 9.5, near.y)
				_jump = _age < 0.1
				aim = Vector3(_met.at.x, 3.0, _met.at.y)
				camera.fov = 50.0
				_set_eye(eye, aim, 1.0 - exp(-3.0 * delta), 0.0)
				return
			var pair := _pair()
			var turn := 0.25 * sin(_age * 0.5) + 0.2
			eye = mine.global_transform * (pair + Vector3(cos(turn) * 2.7, 1.5, sin(turn) * 2.7))
			aim = mine.global_transform * (pair + Vector3(0, 0.95, 0))
			camera.fov = 68.0
		"five":
			var side := Vector3(me.left().x, 0, me.left().y)
			var front := Vector3(me.ahead().x, 0, me.ahead().y)
			var k := minf(1.0, _age / 6.0)
			var there := at - front * long * SeaKraken.BEHIND
			eye = there - side * (long * 0.42 + 8.0) - front * long * lerpf(0.16, 0.0, k) + Vector3(0, 7.5, 0)
			aim = there + side * 6.0 + front * long * 0.06 + Vector3(0, 5.6, 0)
			camera.fov = 60.0
			quick = 1.0 - exp(-2.6 * delta)
		"gun":
			var local := mine.model.transform.affine_inverse() * mine.to_local(mine.muzzle(0, _gun[0] == "guns_l"))
			var turn := _gun_yaw - me.yaw
			var way := Vector3(sin(turn), 0, cos(turn))
			var base: Vector3 = Vector3(mine.captain().at.x, local.y, mine.captain().at.y)
			base.x = local.x
			eye = mine.position + Basis(Vector3.UP, me.yaw) * (base - way * 2.7 + Vector3(0, 2.3, 0))
			var goal := gun_goal()
			aim = Vector3(goal.x, 0.0, goal.y).lerp(mine.position + Basis(Vector3.UP, me.yaw) * (base + way * 8.0), 0.35)
			camera.fov = 60.0
			quick = 1.0 - exp(-9.0 * delta)
		"fly":
			eye = _flight.eye
			aim = _flight.aim
			camera.fov = 62.0
			quick = 1.0 - exp(-7.0 * delta)
		"board":
			eye = _board.eye
			aim = _board.aim
			camera.fov = _board.lens
			quick = 1.0 if _board.phase == "fly" else 1.0 - exp(-9.0 * delta)
	if state == "land":
		eye = _shore.eye
		aim = _shore.aim
		camera.fov = _shore.lens
		quick = 1.0 - exp(-11.0 * delta)
	elif state == "below":
		eye = _below.eye
		aim = _below.aim
		camera.fov = _below.lens
		quick = 1.0 - exp(-5.0 * delta)
	# the ship itself moves on: only what changes besides is softened
	_set_eye(eye, aim, 1.0 if delta == 0.0 else quick, 0.0 if hud.window_open() or voyage.paused or state in ["below", "fly"] else me.rush() * delta)


## The camera on deck stays on the captain's side of a cabin: nearer and higher.
func _past_houses(who: Vector3, from: Vector3) -> Vector3:
	var free := 1.0
	for house: Array in mine.written.get("houses", []):
		for i in range(1, 21):
			var p := who.lerp(from, i / 20.0)
			if absf(p.x) < float(house[0]) + 0.3 and p.z > float(house[1]) - 0.3 and p.z < float(house[2]) + 0.3 and p.y < float(house[3]) + 0.3:
				free = minf(free, (i - 1) / 20.0)
				break
	if free == 1.0:
		return from
	var near := who.lerp(from, maxf(free, 0.12))
	near.y += 2.3 * (1.0 - free)
	return near


func _set_eye(eye: Vector3, aim: Vector3, quick: float, moved: float) -> void:
	var by := Vector3(sin(voyage.me.yaw), 0, cos(voyage.me.yaw)) * moved
	_eye = eye if _jump else (_eye + by).lerp(eye, quick)
	_aim = aim if _jump else (_aim + by).lerp(aim, quick)
	_jump = false
	if state != "below":
		_eye.y = maxf(_eye.y, 1.6)
	camera.position = _eye
	if _eye.distance_squared_to(_aim) > 0.01:
		camera.look_at(_aim)
	for one in mine.crew:  # nobody stands in front of the camera
		if state == "land" and one.index < SeaLandView.TEAM:
			(one.who as Node3D).visible = false
			continue
		if state == "board" and one.index <= _board.play.pals.size() or state == "fly" and one.index == 0:
			(one.who as Node3D).visible = false
			continue
		(one.who as Node3D).visible = one.index == 0 or _eye.distance_squared_to((one.who as Node3D).global_position + Vector3.UP) > (9.0 if state == "deck" else 4.0)


# --- what floats ---

func _show_things() -> void:
	var me := voyage.me
	var there: Array[int] = []
	for thing in voyage.things:
		there.append(thing.id)
		if not _things.has(thing.id):
			var node: Node3D = _part(SlideTheme.common()["Coin"]) if thing.kind == "gold" else SeaKit.light("chest" if thing.kind == "gift" else thing.kind)
			add_child(node)
			node.rotation.y = randf() * TAU
			if thing.kind in ["gold", "gift"]:
				node.scale = Vector3.ONE * (2.1 if thing.kind == "gold" else 1.4)
				node.set_meta("born", _age)
			_things[thing.id] = node
		_bob(_things[thing.id], thing.at, float(int(thing.id) % 7))
		if thing.kind == "lit":  # about to go off
			_things[thing.id].scale = Vector3.ONE * (1.15 + 0.15 * sin(_age * 40.0))
		if _things[thing.id].has_meta("born"):  # they come up from the deep
			var up := smoothstep(0.0, 1.0, _age - float(_things[thing.id].get_meta("born")))
			_things[thing.id].position.y += lerpf(-4.0, 1.5 if thing.kind == "gold" else 0.3, up)
			if thing.kind == "gold":
				_things[thing.id].rotation = Vector3(0, _age * 2.6 + int(thing.id), 0)
		_things[thing.id].visible = (thing.at as Vector2).distance_to(me.at) < 150.0
	for id: int in _things.keys():
		if not id in there:
			_things[id].queue_free()
			_things.erase(id)
	for which in voyage.crosses:
		var at := voyage.treasure_at(which)
		var close := at.distance_to(me.at) < 220.0
		if close and not _crosses.has(which):
			var node := SeaKit.light("chest")
			add_child(node)
			node.scale = Vector3.ONE * (1.5 if which == voyage.rich else 1.25)
			var ring := SeaKit.light("ring")
			node.add_child(ring)
			_crosses[which] = node
		if _crosses.has(which):
			_crosses[which].visible = close
			_bob(_crosses[which], at, float(which))
			_crosses[which].rotation.y = _age * 0.5
	for which: int in _crosses.keys():
		if not which in voyage.crosses:
			_crosses[which].queue_free()
			_crosses.erase(which)
	var floes: Array[int] = []
	for quest in voyage.quests:
		if quest.kind == "rescue" and not quest.have:
			var from := int(quest.from)
			var at := voyage.quest_at(quest)
			if at.distance_to(me.at) < 220.0:
				floes.append(from)
				if not _floes.has(from):
					var node := SeaKit.light("floe")
					add_child(node)
					node.add_child(_lost(int(quest.who)))
					_floes[from] = node
				_bob(_floes[from], at, float(from))
	for from: int in _floes.keys():
		if not from in floes:
			_floes[from].queue_free()
			_floes.erase(from)


## A penguin that has drifted away.
func _lost(number: int) -> Node3D:
	var all: Array = Catalog.RARITY.keys().filter(func(one: String) -> bool: return not one in crew)
	var who := Slide._penguin(all[number % all.size()])
	who.adaptive = true
	who.playful = true
	who.position.y = float(SeaKit.written("islands", "floe").get("top", 0.45))
	var shape: Dictionary = Penguin.SHAPES[who.species]
	who.scale = Vector3.ONE * clampf(1.5 / (float(shape.head_z) + float(shape.head)), 0.72, 1.45)
	return who


func _bob(node: Node3D, at: Vector2, k: float) -> void:
	node.position = Vector3(at.x, SeaWaves.height(at, world.clock), at.y)
	node.rotation.x = 0.10 * sin(world.clock * 1.7 + k)
	node.rotation.z = 0.12 * sin(world.clock * 1.4 + k * 2.0)


## Somebody saved or a parcel is on board.
func _load(quest: Dictionary) -> void:
	var stand := mine.spots("stand")
	var spot: Array = stand[stand.size() - (1 if quest.kind == "rescue" else 2)] if stand.size() > 1 else [0.8, 1.0, 1.0, 0.0]
	var node: Node3D
	if quest.kind == "rescue":
		node = _lost(int(quest.who))
		_guest = node
	else:
		node = SeaKit.light("parcel")
		_cargo = node
	node.position = Vector3(spot[0], mine.deck.height(Vector2(spot[0], spot[2])), spot[2])
	if node.position.y < -9.0:
		node.position.y = float(spot[1])
	mine.model.add_child(node)


func _show_balls() -> void:
	var there: Array[int] = []
	for shot in voyage.shots:
		there.append(shot.id)
		if not _balls.has(shot.id):
			continue
		var node := _balls[shot.id]
		var t := clampf(float(shot.time) / float(shot.long), 0.0, 1.0)
		node.visible = shot.time >= 0.0
		var from: Vector3 = node.get_meta("from")
		var to := Vector3(shot.to.x, 1.4, shot.to.y)
		if SeaWaves.storm.w > 0.0:
			to.y += SeaWaves.height(shot.to, world.clock)
		_blasts.fly(node, SeaBlasts.arc(from, to, t, SeaAmmo.KINDS[shot.ammo].high), shot.ammo, _age)
		if shot.time >= 0.0 and not node.has_meta("out"):
			node.set_meta("out", true)
			_boom(shot)
	for id: int in _balls.keys():
		if not id in there:
			_balls[id].queue_free()
			_balls.erase(id)


func _boom(shot: Dictionary) -> void:
	var who: SeaShip = shot.who
	var actor := actors[who]
	var from := actor.muzzle(shot.gun, shot.left)
	_balls[shot.id].set_meta("from", from)
	actor.shoot(shot.gun, shot.left)
	if actor.visible:
		if shot.has("echo"):
			return
		if shot.ammo == "kraken":
			Sounds.play(self, "kraken_arm", -5.0)
			return
		var giant: bool = shot.ammo == "giant"
		var way := (Vector3(shot.to.x, from.y + 2.0, shot.to.y) - from).normalized()
		Puff.burst(_blasts, from, 22 if not giant else 44, 32.0, 7.0 if not giant else 11.0, Color("#f4fbff"), 0.30 if not giant else 0.44, 0.9, way, -1.5)
		Puff.burst(_blasts, from, 8, 20.0, 9.0, Color("#ffcf5a"), 0.17, 0.25, way, 0.0)
		actor.rock(-1.0 if shot.left else 1.0, 0.35 if not giant else 1.1)
		match shot.ammo:
			"rocket":
				Sounds.play(self, "hugs_throw", -5.0, randf_range(0.8, 0.95))
				Sounds.play(self, "sea_shot", -12.0, 1.3)
			"bubble":
				Sounds.play(self, "bubble_blow", -3.0)
			"giant":
				Sounds.play(self, "sea_cannon", 0.0 if who.human else -5.0, 0.8)
			_:
				Sounds.play(self, "sea_cannon", -5.0 if who.human else -12.0, randf_range(0.95, 1.12))


# --- what happens ---

func _on_fired(shot: Dictionary) -> void:
	var node := _blasts.ball(shot.ammo)
	node.set_meta("from", actors[shot.who].muzzle(shot.gun, shot.left))
	node.hide()
	_balls[shot.id] = node
	if shot.ammo == "kraken":
		var off := ((shot.to as Vector2) - (shot.who as SeaShip).at).normalized()
		SeaArm.call_to(_blasts, (shot.to as Vector2) + off.rotated(0.5) * 8.0, atan2(-off.rotated(0.5).x, -off.rotated(0.5).y), world)
		_called = Vector3(shot.to.x, 4.0, shot.to.y)
		_call_waits = SeaAmmo.CALL + 1.6
		if voyage.foe == null:
			mine.cheer("wave")
	if (shot.who as SeaShip).human and shot.gun == 0:
		mine.to_guns(shot.left)


func _on_fell(shot: Dictionary, what: String, who: SeaShip) -> void:
	var at := Vector3(shot.to.x, 0.6, shot.to.y)
	if shot.ammo == "kraken":
		_slam(shot.to, 1.0 if what != "water" else 0.6)
	if what == "kraken":
		_hit_kraken(shot)
		return
	if what == "thing":
		_splash(shot.to, 20)
		return
	if what == "land":
		at.y = 3.0
		_blasts.hits(at, shot.ammo, true)
		return
	if what == "water":
		if shot.ammo in ["rocket", "giant"]:
			_blasts.hits(at, shot.ammo, true)
		if (shot.to as Vector2).distance_to(voyage.me.at) < 90.0:
			_splash(shot.to, 22)
			Sounds.play(self, "splash", -16.0, randf_range(1.0, 1.25))
		return
	at.y = 2.4
	var from: SeaShip = shot.who
	var side := 1.0 if (who.at - from.at).dot(who.left()) > 0.0 else -1.0
	actors[who].hit({"giant": 1.6, "kraken": 1.8, "rocket": 1.1, "triple": 0.7, "bubble": 0.4}.get(shot.ammo, 1.0))
	actors[who].rock(side, {"giant": 2.0, "kraken": 1.9, "triple": 0.25, "bubble": 0.3}.get(shot.ammo, 0.6))
	if shot.ammo == "kraken":
		actors[who].hop()
	if shot.ammo == "giant":
		who.shove += (who.at - from.at).normalized() * (9.0 if not who.human else 3.0)
	_blasts.hits(at, shot.ammo, from.human)
	if from.human:
		Buzz.go(15, 0.25)
	if who.human:
		(mine.crew[randi() % mine.crew.size()].who as Penguin).quack()


func _splash(at: Vector2, many: int) -> void:
	Puff.burst(self, Vector3(at.x, SeaWaves.height(at, world.clock) + 0.1, at.y), many, 26.0, 7.5, Color("#eaffff"), 0.17, 0.9)


func _on_fight_began(rival: SeaShip) -> void:
	if state == "below":
		_come_up()
	mine.fighting = true
	Game.music.play("sea_battle_song")
	hud.shout("SEA_FIGHT", Color("#ffb347"), true)
	Sounds.play(self, "horn", -8.0)
	for one in actors[rival].mates:
		one.act("joy")
		get_tree().create_timer(1.4).timeout.connect(func() -> void:
			if is_instance_valid(one):
				one.act("idle"))


func _on_fight_over(_rival: SeaShip) -> void:
	mine.fighting = false
	if state != "shake":
		Game.music.play("sea_battle_song" if voyage.storm.state == "in" else "sea_song")


# --- the Kraken ---

## Snow on it: more on its head than on an arm.
func _hit_kraken(shot: Dictionary) -> void:
	var from: SeaShip = shot.who
	var k := int(shot.get("part", -1))
	var at := Vector3(shot.to.x, 2.6, shot.to.y)
	if k >= 0:
		at = _beast.arms[k].point(0.45)
		_beast.arms[k].flash = 0.8
	else:
		at = _beast.head.position + Vector3.UP * 7.0 + Vector3(voyage.me.at.x - _beast.head.position.x, 0, voyage.me.at.y - _beast.head.position.z).normalized() * 5.0
		_beast.hit({"giant": 1.5, "rocket": 1.1, "triple": 0.5}.get(shot.ammo, 0.8))
	_blasts.hits(at, shot.ammo, from.human)
	if from.human:
		Buzz.go(15, 0.25)


## Something huge falls on the water.
func _slam(at: Vector2, strong := 1.0) -> void:
	var there := Vector3(at.x, SeaWaves.height(at, world.clock) + 0.4, at.y)
	Sounds.play(self, "kraken_slap", lerpf(-8.0, -2.0, strong), randf_range(0.93, 1.07))
	for i in 3:
		Puff.burst(_blasts, there, 26, 34.0 + 14.0 * i, 12.0 - 2.0 * i, Color("#eaffff"), 0.42, 1.3)
	_blasts.wave(there, 13.0 * strong, Color("#eaffff"))


func _on_kraken(what: String, at: Vector2, arm: int) -> void:
	var there := Vector3(at.x, 1.0, at.y)
	match what:
		"wake":
			match state:
				"below":
					_come_up()
				"rod":
					_stop_fishing()
			mine.fighting = true
			Game.music.play("kraken_song")
			hud.shout("SEA_KRAKEN", Color("#d9a8ff"), true, 1.0)
			Sounds.play(self, "kraken_rise", -2.0)
			Sounds.play(self, "sea_thunder", -6.0)
			Buzz.go(300, 0.6)
			for i in 6:
				_boil_up(at, i * 0.25)
		"up":
			Sounds.play(self, "kraken_giggle", -4.0)
			_beast.laugh()
		"down":
			Sounds.play(self, "sea_dive", -4.0)
			for i in 3:
				_boil_up(at, i * 0.12)
		"round":
			hud.shout("SEA_KRAKEN_MORE", Color("#d9a8ff"), true, 0.5)
			_earn(20, _beast.top())
			_blasts.firework(_beast.top(), 1.3)
			Sounds.play(self, "kraken_ouch", -4.0)
		"mark":
			Sounds.play(self, "kraken_arm" if arm >= 0 else "kraken_giggle", -6.0, randf_range(0.95, 1.1))
			if arm >= 0:
				_splash(at, 40)
		"slam":
			_slam(at)
			Buzz.go(60, 0.6)
		"wave":
			_beast.slapped()
			_slam(at + voyage.kraken.ahead() * 9.0)
			Sounds.play(self, "sea_crash", -3.0, 0.9)
		"ride":
			mine.hop()
			mine.cheer("hop")
			Sounds.play(self, "sea_surf", -5.0)
			_earn(2, mine.position + Vector3(0, 3, 0))
			hud.shout("SEA_KRAKEN_HOP", Color("#8fe8ff"), false, 0.3)
		"ink":
			Puff.burst(_blasts, there, 34, 60.0, 9.0, Color("#6a34ae"), 0.40, 1.1)
			_blasts.wave(there, 6.0, Color("#a06be0"))
			Sounds.play(self, "floe_splat_big", -6.0, randf_range(0.9, 1.1))
			if arm == 1:
				hud.ink.splash()
		"barrel":
			_splash(at, 30)
			Sounds.play(self, "sea_barrel", -5.0)
		"arm":
			Sounds.play(self, "kraken_ouch", -7.0, randf_range(1.0, 1.25))
			_blasts.wave(there, 9.0, Color("#ffffff"))
			_earn(4, there + Vector3.UP * 4.0)
		"saved":
			Sounds.play(self, "kraken_ouch", -3.0, 1.2)
			_blasts.firework(there + Vector3.UP * 7.0, 1.0)
			hud.shout("SEA_KRAKEN_SAVED", Color("#ffe14d"), true, 0.3)
			_earn(8, there + Vector3.UP * 6.0)
			mine.cheer("hop")
		"missed":
			mine.cheer("wave")
			_earn(3, mine.position + Vector3(0, 4, 0))
		"hit":
			mine.hop()
			mine.hit(1.2)
			mine.rock(1.0 if (voyage.kraken.at - at).dot(voyage.me.left()) > 0.0 else -1.0, 1.3)
			Buzz.go(80, 0.7)
			_beast.laugh()
			(mine.crew[randi() % mine.crew.size()].who as Penguin).quack()
		"dizzy":
			Sounds.play(self, "yeti_dizzy", -4.0)
			_beast.hit(1.5)
			hud.shout("SEA_KRAKEN_DIZZY", Color("#ffe14d"), true, 0.5)
		"clear":
			Sounds.play(self, "kraken_giggle", -5.0)
			_beast.laugh()
		"lift":
			if state == "gun":
				_leave_gun()
			hud.shout("SEA_KRAKEN_LIFT", Color("#d9a8ff"), true, 0.8)
			Sounds.play(self, "kraken_giggle", -2.0, 0.9)
			Sounds.play(self, "kraken_arm", -3.0, 0.8)
			mine.cheer("wave")
			for i in 4:
				_boil_up(at, i * 0.3)
		"put":
			_slam(at)
			mine.hit(0.6)
			mine.cheer("hop")
			Buzz.go(70, 0.6)
			_earn(10, mine.position + Vector3(0, 4, 0))
		"bump":
			Sounds.play(self, "sea_ram", -4.0)
			Sounds.play(self, "kraken_ouch", -3.0)
			_beast.hit(2.0)
			mine.hit(0.6)
			Buzz.go(60, 0.7)
			hud.shout("SEA_RAM", Color("#ffb347"), true, 0.4)
		"tickle":
			Sounds.play(self, "kraken_giggle", -2.0, 1.15)
			_beast.laugh(1.6)
			_beast.hit(1.5)
			_earn(5, there + Vector3.UP * 6.0)
		"beaten":
			_kraken_beaten()
		"happy":
			Sounds.play(self, "kraken_giggle", -2.0)
			Puff.burst(_blasts, _beast.head.position + Vector3.UP * 12.0, 60, 80.0, 12.0, Color("#f7fcff"), 0.7, 1.5)
			hud.shout("SEA_KRAKEN_FIVE", Color("#ffe14d"), true, 1.0)
		"five":
			_high_five(arm)
		"friend":
			_kraken_friend()
		"bye":
			Sounds.play(self, "sea_dive", -4.0)
			mine.fighting = false
			for i in 3:
				_boil_up(at, i * 0.15)
			if state == "five":
				state = "sail"
				_look = Vector2.ZERO
				hud.show_run(true)
				_keep()
			Game.music.play("sea_song")


func _boil_up(at: Vector2, later: float) -> void:
	get_tree().create_timer(later).timeout.connect(func() -> void:
		for i in 3:
			var there := at + Vector2.from_angle(randf() * TAU) * randf_range(1.0, 8.0)
			Puff.burst(_blasts, Vector3(there.x, SeaWaves.height(there, world.clock), there.y), 16, 24.0, 12.0, Color("#eaffff"), 0.42, 1.2))


func _kraken_beaten() -> void:
	match state:
		"rod":
			_stop_fishing()
		"nest":
			_climb()
		"below":
			_come_up()
		"gun":
			_leave_gun()
		"fly":
			_end_flight()
	state = "five"
	_age = 0.0
	_going_back = false
	voyage.shots.clear()
	hud.pad.let_go()
	hud.show_run(false)
	hud.shout("SEA_WON", Color("#ffe14d"), true, 1.2)
	Game.music.play("sea_song")
	Sounds.play(self, "battle_won", -5.0)
	Sounds.play(self, "yeti_dizzy", -6.0)
	Buzz.go(200, 0.8)
	mine.fighting = false
	mine.cheer("dance")
	var helm := _helm()
	mine.captain().at = Vector2(helm[0], helm[2])
	mine.captain().yaw = float(helm[3])
	mine.captain().free = false
	for i in 5:
		get_tree().create_timer(0.1 + 0.32 * i).timeout.connect(func() -> void:
			_blasts.firework(_beast.top() + Vector3(randf_range(-9, 9), randf_range(-4, 4), randf_range(-9, 9)), 1.3))


## One arm after the other, each clap a little higher.
func _high_five(k: int) -> void:
	Sounds.play(self, "kraken_five", -1.0, 0.86 * pow(2.0, [0, 2, 4, 5, 7, 9, 11, 12][k] / 12.0))
	Buzz.go(25, 0.5)
	get_tree().create_timer(0.12).timeout.connect(func() -> void:
		if state != "five":
			return
		var hand := _beast.arms[k].point(0.9)
		Puff.burst(_blasts, hand, 22, 180.0, 6.0, SeaBlasts.COLORS[k % SeaBlasts.COLORS.size()], 0.2, 0.7, Vector3.UP, -2.0)
		_blasts.wave(hand, 3.4, Color("#fff2b0"))
		_earn(5, hand))
	for one in mine.crew:
		if one.index == k % mine.crew.size():
			(one.who as Penguin).trick("hop")
			(one.who as Penguin).quack()


func _kraken_friend() -> void:
	var first := int(Save.sea.kraken) == 0
	Save.sea.kraken += 1
	Save.sea.wins += 1
	if not "figure_kraken" in Save.sea.looks:
		Save.sea.looks.append("figure_kraken")
	Save.save_game()
	Sounds.play(self, "sea_hooray", -3.0)
	Sounds.play(self, "sea_rainbow", -5.0)
	world.gale.rainbow(Vector2(voyage.me.left()))
	mine.cheer("dance")
	_confetti(mine.position + Vector3(0, 6, 0))
	_earn(SeaKraken.FIRST_COINS if first else SeaKraken.COINS, mine.position + Vector3(0, 5, 0))
	hud.shout("SEA_KRAKEN_FRIEND", Color("#d9a8ff"), true, 1.4)
	_fame("kraken")
	if first:  # from now on it comes when it is called
		voyage.me.ammo = "kraken"
		Save.sea.ammo = "kraken"


# --- surprises and pirate fame ---

func _on_wonder(what: String, at: Vector2, number: int) -> void:
	var wonders := voyage.wonders
	var kind := wonders.kind
	var there := Vector3(at.x, SeaWaves.height(at, world.clock), at.y)
	match what:
		"seen":
			if state in ["sail", "deck", "nest"]:
				hud.shout("SEA_WONDER_" + kind.to_upper(), {"dolphins": Color("#8fe6ff"), "rainbow": Color("#ffe14d"), "whirl": Color("#7fd0ff")}[kind])
			Sounds.play(self, "sea_dolphin" if kind == "dolphins" else "sea_rainbow" if kind == "rainbow" else "sea_surf", -7.0)
		"on":
			mine.cheer("wave")
			if kind == "whirl":
				if state == "sail":
					hud.pad.let_go()
				Sounds.play(self, "sea_whirl", -2.0)
				Buzz.go(80, 0.4)
			elif kind == "rainbow":
				Sounds.play(self, "sea_bridge", -2.0)
			else:
				Sounds.play(self, "sea_dolphin", -3.0)
		"hoop":
			Puff.burst(self, there + Vector3(0, 3.0 + voyage.me.lift, 0), 36, 180.0, 9.0, Color("#eaffff"), 0.3, 0.9)
			Puff.burst(self, there + Vector3(0, 3.0 + voyage.me.lift, 0), 12, 180.0, 8.0, Color("#ffd23c"), 0.2, 0.9)
			Buzz.go(25, 0.4)
			if number % 3 == 0:
				Sounds.play(self, "sea_dolphin", -6.0, randf_range(1.0, 1.2))
				mine.cheer("hop")
		"leap":
			_show.leap()
			hud.shout("SEA_WONDER_END", Color("#ffe14d"), true)
			Sounds.play(self, "sea_dolphin", -2.0)
			Sounds.play(self, "sea_hooray", -5.0)
			_confetti(mine.position + Vector3(0, 5, 0))
			mine.cheer("dance")
			_fame("dolphins")
		"top":
			mine.cheer("wave")
			Sounds.play(self, "sea_hooray", -4.0)
		"down":
			Sounds.play(self, "whale_splash", -6.0, 0.8)
			_splash(at, 60)
			for i in 4:  # it boils where the ship was
				get_tree().create_timer(0.35 + 0.22 * i).timeout.connect(func() -> void: Puff.burst(self, Vector3(at.x, -5.5, at.y), 34, 75.0, 7.0, Color("#f4fdff"), 0.75, 0.9))
			if state != "sail":
				hud.flash()
		"shot":
			_show.shoot(at)
			hud.shout("SEA_WONDER_UP", Color("#8fe6ff"), true, 0.9)
			Sounds.play(self, "sea_spout", -1.0)
			Sounds.play(self, "sea_hooray", -5.0)
			Buzz.go(140, 0.9)
			for i in 3:
				Puff.burst(self, Vector3(at.x, 1.0 + i * 5.0, at.y), 46, 40.0, 17.0, Color("#eaffff"), 0.4, 1.7)
			Puff.burst(self, Vector3(at.x, 4.0, at.y), 40, 30.0, 20.0, Color("#ffd23c"), 0.34, 2.0)
			mine.cheer("wave")
		"splash":
			_on_slammed(1.0)
			_blasts.wave(there, 15.0, Color("#ffffff"))
			Sounds.play(self, "whale_splash", -4.0)
			mine.hit(0.7)
			mine.cheer("dance")
			_confetti(mine.position + Vector3(0, 5, 0))
			_open_chest(true)
			_earn(SeaWonders.END_COINS, mine.position + Vector3(0, 5, 0))
			_fame(kind)


## Stars of fame for something nice, out of the ship.
func _fame(what: String) -> void:
	var count := Save.add_sea_fame(what)
	_noted = maxf(_noted, NOTE - 1.0)
	var at := mine.position + Vector3(0, 6, 0)
	var view := get_viewport().get_visible_rect().size
	var there := camera.unproject_position(at) if not camera.is_position_behind(at) else view / 2.0
	hud.stars_from(there.clamp(Vector2(140, 160), view - Vector2(140, 200)), count)
	_medals = maxf(_medals, 2.6)


## A new medal is shown when nothing else is going on.
func _medal(delta: float) -> void:
	_medals -= delta
	if _medals > 0.0 or not state in ["sail", "deck", "nest"] or voyage.busy() or voyage.paused or voyage.wonders.leading() or hud.window_open():
		return
	_medals = 0.5
	var gives := Save.next_medal()
	if gives.is_empty():
		return
	_medals = 6.0
	_foam.set_kind(Save.sea_foam())
	hud.promote(gives)
	Sounds.play(self, "sea_rank", -2.0)
	mine.cheer("dance")
	for i in 4:
		get_tree().create_timer(0.7 + 0.45 * i).timeout.connect(func() -> void:
			var side := 1.0 if i % 2 == 0 else -1.0
			var at := voyage.me.at + voyage.me.ahead() * (14.0 + 5.0 * i) + voyage.me.left() * side * 13.0
			_blasts.firework(Vector3(at.x, 15.0 + 2.0 * i, at.y), 1.2)
			Sounds.play(self, "sea_cannon", -12.0, 1.2))
	if gives.has("coins"):
		get_tree().create_timer(2.2).timeout.connect(func() -> void:  # out of the picture beside the medal
			Save.add_coins(int(gives.coins))
			Save.progress("coins", int(gives.coins))
			hud.coins_from(get_viewport().get_visible_rect().size * Vector2(0.5, 0.40) + Vector2(165, 0), int(gives.coins)))


# --- storms ---

func _on_storm_seen() -> void:
	Sounds.play(self, "sea_gull", -6.0)
	Sounds.play(self, "sea_thunder", -12.0, 0.9)
	if state != "below":
		hud.shout("SEA_STORM_NEAR", Color("#bfe6ff"))


func _on_storm_came() -> void:
	hud.shout("SEA_STORM", Color("#bfe6ff"), true)
	Sounds.play(self, "sea_thunder", -3.0)
	Sounds.play(self, "ship_horn", -12.0)
	if state != "below":
		Game.music.play("sea_battle_song")


func _on_storm_gone(coins: int) -> void:
	_fame("storm")
	if state != "below":
		Game.music.play("sea_song" if voyage.foe == null else "sea_battle_song")
	get_tree().create_timer(3.0).timeout.connect(func() -> void:
		if not state in ["sail", "deck", "nest", "rod"]:
			Save.add_coins(coins)
			return
		world.gale.rainbow(Vector2(-camera.global_basis.z.x, -camera.global_basis.z.z))
		Sounds.play(self, "sea_rainbow", -4.0)
		Sounds.play(self, "sea_hooray", -8.0)
		hud.shout("SEA_RAINBOW", Color("#ffe14d"), true, 1.2)
		mine.cheer("dance")
		_confetti(mine.position + Vector3(0, 5, 0))
		_earn(coins, mine.position + Vector3(0, 4, 0)))


## Down on the water again: a wall of spray on both sides of the bow.
func _on_slammed(strong: float) -> void:
	if state == "below":
		return
	var me := voyage.me
	var long := float(me.numbers.long)
	for side: float in [-1.0, 1.0]:
		var at := me.at + me.ahead() * long * 0.34 + me.left() * side * float(me.numbers.wide) * 0.5
		var out := Vector3(me.left().x * side, 0, me.left().y * side)
		Puff.burst(self, Vector3(at.x, SeaWaves.height(at, world.clock) + 0.4, at.y), 26 + int(26 * strong), 24.0, 8.0 + 6.0 * strong, Color("#f4fdff"), 0.26, 1.2, (out * 0.8 + Vector3.UP * 1.2 + Vector3(me.ahead().x, 0, me.ahead().y) * 0.5).normalized())
	Sounds.play(self, "sea_crash", lerpf(-9.0, -3.0, strong), randf_range(0.92, 1.08))
	Buzz.go(40, 0.3 + 0.4 * strong)
	_earn(SeaStorm.SLAM, mine.position + Vector3(0, 3, 0))


func _hear_storm(delta: float) -> void:
	var near := SeaWorld.gloom(voyage.me.at)
	var goal := lerpf(-26.0, -11.0, near) - (8.0 if state == "below" else 0.0) if near > 0.02 else -50.0
	_gale.volume_db = move_toward(_gale.volume_db, goal, delta * 18.0)
	if _gale.volume_db > -45.0 and not _gale.playing:
		_gale.play()
	elif _gale.volume_db <= -49.0 and _gale.playing:
		_gale.stop()


func _on_small_won(rival: SeaShip) -> void:
	var at := actors[rival].position
	_confetti(at + Vector3(0, 2, 0))
	Sounds.play(self, "success", -6.0)
	mine.cheer()
	_earn(int(rival.numbers.gold), at + Vector3(0, 1.5, 0))
	_fame("small")


func _on_picked(thing: Dictionary) -> void:
	var at := Vector3(thing.at.x, 1.0, thing.at.y)
	match thing.kind:
		"ice":
			at.y = 6.0
		"nut":
			at.y = 5.0
			Sounds.play(self, "success", -10.0, 1.2)
		"gold":  # each higher than the one before
			_gold = _gold + 1 if _age - _gold_at < 2.5 else 0
			_gold_at = _age
			at.y = mine.position.y + 2.0
			Sounds.play(self, "coin", -6.0, minf(1.0 + _gold * 0.07, 1.6))
			Puff.burst(self, at, 10, 60.0, 5.0, Color("#ffd23c"), 0.12, 0.6)
		"gift":
			Sounds.play(self, "chest", -5.0)
			_open_chest(false)
			at = mine.position + Vector3(0, 5.0, 0)
			mine.cheer()
		"hoop":  # each higher than the one before
			at.y = 4.0 + voyage.me.lift
			Sounds.play(self, "sea_hoop", -5.0, minf(0.9 + float(thing.number) * 0.07, 1.6))
		"pod":
			at = mine.position + Vector3(0, 5.0, 0)
		"barrel":
			Sounds.play(self, "sea_barrel", -6.0, randf_range(0.95, 1.1))
			_splash(thing.at, 14)
		"fish":
			at = mine.position + Vector3(0, 2.5, 0)
			Sounds.play(self, "fish", -12.0)
		"bottle":
			Sounds.play(self, "star_dust", -6.0)
			hud.shout("SEA_BOTTLE", Color("#ffe14d"))
			course = voyage.treasure_at(voyage.rich)
			_fame("bottle")
			mine.cheer("wave")
		"chest":
			Sounds.play(self, "chest", -4.0)
			Sounds.play(self, "sea_hooray", -5.0)
			hud.shout("SEA_TREASURE", Color("#ffe14d"), true)
			_open_chest(int(thing.coins) > SeaVoyage.CHEST_COINS)
			_fame("chest")
			at = mine.position + Vector3(0, 5.0, 0)
			mine.cheer()
			Save.sea.seen = true
			if course != Vector2.INF and course.distance_to(thing.at) < 14.0:
				course = Vector2.INF
	if thing.coins > 0:
		_earn(int(thing.coins), at)


## The chest hangs over the deck for a moment, open, and gold jumps out.
func _open_chest(big: bool) -> void:
	var chest := SeaKit.light("chest")
	mine.add_child(chest)
	var high := float(mine.written.get("eye", 1.2)) + 3.4
	chest.position = Vector3(0, high - 2.0, -float(voyage.me.numbers.long) * 0.12)
	chest.rotation.y = PI
	chest.scale = Vector3.ONE * 0.2
	var size_ := 2.0 if big else 1.5
	var show_ := chest.create_tween()
	show_.tween_property(chest, "scale", Vector3.ONE * size_, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	show_.parallel().tween_property(chest, "position:y", high, 0.4)
	var lid := chest.find_child("Lid", true, false) as Node3D
	if lid:
		show_.tween_property(lid, "rotation:x", lid.rotation.x - 1.6, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	show_.tween_callback(func() -> void:
		for i in 2:
			Puff.burst(chest, Vector3(0, 0.8, 0), 26, 45.0, 6.0, Color("#ffd23c") if i == 0 else Color("#fff2b0"), 0.13, 1.2))
	show_.tween_interval(1.5)
	show_.tween_property(chest, "scale", Vector3.ONE * 0.05, 0.3)
	show_.tween_callback(chest.queue_free)


func _on_quest_step(quest: Dictionary, what: String) -> void:
	if what == "take":
		_load(quest)
		Sounds.play(self, "success", -6.0)
		hud.shout("SEA_SAVED" if quest.kind == "rescue" else "SEA_PARCEL", Color("#8dff9a"))
		mine.cheer("wave")
		if quest.kind == "rescue" and is_instance_valid(_guest):
			(_guest as Penguin).trick("hop")
			_splash(voyage.me.at + voyage.me.left() * 4.0, 20)
		course = voyage.quest_at(quest)
		return
	var node := _guest if quest.kind == "rescue" else _cargo
	if is_instance_valid(node):
		node.queue_free()
	if quest.kind == "rescue":
		_guest = null
	else:
		_cargo = null
	Sounds.play(self, "fanfare", -7.0)
	Sounds.play(self, "sea_hooray", -5.0)
	hud.shout("SEA_DONE", Color("#ffe14d"), true)
	_confetti(mine.position + Vector3(0, 5, 0))
	mine.cheer()
	_earn(SeaVoyage.QUEST_COINS, mine.position + Vector3(0, 4, 0))
	_fame("quest")
	course = Vector2.INF


func _on_whale_met(_at: Vector2) -> void:
	_fame("whale")
	animals.spout()
	Sounds.play(self, "whale_call", -5.0)
	get_tree().create_timer(0.8).timeout.connect(func() -> void:
		var hole := Vector3(animals.whale.position.x, 4.5, animals.whale.position.z)
		Sounds.play(self, "whale_splash", -5.0)
		Puff.burst(self, hole, 60, 14.0, 13.0, Color("#eaffff"), 0.26, 1.6)
		Puff.burst(self, hole, 26, 20.0, 12.0, Color("#ffd23c"), 0.26, 1.7)
		_earn(SeaVoyage.WHALE_COINS, hole + Vector3(0, 5, 0)))


func _confetti(at: Vector3) -> void:
	for color: Color in [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b")]:
		Puff.burst(self, at, 20, 38.0 if state == "shake" else 70.0, 6.5, color, 0.05 if state == "shake" else 0.09, 1.8)


## Gold belongs to the player at once.
func _earn(count: int, at: Vector3) -> void:
	Save.add_coins(count)
	Save.progress("coins", count)
	var there := camera.unproject_position(at) if not camera.is_position_behind(at) else get_viewport().get_visible_rect().size / 2.0
	var view := get_viewport().get_visible_rect().size
	hud.coins_from(there.clamp(Vector2(80, 80), view - Vector2(80, 80)), count)
	_noted = maxf(_noted, NOTE - 1.0)


# --- hands after a battle ---

## The middle between the two captains, on the player's deck.
func _pair() -> Vector3:
	if mine.has_meta("pair"):
		return mine.get_meta("pair")
	var best := Vector3(0, float(mine.written.get("eye", 1.0)), 0)
	var deck := mine.deck
	# first a place with much room, on a small ship at least no mast between them
	for room: Array in [[1.25, [-0.5, 0.0, 0.5, 1.0]], [1.25, [0.0, 0.5]], [1.0, [0.0]]]:
		var least := INF
		for y in deck.size.y:
			var z := deck.from.y + y * deck.step
			var a := deck.height(Vector2(0, z))
			var free := a > SeaDeck.NO
			var by := -float(room[0])
			while free and by <= float(room[0]):
				for side: float in room[1]:
					free = free and absf(deck.height(Vector2(side, z + by)) - a) < 0.1
				by += 0.25
			var far := absf(z - float(voyage.me.numbers.long) * 0.1)
			if free and far < least:
				least = far
				best = Vector3(0, a, z)
		if least < INF:
			break
	mine.set_meta("pair", best)
	return best


func _on_met(rival: SeaShip, win: bool) -> void:
	if state == "rod":
		_stop_fishing()
	if state == "nest":
		_climb()
	if state == "below":
		_come_up()
	if state == "gun":
		_leave_gun()
	if state == "fly":
		_end_flight()
	state = "shake"
	_met = rival
	_met_won = win
	_joins = win
	_age = 0.0
	_going_back = false
	voyage.paused = true
	mine.fighting = false
	hud.pad.let_go()
	hud.show_run(false)
	Game.music.play("sea_song")
	Sounds.play(self, "battle_won" if win else "success", -5.0)
	_fame("win" if win else "lost")
	if win:
		Save.sea.wins += 1
	if win:
		actors[rival].bury()
		_blasts.wave(actors[rival].position + Vector3(0, 2, 0), 16.0, Color("#ffffff"))
		Sounds.play(self, "sea_smash", -6.0, 0.9)
		for i in 3:
			get_tree().create_timer(0.3 + 0.28 * i).timeout.connect(func() -> void:
				if actors.has(rival):
					_blasts.firework(actors[rival].position + Vector3(randf_range(-6, 6), 11.0 + 2.0 * i, randf_range(-6, 6)), 1.1))
	hud.shout("SEA_WON" if win else "SEA_LOST", Color("#ffe14d") if win else Color("#8fe8ff"), true, 1.2)
	for one in actors[rival].mates:
		one.act("joy" if not win else "sad")
	mine.cheer()


## After a moment both captains stand together and shake hands.
func _shake_hands(delta: float) -> void:
	if _friend == null and _age > 0.9:
		var pair := _pair()
		if _met.kind == "octopus":
			_friend = SeaKit.light("octopus")
			_friend.scale = Vector3.ONE * (2.0 / maxf(1.0, float(SeaKit.written("creatures", "octopus").get("height", 4.0))))
		else:
			var mate := SeaMate.make(FRIENDS[_met.kind])
			mate.act("shake")
			mate.set_meta("floor", pair.y)
			_friend = mate
			if _met.kind in ["gull", "crab"]:  # the small ones stand on a crate to reach the hand
				var crate := SeaKit.light("crate")
				crate.name = "Step"
				mine.model.add_child(crate)
				crate.position = pair + Vector3(0, 0, 0.95)
				crate.scale = Vector3(0.9, 0.42, 0.9)
				mate.set_meta("floor", pair.y + 0.42)
				_step = crate
		mine.model.add_child(_friend)
		_friend.position = pair + Vector3(0, 0, 0.9)
		_friend.rotation.y = PI - 0.4
		var captain := mine.captain()
		captain.at = Vector2(pair.x, pair.z - 0.9)
		captain.up = NAN
		captain.yaw = 0.4
		captain.way = PackedVector2Array()
		var who: Penguin = captain.who
		who.calm()
		who.waddle = 0.0
		who.eyes = "happy"
		var middle := Vector2(pair.x, pair.z)
		for one in mine.crew:  # the others make room, above all on the side of the camera
			var from: Vector2 = one.at - middle
			if one.index > 0 and (from.length() < 2.0 or from.x > 0.0 and from.length() < 4.0):
				for spot: Array in mine.written.spots.stand:
					var place := Vector2(spot[0], spot[2])
					if place.distance_to(middle) > 2.0 and (place.x - middle.x < 0.5 or place.distance_to(middle) > 4.0) and not mine.crew.any(func(other: Dictionary) -> bool: return (other.at as Vector2).distance_to(place) < 0.7):
						one.at = place
						one.up = NAN
						one.way = PackedVector2Array()
						break
		_jump = true
		hud.flash()
		who.quack()
		Sounds.play(self, "sea_hooray", -4.0)
	if _friend:
		var who: Penguin = mine.captain().who
		who.wings = 0.45 + 0.18 * sin(_age * 9.0)
		if _age > 1.6 and _met_won:
			_met_won = false
			_earn(int(_met.numbers.gold), _friend.global_position + Vector3(0, 2.8, 0))
			_confetti(mine.global_transform * (_pair() + Vector3(0, 2.6, 0)))
	if _age > 4.6 or _age > 2.4 and Input.is_action_just_pressed("ui_accept"):
		_farewell()


func _farewell() -> void:
	if state != "shake":
		return
	if _met_won:
		_met_won = false
		_earn(int(_met.numbers.gold), mine.position)
	if is_instance_valid(_friend):
		_friend.queue_free()
	if is_instance_valid(_step):
		_step.queue_free()
	_step = null
	_friend = null
	var captain := mine.captain()
	var helm := _helm()
	captain.at = Vector2(helm[0], helm[2])
	captain.yaw = float(helm[3])
	(captain.who as Penguin).wings = 0.0
	(captain.who as Penguin).eyes = "open"
	for one in actors[_met].mates:
		one.act("idle")
	voyage.peace(_met, _joins)
	state = "sail"
	_look = Vector2.ZERO
	_jump = true
	hud.show_run(true)
	hud.flash()
	_keep()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()
	elif event is InputEventScreenTouch and event.pressed and state == "five":
		voyage.kraken.five()
	elif event is InputEventScreenTouch and event.pressed and state == "shake" and _age > 2.4:
		_farewell()


# --- the log-book ---

func _keep() -> void:
	Save.sea.voyage = voyage.memory()
	Save.save_game()


func _note() -> void:
	_noted = 0.0
	_keep()


func go_back() -> void:
	if hud.close_window():
		return
	if state == "shake" and _met_won:
		_farewell()
	if state == "five" and voyage.kraken.state in ["beaten", "five"]:  # no need to wait for the last arm
		voyage.kraken.state = "friends"
		voyage.kraken.time = 0.0
		_kraken_friend()
	if state != "choose" or voyage:
		_keep()
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED and is_node_ready() and state != "choose":
		_keep()
