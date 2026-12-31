class_name SiteGame
extends RefCounted
## The rules of the building site without graphics: the ground, the old houses, the machine, what lies in the earth, and four orders of the penguins (knock down,
## build, dig a pool, find). Nothing can be lost, everything may be done in any order or not at all. When all orders are done the next site waits; there is always one.
## A house may stand anywhere; when it is down its place is free again. town = a finished town (site_towns.gd) that wants to be flattened, without orders.

signal house_falling(house: SiteBlocks.Ruin)
signal house_fallen(house: SiteBlocks.Ruin)
signal coins_came(at: Vector3, much: int)
signal found(kind: String, at: Vector3)
signal pool_ready
## which = knock, build, pool, find.
signal order_done(which: String)
signal all_done

## Where the old houses of a fresh site stand.
const RUINS: Array[Vector2] = [Vector2(-19.5, -15), Vector2(0, -16.5), Vector2(19, -15), Vector2(18.5, 10)]
const LOT := Vector2(9.0, 7.6)
## So many houses at once.
const MOST := 12
## The orders want so many knocked down and so many built.
const NEED := 3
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
const TOWN_FILE := "user://town.dat"
## The town of the last site, kept when a new site begins.
const KEPT_FILE := "user://mytown.dat"


class Lot:
	extends RefCounted
	var at := Vector2.ZERO
	## old, built, down (the rubble still settles), gone (snow again, the number is free for the next house)
	var state := "gone"
	var id := ""
	var house: SiteBlocks.Ruin
	## Seconds since the house is down.
	var since := 0.0

	func stands() -> bool:
		return state == "old" or state == "built"


class Find:
	extends RefCounted
	var kind := ""
	var at := Vector2.ZERO
	var deep := 1.0
	var done := false


var number := 0
var town := false
## A copy of the town the player has built: it is never saved, so the real one cannot be harmed.
var own := false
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
## Houses knocked down and built so far.
var knocked := 0
var raised := 0
## All blocks of the town, when it was whole.
var bulk := 0
var _crumbs := 0
var _measure := 0.0


func _init(number_ := 0, bones := 0, town_ := false, own_ := false) -> void:
	number = number_
	town = town_ or own_
	own = own_
	blocks = SiteBlocks.new(ground)
	machine = SiteMachine.new(ground, blocks)
	machine.at = START if not town else SiteTowns.START
	toys = SiteToys.new(ground, blocks, machine)
	water = SiteWater.new(ground)
	machine.water = water
	blocks.water = water
	toys.water = water
	blocks.falling.connect(func(house: SiteBlocks.Ruin) -> void: house_falling.emit(house))
	blocks.fallen.connect(_on_fallen)
	machine.bitten.connect(func(block: SiteBlocks.Block) -> void: _crumb(block.at))
	machine.squashed.connect(func(block: SiteBlocks.Block) -> void: _crumb(block.at))
	if own:  # everything comes with open()
		return
	if town:
		SiteTowns.streets(ground)
		for one: Array in SiteTowns.houses(number):
			_settle(one[0], one[1])
		return
	var luck := RandomNumberGenerator.new()
	luck.seed = 77 + number * 13
	var old: Array = SitePlans.ORDER[number % SitePlans.ORDER.size()]
	for i in RUINS.size():
		_settle(old[i] if i < old.size() else SitePlans.AGAIN[number % SitePlans.AGAIN.size()], RUINS[i])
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
		if lot.stands() and Rect2(lot.at - LOT / 2.0, LOT).grow(1.8).has_point(at):
			return false
	if Rect2(SILO - Vector2(3.4, 4), Vector2(6.8, 8)).grow(1.5).has_point(at):
		return false
	for i in many:
		if finds[i].at.distance_to(at) < 8.0:
			return false
	return true


