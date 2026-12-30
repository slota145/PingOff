extends Node3D
## The building site (docs/references/site_scene.jpg): a sandbox with machines. Drive, dig, knock houses down, put new ones up; or (Save.site.mode = town) flatten a
## whole town. The rules are in site/site_game.gd,
## the machines in site/site_machine.gd, the falling blocks in site/site_blocks.gd.

static var favourite := "kaniek"

@onready var camera: Camera3D = %Camera
@onready var hud: SiteHud = %Hud

## work, plan (from above: where shall the house stand?), build (the crane), show (round the new house)
var state := "work"
var game: SiteGame
var view: SiteView
var night: SiteNight
var blocks_view: SiteBlocksView
var ground_view: SiteGroundView
var actor: SiteMachineActor
var toys_view: SiteToysView
var water_view: SiteWaterView
## What the button puts instead of working ("" = the machine works).
var putting := ""
var _put_at := Vector2.INF
var _boom_calm := 0.0
var _fuse_calm := 0.0
var crane: SiteCrane
var planner: SitePlanner
var town := false
## The town is a copy of what the player has built: its houses, its coins so far.
var own := false
var _own_houses: Array[String] = []
var _own_paid := 0
## The finger holds the house here.
var _grip := Vector2.ZERO
var _show_at := Vector3.ZERO
var _show_high := 0.0
var _show_time := 0.0
var _side := 0.0
## Pictures: the camera stands still where a tool has put it.
var still := false
var _look := Vector3.ZERO
var _pitch := 0.62
var _far := 17.0
## Which way the camera looks: 0 = to the town. The player turns it, and it stays so.
var _turn := 0.0
var _shown_turn := 0.0
var _rise := 0.35
var _tick := 0.0
var _was_block: SiteBlocks.Block
var _was_cab := 0.0
var _spray := 0.0
var _drip := 0
var _drip_wait := 0.0
var _beside := 0.0
var _wet := 0.0
var _was_wet := false
var _stood := true
var _loading := false
var _shake := 0.0
var _slow := 0.0
var _save_in := 20.0
var _landed_calm := 0.0
var _engine: AudioStreamPlayer
var _work: Dictionary[String, AudioStreamPlayer] = {}
var _act := ""
var _coin_calm := 0.0
var _break_calm := 0.0
## Blocks that have come down in one go, and how long the counting still waits for the next one.
var _combo := 0
var _combo_wait := 0.0
var _leaving := false


func _ready() -> void:
	ShaderWarm.run()
	Game.music.play("site_song")
	Game.quality_changed.connect(_on_quality_changed)
	if not favourite in Save.penguins:
		favourite = Save.penguins[0] if not Save.penguins.is_empty() else "kaniek"
	hud.back_pressed.connect(go_back)
	hud.machine_chosen.connect(change_machine)
	hud.driver_chosen.connect(change_driver)
	hud.order_pressed.connect(_on_order_pressed)
	hud.house_chosen.connect(plan)
	hud.plan_touched.connect(_on_plan_touched)
	hud.plan_yes.connect(_on_plan_yes)
	hud.plan_no.connect(stop_plan)
	hud.next_pressed.connect(next_site)
	hud.drop_pressed.connect(func() -> void:
		if crane:
			crane.drop()
		elif state == "show":
			_show_time = 99.0)
	hud.pad.pressed.connect(func() -> void:
		if putting != "":
			_put(true)
		else:
			game.machine.press())
	hud.night_pressed.connect(func() -> void:
		Save.site.night = not Save.site.night
		night.turn(Save.site.night)
		hud.show_night(Save.site.night)
		Sounds.play(self, "site_night" if Save.site.night else "site_day", -6.0)
		view.cheer())
	hud.toy_chosen.connect(choose_toy)
	hud.stop_pressed.connect(func() -> void:
		Sounds.play(self, "click", -8.0)
		choose_toy(""))
	hud.tidy_pressed.connect(_tidy)
	hud.pad.tapped.connect(_on_tapped)
	hud.pad.looked.connect(_on_looked)
	hud.pad.call_look = not Save.site.looked
	hud.pad.call_stick = not Save.site.seen
	hud.pad.call_button = not Save.site.seen
	_engine = Sounds.loop(self, "site_engine", -60.0)
	_engine.play()
	for what: String in ["site_drill", "site_pour", "site_turn", "site_spray", "site_vacuum", "snow_roll"]:
		_work[what] = Sounds.loop(self, what, -60.0)
	var copy := SiteGame.own_town() if Save.site.mode == "own" else {}
	own = not copy.is_empty()
	town = Save.site.mode == "town" or own
	game = SiteGame.new(int(Save.site.town if town else Save.site.number), int(Save.site.bones), town, own)
	game.machine.change(Save.site.now)
	game.open(copy if own else SiteGame.load_site(game.number, town))
	for lot in game.lots:
		if own and lot.stands():
			_own_houses.append(lot.id)
	_listen()
	ground_view = SiteGroundView.new()
	add_child(ground_view)
	ground_view.build(game.ground)
	blocks_view = SiteBlocksView.new()
	add_child(blocks_view)
	blocks_view.build(game.blocks)
	for lot in game.lots:
		if lot.state == "built":
			blocks_view.prepare(lot.id)
	toys_view = SiteToysView.new()
	add_child(toys_view)
	toys_view.build(game.toys, blocks_view)
	water_view = SiteWaterView.new()
	add_child(water_view)
	water_view.build(game, blocks_view, ground_view.picture())
	actor = SiteMachineActor.new()
	add_child(actor)
	actor.build(game.machine)
	actor.stepped.connect(func() -> void:
		Sounds.play(self, "site_step", -15.0, randf_range(0.9, 1.1))
		blocks_view.dust(actor.position + Vector3(0, 0.2, 0), 1, 0.7, Color("#f4f9ff"), 0.9))
	actor.seat(_driver(favourite))
	view = SiteView.new()
	add_child(view)
	view.build(game)
	night = SiteNight.new()
	add_child(night)
	night.build(view, game.toys, game.machine, blocks_view, Save.site.night)
	hud.show_night(Save.site.night)
	hud.show_machine(game.machine.kind, favourite)
	if town:
		hud.set_town()
	_refresh_orders()
	_see(1.0)


