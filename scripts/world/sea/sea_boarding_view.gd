class_name SeaBoardingView
extends Node3D
## On the other ship, the picture: the captain flies over (out of a cannon from far away, on a rope from near), friends hop after, swords, splashes, the chest and
## the flag. Everything hangs on the other ship and moves with its waves; the rules are in sea_boarding.gd.

signal earned(count: int, at: Vector3)
signal word(key: String, color: Color, big: bool)
## won = their flag is ours, otherwise the player jumped back.
signal finished(won: bool)

const ROPE := 34.0
const FLIES := 1.7
const BACK := 1.1

var play: SeaBoarding
var voyage: SeaVoyage
var mine: SeaShipActor
var other: SeaShipActor
var world: SeaWorld
var crew: Array[String] = []
var robot := false
var eye := Vector3.ZERO
var aim := Vector3.ZERO
var lens := 60.0
## fly, play, back, over
var phase := "fly"
var _age := 0.0
var _look := Vector2.ZERO
var _by_rope := false
var _side := 1.0
var _hero: Penguin
var _pals: Array[Penguin] = []
var _swords: Array[Node3D] = []
var _from := Vector3.ZERO
var _from_eye := Vector3.ZERO
var _from_aim := Vector3.ZERO
var _ties: Array[MeshInstance3D] = []
var _swing: MeshInstance3D
var _chest: Node3D
var _flag: Node3D
var _balls: Array[Dictionary] = []
var _swims: Dictionary[int, Node3D] = {}
var _kick := 0.0
var _dodge := 0.0
## Jumps of the others that are still going on.
var _hops: Array[Tween] = []
var _hemp: StandardMaterial3D


func set_up(rules: SeaBoarding, trip: SeaVoyage, own: SeaShipActor, foe: SeaShipActor, sea: SeaWorld, sailors: Array[String], camera: Camera3D) -> void:
	play = rules
	voyage = trip
	mine = own
	other = foe
	world = sea
	crew = sailors
	var me := voyage.me
	var off := play.ship.at - me.at
	_by_rope = off.length() < ROPE
	_side = 1.0 if off.dot(me.left()) > 0.0 else -1.0
	if voyage.shore.off(_beside(_side), 20.0).far < 7.0 and voyage.shore.off(_beside(-_side), 20.0).far > 7.0:
		_side = -_side
	other.furled = true
	other.aside = _side
	_hemp = StandardMaterial3D.new()
	_hemp.albedo_color = Color("#c9a063")
	_from = (mine.captain().who as Node3D).global_position if _by_rope else mine.muzzle(0, _side > 0.0)
	_from_eye = camera.global_position
	_from_aim = _from
	_hero = _penguin(crew[0])
	_swords.append(_sword())
	for i in play.pals.size():
		var pal := _penguin(crew[i + 1])
		pal.hide()
		_pals.append(pal)
		_swords.append(_sword())
		_swords[-1].hide()
	_swords[0].hide()
	for i in 4:
		_ties.append(_line())
	_swing = _line()
	_swing.visible = _by_rope
	for one in other.mates:
		one.arm(true)
		one.act("guard")
	play.swung.connect(_on_swung)
	play.threw.connect(_on_threw)
	play.struck.connect(_on_struck)
	play.raised.connect(func(who: Dictionary) -> void:
		_mate(who).act("raise")
		Sounds.play(self, "sea_sail", -16.0, 1.7))
	play.woke.connect(_on_woke)
	play.climbed.connect(_on_climbed)
	play.beaten.connect(_on_beaten)
	play.opened.connect(_on_opened)
	play.done.connect(func() -> void:
		phase = "over"
		finished.emit(true))
	for foe_: Dictionary in play.foes:
		if foe_.kind == "captain":
			_mate(foe_).set_meta("size", 1.4)
	if _by_rope:
		Sounds.play(self, "sea_swing", -3.0)
		_hero.trick("overhead")
	else:
		Sounds.play(self, "sea_cannon", -2.0, 0.85)
		var way := (other.global_position - _from).normalized()
		Puff.burst(get_parent(), _from, 40, 40.0, 9.0, Color("#f4fbff"), 0.34, 1.1, (way + Vector3.UP * 0.6).normalized(), -2.0)
		_hero.stance = "swim"
		mine.rock(-_side, 1.3)
	Sounds.play(self, "sea_arrr", -5.0)
	_place(0.0)
	_camera(0.0)


