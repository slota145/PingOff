class_name BattleDemo
extends RefCounted
## Shows again and again what the throw, the star or the gadget of a penguin does (battle.gd, state "show"; the text beside it: battle_about.gd).
## It directs a real round without any computer: puts everybody in place, presses the button at the right moment, lets rivals throw where
## something has to be stopped. Nothing here is counted or saved.

const KINDS: Array[String] = ["throw", "star", "gadget"]
## Where the penguin stands, and the others beside it: two friends, three rivals.
const PLACES: Array[Vector2] = [Vector2.ZERO, Vector2(-0.7, 1.7), Vector2(-1.5, -1.4), Vector2(3.7, 0.1), Vector2(3.4, -2.8), Vector2(4.6, 1.9)]
## Gadgets that want something flying at them, a walk, or throws after them.
const UNDER_FIRE: Array[String] = ["blue", "kacha", "hero", "ola", "rainbow", "knight", "rich", "banana", "wizard", "rockhopper", "propeller", "waldek", "fijap"]
const WALKS: Array[String] = ["gentoo", "ice", "firefighter", "king", "catfish", "diver", "adelie", "alchemist"]
const THROWS_AFTER: Array[String] = ["goofy", "viking", "vampire", "bottle", "lava"]

var battle: BattleRound
var me: BattleFighter
var kind := "throw"
## Seconds since this turn began, and how many turns there have been.
var age := 0.0
var turn := 0
var middle: Vector2
var _done := 0
var _long := 5.0


func _init(battle_: BattleRound, kind_: String) -> void:
	battle = battle_
	battle.bots.clear()
	me = battle.fighters[0]
	middle = battle.arena.keep(Vector2(-1.4, 2.6), 0.5)
	show(kind_)


func show(kind_: String) -> void:
	kind = kind_
	turn = 0
	_begin()


## The middle of what happens; it goes along with the penguin a little.
func look() -> Vector2:
	return middle + Vector2(1.9, 0.0) + (me.at - middle).limit_length(9.0) * 0.6


func home(who: BattleFighter) -> Vector2:
	var place := PLACES[who.index]
	if who.team == 1 and kind == "throw" and me.reach < 3.0:  # it hits only from very near
		place = place.normalized() * 1.9
	return battle.arena.keep(middle + place, BattleFighter.RADIUS)


## Everybody is fresh and back in place, nothing flies or lies about.
func _begin() -> void:
	age = 0.0
	_done = 0
	battle.time = 0.0
	battle.baits.clear()
	for shot in battle.shots:
		shot.alive = false
	for zone in battle.zones:
		zone.alive = false
	for one in battle.fishes:
		one.alive = false
	battle._next_fish = 99.0
	for who in battle.fighters:
		if who.kit:
			who.kit.fallen()
		who.gadget.fallen()
		who.gadget.things.clear()
		who.gadget.charge = 1.0
		who.forget()
		who.at = home(who)
		who.velocity = Vector2.ZERO
		who.push = Vector2.ZERO
		who.want = Vector2.ZERO
		who.facing = Vector2.LEFT if who.team == 1 else Vector2.RIGHT
		if who.snowman > 0.0:
			who.snowman = 0.0
			battle.woke.emit(who)
		who.health = who.most
		who.ammo = 3.0
		who.star = 0.0
		who.fish = 0
		who.golden = 0
		who.show = -1.0
		who.drawing = false
		who.draw = 0.0
		who.dash = 0.0
		who.leap = 0.0
		for passing: String in ["safe", "slow", "fast", "hidden", "frozen", "asleep", "slip", "hot", "cool", "guard", "dizzy", "sweep", "pause"]:
			who.set(passing, 0.0)
	_long = 5.0
	match kind:
		"star":
			me.star = 1.0
			me.golden = BattleFighter.GOLD if turn % 3 == 2 else 0  # every third one, as in a round
			_long = BattleStyles.seconds(me.species) + 4.2
			_hurt()
		"gadget":
			_long = 6.0
			_hurt()
			_set_the_stage()


## Friends and the penguin have lost a heart, so that one sees who gets well.
func _hurt() -> void:
	for i in 3:
		battle.fighters[i].health = battle.fighters[i].most * 0.5


func _set_the_stage() -> void:
	match me.species:
		"olek":
			me.star = 0.65
		"bottle":
			me.ammo = 0.4
		"ninja":
			me.at = battle.arena.keep(middle + Vector2(-0.6, 0), BattleFighter.RADIUS)
		"angel":
			battle._strike(battle.fighters[1], 99.0, Vector2.LEFT, 0.0, battle.fighters[3], false)
		"gold", "tofina":
			for to: Vector2 in [Vector2(2.6, 1.4), Vector2(1.4, -2.3), Vector2(0.6, 3.0)]:
				battle._jump_out(middle + to, battle.arena.keep(middle + to, 0.5), 0.2, 0.8)