func _listen() -> void:
	var m := game.machine
	game.coins_came.connect(_on_coins)
	game.house_falling.connect(func(house: SiteBlocks.Ruin) -> void:
		var at := Vector3(house.at.x, 2.0, house.at.y)
		Sounds.play(self, "site_collapse", -4.0)
		_shake = maxf(_shake, 0.75)
		_slow = 0.55
		Buzz.go(90)
		blocks_view.dust(at, 16, 2.6, Color("#efe3d3"), 4.0))
	game.house_fallen.connect(func(house: SiteBlocks.Ruin) -> void:
		Save.site.down += 1
		Save.save_game()
		_slam(Vector3(house.at.x, 0.8, house.at.y)))
	game.blocks.opened.connect(func(house: SiteBlocks.Ruin) -> void: view.open_house(house.lot))
	game.found.connect(_on_found)
	game.pool_ready.connect(func() -> void:
		view.pool_ready()
		view.cheer(true)
		Sounds.play(self, "fanfare" if ResourceLoader.exists(Sounds.FOLDER % "fanfare") else "chest", -8.0)
		_move_view())
	game.order_done.connect(func(_which: String) -> void: Sounds.play(self, "golden_ready", -8.0))
	game.all_done.connect(_on_all_done)
	game.blocks.landed.connect(func(block: SiteBlocks.Block, how: float) -> void:
		if _landed_calm > 0.0 or how < 3.5:
			return
		_landed_calm = 0.07
		if game.water.depth(Vector2(block.at.x, block.at.z)) > 0.3:
			water_view.splash(block.at, clampf(how / 12.0, 0.3, 1.0))
			return
		Sounds.play(self, "site_block", clampf(-17.0 + how * 0.7, -16.0, -7.0), randf_range(0.8, 1.2))
		if how > 6.0:
			blocks_view.dust(block.at - Vector3(0, 0.7, 0), 1, 1.0))
	game.blocks.loosened.connect(_on_loosened)
	game.blocks.knocked.connect(func(block: SiteBlocks.Block) -> void:
		blocks_view.knocked(block)
		blocks_view.crumbs(block.at, 3, _color_of(block), 3.0))
	game.blocks.gone.connect(func(block: SiteBlocks.Block, why: String) -> void:
		if why in ["cleared", "faded"]:
			blocks_view.dust(block.at, 1, 0.9))
	m.scooped.connect(func(at: Vector2, _much: float) -> void:
		var spot := Vector3(at.x, game.ground.height(at) + 0.3, at.y)
		if m.kind != "drill":
			Sounds.play(self, "site_scoop", -6.0, randf_range(0.92, 1.12))
			Buzz.go(18)
		blocks_view.crumbs(spot, 7 if m.kind != "drill" else 3, Color("#a0673c"), 3.2))
	m.tipped.connect(func(at: Vector3, _much: float, what: SiteGround.Look) -> void:
		Sounds.play(self, "site_tip", -7.0, randf_range(0.95, 1.1))
		var color := Color("#a0673c") if what == SiteGround.Look.EARTH else Color("#f0cb80")
		blocks_view.crumbs(at, 12, color, 2.0)
		blocks_view.dust(at - Vector3(0, 0.6, 0), 4, 1.0, color.lightened(0.45)))
	m.smashed.connect(func(at: Vector3, how: float) -> void:
		Sounds.play(self, "site_crash", lerpf(-12.0, -3.0, how), randf_range(0.92, 1.12))
		_shake = maxf(_shake, 0.25 + 0.45 * how)
		actor.kick(how)
		Buzz.go(int(20 + 40 * how))
		blocks_view.crumbs(at, int(6 + 8 * how), Color("#e6d2ba"), 4.0 + 3.0 * how)
		blocks_view.dust(at, int(3 + 4 * how), 1.3)
		if how > 0.6:
			view.cheer())
	m.bitten.connect(func(block: SiteBlocks.Block) -> void:
		Sounds.play(self, "site_bite", -4.0, randf_range(0.9, 1.15))
		Buzz.go(35)
		_shake = maxf(_shake, 0.3)
		blocks_view.crumbs(block.at, 14, _color_of(block), 5.0)
		blocks_view.dust(block.at, 3, 1.1))
	m.squashed.connect(func(block: SiteBlocks.Block) -> void:
		Sounds.play(self, "site_squash", -5.0, randf_range(0.9, 1.2))
		Buzz.go(30)
		blocks_view.dust(block.at, 3, 1.0))
	m.shot.connect(func(from: Vector3, _to: Vector3) -> void:
		Sounds.play(self, "boss_cannon", -6.0, 1.1)
		_shake = maxf(_shake, 0.35)
		actor.kick(1.0)
		Buzz.go(40)
		blocks_view.dust(from, 5, 0.9, Color("#fff2d2"), 0.5))
	m.burst.connect(_on_burst)
	_listen_toys()
	m.grabbed.connect(func(at: Vector3, many: int) -> void:
		if many == 0:
			Sounds.play(self, "star_wait", -14.0)
			return
		Sounds.play(self, "site_magnet", -5.0, randf_range(0.95, 1.1))
		_shake = maxf(_shake, 0.25)
		actor.kick(0.5)
		Buzz.go(45)
		blocks_view.crumbs(at, 6, Color("#ffd23f"), 4.5)
		Puff.burst(self, at, 14, 180.0, 5.0, Color("#8fe3ff"), 0.10, 0.5, Vector3.UP, 0.0))
	m.dropped.connect(func(at: Vector3, _many: int) -> void:
		Sounds.play(self, "site_lock", -4.0, 0.7)
		Buzz.go(20)
		Puff.burst(self, at, 8, 180.0, 3.0, Color("#8fe3ff"), 0.08, 0.4, Vector3.UP, 0.0))
	m.sprayed.connect(func(at: Vector3) -> void:
		_drip = (_drip + 1) % 3
		if _drip == 0:
			Puff.burst(self, at + Vector3(0, 0.2, 0), 7, 65.0, 5.0, Color("#d4f4ff"), 0.10, 0.6))
	_listen_crazy()
	m.bumped.connect(func(_how: float) -> void:
		Sounds.play(self, "glove_boing", -12.0, randf_range(0.8, 1.0))
		view.boing(m.at))
	m.empty.connect(func() -> void:
		Sounds.play(self, "star_wait", -14.0)
		if not town:
			view.point_at(SiteGame.SILO))


func _listen_crazy() -> void:
	var m := game.machine
	m.punched.connect(func(at: Vector3, hit: bool) -> void:
		if m.kind == "robot":
			Sounds.play(self, "site_punch", -5.0 if hit else -12.0, randf_range(0.92, 1.1) if hit else 1.5)
		elif m.kind == "snowball":
			Sounds.play(self, "floe_kick", -7.0, 0.8)
			blocks_view.crumbs(at, 8, Color.WHITE, 4.0)
			actor.kick(0.5)
			Buzz.go(30)
		if hit and m.kind == "robot":
			Puff.burst(self, at, 10, 180.0, 7.0, Color("#ffd23f"), 0.13, 0.4, Vector3.UP, 0.0))
	m.pounded.connect(func(at: Vector3) -> void:
		Sounds.play(self, "site_slam", -4.0, randf_range(1.0, 1.1))
		_shake = maxf(_shake, 0.95)
		Buzz.go(80)
		actor.kick(1.0)
		blocks_view.wave(at, 9.0)
		blocks_view.crumbs(at, 16, Color("#a0673c"), 6.5)
		blocks_view.dust(at, 6, 1.7)
		view.cheer())
	m.swallowed.connect(func(at: Vector3, many: int) -> void:
		Sounds.play(self, "site_gulp", -7.0, 0.8 + many * 0.05)
		actor.kick(0.7)
		Buzz.go(14)
		blocks_view.dust(at, 1, 0.8, Color("#eef6ff"), 0.4))
	m.spit.connect(func(at: Vector3, way: Vector3) -> void:
		Sounds.play(self, "site_spit", -6.0, randf_range(0.9, 1.2))
		_shake = maxf(_shake, 0.22)
		actor.kick(0.8)
		Buzz.go(16)
		blocks_view.dust(at + way * 0.5, 2, 0.9, Color("#fff8ea"), 0.3))
	m.snowed.connect(func(at: Vector3, big: float) -> void:
		Sounds.play(self, "site_snowburst", lerpf(-10.0, -3.0, big / SiteCrazy.BIG), randf_range(0.9, 1.1))
		if game.water.depth(Vector2(at.x, at.z)) > 0.3:
			water_view.splash(at, 0.9)
		blocks_view.crumbs(at, int(8 + 12 * big), Color.WHITE, 4.0 + 2.5 * big)
		blocks_view.dust(at, int(4 + 4 * big), 1.0 + 0.6 * big, Color.WHITE, big)
		_shake = maxf(_shake, 0.3 * big)
		Buzz.go(40))
	m.piled.connect(func(at: Vector3) -> void:
		Sounds.play(self, "golden_ready", -7.0)
		Sounds.play(self, "poof", -6.0)
		blocks_view.dust(at, 10, 1.5, Color.WHITE, 1.2)
		Puff.burst(self, at + Vector3(0, 1.5, 0), 20, 180.0, 6.0, Color("#ffd23f"), 0.13)
		view.cheer(true))
	m.jumped.connect(func() -> void:
		Sounds.play(self, "site_spring", -5.0, randf_range(0.95, 1.08))
		Buzz.go(25)
		blocks_view.dust(Vector3(m.at.x, m.high + 0.3, m.at.y), 6, 1.2, Color("#f4f9ff"), 1.8))
	m.flipped.connect(func() -> void:
		Sounds.play(self, "floe_slide_go", -7.0, 1.15)
		_slow = maxf(_slow, 0.35)
		Puff.burst(self, Vector3(m.at.x, m.high + 1.5, m.at.y), 24, 180.0, 7.0, Color("#ffd23f"), 0.15, 0.8)
		view.cheer(true))