func _penguin(species: String) -> Penguin:
	var who := Slide._penguin(species)
	who.adaptive = true
	var shape: Dictionary = Penguin.SHAPES[species]
	who.scale = Vector3.ONE * clampf(SeaShipActor.TALL / (float(shape.head_z) + float(shape.head)), 0.3, 1.45)
	other.model.add_child(who)
	return who


func _sword() -> Node3D:
	var node := SeaKit.light("sword")
	other.model.add_child(node)
	return node


func _line() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var thread := BoxMesh.new()
	thread.size = Vector3(0.09, 0.09, 1.0)
	thread.material = _hemp
	node.mesh = thread
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	node.hide()
	return node


static func _tie(node: Node3D, a: Vector3, b: Vector3) -> void:
	node.visible = a.distance_to(b) > 0.1
	if node.visible:
		node.global_position = (a + b) / 2.0
		node.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.98 else Vector3.RIGHT)
		node.scale = Vector3(1, 1, a.distance_to(b))


func _mate(who: Dictionary) -> SeaMate:
	return other.mates[int(who.index) % other.mates.size()]


## Where the other ship lies when both are tied together.
func _beside(side: float) -> Vector2:
	var me := voyage.me
	return me.at + me.left() * side * ((float(me.numbers.wide) + float(play.ship.numbers.wide)) * 0.5 + 1.8)


func _floor(at: Vector2) -> Vector3:
	return Vector3(at.x, play.deck.height(at), at.y)


# --- thumbs ---

func buttons() -> Array[String]:
	return (["sword", "wheel", "", "", ""] if phase == "play" and play.stage != "done" and not play.open else ["", "", "", "", ""]) as Array[String]


func calls() -> String:
	return "sword" if phase == "play" and play.stage == "fight" else ""


func press(what: String) -> void:
	if phase != "play":
		return
	if what == "sword":
		play.strike()
	elif what == "wheel" and not play.open:
		leave()


func leave() -> void:
	phase = "back"
	_age = 0.0
	_from = _hero.global_position
	Sounds.play(self, "sea_swing", -4.0)
	for who in _pals:
		who.hide()
	for node in _swords:
		node.hide()


func look(by: Vector2) -> void:
	_look.x -= by.x * 3.2
	_look.y = clampf(_look.y + by.y * 1.4, -0.5, 0.6)


func bars() -> Array[Dictionary]:
	var chief := play.captain()
	if phase != "play" or chief.is_empty() or not chief.has("awake") or chief.out:
		return []
	var full := SeaBoarding.CAPTAIN + roundf(2.0 * play.level)
	return [{"at": other.model.global_transform * (_floor(chief.at) + Vector3(0, 3.1, 0)), "part": 1.0 - float(chief.hits) / full, "mine": false}]


func marks() -> Array[Dictionary]:
	if phase == "play" and play.stage == "loot" and not play.open:
		return [{"kind": "treasure", "at": other.model.global_transform * (_floor(play.chest) + Vector3(0, 2.6, 0)), "chosen": false}]
	return []


# --- every frame ---

func move(delta: float, stick: Vector2) -> void:
	_age += delta
	_kick = maxf(0.0, _kick - delta * 3.0)
	var ship := play.ship
	# the other ship is pulled near
	var pull := 1.0 - exp(-2.6 * delta)
	ship.at = ship.at.lerp(_beside(_side), pull)
	ship.yaw = lerp_angle(ship.yaw, voyage.me.yaw, pull)
	ship.speed = 0.0
	ship.steer = 0.0
	ship.surf = 0.0
	match phase:
		"fly":
			if _age >= FLIES:
				_land()
		"play":
			var way := Vector2.ZERO
			if stick != Vector2.ZERO:
				var turn := PI + _look.x
				way = Vector2(sin(turn), cos(turn)) * -stick.y + Vector2(-cos(turn), sin(turn)) * stick.x
			if robot:
				way = play.clever(delta)
			play.step(delta, way)
		"back":
			if _age >= BACK:
				phase = "over"
				finished.emit(false)
				return
	if phase == "over":
		return
	_place(delta)
	_camera(delta)


