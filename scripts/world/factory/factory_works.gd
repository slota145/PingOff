class_name FactoryWorks
extends RefCounted
## The rules of the factory, without graphics: what stands where, belts, arms, machines, orders and stars.
## The one rule for the player: belts carry things and push them into what stands at their end; arms take them out.

signal built(thing: FactoryThing)
signal gone(thing: FactoryThing)
signal changed  # shapes of belts may be different now
signal made(thing: FactoryThing)
signal delivered(what: String, place: int)  # place of the order, -1 = to the store
signal order_done(place: int, coins: int)
signal order_came(place: int)
signal unlocked(what: Array[String])

const SPEED := 1.5
const GAP := 0.5
const SWING := 0.55
## The longest tunnel, from end to end.
const DIG := 6

var hall := 0
var size := Vector2i(12, 8)
var things: Array[FactoryThing] = []
var cells: Dictionary[Vector2i, FactoryThing] = {}
var plate: FactoryThing
var stars := 0
## Places for customers: {} = free, otherwise {what, need, have, coins, who}.
var orders: Array[Dictionary] = [{}, {}, {}]
var store: Dictionary[String, int] = {}
## How many inventions have ever been made here.
var made_all: Dictionary[String, int] = {}
var random := RandomNumberGenerator.new()
## Seconds until the next customer comes.
var calm := 1.0
## Who may come as a customer.
var guests: Array[String] = ["kaniek"]
var age := 0.0
var _number := 0
var _from_store := 0.0
## Deliveries of the last minutes: [when, what].
var _lately: Array[Array] = []


func _init(seed_ := 0) -> void:
	if seed_:
		random.seed = seed_
	else:
		random.randomize()


# --- building ---

## The first factory: fish go into cans, only a piece of the belt is missing.
func begin() -> void:
	open_hall(0)
	put("fish", Vector2i(0, 3))
	put("arm", Vector2i(2, 3), 0)
	put("can", Vector2i(6, 3))
	put("arm", Vector2i(8, 3), 0)
	put("belt", Vector2i(9, 3), 0)


func open_hall(which: int) -> void:
	var old := plate
	hall = which
	size = FactoryBook.HALLS[which].size
	if old:
		take(old)
	plate = null
	var at := Vector2i(size.x - 2, size.y / 2 - 1)
	for thing in things.duplicate():  # nothing may stand in the way of the plate
		for cell: Vector2i in thing.cells():
			if Rect2i(at, Vector2i(2, 2)).has_point(cell):
				take(thing)
				break
	plate = put("plate", at)


## Everything moves along when the hall grows, so that the end of the line meets the plate again.
func grow() -> void:
	var by := Vector2i(FactoryBook.HALLS[hall + 1].size) - size
	var down := by.y / 2
	var all := things.duplicate()
	take(plate)
	cells.clear()
	things.clear()
	plate = null
	hall += 1
	size = FactoryBook.HALLS[hall].size
	for thing: FactoryThing in all:
		if thing.role == "plate":
			continue
		thing.at += Vector2i(by.x, down)
		_place(thing)
	plate = put("plate", Vector2i(size.x - 2, size.y / 2 - 1))
	changed.emit()


func inside(at: Vector2i) -> bool:
	return Rect2i(Vector2i.ZERO, size).has_point(at)


func thing_at(at: Vector2i) -> FactoryThing:
	return cells.get(at)


func fits(kind: String, at: Vector2i, but: FactoryThing = null) -> bool:
	for y in FactoryBook.size_of(kind):
		for x in FactoryBook.size_of(kind):
			var cell := at + Vector2i(x, y)
			if not inside(cell) or cells.has(cell) and cells[cell] != but:
				return false
	return true


func _place(thing: FactoryThing) -> void:
	things.append(thing)
	for cell in thing.cells():
		cells[cell] = thing


## Builds something; null = there is no room.
func put(kind: String, at: Vector2i, way := 0, gives := "") -> FactoryThing:
	if not fits(kind, at):
		return null
	var thing := FactoryThing.new(kind, at, way, gives)
	_place(thing)
	built.emit(thing)
	changed.emit()
	return thing


func take(thing: FactoryThing) -> void:
	if not thing in things:
		return
	var other := partner(thing)
	things.erase(thing)
	for cell in thing.cells():
		if cells.get(cell) == thing:
			cells.erase(cell)
	gone.emit(thing)
	changed.emit()
	if other:  # both ends of a tunnel go together
		take(other)


