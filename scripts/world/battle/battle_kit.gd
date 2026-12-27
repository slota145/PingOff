class_name BattleKit
extends RefCounted
## What only one penguin can do in the snowball battle: its throw and its star. Every penguin may have a file kits/<species>.gd that extends this
## one; an example with everything: kits/kaniek.gd. There is one kit for each penguin on the arena, so it may remember things.
##
## Constants a kit may have (all are optional; what is missing comes from the tables in battle_styles.gd and so on):
##   THROW and STAR: numbers, like one line of BattleStyles.ALL and BattleStyles.STARS. New keys: a block {"do": "own", ...} calls act() instead
##     of the ready blocks (with "at", "times", "every" as usual); a snowball with "own": true is moved by fly(); in STAR "aim" (line, fan, spot,
##     dash, around), "reach" (metres in which the computer uses it) and "long" (seconds the penguin is busy) replace the guesses.
##   LOOKS: new flying things, lines like in BattleMeshes.LOOKS; for "" as a model the mesh comes from mesh(look).
##   POOLS: look of a puddle -> Color. SPLATS: look -> [Color, clip or "", volume, pitch] where a snowball falls apart.
##   CLIPS: sounds used by effects.sound(). THROW_SOUND and STAR_SOUND: [clip, volume, pitch].
##   THROW_MOVE and STAR_MOVE: name of a movement from move() (THROW_MOVE "" = none, STAR_MOVE "trick:flap" = a trick every penguin knows).
##
## Two halves. The rules (battle, me: act, fly, touched, burst, step, fallen) also run without any picture in tools/battle_balance.gd, thousands of
## times: no nodes there. The pictures (field, actor, effects: ready, show, block, hidden) only look at the rules and never change them.
## Phone rule: a freed node closes the whole game. Add nodes to field in ready(), hide and show them, never free them.

var battle: BattleRound
var me: BattleFighter
## The pictures: a place for own nodes, the penguin of this kit, splashes and sounds.
var field: Node3D
var actor: BattleActor
## Everybody's pictures, in the order of battle.fighters.
var actors: Array[BattleActor] = []
var effects: BattleEffects


# --- the rules ---

## The round begins: everybody is there.
func begin() -> void:
	pass


## A block {"do": "own"}; turn = 0, 1, 2 if it has "times". me.show_way = the aimed way, me.show_far = metres.
func act(_block: Dictionary, _turn: int) -> void:
	pass


## A snowball with "own": true. Move it, call battle._touch(shot) and end it with battle._burst(shot) or battle._end(shot).
func fly(_shot: BattleShot, _delta: float) -> void:
	pass


## A snowball of this penguin has met who (after the damage). It may have fallen apart already.
func touched(_shot: BattleShot, _who: BattleFighter) -> void:
	pass


## A snowball of this penguin has fallen apart.
func burst(_shot: BattleShot) -> void:
	pass


## Every step of the round, also as a snowman.
func step(_delta: float) -> void:
	pass


## This penguin has become a snowman: whatever it began ends here.
func fallen() -> void:
	pass


# --- the pictures ---

## Make and hide everything needed later.
func ready() -> void:
	pass


## Every picture of a running round.
func show(_delta: float) -> void:
	pass


## A block of this penguin begins (again).
func block(_what: Dictionary, _at: Vector2) -> void:
	pass


## A movement for BattleMoves, see there.
static func move(_what: String) -> PenguinMove:
	return null


## The mesh of an own look, about as big as the radius in LOOKS; put together with BattleMeshes.put_together().
static func mesh(_look: String) -> Mesh:
	return null


# --- help ---

## A sound, quieter far from the player.
func sound(clip: String, volume := -8.0, pitch := 1.0, gap := 45, at := me.at) -> void:
	effects.sound(clip, volume - minf(9.0, at.distance_to(battle.fighters[0].at) * 0.7), pitch, gap)


## A model of assets/models/battle/ in the field, hidden.
func prop(id: String) -> Node3D:
	var node := BattleModel.make(id)
	node.hide()
	field.add_child(node)
	return node


## A mesh in the field, hidden and without a shadow.
func piece(what: Mesh, look: Material = null) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = what
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.hide()
	field.add_child(node)
	return node


## Is this penguin playing? Not as a snowman and not when the round is over: then no prop may be seen.
func on() -> bool:
	return battle != null and not battle.over and me.playing()


## The picture of anybody in the round (for a hop: actor_of(who).hop(0.4)).
func actor_of(who: BattleFighter) -> BattleActor:
	for node in actor.get_parent().get_children():
		var one := node as BattleActor
		if one and one.fighter == who:
			return one
	return actor


func enemies() -> Array[BattleFighter]:
	return battle.fighters.filter(func(who: BattleFighter) -> bool: return who.team != me.team and who.playing())


func friends() -> Array[BattleFighter]:
	return battle.fighters.filter(func(who: BattleFighter) -> bool: return who.team == me.team and who.playing())


## A constant of this kit, or other.
func own(what: String, other: Variant = null) -> Variant:
	return (get_script() as Script).get_script_constant_map().get(what, other)