## A house gets its place and its number (it is raised later). Numbers of houses that are gone are used again.
func _settle(id: String, at: Vector2) -> int:
	var i := -1
	for k in lots.size():
		if lots[k].state == "gone":
			i = k
			break
	if i < 0:
		i = lots.size()
		lots.append(Lot.new())
	var lot := lots[i]
	lot.at = at
	lot.id = id
	lot.state = "old" if SitePlans.HOUSES.has(id) else "built"
	lot.since = 0.0
	lot.house = null
	ground.make_firm(_area(at))
	return i


static func _area(at: Vector2) -> Rect2:
	return Rect2(at - LOT / 2.0, LOT)


## Puts the houses up; saved = what load_site() has read.
func open(saved := {}) -> void:
	if not saved.is_empty():
		_put_back(saved)
	elif town:
		for one: Array in SiteTowns.things(number):
			if toys.fits(one[0], one[1]):
				toys.add(one[0], one[1], one[2])
	for i in lots.size():
		var lot := lots[i]
		if lot.stands() and lot.house == null:
			lot.house = blocks.raise(lot.id, i, lot.at, number + i if lot.state == "old" else 0)
	if town and bulk == 0:
		for lot in lots:
			bulk += lot.house.total


func step(delta: float) -> void:
	machine.step(delta)
	toys.step(delta)
	water.step(delta)
	blocks.step(delta)
	ground.settle()
	for i in lots.size():
		if lots[i].state == "down":
			lots[i].since += delta
			if lots[i].since > 2.0:
				_free(i)
	if town:  # nobody drives to the silo here
		machine.fill(delta * 1.5)
		return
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
	knocked += 1
	var first := knocked <= NEED or town
	coins_came.emit(Vector3(lot.at.x, 3.0, lot.at.y), (15 if first else 8) + roundi(house.total * (0.3 if first and not town else 0.15)))
	house_fallen.emit(house)
	blocks.houses.erase(house)
	if not town:
		_check("knock")
	elif not finished and not lots.any(func(one: Lot) -> bool: return one.stands()):
		finished = true
		all_done.emit()


## Snow again: one may dig here, and build.
func _free(i: int) -> void:
	lots[i].state = "gone"
	lots[i].house = null
	ground.make_firm(_area(lots[i].at), false, false)


## How much of the town is flat, 0..1.
func flat() -> float:
	var left := 0
	for lot in lots:
		if lot.stands() and lot.house:
			left += lot.house.standing.size()
	return 1.0 - left / float(maxi(1, bulk))


## What lies on the place of a new house is cleared away, and the machine makes room.
func clear(i: int) -> void:
	for block in blocks.all.duplicate():
		if block.state != SiteBlocks.STAND and _area(lots[i].at).grow(1.2).has_point(Vector2(block.at.x, block.at.z)):
			blocks.take(block, "cleared")
	toys.clear_area(_area(lots[i].at))
	if _area(lots[i].at).grow(2.4).has_point(machine.at):
		machine.at = _way_out(lots[i].at)
		machine.speed = 0.0


## The nearest place beside a new house where the machine can stand.
func _way_out(at: Vector2) -> Vector2:
	var best := at + Vector2(0, LOT.y / 2.0 + 3.6)
	var least := INF
	for way: Vector2 in [Vector2(0, LOT.y / 2.0 + 3.6), Vector2(LOT.x / 2.0 + 3.6, 0), Vector2(-LOT.x / 2.0 - 3.6, 0), Vector2(0, -LOT.y / 2.0 - 3.6)]:
		var spot := at + way
		if absf(spot.x) > SiteGround.HALF.x - 2.6 or absf(spot.y) > SiteGround.HALF.y - 2.6:
			continue
		if lots.any(func(lot: Lot) -> bool: return lot.stands() and _area(lot.at).grow(1.8).has_point(spot)) or machine.walls.any(func(wall: Rect2) -> bool: return wall.grow(2.0).has_point(spot)):
			continue
		if spot.distance_to(machine.at) < least:
			least = spot.distance_to(machine.at)
			best = spot
	return best