## The other end of a tunnel, or null.
func partner(end: FactoryThing) -> FactoryThing:
	if not end.role in ["tunnel", "tunnel_out"]:
		return null
	var way := FactoryBook.WAYS[end.way] * (1 if end.role == "tunnel" else -1)
	for i in range(1, DIG + 1):
		var there := thing_at(end.at + way * i)
		if there and there.way == end.way and there.role in ["tunnel", "tunnel_out"]:
			return there if there.role != end.role else null
	return null


## The tunnel a finger going from the first to the last of these cells wants: [its beginning, its end, the way], [] = it cannot be there.
func tunnel_line(path: Array[Vector2i]) -> Array:
	if path.is_empty():
		return []
	var by := path[-1] - path[0]
	var way := (0 if by.x >= 0 else 2) if absi(by.x) >= absi(by.y) else (1 if by.y > 0 else 3)
	var from := path[0]
	var to := from + FactoryBook.WAYS[way] * clampi(maxi(absi(by.x), absi(by.y)), 2, DIG)
	for end: Vector2i in [from, to]:
		if not inside(end) or thing_at(end) and thing_at(end).role != "belt":
			return []
	for old in things:  # tunnels of the same way cannot lie in one another
		if old.role == "tunnel" and old.way == way:
			var end := partner(old)
			var mine := Rect2i(from, Vector2i.ONE).merge(Rect2i(to, Vector2i.ONE))
			if end and mine.intersects(Rect2i(old.at, Vector2i.ONE).merge(Rect2i(end.at, Vector2i.ONE))):
				return []
	return [from, to, way]


## Digs it; pay(price) says whether it can be paid.
func dig(path: Array[Vector2i], pay: Callable) -> bool:
	var plan_ := tunnel_line(path)
	if plan_.is_empty() or not pay.call(FactoryBook.KINDS.tunnel.price):
		return false
	for i in 2:
		if thing_at(plan_[i]):
			take(thing_at(plan_[i]))
		put(["tunnel", "tunnel_out"][i], plan_[i], plan_[2])
	return true


func move(thing: FactoryThing, to: Vector2i) -> bool:
	if thing.role in ["tunnel", "tunnel_out"] or not fits(thing.kind, to, thing):
		return false
	for cell in thing.cells():
		cells.erase(cell)
	thing.at = to
	for cell in thing.cells():
		cells[cell] = thing
	thing.load.clear()
	changed.emit()
	return true


func turn(thing: FactoryThing) -> void:
	if thing.role in ["tunnel", "tunnel_out"]:
		return
	thing.way = (thing.way + 1) % 4
	thing.load.clear()
	thing.swing = 0.0
	changed.emit()


## What an assembler makes from now on; the parts it has go away.
func choose(thing: FactoryThing, what: String) -> void:
	if thing.gives == what:
		return
	thing.gives = what
	thing.store.clear()
	thing.ready = 0
	thing.left = -1.0
	changed.emit()


## What drawing a line with the finger over these cells would build: [[kind, cell, way]], without prices. From a machine it begins with an arm,
## in the way of another belt it makes a bridge, and into whatever stands at the end the last belt points.
func line(path: Array[Vector2i]) -> Array[Array]:
	var out: Array[Array] = []
	if path.is_empty():
		return out
	var way := -1
	var start := thing_at(path[0])
	path = _tidy(path, start)
	var leaving := start != null and (start.makes() or start.role == "chest" or start.role == "arm")
	for i in path.size():
		var cell := path[i]
		var here := thing_at(cell)
		var next := FactoryBook.WAYS.find(path[i + 1] - cell) if i + 1 < path.size() else -1
		if here == null:
			if next < 0 and way < 0:
				next = 0  # a single tile
			if leaving and start.role != "arm" and way >= 0:
				out.append(["arm", cell, way])
				if next >= 0 and next != way:
					return out  # an arm cannot bend
			else:
				out.append(["belt", cell, next if next >= 0 else way])
			leaving = false
		elif here.role == "belt":
			if next >= 0:
				if way >= 0 and way == next and here.way % 2 != way % 2 and _straight(here):
					out.append(["bridge", cell, 0])
				else:
					out.append(["belt", cell, next])
			leaving = false
		elif here.role == "bridge" or here.role == "fork" or here.role == "tunnel_out" and i == 0:
			leaving = false
		elif not leaving or here != start:
			if out.is_empty() and here.role == "arm" and i > 0 and leaving:
				start = here
			else:
				return out
		if next >= 0:
			way = next
		elif i + 1 < path.size():
			return out  # a jump
	return out