func step(delta: float) -> void:
	age += delta
	if age >= _long:
		turn += 1
		_begin()
		return
	match kind:
		"throw":
			_throws([0.8, 2.0, 3.2])
		"star":
			if _once(0, 0.8):
				_use_star()
			elif _done > 0:  # what is steered by walking goes to the rivals
				var enemy := battle.target(me, 9.0)
				var busy := me.dash > 0.0 or me.show >= 0.0 or age < BattleStyles.seconds(me.species) + 1.0
				me.want = (enemy.at - me.at).limit_length(0.55) if enemy and busy and enemy.at.distance_to(me.at) > 1.6 else Vector2.ZERO
		"gadget":
			_gadget()
	# whoever has been pushed away comes back
	if kind == "throw":
		for who in battle.fighters.slice(3):
			var way: Vector2 = home(who) - who.at
			who.want = way.limit_length(0.6) if way.length() > 0.5 and who.rest > 0.8 else Vector2.ZERO


## True once, when it is time for number.
func _once(number: int, when: float) -> bool:
	if _done != number or age < when:
		return false
	_done += 1
	return true


func _throws(when: Array[float]) -> void:
	if _done >= when.size():
		return
	var enemy: BattleFighter = battle.fighters[3 + _done % 3] if battle.fighters[3 + _done % 3].playing() else battle.target(me, 9.0)
	if enemy == null:
		return
	var way := enemy.at - me.at
	if me.numbers.has("draw"):
		me.drawing = age > when[_done] - 0.7
		if me.drawing:
			me.facing = way.normalized()
	if _once(_done, when[_done]):
		me.drawing = false
		if float(me.numbers.range) < 5.5 and way.length() > me.reach:  # it is good from near only
			way = way.normalized() * me.reach
		me.ammo = 3.0
		if not battle.throw(me, way, way.length()):
			_done -= 1


func _use_star() -> void:
	var enemy := battle.fighters[3]
	var way := enemy.at - me.at
	if not battle.use_star(me, way, way.length()):
		_done -= 1


func _gadget() -> void:
	var id := me.species
	if id == "ninja" and _done == 0:  # it has to be somewhere else first
		me.want = Vector2(0.8, 0) if age > 0.4 and me.at.x < middle.x + 2.4 else Vector2.ZERO
	var when := 1.5 if id == "ninja" else 0.8
	if id in UNDER_FIRE and age > 1.15 and int((age - 1.15) / 0.55) != int((age - 1.15 - 0.017) / 0.55) and age < 3.8:
		var foe := battle.fighters[3 + int(age / 0.55) % 3]
		var goal := battle.bait(foe, 9.0)
		var way: Vector2 = (goal if goal != Vector2.INF else me.at) - foe.at
		foe.ammo = 3.0
		battle.throw(foe, way, way.length())
	if _once(0, when):
		var enemy := battle.fighters[3]
		if not battle.use_gadget(me, enemy.at - me.at):
			_done -= 1
		elif id == "angel":  # the friend comes back here, not at the start
			battle.fighters[1].at = home(battle.fighters[1])
		return
	if _done == 0:
		return
	if id in WALKS:
		var round := (age - when) * 1.5
		me.want = Vector2(cos(round), -sin(round)) if age < when + 4.2 else Vector2.ZERO
		if id in ["king", "firefighter"]:
			battle.fighters[1].want = Vector2(1, -0.5 if id == "king" and battle.fighters[1].at.y > me.at.y + 0.2 else 0.0) if age < when + 1.6 else Vector2.ZERO
	elif id == "chubby":
		var friend := battle.fighters[1]
		friend.want = (home(me) - friend.at).normalized() if age > when + 1.2 and friend.at.distance_to(home(me)) > 0.3 and _done == 1 else Vector2.ZERO
		if friend.leap > 0.0:
			_done = 2
	elif id in ["watermelon", "bee"]:  # somebody comes too near
		var foe := battle.fighters[3]
		foe.want = (me.at + Vector2(0.9, 0) - foe.at).limit_length(0.7) if age > when + 1.0 and age < when + 2.4 else Vector2.ZERO
	elif id == "olek" and _once(1, when + 1.1):
		_use_star()
	elif id in THROWS_AFTER and _done < 4 and _once(_done, when + 0.2 + 0.8 * _done):
		for who: BattleFighter in ([me, battle.fighters[1]] if id == "viking" else [me]):
			var way := battle.fighters[2 + mini(_done, 3)].at - who.at
			battle.throw(who, way, way.length())