## Snow and dust fly into the horn of the vacuum cleaner.
func _draught(delta: float) -> void:
	var m := game.machine
	if m.kind != "vacuum" or m.act != "suck":
		return
	_drip_wait -= delta
	if _drip_wait > 0.0:
		return
	_drip_wait = 0.035
	var horn := SiteCrazy.horn(m)
	var away := SiteMachine.way(m.yaw + m.cab + randf_range(-0.6, 0.6)) * randf_range(2.5, 6.0)
	var from := horn + Vector3(away.x, randf_range(-0.3, 1.8), away.y)
	blocks_view.whiff(from, horn, Color("#ffffff") if not game.ground.bare(Vector2(from.x, from.z)) else Color("#d9b48f"))


func _listen_toys() -> void:
	var toys := game.toys
	toys.lit.connect(func(toy: SiteToys.Toy) -> void:
		if _fuse_calm <= 0.0:
			_fuse_calm = 0.35
			Sounds.play(self, "site_fuse", -9.0, randf_range(0.95, 1.15)))
	toys.boomed.connect(func(_toy: SiteToys.Toy, at: Vector3) -> void:
		_on_burst(at + Vector3(0, 0.6, 0))
		for k in 2:  # the fireworks inside fly up
			var color: Color = [Color("#ff5f6d"), Color("#ffd23f"), Color("#4fc3ff"), Color("#7be36b"), Color("#ff9d3c")].pick_random()
			Puff.burst(self, at + Vector3(randf_range(-2, 2), 4.0 + k * 2.5, randf_range(-2, 2)), 16, 180.0, 9.0, color, 0.16, 1.1, Vector3.UP, -5.0))
	toys.starred.connect(func(at: Vector3) -> void:
		var top := at + Vector3(randf_range(-3.0, 3.0), randf_range(6.0, 10.0), randf_range(-3.0, 3.0))
		var color: Color = [Color("#ff5f6d"), Color("#ffd23f"), Color("#4fc3ff"), Color("#7be36b"), Color("#ff9d3c")].pick_random()
		Sounds.play(self, "party_popper", -10.0, randf_range(1.1, 1.5))
		blocks_view.dust(at, 2, 0.7, Color("#fff4e2"), 0.4)
		blocks_view.crumbs(at, 5, Color("#ffd23f"), 4.0, (top - at))
		night.flash(top, color, 28.0)
		Puff.burst(self, top, 26, 180.0, 10.0, color, 0.17, 1.2, Vector3.UP, -5.0))
	toys.doused.connect(func(toy: SiteToys.Toy) -> void:
		var at := toy.place() + Vector3(0, 1.0, 0)
		Sounds.play(self, "site_hiss", -5.0, randf_range(0.95, 1.1))
		blocks_view.dust(at, 9, 1.3, Color("#f2f7fb"), 1.0)
		Buzz.go(25)
		view.cheer(toy.kind == "fire"))
	toys.grew.connect(func(toy: SiteToys.Toy) -> void:
		Sounds.play(self, "golden_ready", -13.0, 0.9 + toy.grown * 0.5)
		Puff.burst(self, toy.place() + Vector3(0, 2.0 + toy.grown, 0), 9, 120.0, 4.0, Color("#8be36b") if toy.kind != "snowman" else Color.WHITE, 0.11, 0.7))
	toys.squeaked.connect(func(toy: SiteToys.Toy) -> void:
		Sounds.play(self, "site_duck", -6.0, randf_range(0.9, 1.2))
		toys_view.squeeze(toy))
	toys.pushed.connect(func(toy: SiteToys.Toy) -> void:
		if toy.kind == "rocket":
			Sounds.play(self, "rocket_start", -8.0, 1.15)
			_shake = maxf(_shake, 0.3)
		else:
			Sounds.play(self, "site_lock", -2.0, 0.6)
			Sounds.play(self, "golden_ready", -8.0)
			Buzz.go(40))
	toys.tossed.connect(func(toy: SiteToys.Toy) -> void:
		var at := toy.place() + Vector3(0, 0.8, 0)
		Sounds.play(self, "poof" if toy.kind in ["snowman", "flowers"] else "splash" if toy.kind == "fountain" else "site_wood", -7.0, randf_range(0.95, 1.25))
		Buzz.go(25)
		_shake = maxf(_shake, 0.2)
		var color: Color = {"tree": Color("#6fbf3f"), "pine": Color("#e2edf9"), "flowers": Color("#f080a8"), "snowman": Color.WHITE, "fountain": Color("#8fe3fa"), "gate": Color("#ffd23f"), "letters": Color("#7cc0f0")}.get(toy.kind, Color("#d9a466"))
		blocks_view.crumbs(at, 9, color, 5.0)
		blocks_view.dust(at, 2, 1.0, color.lightened(0.6)))
	toys.removed.connect(func(toy: SiteToys.Toy) -> void:
		if toy.loose:
			blocks_view.dust(toy.air, 3, 1.1, Color("#f4f9ff")))
	toys.knocked.connect(func(toy: SiteToys.Toy, how: float) -> void:
		if toy.kind == "domino":
			Sounds.play(self, "site_domino", -9.0 + 5.0 * how, randf_range(0.92, 1.12))
			if how > 0.8:
				blocks_view.dust(toy.place() + Vector3(0, 0.3, 0), 2, 1.0, Color("#f4f9ff"))
			Buzz.go(10)
		elif SiteToys.is_decor(toy.kind):
			Sounds.play(self, "site_wood", -14.0, randf_range(1.0, 1.3))
		elif toy.kind == "trampoline":
			Sounds.play(self, "belly_boing", -12.0, 1.2)
		else:
			Sounds.play(self, "floe_strike" if how > 0.55 else "site_block", lerpf(-14.0, -5.0, how), randf_range(0.85, 1.0))
			Buzz.go(int(15 + 30 * how))
			_shake = maxf(_shake, 0.4 * how))
	var m := game.machine
	m.took_off.connect(func(over: bool) -> void:
		if over:
			Sounds.play(self, "floe_slide_go", -8.0, 0.9)
			if m.speed > 5.0:
				_slow = 0.5
		elif m.up > 5.0 and m.kind != "monster":
			Sounds.play(self, "belly_boing", -5.0, 0.85)
			Buzz.go(30))
	m.touched_down.connect(_on_touched_down)