## A finger seldom leaves a machine quite straight: the line begins where it last touched its side.
func _tidy(path: Array[Vector2i], start: FactoryThing) -> Array[Vector2i]:
	if start == null or start.size < 2:
		return path
	for i in range(path.size() - 1, 0, -1):
		for way in FactoryBook.WAYS:
			if thing_at(path[i] - way) == start and thing_at(path[i]) == null and (i + 1 == path.size() or path[i + 1] == path[i] + way):
				var out: Array[Vector2i] = [path[i] - way]
				out.append_array(path.slice(i))
				return out
	return path


func _straight(belt: FactoryThing) -> bool:
	return shape(belt) == 0


## Builds such a line. Returns what is new; pay(price) says whether it can be paid.
func draw(path: Array[Vector2i], pay: Callable) -> Array[FactoryThing]:
	var out: Array[FactoryThing] = []
	for step: Array in line(path):
		var old := thing_at(step[1])
		if old and old.kind == step[0] and old.role == "belt":
			if old.way != int(step[2]):
				old.way = step[2]
				changed.emit()
			continue
		if not pay.call(FactoryBook.KINDS[step[0]].price):
			break
		if old:
			take(old)
		out.append(put(step[0], step[1], step[2]))
	return out


## The best way for an arm in this place, or the given one.
func best_way(at: Vector2i, reach: int, now := 0) -> int:
	var best := now
	var most := 0
	for k in 4:
		var way := (now + k) % 4
		var from := thing_at(at - FactoryBook.WAYS[way] * reach)
		var to := thing_at(at + FactoryBook.WAYS[way] * reach)
		var good := 0
		if from and to and from != to:
			if from.makes() and from.gives != "":
				good = 6 if to.makes() and to.needs().has(from.gives) else 5 if to.role in ["belt", "plate", "chest", "fork"] else 0
				if to.role == "belt" and not from.needs().is_empty() and _stream(to.at).any(func(what: String) -> bool: return from.needs().has(what)) and not _fed(from):
					good = 1  # the belt brings what this machine needs: rather the other way round
			elif from.role in ["belt", "chest"] and to.makes():
				good = 2
				if _stream(from.at).any(func(what: String) -> bool: return to.needs().has(what)):
					good = 7 if not _fed(to) else 4
			elif from.role in ["belt", "chest"] and to.role in ["belt", "chest", "plate"]:
				good = 1
		if good > most:
			most = good
			best = way
	return best


## Does something bring this machine all it needs?
func _fed(machine: FactoryThing) -> bool:
	return machine.needs().keys().all(func(what: String) -> bool: return brings(machine, what))


## What may come along the belt to this place.
func _stream(at: Vector2i) -> Array[String]:
	var out: Array[String] = []
	var seen: Dictionary[Vector2i, bool] = {at: true}
	var open: Array[Vector2i] = [at]
	while not open.is_empty() and seen.size() < 300:
		var here: Vector2i = open.pop_back()
		var thing := thing_at(here)
		if thing == null:
			continue
		if thing.role == "chest":
			for what in thing.store:
				if not what in out:
					out.append(what)
		if thing.role == "tunnel_out":
			var end := partner(thing)
			if end and not seen.has(end.at):
				seen[end.at] = true
				open.append(end.at)
			continue
		for k in 4:
			if thing.role == "tunnel" and k != thing.way:
				continue  # only from behind
			var near := thing_at(here - FactoryBook.WAYS[k])
			if near and not seen.has(near.at) and (near.role in ["belt", "tunnel_out"] and near.way == k or near.role in ["fork", "bridge"]):
				seen[near.at] = true
				open.append(near.at)
		for arm in things:
			if arm.role == "arm" and target(arm) == thing and source(arm) and source(arm).makes() and not source(arm).gives in out:
				out.append(source(arm).gives)
	return out


func source(arm: FactoryThing) -> FactoryThing:
	return thing_at(arm.at - FactoryBook.WAYS[arm.way] * arm.reach)


func target(arm: FactoryThing) -> FactoryThing:
	return thing_at(arm.at + FactoryBook.WAYS[arm.way] * arm.reach)


## Does this thing bring goods into the cell next to it in this way?
func _leads(from: FactoryThing, way: int) -> bool:
	if from == null:
		return false
	if from.role in ["belt", "tunnel_out"]:
		return from.way == way
	if from.role == "fork":
		return true
	if from.role == "bridge":
		return _leads(thing_at(from.at - FactoryBook.WAYS[way]), way)
	return false


