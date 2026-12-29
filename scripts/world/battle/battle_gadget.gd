class_name BattleGadget
extends RefCounted
## The green button of the snowball battle: every penguin has one gadget of its own (gadgets/<species>.gd extends this; the picture on the button is
## assets/ui/gadget_<species>.png). It fills up by itself. Like a kit it has two halves: the rules (use, live, move, fallen) run without any
## picture, thousands of times in tools/battle_balance.gd; the pictures (ready, used, show) only look at them. Never free nodes, hide them.
##
## Constants a gadget may have: TIME seconds until it is full again; AIM "run" (where the penguin walks) or "enemy"; WHEN the computer uses it (see
## good()); SOUND [clip, volume, pitch]; COLOR and RING (metres) of the ring that runs out; TRICK a short movement; MODEL of its things, SIZE, MANY
## (how many at once); WEAR [model, height, forward, size] what the penguin has on as long as worn() is above zero; FREE = also when frozen.

## Something a gadget has put on the snow.
class Thing:
	var at: Vector2
	var velocity := Vector2.ZERO
	var radius := 1.0
	var team := 0
	var age := 0.0
	var left := 1.0
	var marks := 0
	var angle := 0.0
	var count := 0
	var who: BattleFighter

var battle: BattleRound
var me: BattleFighter
var charge := 1.0
var things: Array[Thing] = []
## The pictures, as in a kit.
var field: Node3D
var actor: BattleActor
var actors: Array[BattleActor] = []
var effects: BattleEffects
var _nodes: Array[Node3D] = []
var _worn: Node3D
var _worn_size := 0.0
var _pop: MeshInstance3D
var _pop_age := 9.0
var _pop_at := Vector2.ZERO
var _clock := 0.0


static func of(species: String) -> BattleGadget:
	return (load("res://scripts/world/battle/gadgets/%s.gd" % species) as GDScript).new()


static func picture(species: String) -> Texture2D:
	return load("res://assets/ui/gadget_%s.png" % species)


## A constant of this gadget, or other.
func own(what: String, other: Variant = null) -> Variant:
	return (get_script() as Script).get_script_constant_map().get(what, other)


func close() -> void:
	battle = null
	me = null
	for thing in things:
		thing.who = null
	things.clear()


# --- the rules ---

## Pressed. to = where it is aimed, in metres from the penguin. False: it is good for nothing now and stays full.
func use(_to: Vector2) -> bool:
	return false


func step(delta: float) -> void:
	charge = minf(1.0, charge + delta / float(own("TIME", 13.0)))
	for i in range(things.size() - 1, -1, -1):
		var thing := things[i]
		thing.age += delta
		thing.left -= delta
		if thing.left > 0.0:
			move(thing, delta)
		if thing.left <= 0.0:
			gone(thing)
			things.remove_at(i)
	live(delta)


## Every step for every thing on the snow. left = 0 ends it.
func move(_thing: Thing, _delta: float) -> void:
	pass


func gone(_thing: Thing) -> void:
	pass


## Every step of the round.
func live(_delta: float) -> void:
	pass


## The penguin has become a snowman.
func fallen() -> void:
	pass


## Should the computer press it now? enemy = the nearest one it sees, or null.
func good(enemy: BattleFighter) -> bool:
	var far := enemy.at.distance_to(me.at) if enemy else 99.0
	match own("WHEN", "fight"):
		"near":
			return far < 3.0
		"chase":
			return far > 2.5 and far < 7.0
		"hurt":
			return me.health < me.most * 0.7
		"danger":
			return far < 7.0 and me.rest < 2.0
	return far < me.reach + 1.0


func put(at: Vector2, seconds: float, radius: float, velocity := Vector2.ZERO) -> Thing:
	var thing := Thing.new()
	thing.at = at
	thing.left = seconds
	thing.radius = radius
	thing.velocity = velocity
	thing.team = me.team
	things.append(thing)
	return thing


## On the snow, away from walls.
func spot(to: Vector2, room := 0.5) -> Vector2:
	return battle.arena.keep(me.at + to, room)


func enemies(at: Vector2, radius: float) -> Array[BattleFighter]:
	var out: Array[BattleFighter] = []
	for who in battle.fighters:
		if who.team != me.team and who.playing() and who.under <= 0.0 and not who.flying() and who.leap <= 0.0 and who.at.distance_squared_to(at) < radius * radius:
			out.append(who)
	return out


