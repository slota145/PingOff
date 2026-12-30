class_name SiteGame
extends RefCounted
## The rules of the building site without graphics: the ground, the old houses, the machine, what lies in the earth, and four orders of the penguins (knock down,
## build, dig a pool, find). Nothing can be lost, everything may be done in any order or not at all. When all orders are done the next site waits; there is always one.

signal house_falling(house: SiteBlocks.Ruin)
signal house_fallen(house: SiteBlocks.Ruin)
signal coins_came(at: Vector3, much: int)
signal found(kind: String, at: Vector3)
signal pool_ready
## which = knock, build, pool, find.
signal order_done(which: String)
signal all_done

const LOTS: Array[Vector2] = [Vector2(-19.5, -15), Vector2(0, -16.5), Vector2(19, -15), Vector2(18.5, 10)]
## The lot where an old house comes again and again.
const AGAIN := 3
const LOT := Vector2(9.0, 7.6)
## So many more houses the player may put wherever there is room; their lots come after the four.
const MORE := 6
const POOL := Vector2(-17, 9)
const POOL_WIDE := 4.2
const POOL_NEED := 15.0
const SILO := Vector2(27.5, -2)
const START := Vector2(0, 5)
const ORDERS: Array[String] = ["knock", "build", "pool", "find"]
const FINDS := 4
const TREASURES: Array[String] = ["chest", "crystals", "crown", "fossil"]
const BONES: Array[String] = ["skull", "ribs", "tail", "leg"]
const FILE := "user://site.dat"


class Lot:
	extends RefCounted
	var at := Vector2.ZERO
	## old, down, built, gone (a place of the player's own which is free again)
	var state := "old"
	var house: SiteBlocks.Ruin
	var old := ""
	var new := ""
	## For the orders: an old house was here and is gone / a new one has been built (they stay done if it is knocked down).
	var broke := false
	var made := false
	## Seconds since the house is down.
	var since := 0.0


class Find:
	extends RefCounted
	var kind := ""
	var at := Vector2.ZERO
	var deep := 1.0
	var done := false


var number := 0
var ground := SiteGround.new()
var blocks: SiteBlocks
var machine: SiteMachine
var toys: SiteToys
var water: SiteWater
var lots: Array[Lot] = []
var finds: Array[Find] = []
var pool := false
var pool_part := 0.0
var finished := false
var _crumbs := 0
var _measure := 0.0
var _again := 0


func _init(number_ := 0, bones := 0) -> void:
	number = number_
	blocks = SiteBlocks.new(ground)
	machine = SiteMachine.new(ground, blocks)
	machine.at = START
	toys = SiteToys.new(ground, blocks, machine)
	water = SiteWater.new(ground)
	machine.water = water
	blocks.water = water
	toys.water = water
	blocks.falling.connect(func(house: SiteBlocks.Ruin) -> void: house_falling.emit(house))
	blocks.fallen.connect(_on_fallen)
	machine.bitten.connect(func(block: SiteBlocks.Block) -> void: _crumb(block.at))
	machine.squashed.connect(func(block: SiteBlocks.Block) -> void: _crumb(block.at))
	var luck := RandomNumberGenerator.new()
	luck.seed = 77 + number * 13
	var old: Array = SitePlans.ORDER[number % SitePlans.ORDER.size()]
	var new: Array = SitePlans.NEW[number % SitePlans.NEW.size()]
	for i in LOTS.size():
		var lot := Lot.new()
		lot.at = LOTS[i]
		lot.old = old[i] if i != AGAIN else SitePlans.AGAIN[number % SitePlans.AGAIN.size()]
		lot.new = new[i] if i != AGAIN else ""
		ground.make_firm(Rect2(lot.at - LOT / 2.0, LOT))
		lots.append(lot)
	_again = number
	ground.make_firm(Rect2(SILO - Vector2(3.4, 4.0), Vector2(6.8, 8.0)))
	for side: Vector2 in [Vector2(-2.6, -2.2), Vector2(2.6, -2.2), Vector2(-2.6, 2.2), Vector2(2.6, 2.2)]:
		machine.walls.append(Rect2(SILO + side * Vector2(1.25, 1.0) - Vector2(0.3, 0.3), Vector2(0.6, 0.6)))
	for i in FINDS:
		var one := Find.new()
		one.kind = BONES[(bones + i) % BONES.size()] if i == 0 else TREASURES[(number + i * (1 + number % 2)) % TREASURES.size()]
		for turn in 200:
			one.at = Vector2(luck.randf_range(-24, 24), luck.randf_range(-8, 20))
			if _is_free(one.at, i):
				break
		one.deep = luck.randf_range(0.75, 1.0) + 0.12 * i
		finds.append(one)
	# paths of the site: earth where one drives, snow elsewhere
	for i in 34:
		var t := i / 33.0
		ground.paint(Vector2(lerpf(-29, 25, t), 0.5 + 2.6 * sin(t * 7.0)), 3.6, SiteGround.Look.EARTH, 0.85)
	for i in 12:
		ground.paint(Vector2(luck.randf_range(-26, 26), luck.randf_range(-10, 21)), luck.randf_range(2.0, 4.0), SiteGround.Look.EARTH, 0.7)
	for lot in lots:
		ground.paint(lot.at, 6.8, SiteGround.Look.EARTH, 0.6)
	ground.heap(Vector2(23.0, 19.5), 26.0, SiteGround.Look.SAND, 4.2)
	ground.heap(Vector2(-26.5, -4.0), 16.0, SiteGround.Look.SAND, 3.4)
	ground.heap(Vector2(6.0, 18.5), 12.0, SiteGround.Look.EARTH, 3.0)