## 0 = straight, 1 = a bend to the right (seen along the belt), -1 = to the left.
func shape(belt: FactoryThing) -> int:
	if _leads(thing_at(belt.at - FactoryBook.WAYS[belt.way]), belt.way):
		return 0
	var right := _leads(thing_at(belt.at - FactoryBook.WAYS[(belt.way + 3) % 4]), (belt.way + 3) % 4)
	var left := _leads(thing_at(belt.at - FactoryBook.WAYS[(belt.way + 1) % 4]), (belt.way + 1) % 4)
	return 0 if right == left else 1 if right else -1


## Does the belt go on, or is this its end?
func goes_on(belt: FactoryThing) -> bool:
	var next := thing_at(belt.at + FactoryBook.WAYS[belt.way])
	return next != null and next.role != "arm" and not (next.role == "belt" and (next.way + 2) % 4 == belt.way)


# --- time ---

func step(delta: float) -> void:
	age += delta
	for thing in things:
		match thing.role:
			"belt":
				if not thing.load.is_empty():
					_roll(thing, delta)
			"fork":
				if not thing.load.is_empty():
					_fork(thing, delta)
			"bridge":
				if not thing.load.is_empty():
					_bridge(thing, delta)
			"tunnel":
				if not thing.load.is_empty():
					_dive(thing, delta)
			"arm":
				_swing(thing, delta)
			"maker", "lab":
				_work(thing, delta)
	_serve(delta)


func _roll(belt: FactoryThing, delta: float) -> void:
	var limit := 1.0
	var i := 0
	while i < belt.load.size():
		var piece := belt.load[i]
		piece[1] = minf(float(piece[1]) + SPEED * delta, maxf(limit, float(piece[1])))
		if i == 0 and float(piece[1]) >= 1.0:
			if _hand_over(piece[0], belt.at + FactoryBook.WAYS[belt.way], belt.way, piece[4]):
				belt.load.pop_front()
				continue
		limit = float(piece[1]) - GAP
		i += 1


## A thing leaves one tile and wants into the next.
func _hand_over(what: String, to: Vector2i, way: int, number: int) -> bool:
	var next := thing_at(to)
	if next == null:
		return false
	match next.role:
		"belt":
			if (next.way + 2) % 4 == way or not next.load.is_empty() and float(next.load[-1][1]) < GAP:
				return false
			next.load.append([what, 0.0, way, next.way, number])
			return true
		"fork":
			if next.load.size() >= 2 or not next.load.is_empty() and float(next.load[-1][1]) < GAP:
				return false
			next.load.append([what, 0.0, way, -1, number])
			return true
		"bridge":
			for piece in next.load:
				if int(piece[2]) % 2 == way % 2 and (int(piece[2]) != way or float(piece[1]) < GAP):
					return false
			next.load.append([what, 0.0, way, way, number])
			return true
		"tunnel":
			if next.way != way or not next.load.is_empty() and float(next.load[-1][1]) < GAP:
				return false
			next.load.append([what, 0.0, way, way, number])
			return true
	return _give(next, what)


## Things on their way under the floor: all of them belong to the beginning of the tunnel, 1 = one tile.
func _dive(end: FactoryThing, delta: float) -> void:
	var out := partner(end)
	var limit := 1.0 if out == null else 1.0 + absi(out.at.x - end.at.x) + absi(out.at.y - end.at.y)
	var i := 0
	while i < end.load.size():
		var piece := end.load[i]
		piece[1] = minf(float(piece[1]) + SPEED * delta, maxf(limit, float(piece[1])))
		if i == 0 and out and float(piece[1]) >= limit and _hand_over(piece[0], out.at + FactoryBook.WAYS[out.way], out.way, piece[4]):
			end.load.pop_front()
			limit = float(piece[1])
			continue
		limit = float(piece[1]) - GAP
		i += 1


## Puts a thing into a machine, a chest or on the plate.
func _give(thing: FactoryThing, what: String) -> bool:
	if not thing.wants(what):
		return false
	if thing.role == "plate":
		_deliver(what)
	else:
		thing.store[what] = thing.store.get(what, 0) + 1
	return true