## Down again after a jump: so many metres, so many coins.
func _on_touched_down(metres: float, how: float, soft: int) -> void:
	var at := Vector3(game.machine.at.x, game.machine.high + 0.4, game.machine.at.y)
	if soft > 0:
		Sounds.play(self, "pillow_puff", -3.0)
		blocks_view.dust(at, 8, 1.4, Color("#fff8ea"), 2.6)
	else:
		Sounds.play(self, "site_land", lerpf(-14.0, -2.0, how), randf_range(0.95, 1.08))
		blocks_view.dust(at, int(3 + 8 * how), 1.2, Color("#f4f9ff"), 2.4)
		_shake = maxf(_shake, 0.7 * how)
	if how > 0.6 and soft == 0:
		blocks_view.wave(at, 7.0)
	Buzz.go(int(20 + 50 * how))
	actor.kick(how)
	if metres < 3.0:
		return
	var best := metres > float(Save.site.leap) + 0.05
	if best:
		Save.site.leap = metres
	hud.text(("%.1f m" % metres).replace(".", ","), get_viewport().get_visible_rect().size * Vector2(0.5, 0.36), Color("#ffe066") if not best else Color("#ff9d3c"), 110 if not best else 140)
	view.cheer(best or soft == 2)
	if best:
		Sounds.play(self, "floe_combo_big", -8.0)
	_on_coins(at + Vector3(0, 2, 0), clampi(int(metres * 0.5), 2, 9) + soft * 5)


# --- things from the bag ---

func choose_toy(kind: String) -> void:
	putting = kind
	_put_at = Vector2.INF
	hud.putting(kind)
	if kind == "":
		toys_view.ghost("", Vector2.ZERO, 0.0, false)


## A toy goes where the machine looks, a bench looks to whoever puts it.
func _turned(what: String) -> float:
	var yaw := game.machine.yaw
	return yaw + PI + float(SiteToys.KINDS[what].get("turn", 0.0)) if SiteToys.is_decor(what) else yaw


## In front of the machine; while it drives they are left behind it, so that a row grows.
func _put_place() -> Vector2:
	var m := game.machine
	var far := float(m.spec.long) * 0.5 + float(SiteToys.KINDS[putting].far)
	return m.front(far + 1.6) if m.speed < 1.5 else m.front(-far - 0.5)


func _put(loud: bool) -> void:
	var at := _put_place()
	if game.toys.fits(putting, at):
		_put_at = at
		_set_down(at)
	elif loud:
		Sounds.play(self, "star_wait", -14.0)


func _set_down(at: Vector2) -> void:
	var toy := game.toys.add(putting, at, _turned(putting))
	Sounds.play(self, "site_place", -9.0, randf_range(1.15, 1.35))
	Buzz.go(20)
	blocks_view.dust(toy.place() + Vector3(0, 0.3, 0), 4, 0.9, Color("#f4f9ff"), float(SiteToys.KINDS[putting].far))


func _putting(_delta: float) -> void:
	if state != "work" or putting == "":
		return
	var at := _put_place()
	if hud.pad.held and game.machine.speed > 1.5 and at.distance_to(_put_at) > float(SiteToys.KINDS[putting].gap):
		_put(false)
	toys_view.ghost(putting, at, _turned(putting), game.toys.fits(putting, at))


func _tidy(decor: bool) -> void:
	for toy in game.toys.all:
		if SiteToys.is_decor(toy.kind) == decor:
			blocks_view.dust(toy.place() + Vector3(0, 0.5, 0), 2, 1.1, Color("#f4f9ff"))
	game.toys.clear(decor)
	Sounds.play(self, "poof", -5.0)


## A crumb of a block looks like the block.
static func _color_of(block: SiteBlocks.Block) -> Color:
	if block.color.a > 0.0:
		return block.color
	var piece := block.piece
	if piece.begins_with("b_ice") or piece == "b_flag":
		return Color("#bfe9fa")
	if "brick" in piece or piece in ["b_bars", "b_saw", "b_chimney", "b_stackred", "b_stacktop", "b_slope", "b_ridge", "b_cone"]:
		return Color("#d8674a")
	if "plank" in piece or "wood" in piece or piece in ["b_leg", "b_deck"]:
		return Color("#c08a50")
	return Color("#5aa6d8") if piece == "b_tank" else Color("#c9ccd3")


## It breaks: glass rings, wood cracks, and everything that comes down in one go is counted.
func _on_loosened(block: SiteBlocks.Block) -> void:
	blocks_view.crumbs(block.at, 3, _color_of(block), 4.0)
	var glass := "window" in block.piece or "balcony" in block.piece or block.piece.begins_with("b_ice") or block.piece.begins_with("c_") and block.number % 3 == 0
	if glass:
		blocks_view.crumbs(block.at, 4, Color("#c8f0ff"), 6.0)
	if _break_calm <= 0.0:
		_break_calm = 0.13
		if glass:
			Sounds.play(self, "site_glass", -11.0, randf_range(0.9, 1.25))
		elif "plank" in block.piece or "wood" in block.piece or block.piece in ["b_leg", "b_deck"]:
			Sounds.play(self, "site_wood", -7.0, randf_range(0.85, 1.2))
	_combo += 1
	_combo_wait = 1.3
	hud.show_combo(_combo)
	if _combo % 5 == 0:
		Sounds.play(self, "floe_combo", -8.0, minf(0.8 + _combo * 0.016, 2.0))
		Buzz.go(12)


## The last block of a house is off: the ground trembles.
func _slam(at: Vector3) -> void:
	Sounds.play(self, "site_slam", -2.0, randf_range(0.95, 1.05))
	Sounds.play(self, "crowd_yay", -10.0)
	_shake = maxf(_shake, 1.0)
	Buzz.go(120)
	blocks_view.dust(at, 10, 2.4, Color("#efe3d3"), 4.0)
	blocks_view.wave(at, 11.0)
	game.blocks.tremble(at, 9.0)
	hud.text(tr("SITE_BOOM"), get_viewport().get_visible_rect().size * Vector2(0.5, 0.56), Color("#ff8a3c"), 130)
	view.cheer(true)


## Nothing has fallen for a moment: the count is paid out.
func _pay_combo() -> void:
	if _combo >= 10:
		_on_coins(Vector3(game.machine.at.x, 3.0, game.machine.at.y), mini(_combo / 10, 12))
		Sounds.play(self, "floe_combo_big", -10.0)
	_combo = 0
	hud.show_combo(0)