func is_full() -> bool:
	return lots.filter(func(lot: Lot) -> bool: return lot.state != "gone").size() >= MOST


## May a house stand here? Not on another one, the pool or the silo; a treasure moves on to another place (add_lot).
func has_room(at: Vector2) -> bool:
	if absf(at.x) > SiteGround.HALF.x - LOT.x / 2.0 - 0.8 or absf(at.y) > SiteGround.HALF.y - LOT.y / 2.0 - 0.8 or is_full():
		return false
	return not taken().any(func(area: Rect2) -> bool: return area.intersects(_area(at)))


## Where no house can stand.
func taken() -> Array[Rect2]:
	var out: Array[Rect2] = []
	for lot in lots:
		if lot.state != "gone":
			out.append(_area(lot.at))
	if not town:
		out.append(Rect2(POOL - Vector2.ONE * 5.4, Vector2.ONE * 10.8))
		out.append(Rect2(SILO - Vector2(3.4, 4.0), Vector2(6.8, 8.0)))
	return out


## The nearest place with room, not further than far; INF = there is none.
func room_near(at: Vector2, far: float) -> Vector2:
	var start := at.snappedf(0.5)
	if is_full():
		return Vector2.INF
	if has_room(start):
		return start
	var best := Vector2.INF
	var least := far
	var step := 0.5 if far < 6.0 else 1.0
	var reach := ceili(far / step)
	for x in range(-reach, reach + 1):
		for y in range(-reach, reach + 1):
			var spot := start + Vector2(x, y) * step
			if spot.distance_to(at) < least and has_room(spot):
				least = spot.distance_to(at)
				best = spot
	return best


## A place for one more house. Returns its number; built() or raise_old() puts it there.
func add_lot(id: String, at: Vector2) -> int:
	var i := _settle(id, at)
	lots[i].state = "down"
	lots[i].since = -INF  # the crane works here
	ground.paint(at, 5.6, SiteGround.Look.EARTH, 0.6)
	clear(i)
	_move_finds()
	return i


## No house may stand on a treasure for ever: what has not been found yet hides somewhere else.
func _move_finds() -> void:
	for k in finds.size():
		var one := finds[k]
		if one.done or not lots.any(func(lot: Lot) -> bool: return lot.state != "gone" and _area(lot.at).grow(0.8).has_point(one.at)):
			continue
		for turn in 300:
			var at := Vector2(randf_range(-26, 26), randf_range(-10, 22))
			var under := lots.any(func(lot: Lot) -> bool: return lot.state != "gone" and _area(lot.at).grow(1.8).has_point(at))
			if not under and _is_free(at, 0) and finds.all(func(other: Find) -> bool: return other == one or other.at.distance_to(at) > 5.0) and ground.height(at) > -0.3:
				one.at = at
				break


## An old house pops up, to be knocked down.
func raise_old(i: int) -> SiteBlocks.Ruin:
	var lot := lots[i]
	lot.state = "old"
	lot.house = blocks.raise(lot.id, i, lot.at, randi() % 4)
	return lot.house


## good = so many parts were put down exactly.
func built(i: int, good: int) -> int:
	var lot := lots[i]
	lot.state = "built"
	lot.house = blocks.raise(lot.id, i, lot.at)
	raised += 1
	var much := 10 + good * 3 if raised > NEED else 25 + good * 5
	coins_came.emit(Vector3(lot.at.x, 4.0, lot.at.y), much)
	if not town:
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
		"knock": return [float(mini(knocked, NEED)), float(NEED)]
		"build": return [float(mini(raised, NEED)), float(NEED)]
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
		if lot.stands() and lot.house:
			out.append({"state": lot.state, "id": lot.id, "at": lot.at, "cells": lot.house.standing.keys(), "coat": lot.house.coat})
	return {"number": number, "ground": ground.to_bytes(), "lots": out, "pool": pool, "finds": finds.map(func(one: Find) -> bool: return one.done), "spots": finds.map(func(one: Find) -> Vector2: return one.at), "knocked": knocked, "raised": raised,
		"bulk": bulk, "finished": finished, "at": machine.at, "toys": toys.to_save(), "water": water.to_save()}