func _fork(fork: FactoryThing, delta: float) -> void:
	var i := 0
	while i < fork.load.size():
		var piece := fork.load[i]
		var limit := 1.0 if i == 0 else float(fork.load[i - 1][1]) - GAP
		if int(piece[3]) < 0:
			limit = minf(limit, 0.5)
		piece[1] = minf(float(piece[1]) + SPEED * delta, maxf(limit, float(piece[1])))
		if int(piece[3]) < 0 and float(piece[1]) >= 0.5:
			for k in 4:  # every way in turn
				var way := (fork.turn + 1 + k) % 4
				if way != (int(piece[2]) + 2) % 4 and _free(fork.at + FactoryBook.WAYS[way], way, piece[0]):
					piece[3] = way
					fork.turn = way
					break
		if float(piece[1]) >= 1.0:
			if _hand_over(piece[0], fork.at + FactoryBook.WAYS[piece[3]], piece[3], piece[4]):
				fork.load.remove_at(i)
				continue
			if not _free(fork.at + FactoryBook.WAYS[piece[3]], piece[3], piece[0]) and thing_at(fork.at + FactoryBook.WAYS[piece[3]]) == null:
				piece[3] = -1  # that way is not there any more
				piece[1] = 0.5
		i += 1


func _free(to: Vector2i, way: int, what: String) -> bool:
	var next := thing_at(to)
	if next == null or next.role == "arm":
		return false
	if next.role == "belt":
		return (next.way + 2) % 4 != way and (next.load.is_empty() or float(next.load[-1][1]) >= GAP * 0.5)
	if next.role == "tunnel":
		return next.way == way and (next.load.is_empty() or float(next.load[-1][1]) >= GAP * 0.5)
	return next.role in ["fork", "bridge"] or next.wants(what)


func _bridge(bridge: FactoryThing, delta: float) -> void:
	var limit := [1.0, 1.0]
	var i := 0
	while i < bridge.load.size():
		var piece := bridge.load[i]
		var lane := int(piece[2]) % 2
		piece[1] = minf(float(piece[1]) + SPEED * delta, maxf(limit[lane], float(piece[1])))
		if float(piece[1]) >= 1.0 and limit[lane] >= 1.0 and _hand_over(piece[0], bridge.at + FactoryBook.WAYS[piece[2]], piece[2], piece[4]):
			bridge.load.remove_at(i)
			continue
		limit[lane] = float(piece[1]) - GAP
		i += 1


func _swing(arm: FactoryThing, delta: float) -> void:
	if arm.holds == "":
		if arm.swing > 0.0:
			arm.swing = maxf(0.0, arm.swing - delta / SWING)
			return
		var from := source(arm)
		var to := target(arm)
		if from and to and from != to:
			arm.holds = _pick(from, to)
		return
	if arm.swing < 1.0:
		arm.swing = minf(1.0, arm.swing + delta / SWING)
		return
	var there := target(arm)
	if there == null:
		return
	if there.role == "belt":
		if _lay(there, arm.holds):
			arm.holds = ""
	elif _give(there, arm.holds):
		arm.holds = ""


## Takes something the other side can use.
func _pick(from: FactoryThing, to: FactoryThing) -> String:
	var all_ways := to.role == "belt"
	if from.makes():
		if from.ready > 0 and (all_ways or to.wants(from.gives)):
			from.ready -= 1
			return from.gives
	elif from.role == "chest":
		for what in from.store:
			if from.store[what] > 0 and (all_ways or to.wants(what)):
				from.store[what] -= 1
				if from.store[what] == 0:
					from.store.erase(what)
				return what
	elif from.role == "belt":
		for i in from.load.size():
			if float(from.load[i][1]) > 0.15 and (all_ways or to.wants(from.load[i][0])):
				return from.load.pop_at(i)[0]
	return ""


## Puts a thing in the middle of a belt, if there is room.
func _lay(belt: FactoryThing, what: String) -> bool:
	var i := 0
	while i < belt.load.size() and float(belt.load[i][1]) > 0.5:
		i += 1
	if i > 0 and float(belt.load[i - 1][1]) < 0.5 + GAP * 0.8 or i < belt.load.size() and float(belt.load[i][1]) > 0.5 - GAP * 0.8:
		return false
	_number += 1
	belt.load.insert(i, [what, 0.5, belt.way, belt.way, _number])
	return true


func _work(machine: FactoryThing, delta: float) -> void:
	if machine.gives == "":
		return
	if machine.left >= 0.0:
		machine.left -= delta
		if machine.left < 0.0:
			machine.ready += 1
			if FactoryBook.INVENTIONS.has(machine.gives):
				made_all[machine.gives] = made_all.get(machine.gives, 0) + 1
			made.emit(machine)
	if machine.left < 0.0:
		if machine.ready < 3 and machine.lacks() == "":
			var need := machine.needs()
			for what: String in need:
				machine.store[what] -= int(need[what])
			machine.left = machine.time
			machine.idle = 0.0
		else:
			machine.idle += delta