## Stars, a flash, smoke: a firework that knocks houses down.
func _on_burst(at: Vector3) -> void:
	if _boom_calm <= 0.0:  # a long chain: not all of them at once
		_boom_calm = 0.09
		Sounds.play(self, "site_boom", -3.0, randf_range(0.88, 1.15))
	_shake = maxf(_shake, 0.9)
	night.flash(at + Vector3(0, 2.5, 0), Color("#ffe0a0"), 26.0)
	Buzz.go(80)
	blocks_view.dust(at, 9, 2.0, Color("#fff0c8"), 1.8)
	blocks_view.crumbs(at, 18, Color("#e6d2ba"), 7.5)
	var flash := MeshInstance3D.new()
	flash.mesh = Puff.ball(Color("#fff6c8"), 1.0)
	flash.position = at
	flash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(flash)
	var tween := flash.create_tween()
	tween.tween_property(flash, "scale", Vector3.ONE * 2.6, 0.10)
	tween.tween_property(flash, "scale", Vector3.ZERO, 0.12)
	tween.tween_callback(flash.queue_free)
	for color: Color in [Color("#ff5f6d"), Color("#ffd23f"), Color("#4fc3ff")]:
		Puff.burst(self, at, 12, 180.0, 13.0, color, 0.17, 0.9, Vector3.UP, -8.0)
	view.cheer()


func _on_quality_changed() -> void:
	if is_instance_valid(view) and view.sun:
		view.sun.shadow_enabled = Game.shadows()


func change_machine(kind: String) -> void:
	if not Save.has_machine(kind) or state != "work":
		return
	Save.site.now = kind
	if kind == game.machine.kind:
		return
	game.machine.change(kind)
	actor.change()
	hud.show_machine(kind, favourite)
	choose_toy("")
	Puff.burst(self, actor.position + Vector3(0, 1.0, 0), 26, 80.0, 6.0, Color.WHITE, 0.14)
	blocks_view.dust(actor.position + Vector3(0, 0.8, 0), 8, 1.6, Color("#f4f9ff"), 1.6)
	Sounds.play(self, "kart_siren" if kind in ["tank", "firetruck"] else "truck_beep", -12.0)
	Save.save_game()


## Everybody who works here wears the orange helmet.
static func _driver(species: String) -> Penguin:
	var who := Slide._penguin(species)
	var worn: Array = Save.worn(species).filter(func(id: String) -> bool: return not Wear._on_head(id))
	who.ready.connect(func() -> void: Wear.dress(who, worn + ["hardhat"]))
	return who


func change_driver(species: String) -> void:
	if not species in Save.penguins:
		return
	favourite = species
	actor.seat(_driver(species))
	hud.show_machine(game.machine.kind, species)
	Sounds.play(self, "quack_1", -8.0, Catalog.PITCH[species])


# --- the thumb points ---

func _on_looked(by: Vector2) -> void:
	_turn = wrapf(_turn - by.x * 0.0062, -PI, PI)
	_rise = clampf(_rise - by.y / 330.0, 0.0, 1.0)
	if not Save.site.looked and not hud.pad.call_look:
		Save.site.looked = true


## Away from the camera, over the ground.
func _ahead() -> Vector2:
	return SiteMachine.way(PI + _shown_turn)


static func _right_of(ahead: Vector2) -> Vector2:
	return Vector2(-ahead.y, ahead.x)


## The mark that shows where the button works.
func _show_aim(delta: float) -> void:
	var m := game.machine
	var aim := hud.aim
	_tick -= delta
	aim.what = SiteAim.NONE
	if state != "work" or putting != "" or m.air or hud.is_open() or m.mark == Vector3.INF or m.act == "whirl" or camera.is_position_behind(m.mark):
		return
	if m.mark_block != _was_block:
		if m.mark_block and m.looks() and _tick <= 0.0:
			_tick = 0.16
			aim.pop()
			Sounds.play(self, "site_lock", -15.0, randf_range(0.97, 1.05))
			Buzz.go(8)
		_was_block = m.mark_block
	aim.middle = _screen(m.mark)
	aim.color = Color("#ffb02e") if m.mark_block or m.mark_toy else Color.WHITE
	if m.kind == "firetruck":
		aim.what = SiteAim.CROSS
		aim.color = Color("#58d0ff")
		aim.ready_ = 1.0
	elif m.kind == "tank":
		aim.what = SiteAim.CROSS
		aim.color = Color("#ff5a3c") if m.mark_block else Color.WHITE
		aim.ready_ = clampf(m.time / 0.75, 0.0, 1.0) if m.act == "load" else 1.0
	elif m.mark_block or m.mark_toy:
		aim.what = SiteAim.BLOCK
		aim.big = clampf(_screen(m.mark + camera.global_basis.x * 0.95).distance_to(aim.middle), 24.0, 110.0)
	else:
		var wide := 1.35 if m.kind != "crane" else 1.1
		aim.what = SiteAim.RING
		if m.kind == "excavator" and m.load > 0.0 or m.kind == "magnet" and m.full_hands():
			aim.color = Color("#ffd23f")
		var points := PackedVector2Array()
		for i in 28:
			var spot := Vector2(m.mark.x, m.mark.z) + Vector2.from_angle(i * TAU / 28.0) * wide
			points.append(_screen(Vector3(spot.x, maxf(game.water.top(spot), m.mark.y if m.kind == "magnet" else -9.0) + 0.08, spot.y)))
		aim.ring = points


## Snow flies from the tracks, and the engine roars when it starts.
func _splash(delta: float) -> void:
	var m := game.machine
	var goes := m.stick.length() > 0.5 and state == "work"
	if goes and _stood and absf(m.speed) < 1.0:
		_stood = false
		Sounds.play(self, "site_rev", -13.0, randf_range(0.92, 1.12))
		for side: float in [-1.0, 1.0]:
			_snow(m, side, 4, 3.4)
	elif not goes and absf(m.speed) < 0.6:
		_stood = true
	_spray -= delta * (absf(m.speed) + absf(m.veer) * 1.2)
	if _spray < 0.0:
		_spray = 0.75
		for side: float in [-1.0, 1.0]:
			_snow(m, side, 1, 1.6 + absf(m.speed) * 0.2)


## A machine in the water: a big splash when it goes in, then small ones while it drives.
func _wade(delta: float) -> void:
	var m := game.machine
	var deep := game.water.depth(m.at) if not m.air else 0.0
	var at := Vector3(m.at.x, game.water.top(m.at) + 0.1, m.at.y)
	if deep > 0.35 and not _was_wet:
		water_view.splash(at, clampf(0.4 + absf(m.speed) / 12.0, 0.4, 1.0))
		Buzz.go(25)
	_was_wet = deep > 0.35 or _was_wet and deep > 0.15
	if deep > 0.15:
		_wet -= delta * absf(m.speed)
		if _wet < 0.0:
			_wet = 1.3
			for side: float in [-1.0, 1.0]:
				var spot := m.front(1.2) + SiteMachine.way(m.yaw).orthogonal() * side * 1.3
				Puff.burst(self, Vector3(spot.x, at.y, spot.y), 5, 50.0, 3.4, Color("#c9f3ff"), 0.10, 0.5)