func _land() -> void:
	phase = "play"
	_age = 0.0
	_hero.stance = "stand"
	_hero.rotation = Vector3(0, PI, 0)
	_hero.quack()
	_kick = 1.0
	Sounds.play(self, "hugs_chest_land", -5.0)
	Puff.burst(self, other.model.global_transform * _floor(play.hero.at), 26, 80.0, 5.0, Color("#f4fbff"), 0.16, 0.6)
	other.rock(-_side, 0.7)
	_swing.hide()
	_swords[0].show()
	word.emit("SEA_BOARD", Color("#ffb347"), true)
	Sounds.play(self, "sea_board", -7.0)
	for i in _pals.size():
		var who := _pals[i]
		var from := other.model.global_transform.affine_inverse() * (mine.crew[i + 1].who as Node3D).global_position
		var goal := _floor(play.pals[i].at)
		who.show()
		who.position = from
		who.set_meta("busy", true)
		var hop := who.create_tween()
		hop.tween_interval(0.25 + 0.3 * i)
		hop.tween_method(func(t: float) -> void: who.position = from.lerp(goal, t) + Vector3.UP * sin(t * PI) * 2.6, 0.0, 1.0, 0.7)
		hop.tween_callback(func() -> void:
			who.remove_meta("busy")
			who.quack()
			_swords[i + 1].show())


func _place(delta: float) -> void:
	var there := other.model.global_transform
	# ropes from rail to rail
	var tight := clampf(_age * 1.6, 0.0, 1.0) if phase == "fly" else 1.0
	for i in _ties.size():
		var z := (i - 1.5) * float(play.ship.numbers.long) * 0.16
		var a := mine.global_transform * Vector3(_side * float(voyage.me.numbers.wide) * 0.46, 2.6, z)
		var b := there * Vector3(-_side * float(play.ship.numbers.wide) * 0.42, 2.9, z * 0.9)
		_tie(_ties[i], a, a.lerp(b, tight))
	if phase == "fly" or phase == "back":
		var t := clampf(_age / (FLIES if phase == "fly" else BACK), 0.0, 1.0)
		var goal := there * _floor(play.hero.at) if phase == "fly" else (mine.global_transform * _helm())
		var rope := _by_rope or phase == "back"
		var at := _from.lerp(goal, smoothstep(0.0, 1.0, t) if rope else t)
		if rope:  # first up on the mast, then the swing
			at.y += 7.5 * sin(t * PI) * (0.55 + 0.45 * cos(t * TAU))
			var top := (_from + goal) / 2.0 + Vector3(0, 15.0, 0)
			_tie(_swing, top, at + Vector3.UP * 1.3)
		else:
			at.y += sin(t * PI) * (4.0 + _from.distance_to(goal) * 0.16)
		_hero.global_position = at
		var way := goal - _from
		_hero.global_rotation = Vector3((0.5 - t) * -1.4 if not rope else 0.4 * cos(t * PI), atan2(way.x, way.z), _age * 7.0 if not rope and t < 0.85 else 0.0)
		_hero.wings = 1.0
	else:
		_stand(_hero, play.hero, delta)
		_hold(_swords[0], _hero, play.hero)
		for i in _pals.size():
			if not _pals[i].has_meta("busy"):
				_stand(_pals[i], play.pals[i], delta)
				_hold(_swords[i + 1], _pals[i], play.pals[i])
	for foe: Dictionary in play.foes:
		_show_foe(foe, delta)
	for ball in _balls.duplicate():
		ball.time += delta
		var t: float = ball.time / SeaBoarding.FLY
		var node: Node3D = ball.node
		if t >= 1.0:
			_balls.erase(ball)
			node.queue_free()
			continue
		node.position = (ball.from as Vector3).lerp(_floor(ball.to.at) + Vector3.UP * 0.9, t) + Vector3.UP * sin(t * PI) * 0.8
	if is_instance_valid(_flag):
		_flag.rotation.y += delta * 0.6