# --- orders ---

## How many customers come at the same time.
func places() -> int:
	return 1 if stars < 5 else 2 if stars < 8 else FactoryBook.PLACES


func _serve(delta: float) -> void:
	calm -= delta
	if calm <= 0.0:
		var here := orders.filter(func(order: Dictionary) -> bool: return not order.is_empty()).size()
		if here < places():
			var free := orders.find({})
			orders[free] = _new_order()
			calm = 4.0 if stars < 5 else FactoryBook.CALM
			order_came.emit(free)
	_from_store -= delta
	if _from_store <= 0.0:  # what waits in the store goes to the customers one by one
		_from_store = 0.35
		for i in orders.size():
			var order := orders[i]
			if not order.is_empty() and store.get(order.what, 0) > 0 and int(order.have) < int(order.need):
				store[order.what] -= 1
				_fill(i)
				break


func _new_order() -> Dictionary:
	var what := ""
	var need := 0
	if stars < FactoryBook.FIRST.size():
		what = FactoryBook.FIRST[stars][0]
		need = FactoryBook.FIRST[stars][1]
	else:
		var all := FactoryBook.wanted(stars).filter(func(one: String) -> bool: return not orders.any(func(order: Dictionary) -> bool: return order.get("what", "") == one))
		var special := all.filter(func(one: String) -> bool: return FactoryBook.INVENTIONS.has(one))
		var fresh := special.filter(func(one: String) -> bool: return not made_all.has(one))
		if not fresh.is_empty() and random.randf() < 0.6:
			what = fresh[0]  # something new to build
			need = 1
		elif not special.is_empty() and random.randf() < 0.55:
			what = special[random.randi() % special.size()]
			need = random.randi_range(1, 2 + mini(stars / 12, 3))
		else:
			what = all[random.randi() % all.size()]
			need = random.randi_range(3, 5 + mini(stars / 6, 4)) if not FactoryBook.INVENTIONS.has(what) else 2
	return {"what": what, "need": need, "have": 0, "coins": FactoryBook.GIFT if stars < FactoryBook.FIRST.size() else mini(FactoryBook.TIP + need * FactoryBook.WORTH[what], FactoryBook.MOST), "who": guests[random.randi() % guests.size()]}


func _deliver(what: String) -> void:
	_lately.append([age, what])
	while not _lately.is_empty() and age - float(_lately[0][0]) > 120.0:
		_lately.pop_front()
	for i in orders.size():
		var order := orders[i]
		if not order.is_empty() and order.what == what and int(order.have) < int(order.need):
			_fill(i)
			return
	store[what] = mini(store.get(what, 0) + 1, FactoryBook.STORE)
	delivered.emit(what, -1)


func _fill(i: int) -> void:
	var order := orders[i]
	order.have = int(order.have) + 1
	delivered.emit(order.what, i)
	if int(order.have) >= int(order.need):
		orders[i] = {}
		stars += 1
		calm = maxf(calm, 3.0)
		order_done.emit(i, int(order.coins))
		var news := FactoryBook.news(stars)
		if not news.is_empty():
			unlocked.emit(news)


## A machine for this thing, or null.
func maker(what: String) -> FactoryThing:
	for thing in things:
		if thing.makes() and thing.gives == what:
			return thing
	return null


## The belt that is missing at the very beginning: from and to, or nothing.
func missing_belt() -> Array[Vector2i]:
	if stars > 0 or not thing_at(Vector2i(2, 3)) or not thing_at(Vector2i(6, 3)) or thing_at(Vector2i(2, 3)).kind != "arm" or thing_at(Vector2i(6, 3)).kind != "can":
		return []
	for x in range(3, 6):
		var here := thing_at(Vector2i(x, 3))
		if here == null:
			return [Vector2i(2, 3), Vector2i(6, 3)]
		if here.role != "belt" or here.way != 0:
			return []
	return []


# --- advice ---

## What is missing for this order: {} = nothing, {do: "build", what: kind}, {do: "choose", thing, what} or {do: "link", path: cells the finger goes along}.
func advice(what: String) -> Dictionary:
	var gap := missing_belt()
	if not gap.is_empty():
		var path: Array[Vector2i] = []
		for x in range(gap[0].x + 1, gap[1].x + 1):
			path.append(Vector2i(x, gap[0].y))
		return {"do": "link", "path": path}
	return _fix(what, plate, 0)