func _is_free(at: Vector2, many: int) -> bool:
	if at.distance_to(POOL) < 6.5 or at.distance_to(START) < 5.0 or at.distance_to(Vector2(23, 19.5)) < 6.0 or at.distance_to(Vector2(6, 18.5)) < 4.5:
		return false
	for lot in lots:
		if lot.state != "gone" and Rect2(lot.at - LOT / 2.0, LOT).grow(1.8).has_point(at):
			return false
	if Rect2(SILO - Vector2(3.4, 4), Vector2(6.8, 8)).grow(1.5).has_point(at):
		return false
	for i in many:
		if finds[i].at.distance_to(at) < 8.0:
			return false
	return true


## Puts the old houses up; saved = what load_site() has read.
func open(saved := {}) -> void:
	if not saved.is_empty():
		_put_back(saved)
	for i in lots.size():
		var lot := lots[i]
		if lot.state == "old" and lot.house == null:
			lot.house = blocks.raise(lot.old, i, lot.at, number + i)
		elif lot.state == "built" and lot.house == null:
			lot.house = blocks.raise(lot.new, i, lot.at)


func step(delta: float) -> void:
	machine.step(delta)
	toys.step(delta)
	water.step(delta)
	blocks.step(delta)
	ground.settle()
	for lot in lots:
		if lot.state == "down":
			lot.since += delta
	if machine.kind == "truck" and machine.at.distance_to(SILO) < 2.6 and absf(machine.speed) < 5.0:
		machine.fill(delta * 6.0)
	for one in finds:
		if not one.done and ground.height(one.at) < -one.deep + 0.3:
			_dug_up(one)
	_measure -= delta
	if _measure <= 0.0 and not pool:
		_measure = 0.25
		pool_part = clampf(ground.hole(POOL, POOL_WIDE) / POOL_NEED, 0.0, 1.0)
		if pool_part >= 1.0:
			_fill_pool()


func _crumb(at: Vector3) -> void:
	_crumbs += 1
	if _crumbs % 3 == 0:
		coins_came.emit(at, 1)


# --- houses ---

func _on_fallen(house: SiteBlocks.Ruin) -> void:
	var lot := lots[house.lot]
	lot.state = "down"
	lot.since = 0.0
	var first := house.lot != AGAIN and not lot.broke
	lot.broke = true
	if not SitePlans.HOUSES.has(house.id):
		lot.new = _next_new(lot)
	coins_came.emit(Vector3(lot.at.x, 3.0, lot.at.y), (15 if first else 8) + roundi(house.total * (0.3 if first else 0.15)))
	house_fallen.emit(house)
	blocks.houses.erase(house)
	_check("knock")


## May something new be put here now?
func waits(i: int) -> bool:
	return lots[i].state == "down" and lots[i].since > 2.2


## What lies on the lot is cleared away.
func clear(i: int) -> void:
	for block in blocks.all.duplicate():
		if block.state != SiteBlocks.STAND and Rect2(lots[i].at - LOT / 2.0, LOT).grow(1.2).has_point(Vector2(block.at.x, block.at.z)):
			blocks.take(block, "cleared")
	var area := Rect2(lots[i].at - LOT / 2.0, LOT).grow(2.4)
	toys.clear_area(Rect2(lots[i].at - LOT / 2.0, LOT))
	if area.has_point(machine.at):  # the machine makes room
		machine.at = lots[i].at + Vector2(0, LOT.y / 2.0 + 3.6)
		machine.speed = 0.0