func _helm() -> Vector3:
	var helm := mine.spots("helm")
	return Vector3(helm[0][0], helm[0][1], helm[0][2]) if not helm.is_empty() else Vector3(0, 1.5, 0)


func _stand(who: Penguin, one: Dictionary, delta: float) -> void:
	var goal := _floor(one.at)
	who.position = Vector3(goal.x, lerpf(who.position.y, goal.y, 1.0 - exp(-14.0 * delta)), goal.z)
	who.rotation = Vector3(0, lerp_angle(who.rotation.y, one.yaw, 1.0 - exp(-14.0 * delta)), 0)
	who.waddle = lerpf(who.waddle, one.goes, 1.0 - exp(-10.0 * delta))
	who.walked = one.get("walks", 0.0)
	who.wings = 0.0
	who.carry = lerpf(who.carry, 1.0 if one.down <= 0.0 else 0.0, 1.0 - exp(-10.0 * delta))
	who.eyes = "open" if one.down <= 0.0 else "sleepy"
	if one.down > 0.0:  # it sits down and sees stars
		who.rotation.x = -0.55 * minf(1.0, one.down * 5.0)


## The sword beside the penguin: up at the shoulder, then once across.
func _hold(sword: Node3D, who: Penguin, one: Dictionary) -> void:
	sword.visible = one.down <= 0.0 and play.stage == "fight"
	var t := 1.0 - float(one.swing) / SeaBoarding.SWING
	var turn := who.rotation.y
	var way := Vector3(sin(turn), 0, cos(turn))
	var side := Vector3(way.z, 0, -way.x)  # left
	if one.swing > 0.0:
		var a := lerpf(-1.9, 1.7, 1.0 - pow(1.0 - t, 2.5))
		var out := way * cos(a) + side * sin(a)
		sword.position = who.position + out * 0.62 + Vector3.UP * 0.72
		sword.basis = Basis(Vector3.UP, atan2(out.x, out.z)) * Basis(Vector3.RIGHT, PI * 0.5) * Basis.from_scale(Vector3.ONE * 1.15)
	else:
		sword.position = who.position + way * 0.42 - side * 0.50 + Vector3.UP * 0.62
		sword.basis = Basis(Vector3.UP, turn) * Basis(Vector3.RIGHT, 0.45) * Basis(Vector3.BACK, 0.18)


func _show_foe(foe: Dictionary, delta: float) -> void:
	var mate := _mate(foe)
	if foe.out:
		if _swims.has(foe.index):
			var ring := _swims[foe.index]
			var spot := other.model.global_transform * Vector3(mate.position.x, 0, mate.position.z)
			var high := SeaWaves.height(Vector2(spot.x, spot.z), world.clock) - spot.y
			mate.set_meta("floor", high - 0.55)
			ring.position = Vector3(mate.position.x, high + 0.1, mate.position.z)
			mate.rotation.y += delta * 0.8
		return
	if mate.has_meta("busy"):
		return
	var goal := _floor(foe.at)
	mate.position.x = goal.x
	mate.position.z = goal.z
	mate.set_meta("floor", lerpf(float(mate.get_meta("floor", goal.y)), goal.y, 1.0 - exp(-14.0 * delta)))
	mate.rotation = Vector3(-0.4 * minf(1.0, foe.down * 4.0), foe.yaw, 0)
	if foe.kind == "captain" and not foe.has("awake"):
		if mate.mood != "joy":
			mate.act("joy")
		var off: Vector2 = (play.hero.at as Vector2) - (foe.at as Vector2)
		mate.rotation.y = atan2(off.x, off.y)
	elif play.stage == "loot" and mate.mood != "sad":
		mate.act("sad")
		mate.arm(false)


# --- what happens ---