func friends(at := Vector2.ZERO, radius := 99.0) -> Array[BattleFighter]:
	var out: Array[BattleFighter] = []
	for who in battle.fighters:
		if who.team == me.team and who.playing() and who.at.distance_squared_to(at) < radius * radius:
			out.append(who)
	return out


## Everybody of the others there is hit; more = slow, freeze ... as in a block.
func blast(at: Vector2, radius: float, damage: float, push: float, more := {}) -> int:
	var hit := enemies(at, radius)
	for who in hit:
		if not more.is_empty():
			battle._touch_with(who, more)
		battle._strike(who, damage, who.at - at if who.at.distance_squared_to(at) > 0.01 else me.facing, push, me, false)
	return hit.size()


func mend(who: BattleFighter, snow: float) -> bool:
	if who.health >= who.most:
		return false
	who.health = minf(who.most, who.health + snow)
	battle.healed.emit(who)
	return true


func dash(to: Vector2, seconds: float, fly: float, damage: float, push: float, more := {}) -> void:
	me.dash = seconds
	me.dash_way = to.normalized()
	me.dash_star = false
	me.dash_block = {"do": "dash", "gadget": true, "steer": true, "fly": fly, "seconds": seconds, "damage": damage, "push": push, "wide": 1.05}
	me.dash_block.merge(more)
	me.marks = 0


## Over the walls.
func jump(who: BattleFighter, to: Vector2, seconds: float) -> void:
	who.leap_from = who.at
	who.leap_to = battle.arena.keep(battle.arena.keep_in(who.at + to, 0.5), BattleFighter.RADIUS)
	who.leap_long = seconds
	who.leap = seconds
	who.safe = maxf(who.safe, seconds + 0.1)


## The snowballs of the others there are gone.
func swallow(at: Vector2, radius: float) -> int:
	var count := 0
	for shot in battle.shots:
		if shot.alive and shot.team != me.team and not shot.heavy and shot.way != BattleShot.ORBIT and shot.height < 1.9 and shot.at.distance_squared_to(at) < pow(radius + shot.radius, 2):
			shot.alive = false
			battle.splat.emit(shot, shot.radius)
			count += 1
	return count


## The computer runs away or comes to look; the player is only a little slower for a moment.
func scare(who: BattleFighter, from: Vector2, seconds: float) -> void:
	if who.safe > 0.0 or who.steady > 0.0:
		return
	if who.human:
		who.slow = maxf(who.slow, seconds * 0.7)
	else:
		who.scared = seconds
		who.scare_from = from


func lure(who: BattleFighter, to: Vector2, seconds: float) -> void:
	if who.safe > 0.0 or who.steady > 0.0:
		return
	if who.human:
		who.slow = maxf(who.slow, seconds * 0.5)
	else:
		who.lured = seconds
		who.lure_to = to


## A wall across the way: stops the snowballs of the others and the others, not the friends.
func block_way(thing: Thing, half: float, strong := true) -> int:
	var along := Vector2.from_angle(thing.angle)
	var out := along.orthogonal()
	var count := 0
	for shot in battle.shots:
		if shot.alive and shot.team != me.team and not shot.heavy and shot.way != BattleShot.ORBIT and shot.height < 1.7:
			var to := shot.at - thing.at
			if absf(to.dot(along)) < half and absf(to.dot(out)) < 0.35 + shot.radius:
				shot.alive = false
				battle.splat.emit(shot, shot.radius)
				count += 1
	for who in battle.fighters:
		if who.team != me.team and who.playing() and who.leap <= 0.0 and not who.flying():
			var to := who.at - thing.at
			var deep := to.dot(out)
			if absf(to.dot(along)) < half + 0.3 and absf(deep) < 0.75:
				if strong:
					who.at = battle.arena.keep(who.at + out * (signf(deep) * 0.75 - deep) * 0.5, BattleFighter.RADIUS)
				elif who.safe <= 0.0:
					who.slow = maxf(who.slow, 0.4)
	return count


# --- the pictures ---