## What will be built where a new house has been knocked down: something else, and nothing that stands here already.
func _next_new(lot: Lot) -> String:
	var every := SitePlans.TOWN
	for i in range(1, every.size()):
		var id: String = every[(every.find(lot.new) + i) % every.size()]
		if not lots.any(func(other: Lot) -> bool: return other.new == id):
			return id
	return lot.new


## May a house stand here? Not on another one, the pool or the silo; a treasure moves on to another place (add_lot).
func has_room(at: Vector2) -> bool:
	var area := Rect2(at - LOT / 2.0, LOT)
	if absf(at.x) > SiteGround.HALF.x - LOT.x / 2.0 - 0.8 or absf(at.y) > SiteGround.HALF.y - LOT.y / 2.0 - 0.8:
		return false
	if lots.size() - LOTS.size() >= MORE and not lots.any(func(lot: Lot) -> bool: return lot.state == "gone"):
		return false
	for lot in lots:
		if lot.state != "gone" and area.intersects(Rect2(lot.at - LOT / 2.0, LOT)):
			return false
	if area.intersects(Rect2(POOL - Vector2.ONE * 5.4, Vector2.ONE * 10.8)) or area.intersects(Rect2(SILO - Vector2(3.4, 4.0), Vector2(6.8, 8.0))):
		return false
	return true


## A place for one more house. Returns its number (its state is down until built() is called).
func add_lot(id: String, at: Vector2, fresh := true) -> int:
	var i := -1
	for k in range(LOTS.size(), lots.size()):
		if lots[k].state == "gone":
			i = k
			break
	if i < 0:
		i = lots.size()
		lots.append(Lot.new())
	var lot := lots[i]
	lot.at = at
	lot.new = id
	lot.state = "down"
	lot.since = 9.0
	lot.house = null
	lot.broke = true
	lot.made = true
	ground.make_firm(Rect2(at - LOT / 2.0, LOT))
	if fresh:
		ground.paint(at, 5.6, SiteGround.Look.EARTH, 0.6)
		_move_finds()
	return i


## No house may stand on a treasure for ever: what has not been found yet hides somewhere else.
func _move_finds() -> void:
	for k in finds.size():
		var one := finds[k]
		if one.done or not lots.any(func(lot: Lot) -> bool: return lot.state != "gone" and Rect2(lot.at - LOT / 2.0, LOT).grow(0.8).has_point(one.at)):
			continue
		for turn in 300:
			var at := Vector2(randf_range(-26, 26), randf_range(-10, 22))
			if _is_free(at, 0) and finds.all(func(other: Find) -> bool: return other == one or other.at.distance_to(at) > 5.0) and ground.height(at) > -0.3:
				one.at = at
				break


## The place of the player's own is snow again.
func forget_lot(i: int) -> void:
	if i < LOTS.size() or lots[i].state != "down":
		return
	clear(i)
	lots[i].state = "gone"
	lots[i].house = null
	ground.make_firm(Rect2(lots[i].at - LOT / 2.0, LOT), false, false)


## The next old house on the lot in front.
func next_old() -> String:
	return SitePlans.AGAIN[(_again + 1) % SitePlans.AGAIN.size()]


func raise_again() -> SiteBlocks.Ruin:
	var lot := lots[AGAIN]
	clear(AGAIN)
	lot.old = next_old()
	_again += 1
	lot.state = "old"
	lot.house = blocks.raise(lot.old, AGAIN, lot.at, _again)
	return lot.house


## good = so many parts were put down exactly.
func built(i: int, good: int) -> int:
	var lot := lots[i]
	lot.state = "built"
	lot.house = blocks.raise(lot.new, i, lot.at)
	var much := 10 + good * 3 if lot.made else 25 + good * 5
	lot.made = true
	coins_came.emit(Vector3(lot.at.x, 4.0, lot.at.y), much)
	_check("build")
	return much


# --- the pool, treasures, orders ---

func _fill_pool() -> void:
	pool = true
	pool_part = 1.0
	_close_pool()
	coins_came.emit(Vector3(POOL.x, 1.5, POOL.y), 40)
	pool_ready.emit()
	_check("pool")


func _close_pool() -> void:
	ground.make_firm(Rect2(POOL - Vector2.ONE * 5.4, Vector2.ONE * 10.8), true, false)
	ground.basin(POOL, POOL_WIDE + 0.5, 1.9)
	water.close(POOL, POOL_WIDE + 1.0)
	machine.walls.append(Rect2(POOL - Vector2.ONE * (POOL_WIDE - 0.5), Vector2.ONE * (POOL_WIDE * 2.0 - 1.0)))
	if Rect2(POOL - Vector2.ONE * 5.0, Vector2.ONE * 10.0).has_point(machine.at):
		machine.at = POOL + Vector2(7.5, 0)