func _on_swung(who: Dictionary, at: Dictionary) -> void:
	if who.kind in ["mate", "captain"]:
		_mate(who).act("slash")
	var color := Color("#bfe9ff") if who.mine else Color("#ff9a8a")
	_arc(_floor(who.at) + Vector3.UP * 0.8, who.yaw, color, 1.5 if who.kind != "captain" else 2.0)
	if at.is_empty():
		Sounds.play(self, "throw", -12.0, randf_range(1.1, 1.3))


func _on_threw(at: Dictionary) -> void:
	var ball := SeaKit.light("snowball")
	ball.scale = Vector3.ONE * 0.5
	other.model.add_child(ball)
	_balls.append({"node": ball, "from": _hero.position + Vector3.UP * 1.0, "to": at, "time": 0.0})
	ball.position = _balls[-1].from
	Sounds.play(self, "hugs_throw", -8.0, randf_range(0.95, 1.1))


func _on_struck(who: Dictionary, last: bool) -> void:
	var at := other.model.global_transform * (_floor(who.at) + Vector3.UP * 1.0)
	if who.kind == "me":
		_hero.quack()
		_kick = 1.0
		Sounds.play(self, "hugs_smack", -7.0, 0.85)
		Puff.burst(self, at + Vector3.UP * 0.7, 12, 80.0, 3.5, Color("#ffe14d"), 0.10, 0.8)
		return
	if who.kind == "pal":
		Sounds.play(self, "hugs_smack", -14.0)
		return
	var near := 1.0 if play.row > 0 else 0.6
	Sounds.play(self, "sea_clack", -5.0 if near == 1.0 else -12.0, minf(0.9 + play.row * 0.035, 1.5) * randf_range(0.97, 1.03))
	Puff.burst(self, at, 11, 80.0, 5.5, Color("#fff2b0"), 0.08, 0.45)
	Puff.burst(self, at, 7, 80.0, 4.0, Color("#f7fcff"), 0.11, 0.5)
	_kick = maxf(_kick, 0.35)
	var mate := _mate(who)
	if not last:
		mate.act("dizzy")
		return
	_overboard(who, mate)


## Up in the air, head over heels, and into the water with a swimming ring.
func _overboard(who: Dictionary, mate: SeaMate) -> void:
	var from := _floor(who.at)
	var goal := Vector3((float(play.ship.numbers.wide) * 0.5 + 3.2) * (-_side if who.way.x == 0.0 else signf(who.way.x)), 0.0, from.z + float(who.way.y) * 3.0)
	if signf(goal.x) == -_side:  # not between the two ships
		goal.x = _side * absf(goal.x)
	who.way = Vector2(signf(goal.x), 0)
	mate.act("dizzy")
	mate.arm(false)
	mate.set_meta("busy", true)
	_kick = 1.0
	Buzz.go(30, 0.4)
	Sounds.play(self, "hugs_crit" if who.kind == "captain" else "hugs_smack", -5.0)
	Sounds.play(self, "sea_overboard", -4.0, randf_range(0.95, 1.1) if who.kind != "captain" else 0.8)
	var fly := mate.create_tween()
	_hops.append(fly)
	fly.tween_method(func(t: float) -> void:
		mate.position.x = lerpf(from.x, goal.x, t)
		mate.position.z = lerpf(from.z, goal.z, t)
		mate.set_meta("floor", lerpf(from.y, -0.6, t) + sin(t * PI) * 4.4)
		mate.rotation.x = -t * TAU * 2.0, 0.0, 1.0, 1.0)
	fly.tween_callback(func() -> void:
		mate.remove_meta("busy")
		mate.rotation = Vector3.ZERO
		mate.act("splash")
		var ring: Node3D = (load("res://assets/models/battle/gadget_swimring.glb") as PackedScene).instantiate()
		KartWorld.painted(ring)
		other.model.add_child(ring)
		ring.scale = Vector3.ONE * 1.5
		ring.position = Vector3(goal.x, 0.1, goal.z)
		_swims[who.index] = ring
		Puff.burst(self, other.model.global_transform * Vector3(goal.x, 0.3, goal.z), 40, 24.0, 8.0, Color("#eaffff"), 0.2, 1.0))


