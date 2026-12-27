class_name FlockRun
extends RefCounted
## The rules of the penguin crowd, without any graphics. The penguins run by themselves, the player only moves them left and right.
## The first penguin is the leader: nothing ever happens to it, so nobody can lose.

signal gate_passed(row: FlockItem, which: int, gained: int)
signal joined(who: String, at: Vector2)
signal fell(who: String, at: Vector2, item: FlockItem)
signal coins_came(count: int, at: Vector2)
signal egg_opened(item: FlockItem)
signal power_came(what: String)
signal saved_by_shield(item: FlockItem)
signal land_came(which: int)
signal arrived

const SPEED := 8.6
const FAST := 10.4
## Most penguins on the road; the others change into coins.
const MOST := 120
const GAP := 0.72
const BODY := 0.26
const POWER := 7.0
## Chicks in an egg.
const EGG := 4
## One obstacle takes at most this part of the crowd, and never more than so many.
const SHARE := 0.22
const WORST := 12
const NEAR := 78.0
const WAKE := 46.0
const ROLL := 4.6
const BLOW := 3.4


class Bird:
	var who := ""
	## x and s of the road.
	var at := Vector2.ZERO
	var step := 0.0
	## 0..1: white flash of a new one, wings up of a glad one.
	var fresh := 0.0
	var joy := 0.0
	## Seconds in which nothing can knock it down.
	var safe := 0.0
	var hop := 0.0


var road: FlockRoad
## [0] is the leader.
var birds: Array[Bird] = []
var s := 0.0
var x := 0.0
## Where the finger wants the crowd.
var goal := 0.0
var time := 0.0
var coins := 0
## The biggest crowd of this run.
var best := 1
var powers: Dictionary[String, float] = {"magnet": 0.0, "shield": 0.0}
var over := false
var land := 0
## The fan pushes: metres a second.
var wind := 0.0
var _next := 0
var _rng := RandomNumberGenerator.new()
## Places in the crowd, the nearest to the middle first.
static var _slots: PackedVector2Array = []


func _init(way: FlockRoad, leader: String) -> void:
	road = way
	_rng.seed = way.rng.seed + 7
	if _slots.is_empty():
		_make_slots()
	_add_bird(leader, Vector2(0, 0))


static func _make_slots() -> void:
	var all: Array[Vector2] = []
	for row in range(-9, 10):
		for k in range(-9, 10):
			all.append(Vector2((k + 0.5 * (row & 1)) * GAP, row * GAP * 0.90))
	all.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.length_squared() + a.x * 0.01 < b.length_squared() + b.x * 0.01)
	_slots = PackedVector2Array(all.slice(0, MOST + 8))


func count() -> int:
	return birds.size()


## Metres from the middle of the crowd to its edge.
func radius() -> float:
	return 0.0 if birds.size() < 2 else sqrt((birds.size() - 1) / PI) * GAP + 0.15


## How far to the side the middle of the crowd may go.
func room() -> float:
	return FlockRoad.HALF - 0.35 - 0.48 * radius()


func speed() -> float:
	return lerpf(SPEED, FAST, s / road.length)


## Where bird i should run: a round crowd behind the leader, narrower at the edge of the road.
func place(i: int) -> Vector2:
	var r := radius()
	if i == 0:
		return Vector2(x, s + (r + 0.75 if birds.size() > 1 else 0.0))
	var slot := _slots[i - 1]
	var wall := FlockRoad.HALF - absf(x)
	var thin := clampf(wall / maxf(r, 0.1), 0.45, 1.0)
	return Vector2(clampf(x + slot.x * thin, -FlockRoad.HALF, FlockRoad.HALF), s + slot.y / maxf(thin, 0.65))


func step(delta: float) -> void:
	if over:
		return
	time += delta
	for what in powers:
		powers[what] = maxf(0.0, powers[what] - delta)
	s += speed() * delta
	goal = clampf(goal, -room(), room())
	x = move_toward(x, goal, (4.0 + 9.0 * absf(goal - x)) * delta)
	if wind != 0.0:
		x = clampf(x + wind * delta, -room(), room())
		goal = clampf(goal + wind * delta, -room(), room())
	wind = 0.0
	_run_birds(delta)
	var here := road.land_at(s)
	if here != land:
		land = here
		land_came.emit(land)
	_look_ahead(delta)
	best = maxi(best, birds.size())
	if s >= road.length:
		over = true
		arrived.emit()


func _run_birds(delta: float) -> void:
	var follow := 1.0 - exp(-7.0 * delta)
	var ahead := speed() * delta
	for i in birds.size():
		var bird := birds[i]
		bird.at.y += ahead
		var want := place(i) - bird.at
		bird.at += (want * follow).limit_length(7.5 * delta)
		bird.step += delta * (13.0 + (i % 5) * 0.25)
		bird.fresh = maxf(0.0, bird.fresh - delta * 2.2)
		bird.joy = maxf(0.0, bird.joy - delta * 1.3)
		bird.safe = maxf(0.0, bird.safe - delta)
		bird.hop = maxf(0.0, bird.hop - delta * 2.4)