const WORTH: Dictionary[String, int] = {"chest": 30, "crown": 25, "crystals": 20, "fossil": 20}


func _dug_up(one: Find) -> void:
	one.done = true
	var at := Vector3(one.at.x, -one.deep, one.at.y)
	coins_came.emit(at + Vector3(0, 1.5, 0), WORTH.get(one.kind, 15))
	found.emit(one.kind, at)
	_check("find")


## How far an order is: [have, need].
func order(which: String) -> Array[float]:
	match which:
		"knock": return [float(lots.slice(0, AGAIN).filter(func(lot: Lot) -> bool: return lot.broke).size()), 3.0]
		"build": return [float(lots.slice(0, AGAIN).filter(func(lot: Lot) -> bool: return lot.made).size()), 3.0]
		"pool": return [pool_part, 1.0]
	return [float(finds.filter(func(one: Find) -> bool: return one.done).size()), float(FINDS)]


func _check(which: String) -> void:
	var now := order(which)
	if now[0] >= now[1]:
		order_done.emit(which)
	if not finished and ORDERS.all(func(one: String) -> bool: return order(one)[0] >= order(one)[1]):
		finished = true
		all_done.emit()


# --- the file: the site stays as it was left ---

func to_save() -> Dictionary:
	var out: Array = []
	for lot in lots:
		out.append({"state": lot.state, "old": lot.old, "new": lot.new, "broke": lot.broke, "made": lot.made, "at": lot.at, "cells": lot.house.standing.keys() if lot.state in ["old", "built"] and lot.house else [], "coat": lot.house.coat if lot.house else 0})
	return {"number": number, "ground": ground.to_bytes(), "lots": out, "pool": pool, "finds": finds.map(func(one: Find) -> bool: return one.done), "spots": finds.map(func(one: Find) -> Vector2: return one.at), "again": _again, "finished": finished,
		"at": machine.at, "toys": toys.to_save(), "water": water.to_save()}


func save_site() -> void:
	var file := FileAccess.open(FILE, FileAccess.WRITE)
	if file:
		file.store_var(to_save())


static func load_site(number_: int) -> Dictionary:
	if not FileAccess.file_exists(FILE):
		return {}
	var file := FileAccess.open(FILE, FileAccess.READ)
	if file == null or file.get_length() < 8:
		return {}
	var data: Variant = file.get_var()
	if data is Dictionary and data.get("number") is int and data.number == number_ and data.get("lots") is Array and data.lots.size() >= LOTS.size() and data.get("ground") is PackedByteArray and data.get("finds") is Array:
		return data
	return {}


func _put_back(saved: Dictionary) -> void:
	ground.from_bytes(saved.ground)
	pool = saved.get("pool") == true
	finished = saved.get("finished") == true
	_again = int(saved.get("again", number))
	if pool:
		pool_part = 1.0
		_close_pool()
	for i in mini(finds.size(), saved.finds.size()):
		finds[i].done = saved.finds[i] == true
		if saved.get("spots") is Array and saved.spots.size() > i and saved.spots[i] is Vector2:
			finds[i].at = saved.spots[i]
	for i in range(LOTS.size(), mini(saved.lots.size(), LOTS.size() + MORE)):
		var one: Variant = saved.lots[i]
		if one is Dictionary and one.get("at") is Vector2 and one.get("new") in SitePlans.TOWN and one.get("state") in ["down", "built"] and has_room(one.at):
			var k := add_lot(one.new, one.at, false)
			lots[k].state = one.state
			if one.state == "built":
				lots[k].house = blocks.raise(one.new, k, one.at, 0, one.get("cells") if one.get("cells") is Array else [])
	for i in LOTS.size():
		var one: Variant = saved.lots[i]
		if not one is Dictionary or not one.get("state") in ["old", "down", "built"]:
			continue
		var lot := lots[i]
		if SitePlans.HOUSES.has(one.get("old")):
			lot.old = one.old
		lot.state = one.state
		if i != AGAIN and one.get("new") in SitePlans.TOWN:
			lot.new = one.new
		lot.made = one.get("made", one.state == "built") == true
		lot.broke = one.get("broke", one.state != "old") == true
		if i == AGAIN and lot.state == "built":
			lot.state = "down"
		if lot.state == "down":
			lot.since = 1.0
		if lot.state != "down":
			var cells: Array = one.get("cells") if one.get("cells") is Array else []
			lot.house = blocks.raise(lot.old if lot.state == "old" else lot.new, i, lot.at, int(one.get("coat", 0)), cells)
	if saved.get("at") is Vector2:
		machine.at = saved.at
	toys.put_back(saved.get("toys"))
	water.put_back(saved.get("water"))