func _snow(m: SiteMachine, side: float, many: int, fast: float) -> void:
	var spot := m.front(-float(m.spec.long) * 0.42) + SiteMachine.way(m.yaw).orthogonal() * side * float(m.spec.wide) * 0.42
	var back := -SiteMachine.way(m.yaw)
	blocks_view.crumbs(Vector3(spot.x, game.ground.height(spot) + 0.5, spot.y), many, Color("#a0673c") if game.ground.bare(spot) else Color("#f4f9ff"), fast, Vector3(back.x, 0.3, back.y) * fast * 0.8)

func _on_tapped(at: Vector2) -> void:
	if state != "work":
		return
	var from := camera.project_ray_origin(at)
	var way := camera.project_ray_normal(at)
	var goal := Vector3.INF
	for i in 160:
		var spot := from + way * (4.0 + i * 0.3)
		if spot.y < game.ground.height(Vector2(spot.x, spot.z)):
			goal = spot
			break
		if spot.y < 13.0 and i % 2 == 0:
			for block in game.blocks.all:
				if block.state != SiteBlocks.GONE and block.at.distance_squared_to(spot) < 0.9:
					goal = block.at
					break
			if goal != Vector3.INF:
				break
	if goal == Vector3.INF:
		return
	var m := game.machine
	var flat := Vector2(goal.x, goal.z)
	if putting != "":  # right where the finger points
		if game.toys.fits(putting, flat) and flat.distance_to(m.at) > float(m.spec.long) * 0.5 + float(SiteToys.KINDS[putting].far):
			_set_down(flat)
		else:
			Sounds.play(self, "star_wait", -14.0)
		return
	var toy := game.toys.nearest(flat, 0.8)
	if toy and toy.kind == "duck":
		game.toys.squeaked.emit(toy)
		if m.kind != "magnet":
			return
	if toy and m.kind not in ["magnet", "firetruck"] and (toy.kind in SiteToys.FIRE or toy.kind == "button"):  # a finger lights them, too
		if toy.kind == "button":
			game.toys.press(toy)
		else:
			game.toys.light(toy, 0.6)
		return
	var reach := 24.0 if m.kind in ["tank", "firetruck"] else 8.0
	if m.kind in SiteMachine.TURNS and Vector2(goal.x, goal.z).distance_to(m.at) < reach:
		m.wish = goal
		m.press()


func _on_order_pressed(which: String) -> void:
	Sounds.play(self, "click", -10.0)
	var goals: Array[Vector2] = []
	match which:
		"build":
			hud.open_bag("house")
			return
		"knock":
			for lot in game.lots:
				if lot.stands():
					goals.append(lot.at + Vector2(0, 4))
			if goals.is_empty() and not town:  # nothing left to knock down: choose an old house
				hud.open_bag("old")
				return
		"pool":
			if not game.pool:
				goals.append(SiteGame.POOL)
		"find":
			for one in game.finds:
				if not one.done:
					goals.append(one.at)
	if goals.is_empty():
		view.cheer()
		return
	goals.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_to(game.machine.at) < b.distance_to(game.machine.at))
	view.point_at(goals[0])


func _refresh_orders() -> void:
	if town:
		hud.show_flat(game.flat())
		return
	for which in SiteGame.ORDERS:
		var now := game.order(which)
		hud.set_order(which, now[0], now[1])


# --- a new house: the plan from above, then the crane ---

func plan(id: String) -> void:
	if state != "work":
		return
	var at := game.room_near(game.machine.at + SiteMachine.way(PI + _shown_turn) * 9.0, 60.0)
	if at == Vector2.INF:
		Sounds.play(self, "star_wait", -10.0)
		hud.text(tr("SITE_FULL"), get_viewport().get_visible_rect().size * Vector2(0.5, 0.4))
		return
	choose_toy("")
	state = "plan"
	hud.pad.let_go()
	game.machine.stick = Vector2.ZERO
	game.machine.held = false
	planner = SitePlanner.new()
	add_child(planner)
	planner.build(game, id, at)
	planner.frame(0.0)
	hud.set_planning(true)
	view.sun.directional_shadow_max_distance = 105.0
	Sounds.play(self, "whoosh" if ResourceLoader.exists(Sounds.FOLDER % "whoosh") else "site_arm", -10.0)


func stop_plan() -> void:
	if state != "plan":
		return
	state = "work"
	planner.queue_free()
	planner = null
	hud.set_planning(false)
	view.sun.directional_shadow_max_distance = 46.0
	Sounds.play(self, "click", -8.0)


## Whoever takes the house pulls it; whoever taps somewhere else calls it there.
func _on_plan_touched(at: Vector2, first: bool) -> void:
	if state != "plan":
		return
	var way := camera.project_ray_normal(at)
	if way.y > -0.05:
		return
	var from := camera.project_ray_origin(at)
	var spot := from - way * (from.y / way.y)
	var flat := Vector2(spot.x, spot.z)
	if first:
		_grip = planner.at - flat if planner.at.distance_to(flat) < 7.5 else Vector2.ZERO
	var was := planner.at
	planner.move(flat + _grip)
	if planner.at != was and _tick <= 0.0:
		_tick = 0.07
		Sounds.play(self, "site_lock", -20.0, 1.3 if planner.good else 0.8)
		Buzz.go(6)


func _on_plan_yes() -> void:
	if state != "plan":
		return
	if not planner.good:
		Sounds.play(self, "star_wait", -10.0)
		return
	var id := planner.id
	var at := planner.at
	stop_plan()
	var i := game.add_lot(id, at)
	_move_view()
	if SitePlans.HOUSES.has(id):
		var house := game.raise_old(i)
		Sounds.play(self, "site_place", -6.0)
		blocks_view.dust(Vector3(at.x, 0.6, at.y), 14, 2.0, Color("#f4f9ff"), 4.0)
		for block: SiteBlocks.Block in house.standing.values():  # it pops up floor by floor
			block.shiver = 0.2 + 0.12 * block.cell.y
		keep()
		return
	_build(i)


## The crane brings the house, part by part.
func _build(i: int) -> void:
	state = "build"
	hud.pad.let_go()
	game.machine.stick = Vector2.ZERO
	game.machine.held = false
	hud.set_building(true)
	blocks_view.prepare(game.lots[i].id)
	crane = SiteCrane.new()
	add_child(crane)
	crane.build(game.lots[i].id, Vector3(game.lots[i].at.x, 0, game.lots[i].at.y))
	crane.placed.connect(func(at: Vector3, good: bool) -> void:
		_shake = maxf(_shake, 0.35)
		Buzz.go(45)
		Sounds.play(self, "site_place", -4.0, 1.12 if good else 0.95)
		blocks_view.dust(at, 6, 1.4, Color("#f4f9ff"), 2.6)
		if good:
			Sounds.play(self, "golden_ready", -9.0, 1.0 + 0.12 * crane.good)
			Puff.burst(self, at + Vector3(0, 1.5, 0), 20, 180.0, 7.0, Color("#ffd23f"), 0.13))
	crane.finished.connect(func() -> void:
		var much := game.built(i, crane.good)
		view.show_new(i)
		view.boing(game.lots[i].at)
		crane.queue_free()
		crane = null
		state = "show"
		_show_at = Vector3(game.lots[i].at.x, 0, game.lots[i].at.y)
		_show_high = game.lots[i].house.size.y * SitePlans.CELL
		_show_time = 0.0
		hud._hand.hide()
		view.cheer(true)
		Sounds.play(self, "fireworks", -8.0)
		for k in 3:
			Puff.burst(self, Vector3(game.lots[i].at.x + (k - 1) * 3.0, 7.0, game.lots[i].at.y), 22, 180.0, 8.0, [Color("#ff5f6d"), Color("#ffd23f"), Color("#4fc3ff")][k], 0.14, 1.2)
		if much > 0:
			_refresh_orders())