func _look_ahead(delta: float) -> void:
	while _next < road.items.size() and (road.items[_next].done or road.items[_next].s < s - 14.0):
		_next += 1
	var r := radius()
	for i in range(_next, road.items.size()):
		var item := road.items[i]
		if item.s > s + NEAR:
			break
		if item.done:
			continue
		if item.kind == "gates":
			if item.gates.is_empty():
				road.open_gates(item, birds.size())
			if s + r >= item.s:
				_pass(item)
			continue
		if item.kind == "snowball" and item.s - s < WAKE:
			item.awake = true
			item.rolled += ROLL * item.pace * delta
		var near := item.here() - s
		if near > r + 5.0 or near < -r - 4.0:
			if near < -r - 4.0:
				item.done = item.kind != "snowball" or near < -14.0
			continue
		if item.is_obstacle():
			if item.kind == "fan" and absf(near) < 4.5:
				wind = -item.side * BLOW * item.pace
			_touch(item)
		else:
			_reach(item)


func _pass(row: FlockItem) -> void:
	row.done = true
	var which := 0 if x < 0.0 else 1
	var gate := row.gates[which]
	var before := birds.size()
	match gate.kind:
		"plus", "more":
			add(int(gate.n))
		"twice":
			add(before)
		"minus":
			for i in mini(int(gate.n), before - 1):
				_lose(birds.size() - 1, row)
		"gold":
			coins += int(gate.n)
			coins_came.emit(int(gate.n), Vector2(x, row.s))
		"rainbow":
			for i in range(1, birds.size()):
				birds[i].who = gate.who
				birds[i].fresh = 1.0
				birds[i].joy = 1.0
			add(3, gate.who)
	gate_passed.emit(row, which, birds.size() - before)


## New penguins; who = "": mostly like the leader, some of the guests.
func add(amount: int, who := "", from := Vector2.INF) -> void:
	for i in amount:
		if birds.size() >= MOST:
			coins += amount - i
			coins_came.emit(amount - i, Vector2(x, s))
			return
		var kind := who
		if kind == "":
			kind = birds[0].who if _rng.randf() < 0.55 else road.guests[_rng.randi_range(0, road.guests.size() - 1)]
		_add_bird(kind, from if from != Vector2.INF else place(birds.size()) + Vector2(_rng.randf_range(-0.5, 0.5), _rng.randf_range(-1.2, 0.2)))
	for i in birds.size():
		birds[i].joy = maxf(birds[i].joy, 0.8)


func _add_bird(who: String, at: Vector2) -> void:
	var bird := Bird.new()
	bird.who = who
	bird.at = at
	bird.fresh = 1.0
	bird.joy = 1.0
	bird.safe = 0.35
	bird.step = _rng.randf() * TAU
	birds.append(bird)


func _lose(i: int, item: FlockItem) -> void:
	var bird := birds[i]
	fell.emit(bird.who, bird.at, item)
	birds[i] = birds[-1]
	birds.pop_back()


func _touch(item: FlockItem) -> void:
	var i := birds.size() - 1
	var shapes := item.shapes(time)
	while i > 0:
		var bird := birds[i]
		for shape in shapes:
			if Vector2(shape.x, shape.y).distance_squared_to(bird.at) > (shape.z + BODY) ** 2 or bird.safe > 0.0:
				continue
			if powers.shield > 0.0:
				bird.safe = 0.5
				bird.hop = 1.0
				if item.left != 0:
					item.left = 0
					saved_by_shield.emit(item)
				break
			if item.left < 0:
				item.left = clampi(ceili((birds.size() - 1) * SHARE), 1, WORST)
			if item.left > 0:
				item.left -= 1
				_lose(i, item)
			else:  # it has taken enough: the others jump over
				bird.safe = 0.6
				bird.hop = 1.0
			break
		i -= 1


func _reach(item: FlockItem) -> void:
	var at := Vector2(item.x, item.s)
	var arm := 0.75
	if item.kind == "coin" and powers.magnet > 0.0:
		arm = 5.0
	elif item.kind in ["nest", "magnet", "shield"]:
		arm = 1.35
	elif item.kind == "loner":
		arm = 1.1
	for bird in birds:
		if bird.at.distance_squared_to(at) > arm * arm:
			continue
		item.done = true
		match item.kind:
			"coin":
				coins += 1
				coins_came.emit(1, at)
			"loner":
				if birds.size() < MOST:
					_add_bird(item.who, at)
				joined.emit(item.who, at)
			"nest":
				add(EGG, item.who, at)
				egg_opened.emit(item)
			_:
				powers[item.kind] = POWER
				power_came.emit(item.kind)
		return


# --- the finish ---

## The step of the tower (1..6) or the size of the tickling, for so many penguins.
static func prize_step(count_: int) -> int:
	var out := 1
	for i in Catalog.FLOCK_STEPS.size():
		if count_ >= Catalog.FLOCK_STEPS[i]:
			out = i + 1
	return out