func _fix(what: String, goal: FactoryThing, deep: int) -> Dictionary:
	if deep > 6:
		return {}
	var there := brings(goal, what)
	var from: FactoryThing = null
	var idle_lab: FactoryThing = null
	for thing in things:
		if thing.role == "lab" and thing.gives == "":
			idle_lab = thing
		if thing.makes() and thing.gives == what and (from == null or there and not free_end(thing) or not there and free_end(thing)):
			from = thing
	if from == null and there:
		return {}  # out of a chest
	if from == null or not there and not free_end(from) and FactoryBook.is_source(from.kind):
		if FactoryBook.INVENTIONS.has(what) and idle_lab:
			return {"do": "choose", "thing": idle_lab, "what": what}
		return {"do": "build", "what": FactoryBook.maker_of(what)}
	if from.role == "lab" and not there:  # its way out first, before the many ways in close it
		var out := way_between(from, goal)
		if not out.is_empty():
			return {"do": "link", "path": out}
	for part: String in from.needs():
		var first := _fix(part, from, deep + 1)
		if not first.is_empty():
			return first
	if there:
		return {}
	var path := way_between(from, goal)
	return {} if path.is_empty() else {"do": "link", "path": path}


## The next step for one machine: what it still needs, then where its things should go.
func advice_for(machine: FactoryThing) -> Dictionary:
	if machine.role == "lab" and machine.gives == "":
		return {"do": "choose", "thing": machine, "what": ""}
	for part: String in machine.needs():
		var first := _fix(part, machine, 1)
		if not first.is_empty():
			return first
	if machine.makes() and free_end(machine):
		var goal := plate
		for thing in things:
			if thing.needs().has(machine.gives) and not brings(thing, machine.gives):
				goal = thing
				break
		if goal == plate and not orders.any(func(order: Dictionary) -> bool: return order.get("what", "") == machine.gives):
			for what in FactoryBook.RECIPES:  # nobody wants it as it is: something else is made of it
				var kind := FactoryBook.maker_of(what)
				if (FactoryBook.RECIPES[what] as Dictionary).has(machine.gives) and maker(what) == null and FactoryBook.open(kind, stars) and stars >= int(FactoryBook.INVENTIONS.get(what, 0)):
					if kind == "lab":
						for thing in things:
							if thing.role == "lab" and thing.gives == "":
								return {"do": "choose", "thing": thing, "what": what}
					return {"do": "build", "what": kind}
			if not FactoryBook.WORTH.has(machine.gives):
				return {}
		var path := way_between(machine, goal)
		if not path.is_empty():
			return {"do": "link", "path": path}
	return {}