## Once round the new house, then back to the machine.
func _showing(delta: float) -> void:
	if state != "show":
		return
	_show_time += delta
	if _show_time > 3.4:
		state = "work"
		hud.set_building(false)
		keep()


## The machine was set aside: the camera must not fly.
func _move_view() -> void:
	actor.frame(0.0)


# --- finds, the end ---

func _on_found(kind: String, at: Vector3) -> void:
	var bone := kind in SiteGame.BONES
	Sounds.play(self, "chest", -5.0)
	Buzz.go(60)
	_shake = maxf(_shake, 0.2)
	blocks_view.crumbs(at + Vector3(0, 0.5, 0), 14, Color("#a0673c"), 5.0)
	var one := SiteModel.make(kind)
	one.position = at
	add_child(one)
	var tween := one.create_tween()
	tween.tween_property(one, "position:y", 3.4, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(one, "scale", Vector3.ONE * 1.7, 0.7)
	tween.parallel().tween_property(one, "rotation:y", TAU, 0.7)
	tween.tween_callback(func() -> void: Puff.burst(self, one.position, 26, 180.0, 6.0, Color("#ffe27a"), 0.12, 1.0))
	tween.tween_property(one, "rotation:y", TAU * 2.0, 1.4)
	tween.tween_property(one, "scale", Vector3.ONE * 0.01, 0.35)
	tween.tween_callback(one.queue_free)
	view.cheer(true)
	if bone:
		Save.site.bones += 1
		view.new_bone()
		if int(Save.site.bones) % SiteGame.BONES.size() == 0:
			_on_coins(at, Catalog.SITE_DINO)
			hud.text("+%d" % Catalog.SITE_DINO, _screen(at + Vector3(0, 4, 0)))
		Save.save_game()


func _on_all_done() -> void:
	_on_coins(Vector3(game.machine.at.x, 3, game.machine.at.y), Catalog.SITE_COINS if not town else Catalog.SITE_TOWN if not own else Catalog.SITE_OWN * _own_houses.size())
	if town:
		hud.text("100%", get_viewport().get_visible_rect().size * Vector2(0.5, 0.4), Color("#4fe06a"), 170)
		_fireworks()
	var timer := get_tree().create_timer(3.2)
	timer.timeout.connect(func() -> void:
		if is_instance_valid(self) and is_inside_tree() and not _leaving and state == "work":
			Sounds.play(self, "fireworks", -6.0)
			view.cheer(true)
			_card())


func _card() -> void:
	var houses: Array[String] = []
	if own:
		hud.show_card(_own_paid, 0, _own_houses, true)
		return
	if town:
		for one: Array in SiteTowns.houses(game.number):
			houses.append(one[0])
	hud.show_card(int(Save.site.paid if town else Save.site.earned), int(Save.site.bones), houses)


## The town is flat: rockets over the whole place.
func _fireworks() -> void:
	for i in 9:
		var timer := get_tree().create_timer(0.2 + i * 0.28)
		timer.timeout.connect(func() -> void:
			if is_instance_valid(self) and is_inside_tree() and not _leaving:
				game.toys.starred.emit(Vector3(game.machine.at.x + randf_range(-9, 9), 1.0, game.machine.at.y - randf_range(5, 14))))


func next_site() -> void:
	if _leaving or not game.finished:
		return
	_leaving = true
	if own:  # the same once more
		Save.save_game()
		Game.go(Game.SITE)
		return
	if not town:
		game.keep_town()
	Save.site["town" if town else "number"] += 1
	Save.site["paid" if town else "earned"] = 0
	Save.save_game()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SiteGame.TOWN_FILE if town else SiteGame.FILE))
	Game.go(Game.SITE)


func _on_coins(at: Vector3, count: int) -> void:
	Save.add_coins(count)
	if own:
		_own_paid += count
	else:
		Save.site["paid" if town else "earned"] += count
	hud.fly(_screen(at), count)
	if _coin_calm <= 0.0:
		_coin_calm = 0.15
		Sounds.play(self, "coin", -9.0)
	if count >= 10:
		hud.text("+%d" % count, _screen(at + Vector3(0, 2, 0)))


func _screen(at: Vector3) -> Vector2:
	return camera.unproject_position(at) if not camera.is_position_behind(at) else Vector2(640, 200)


# --- every frame ---

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_landed_calm -= delta
	_coin_calm -= delta
	_break_calm -= delta
	_boom_calm -= delta
	_fuse_calm -= delta
	if _combo > 0:
		_combo_wait -= delta
		if _combo_wait <= 0.0:
			_pay_combo()
	_slow -= delta
	var m := game.machine
	if state == "work" and not still:
		var ahead := _ahead()  # up on the stick = away from the camera
		m.stick = _right_of(ahead) * hud.pad.stick.x - ahead * hud.pad.stick.y
		m.rise = _rise
		if hud.pad.looking and m.turns():
			m.look = PI + _turn
			m._since = 0.0
		m.held = hud.pad.held and putting == ""
	var slow := 0.45 if _slow > 0.0 else 1.0
	game.step(delta * slow)
	if crane:
		crane.frame(delta)
	if planner:
		planner.frame(delta)
		hud.show_plan(_screen(planner.middle()), planner.good)
	_showing(delta)
	ground_view.frame()
	blocks_view.frame(delta * slow)
	_putting(delta)
	toys_view.frame(delta * slow)
	water_view.frame(delta * slow)
	_wade(delta)
	actor.frame(delta)
	view.frame(delta)
	night.frame(delta)
	actor.dim(night.dark)
	_sounds(delta)
	if not still:
		_see(1.0 - exp(-4.5 * delta))
	_splash(delta)
	_draught(delta)
	if state == "work":
		_marks()
	_show_aim(delta)
	if hud.pad.visible and not Save.site.seen and not hud.pad.call_stick and not hud.pad.call_button:
		Save.site.seen = true
	_save_in -= delta
	if _save_in < 0.0:
		keep()


func _marks() -> void:
	var m := game.machine
	if Engine.get_process_frames() % 10 == 0:
		_refresh_orders()
	hud.show_next(game.finished and not hud.is_open())
	hud.has_toys = game.toys.all.any(func(toy: SiteToys.Toy) -> bool: return not SiteToys.is_decor(toy.kind))
	hud.has_decor = game.toys.all.any(func(toy: SiteToys.Toy) -> bool: return SiteToys.is_decor(toy.kind))
	if m.kind == "vacuum" and putting == "":
		hud.button("site_spit" if m.spits else "site_vacuum")
	if m.kind == "excavator" and putting == "":
		hud.button("site_tip" if m.load > 0.0 and m.act != "dig" else "site_excavator")
	var goal := view.arrow_place()
	if goal != Vector3.INF:
		var here := _screen(actor.position + Vector3(0, 1, 0))
		var there := _screen(goal)
		if camera.is_position_behind(goal):
			var off := Vector2(goal.x - actor.position.x, goal.z - actor.position.z)
			there = here + Vector2(off.dot(_right_of(_ahead())), -off.dot(_ahead())) * 40.0
		hud.point(here, there if not get_viewport().get_visible_rect().grow(-80).has_point(there) else Vector2.INF)
	else:
		hud.point(Vector2.ZERO, Vector2.INF)