func save_site() -> void:
	if own:
		return
	var file := FileAccess.open(TOWN_FILE if town else FILE, FileAccess.WRITE)
	if file:
		file.store_var(to_save())


static func load_site(number_: int, town_ := false) -> Dictionary:
	var data := _read(TOWN_FILE if town_ else FILE)
	return data if not data.is_empty() and data.number == number_ else {}


static func _read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_length() < 8:
		return {}
	var data: Variant = file.get_var()
	if data is Dictionary and data.get("number") is int and data.get("lots") is Array and data.get("ground") is PackedByteArray and data.get("finds") is Array:
		return data
	return {}


## What the player has built, new again and whole: from this site, or from the last one if nothing has been built here yet. Empty = no house so far.
static func own_town() -> Dictionary:
	for path: String in [FILE, KEPT_FILE]:
		var data := _read(path)
		if data.is_empty() or not has_built(data):
			continue
		for key: String in ["finds", "spots"]:
			data[key] = []
		for key: String in ["bulk", "knocked", "raised"]:
			data[key] = 0
		data.finished = false
		for one: Variant in data.lots:
			if one is Dictionary:
				one.cells = []
		return data
	return {}


static func has_built(data: Dictionary) -> bool:
	return data.lots.any(func(one: Variant) -> bool: return one is Dictionary and one.get("state") == "built")


static func houses_of(data: Dictionary) -> int:
	return data.lots.filter(func(one: Variant) -> bool: return one is Dictionary and one.get("state") in ["old", "built"]).size() if not data.is_empty() else 0


## A new site begins: the town of this one is kept.
func keep_town() -> void:
	save_site()
	if has_built(to_save()):
		DirAccess.copy_absolute(ProjectSettings.globalize_path(FILE), ProjectSettings.globalize_path(KEPT_FILE))


func _put_back(saved: Dictionary) -> void:
	ground.from_bytes(saved.ground)
	pool = saved.get("pool") == true
	finished = saved.get("finished") == true
	bulk = maxi(0, int(saved.get("bulk", 0)))
	knocked = maxi(0, int(saved.get("knocked", _count(saved.lots, "broke"))))
	raised = maxi(0, int(saved.get("raised", _count(saved.lots, "made"))))
	if pool:
		pool_part = 1.0
		_close_pool()
	for i in mini(finds.size(), saved.finds.size()):
		finds[i].done = saved.finds[i] == true
		if saved.get("spots") is Array and saved.spots.size() > i and saved.spots[i] is Vector2:
			finds[i].at = saved.spots[i]
	for i in lots.size():
		_free(i)
	for i in saved.lots.size():
		var one: Variant = saved.lots[i]
		if not one is Dictionary or not one.get("state") in ["old", "built"]:
			continue
		var id: Variant = one.get("id", one.get("old") if one.state == "old" else one.get("new"))  # up to 0.64.0 every place had two houses
		var at: Variant = one.get("at", RUINS[mini(i, RUINS.size() - 1)])
		if not at is Vector2 or not id is String or not (id in SitePlans.TOWN or SitePlans.HOUSES.has(id)) or not has_room(at):
			continue
		var k := _settle(id, at)
		lots[k].house = blocks.raise(id, k, at, int(one.get("coat", 0)), one.get("cells") if one.get("cells") is Array else [])
	if saved.get("at") is Vector2:
		machine.at = saved.at
	toys.put_back(saved.get("toys"))
	water.put_back(saved.get("water"))


## Saves up to 0.64.0: the first three places counted for the orders.
static func _count(some: Array, what: String) -> int:
	return some.slice(0, NEED).filter(func(one: Variant) -> bool: return one is Dictionary and one.get(what) == true).size()