## Everything this thing takes, for the list on the screen: rows of {steps: [{what, kind, state}], count}. state: 0 = there is no such machine,
## 1 = it stands, but nothing carries its things on, 2 = done. Each step brings its things to the next, the last row is what is wanted.
func plan(what: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if FactoryBook.INVENTIONS.has(what):
		for part: String in FactoryBook.RECIPES[what]:
			out.append({"steps": _steps(part, what), "count": int(FactoryBook.RECIPES[what][part])})
		out.append({"steps": [_step_of(what, "")], "count": 1})
	else:
		out.append({"steps": _steps(what, ""), "count": 1})
	return out


func _steps(what: String, goal: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = [_step_of(what, goal)]
	var parts: Dictionary = FactoryBook.RECIPES[what]
	while not parts.is_empty():
		var part: String = parts.keys()[0]
		out.push_front(_step_of(part, out[0].what))
		parts = FactoryBook.RECIPES[part]
	return out


func _step_of(what: String, goal: String) -> Dictionary:
	var state := 0
	for thing in things:
		if thing.makes() and thing.gives == what or thing.role == "lab" and thing.gives == "" and FactoryBook.INVENTIONS.has(what):
			state = maxi(state, 1)
		if (thing.gives == goal and thing.makes() if goal != "" else thing.role == "plate") and brings(thing, what):
			state = 2
	return {"what": what, "kind": FactoryBook.maker_of(what), "state": state}


## Nobody takes anything out of this machine yet.
func free_end(machine: FactoryThing) -> bool:
	return not things.any(func(arm: FactoryThing) -> bool: return arm.role == "arm" and source(arm) == machine)


## Does some belt or arm bring this into the thing?
func brings(goal: FactoryThing, what: String) -> bool:
	for thing in things:
		if thing.role == "arm" and target(thing) == goal:
			var from := source(thing)
			if from and (from.gives == what if from.makes() else what in _stream(from.at)):
				return true
		elif thing.role in ["belt", "tunnel_out"] and thing_at(thing.at + FactoryBook.WAYS[thing.way]) == goal and what in _stream(thing.at):
			return true
		elif thing.role == "fork" and FactoryBook.WAYS.any(func(way: Vector2i) -> bool: return thing_at(thing.at + way) == goal) and what in _stream(thing.at):
			return true
	return false


## A short way for the finger over free tiles from one machine to another thing (the first tile is an arm, so the way begins straight).
## It keeps away from machines, so that there stays room for other belts.
func way_between(from: FactoryThing, to: FactoryThing) -> Array[Vector2i]:
	var before: Dictionary[Vector2i, Vector2i] = {}
	var done: Dictionary[Vector2i, bool] = {}
	var open: Array[Array] = [[]]  # tiles by the price of the way to them
	var add := func(at: Vector2i, back: Vector2i, price: int) -> void:
		while open.size() <= price:
			open.append([])
		open[price].append([at, back])
	for cell in from.cells():
		for way in FactoryBook.WAYS:
			var first := cell + way
			if cells.has(first) or not inside(first):
				continue
			if thing_at(first + way) == to:
				return [cell, first, first + way]
			if inside(first + way) and not cells.has(first + way):
				add.call(first + way, first, 1 + _narrow(first + way))
				before[first] = cell
	var price := 0
	while price < open.size():
		while not open[price].is_empty():
			var one: Array = open[price].pop_front()
			var here: Vector2i = one[0]
			if done.has(here) or before.has(here):
				continue
			done[here] = true
			before[here] = one[1]
			if before.has(one[1]) == false:  # over a belt
				before[one[1]] = one[2] if one.size() > 2 else here
			for way in FactoryBook.WAYS:
				var next := here + way
				if thing_at(next) == to:
					var out: Array[Vector2i] = [next, here]
					while before.has(out[-1]) and out.size() < 200:
						out.append(before[out[-1]])
					out.reverse()
					return out
				if not inside(next) or before.has(next):
					continue
				if not cells.has(next):
					add.call(next, here, price + 1 + _narrow(next))
					continue
				var belt := thing_at(next)
				var over := next + way
				if belt.role == "belt" and belt.way % 2 != FactoryBook.WAYS.find(way) % 2 and _straight(belt) and before[here] == here - way and inside(over) and not cells.has(over) and not before.has(over):
					while open.size() <= price + 4:
						open.append([])
					open[price + 4].append([over, next, here])
		price += 1
	return []


## Tiles beside machines are dear: somebody will need them.
func _narrow(at: Vector2i) -> int:
	for way in FactoryBook.WAYS:
		var near := thing_at(at + way)
		if near and near.size > 1:
			return 3
	return 0


# --- the save ---

func written() -> Dictionary:
	var rate: Dictionary[String, float] = {}
	var over := clampf(age, 20.0, 120.0)
	for one in _lately:
		if age - float(one[0]) < 120.0:
			rate[one[1]] = rate.get(one[1], 0.0) + 60.0 / over
	return {"hall": hall, "stars": stars, "things": things.filter(func(thing: FactoryThing) -> bool: return thing.role != "plate").map(func(thing: FactoryThing) -> Array: return thing.written()),
		"orders": orders.duplicate(true), "store": store.duplicate(), "made": made_all.duplicate(), "rate": rate}


## minutes = how long nobody was here: the factory has been working a little, too.
func read(data: Dictionary, minutes := 0.0) -> void:
	stars = data.get("stars", 0)
	for what: String in data.get("made", {}):
		made_all[what] = int(data.made[what])
	if (data.get("things", []) as Array).is_empty() and stars == 0:
		begin()
		return
	open_hall(data.get("hall", 0))
	for one: Array in data.things:
		put(one[0], Vector2i(int(one[1]), int(one[2])), int(one[3]), one[4])
	for i in orders.size():
		var order: Dictionary = data.orders[i] if i < (data.orders as Array).size() else {}
		orders[i] = order.duplicate()
	for what: String in data.get("store", {}):
		store[what] = int(data.store[what])
	var rate: Dictionary = data.get("rate", {})
	for what: String in rate:
		var more := int(float(rate[what]) * clampf(minutes, 0.0, 20.0) * 0.5)
		if more > 0:
			store[what] = mini(store.get(what, 0) + more, FactoryBook.STORE)