func _sounds(delta: float) -> void:
	var m := game.machine
	var quick := 1.0 - exp(-6.0 * delta)
	_engine.volume_db = lerpf(_engine.volume_db, (-13.0 if absf(m.speed) > 0.5 or m.working else -19.0) if state == "work" else -40.0, quick)
	_engine.pitch_scale = lerpf(_engine.pitch_scale, 0.85 + absf(m.speed) * 0.05 + (0.18 if m.working else 0.0), quick)
	var spun := absf(angle_difference(_was_cab, m.cab + m.yaw)) / maxf(delta, 0.001)
	_was_cab = m.cab + m.yaw
	var loading := m.kind == "tank" and m.act == "load" and m.time > 0.3
	if loading and not _loading:
		Sounds.play(self, "site_reload", -11.0, randf_range(0.96, 1.06))
	_loading = loading
	for what in _work:
		var on := m.working and (what == "site_drill" and m.kind == "drill" or what == "site_pour" and m.kind == "mixer") or what == "site_spray" and m.jet > 0.3 \
				or what == "site_vacuum" and m.act == "suck" or what == "snow_roll" and m.kind == "snowball" and absf(m.speed) > 1.0
		if what == "site_turn":
			on = m.turns() and state == "work" and spun > 0.5 and m.act in ["", "load"]
		var player := _work[what]
		if on and not player.playing:
			player.play()
		player.volume_db = lerpf(player.volume_db, (-15.0 if what == "site_turn" else -11.0 if what == "snow_roll" else -6.0) if on else -60.0, quick * (1.0 if on else 0.6 if what != "site_spray" else 0.25))
		if not on and player.volume_db < -50.0:
			player.stop()
	if m.act != _act:
		if m.act in ["dig", "smash", "bite", "swing", "tip"]:
			Sounds.play(self, "site_arm", -14.0, randf_range(0.9, 1.15))
		_act = m.act


## The whole place from above / round the new house.
func _see_house(part: float) -> void:
	var goal := Vector3(0, 0, 1.5)
	var pitch := 1.12
	var far := 60.0
	var side := 0.0
	if state == "show":
		goal = _show_at + Vector3(0, _show_high * 0.45, 0)
		pitch = 0.34
		far = 15.0 + _show_high * 0.9
		side = 1.0 * sin(_show_time / 3.4 * TAU)
	elif state == "build" and crane:  # a little to and fro, so that it looks like a house and not like a picture
		goal = crane.position + Vector3(0, crane.top() * 0.5 + 1.2, 0)
		pitch = 0.30
		far = 17.0 + crane.top() * 0.9
		side = 0.16 * sin(Time.get_ticks_msec() * 0.0006)
	_look = _look.lerp(goal, part)
	_pitch = lerpf(_pitch, pitch, part)
	_far = lerpf(_far, far, part)
	_side = lerpf(_side, side, part)
	_beside = lerpf(_beside, 0.0, part)


## From behind and above. It turns only when the player turns it. Behind a house, or with the back to the fence, it looks down more steeply.
func _see(part: float) -> void:
	var m := game.machine
	var goal: Vector3
	_shown_turn = lerp_angle(_shown_turn, _turn if state == "work" else 0.0, minf(1.0, part * 3.5))
	var f := _ahead().rotated(_side)
	if state != "work":
		_see_house(part)
		_aim_camera(f)
		return
	var pitch := (0.56 if not m.turns() or m.kind in ["tank", "firetruck"] else 0.68) + (0.35 - _rise) * 0.42  # the place of the bucket has to be seen over the cab
	var far := 18.5 if not m.kind in ["tank", "firetruck", "magnet"] else 20.0
	var ahead := m.at + SiteMachine.way(m.facing()) * 2.6 + f * (2.4 if not m.kind in ["tank", "firetruck"] or not m.looks() else 4.5)
	goal = Vector3(ahead.x, 1.6 + maxf(0.0, m.high) * 0.7, ahead.y)
	far += absf(m.speed) * 0.13
	for lot in game.lots:
		var away := (lot.at - m.at).dot(f)
		var aside := absf((lot.at - m.at).cross(f))
		if away < 1.0 and away > -11.0 and aside < 6.0:
			if lot.house and not lot.house.done:
				pitch = 1.12
		elif lot.house and not lot.house.done and aside < 9.0 and away > 0.0 and away < 14.0:  # a tall house: up to its roof
			var tall := clampf(lot.house.size.y * SitePlans.CELL - 3.0, 0.0, 9.0)
			goal.y += tall * 0.42
			far += tall * 0.55
			pitch -= 0.06
	goal.x = clampf(goal.x, -SiteGround.HALF.x + 9.0, SiteGround.HALF.x - 9.0)
	goal.z = clampf(goal.z, -SiteGround.HALF.y - 3.0, SiteGround.HALF.y - 6.0)
	# no room behind: up instead
	var room := minf(((goal.x + 32.5) if f.x > 0.0 else (32.5 - goal.x)) / maxf(absf(f.x), 0.001), ((goal.z + 29.0) if f.y > 0.0 else (44.0 - goal.z)) / maxf(absf(f.y), 0.001))
	pitch = minf(maxf(pitch, acos(clampf(room / far, 0.2, 1.0))), 1.35)
	_look = _look.lerp(goal, part)
	_side = lerpf(_side, 0.0, part)
	_pitch = lerpf(_pitch, pitch, part * 0.6)
	_far = lerpf(_far, far, part * 0.6)
	if _slow > 0.0:  # a house comes down: nearer
		_far = lerpf(_far, far * 0.84, part * 1.2)
	# the boom of the magnet would hide what hangs on it, the cannon its water: seen a little from the side
	_beside = lerpf(_beside, float({"magnet": 5.2, "firetruck": 4.0, "robot": 5.0, "vacuum": 4.0, "snowball": 4.5}.get(m.kind, 0.0)) if state == "work" else 0.0, part * 0.6)
	_aim_camera(f)


func _aim_camera(f: Vector2) -> void:
	_shake = maxf(0.0, _shake - get_process_delta_time() * 1.8)
	var jolt := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * _shake * _shake * 0.4
	var aside := Vector3(-f.y, 0, f.x) * _beside
	camera.look_at_from_position(_look + aside + Vector3(-f.x * cos(_pitch), sin(_pitch), -f.y * cos(_pitch)) * _far + jolt, _look + jolt * 0.5, Vector3.UP)


# --- leaving ---

func keep() -> void:
	_save_in = 20.0
	if not _leaving and state == "work":
		game.save_site()
		Save.save_game()


func go_back() -> void:
	if hud.close_window():
		return
	if state == "plan":
		stop_plan()
		return
	if state != "work":
		return
	if putting != "":
		choose_toy("")
		return
	keep()
	Game.go(Game.ENCLOSURE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_node_ready():
		if not hud.is_open():  # a window hears it itself
			go_back()
	elif what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_CLOSE_REQUEST] and is_node_ready():
		keep()