## Makes everything needed later.
func ready() -> void:
	effects.learn([own("SOUND", ["power"])[0]] + own("CLIPS", []))
	if own("MODEL"):
		for i in int(own("MANY", 1)):
			_nodes.append(prop(own("MODEL")))
	if own("WEAR"):
		_worn = prop(own("WEAR")[0])
	_pop = MeshInstance3D.new()
	var card := QuadMesh.new()
	card.size = Vector2.ONE
	_pop.mesh = card
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_texture = picture(me.species)
	look.render_priority = 2
	_pop.material_override = look
	_pop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_pop.rotation.x = -Battle.PITCH
	_pop.hide()
	field.add_child(_pop)


## A model of assets/models/battle/ (with a folder in its name: of another game), hidden.
func prop(id: String) -> Node3D:
	var node := BattleModel.make(id)
	node.hide()
	field.add_child(node)
	return node


## The moment it is pressed: its picture jumps out of the penguin, a ring, a sound.
func used() -> void:
	_pop_age = 0.0
	_pop_at = me.at
	var color: Color = own("COLOR", Color("#7fe08a"))
	effects.ring(me.at, own("RING", 1.8), color, 0.45)
	effects.puff(Vector3(me.at.x, 0.7, me.at.y), color, 0.07, 3.6, 0.5)
	var clip: Array = own("SOUND", ["power", -9.0, 1.3])
	sound(clip[0], float(clip[1]) - (0.0 if me.index == 0 else 6.0), clip[2])
	var trick: String = own("TRICK", "")
	if trick != "" and me.dash <= 0.0:
		actor.penguin.trick(trick)


func sound(clip: String, volume := -8.0, pitch := 1.0, gap := 45, at := me.at) -> void:
	effects.sound(clip, volume - minf(9.0, at.distance_to(battle.fighters[0].at) * 0.7), pitch, gap)


## Seconds the penguin still has WEAR on.
func worn() -> float:
	return 0.0


func show(delta: float) -> void:
	_clock += delta
	var on := battle != null and not battle.over
	for i in _nodes.size():
		var shown := on and i < things.size()
		_nodes[i].visible = shown
		if shown:
			_nodes[i].position = Vector3(things[i].at.x, 0, things[i].at.y)
			_nodes[i].rotation = Vector3(0, -things[i].angle, 0)
			_nodes[i].scale = Vector3.ONE * KitBits.pop(things[i].age, things[i].left) * float(own("SIZE", 1.0))
			picture_of(_nodes[i], things[i], delta)
	if _worn:
		var how: Array = own("WEAR")
		var here := on and me.playing() and worn() > 0.0
		_worn_size = move_toward(_worn_size, 1.0 if here else 0.0, delta * 7.0)
		_worn.visible = on and me.playing() and _worn_size > 0.02 and (actor.visible or me.veil > 0.0)
		if _worn.visible:
			var ahead := Vector3(sin(actor._yaw), 0, cos(actor._yaw))
			_worn.position = Vector3(me.at.x, float(how[1]) + actor.penguin.position.y, me.at.y) + ahead * float(how[2])
			_worn.rotation = Vector3(0, actor._yaw, 0)
			_worn.scale = Vector3.ONE * maxf(0.02, _worn_size) * float(how[3]) * actor.grown
			picture_worn(_worn, delta)
	_pop_age += delta
	_pop.visible = on and _pop_age < 1.0 and (actor.visible or me.team == 0)
	if _pop.visible:
		var t := _pop_age
		if me.leap <= 0.0 and me.dash <= 0.0:
			_pop_at = me.at if _pop_at.distance_to(me.at) < 1.0 else _pop_at  # it does not hide the flight
		_pop.position = Vector3(_pop_at.x, 2.5 + 0.9 * (1.0 - pow(1.0 - minf(1.0, t * 1.6), 3.0)), _pop_at.y)
		_pop.scale = Vector3.ONE * 1.25 * KitBits.pop(t, 1.0 - t, 7.0)


## What else moves on a thing or on what the penguin wears.
func picture_of(_node: Node3D, _thing: Thing, _delta: float) -> void:
	pass


func picture_worn(_node: Node3D, _delta: float) -> void:
	pass


## Thing.angle for a model that looks where way goes, and for a wall across the way.
static func look_to(way: Vector2) -> float:
	return -atan2(way.x, way.y)