func _on_climbed(who: Dictionary) -> void:
	var mate := _mate(who)
	if _swims.has(who.index):
		_swims[who.index].queue_free()
		_swims.erase(who.index)
	var from := mate.position
	var goal := _floor(who.at)
	mate.set_meta("busy", true)
	mate.act("guard")
	Sounds.play(self, "splash", -12.0, 1.2)
	var hop := mate.create_tween()
	_hops.append(hop)
	hop.tween_method(func(t: float) -> void:
		mate.position.x = lerpf(from.x, goal.x, t)
		mate.position.z = lerpf(from.z, goal.z, t)
		mate.set_meta("floor", lerpf(from.y, goal.y, t) + sin(t * PI) * 2.0)
		mate.rotation = Vector3.ZERO, 0.0, 1.0, 0.6)
	hop.tween_callback(func() -> void:
		mate.remove_meta("busy")
		mate.arm(true))


func _on_woke(who: Dictionary) -> void:
	var mate := _mate(who)
	mate.act("guard")
	Sounds.play(self, "horn", -8.0, 0.85)
	word.emit("SEA_CAPTAIN", Color("#ff9a5a"), true)
	Puff.burst(self, other.model.global_transform * (_floor(who.at) + Vector3.UP), 24, 80.0, 5.0, Color("#ff9a5a"), 0.14, 0.7)


func _on_beaten() -> void:
	_hero.trick("overhead")
	for who in _pals:
		who.trick("hop")
	Sounds.play(self, "sea_hooray", -4.0)
	_chest = SeaKit.light("chest")
	other.model.add_child(_chest)
	var goal := _floor(play.chest)
	_chest.scale = Vector3.ONE * 0.95
	_chest.rotation.y = 0.0
	_chest.position = goal + Vector3.UP * 7.0
	var fall := _chest.create_tween()
	fall.tween_interval(0.7)
	fall.tween_property(_chest, "position", goal, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fall.tween_callback(func() -> void:
		Sounds.play(self, "hugs_chest_land", -4.0)
		_kick = 1.0
		Puff.burst(self, other.model.global_transform * goal, 30, 80.0, 5.0, Color("#ffd23c"), 0.14, 0.7))
	fall.tween_property(_chest, "scale", Vector3(1.1, 0.8, 1.1), 0.08)
	fall.tween_property(_chest, "scale", Vector3.ONE * 0.95, 0.3).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


func _on_opened(coins: int) -> void:
	Sounds.play(self, "chest", -3.0)
	Sounds.play(self, "battle_won", -6.0)
	_hero.trick("dance")
	for who in _pals:
		who.trick("dance")
	if is_instance_valid(_chest):
		var lid := _chest.find_child("Lid", true, false) as Node3D
		if lid:
			lid.create_tween().tween_property(lid, "rotation:x", lid.rotation.x - 1.7, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var at := other.model.global_transform * (_floor(play.chest) + Vector3.UP)
	for color: Color in [Color("#ffd23c"), Color("#fff2b0")]:
		Puff.burst(self, at, 30, 30.0, 8.5, color, 0.14, 1.3)
	earned.emit(coins, at)
	word.emit("SEA_FLAG", Color("#ffe14d"), true)
	_flag = SeaKit.light("trophy_" + play.ship.kind)  # the flag of this ship
	other.model.add_child(_flag)
	_flag.position = _floor(play.chest) + Vector3(0, 0.6, 0)
	_flag.scale = Vector3.ONE * 0.1
	var up := _flag.create_tween()
	up.tween_property(_flag, "scale", Vector3.ONE * 1.35, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	up.parallel().tween_property(_flag, "position:y", _flag.position.y + 1.0, 0.6)


## A bright sickle in front of somebody who swings a sword (in the metres of the other ship).
func _arc(at: Vector3, yaw: float, color: Color, wide: float) -> void:
	var node := MeshInstance3D.new()
	node.mesh = sickle(-1.5, 1.4, 0.55)
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.vertex_color_use_as_albedo = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.albedo_color = color
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	other.model.add_child(node)
	node.position = at
	node.rotation.y = yaw
	node.scale = Vector3.ONE * wide * 0.8
	var fade := node.create_tween()
	fade.tween_property(node, "scale", Vector3.ONE * wide * 1.15, 0.22)
	fade.parallel().tween_property(look, "albedo_color:a", 0.0, 0.22)
	fade.tween_callback(node.queue_free)


## A flat bow from angle a to b (0 = +z), one metre big, thin = where it begins.
static func sickle(a: float, b: float, thin: float) -> ArrayMesh:
	var points := PackedVector3Array()
	var colors := PackedColorArray()
	var order := PackedInt32Array()
	var n := 24
	for i in n + 1:
		var t := float(i) / n
		var at := lerpf(a, b, t)
		var full := b - a > 6.0
		var wide := 1.0 if full else sin(t * PI)
		for k in 2:
			var r := 1.0 if k == 0 else lerpf(1.0, thin, wide)
			points.append(Vector3(sin(at) * r, 0, cos(at) * r))
			colors.append(Color(1, 1, 1, 0.95 if k == 0 else 0.10))
		if i > 0:
			var c := i * 2
			order.append_array([c - 2, c - 1, c, c - 1, c + 1, c])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## The sailors go back to their places, dry again.
func clear() -> void:
	other.furled = false
	for hop in _hops:
		if hop.is_valid():
			hop.kill()
	other.aside = 0.0
	for i in other.mates.size():
		var mate := other.mates[i]
		var spot: Array = other.spots("crew")[i]
		mate.remove_meta("busy")
		mate.arm(false)
		mate.act("idle")
		mate.set_meta("size", 1.0)
		mate.set_meta("floor", float(spot[1]))
		mate.position = Vector3(spot[0], spot[1], spot[2])
		mate.rotation = Vector3(0, float(spot[3]) if spot.size() > 3 else 0.0, 0)
	for node: Node in ([_hero, _chest, _flag] as Array) + _pals + _swords + _swims.values() + _balls.map(func(one: Dictionary) -> Node: return one.node):
		if is_instance_valid(node):
			node.queue_free()
	_balls.clear()
	_swims.clear()


# --- the camera ---

## A mast between the camera and the captain? Then a bit to the side.
func _free_side() -> float:
	if phase != "play":
		return 0.0
	for by: float in [_dodge, 0.0, 0.4, -0.4, 0.75, -0.75]:
		var turn := PI + _look.x + by
		var back := Vector2(-sin(turn), -cos(turn))
		var free := true
		for k in 11:
			var at := Vector2(play.hero.at) + back * (0.8 + 0.5 * k)
			for side: float in [-0.3, 0.0, 0.3]:
				var spot := at + back.orthogonal() * side
				# a hole in the middle of the deck = a mast; beyond the rail there is only air
				if absf(spot.x) < 0.7 and play.deck.height(spot) <= SeaDeck.NO and play.deck.height(Vector2(1.3, spot.y)) > SeaDeck.NO:
					free = false
		if free:
			return by if by != _dodge else roundf(by / 0.05) * 0.05
	return _dodge



func _camera(delta: float) -> void:
	var there := other.model.global_transform
	_dodge = lerpf(_dodge, _free_side(), 1.0 - exp(-3.5 * delta))
	var turn := PI + _look.x + _dodge
	var way := Vector3(sin(turn), 0, cos(turn))
	var local := _hero.position if phase == "play" else _floor(play.hero.at)
	var from := local - way * 6.4 + Vector3(0, 4.6 + _look.y * 3.5, 0)
	from.y = maxf(from.y, play.deck.height(Vector2(from.x, from.z)) + 2.6)
	var eye_ := there * from
	var aim_ := there * (local + way * 1.9 + Vector3(0, 0.7, 0))
	lens = 58.0 + 3.0 * _kick
	if phase == "fly":
		var t := smoothstep(0.25, 1.0, _age / FLIES)
		eye = _from_eye.lerp(eye_, t)
		aim = _from_aim.lerp(_hero.global_position, smoothstep(0.0, 0.25, _age / FLIES)).lerp(aim_, smoothstep(0.7, 1.0, _age / FLIES))
		return
	if phase == "back":
		aim = _hero.global_position
		return
	eye = eye_
	aim = aim_
