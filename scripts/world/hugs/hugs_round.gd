class_name HugsRound
extends RefCounted
## The rules of the hug game (docs/references/hug_scene.jpg), without any picture: a crowd of loving snowmen runs for a hug, the penguin runs about and
## throws by itself. Snowmen leave snowflakes, enough of them = a choice of one of three powers. After two and a half minutes a giant comes.
## Places are Vector2(x, z), the camera looks from +z.

signal popped(foe: HugsFoe)
signal struck(foe: HugsFoe, strong: bool)
signal hugged(foe: HugsFoe)
signal shielded
signal level_came
signal thrown(shot: HugsShot)
signal landed(what: String, at: Vector2, size: float)
signal flake_came(worth: int)
signal found(what: String, at: Vector2, count: int)
signal broke(what: String, at: Vector2)
signal giant_came(foe: HugsFoe)
signal giant_acts(foe: HugsFoe, what: String)
signal giant_gone(foe: HugsFoe)
signal crowd_comes(how: String)
signal won(what: Dictionary)
signal ended

const PACE := 3.9
const BODY := 0.34
const HEARTS := 5
const SAFE := 2.4
const REACH := 1.5
const CELL := 1.5
## Spots on a half of the screen and a bit more: new snowmen come from outside of it.
const EDGE := Vector2(14.0, 10.5)
const FAR := 20.0
const CROWD := 130
const FLAKES := 130
const MIGHTY := 5
const SPLASH := 1.25

var land := "meadow"
var hard := 1.0
var field: HugsField
var time := 0.0
var step_number := 0
var at := Vector2.ZERO
var stick := Vector2.ZERO
var facing := Vector2(0, 1)
var speed := 0.0
var hearts := HEARTS
var most_hearts := HEARTS
var safe := 0.0
var over := false
var level := 1
var flakes := 0
## Choices the player has still to make; the round waits meanwhile.
var waiting := 0
## What came out of a chest: {cards, coins, gold}. The penguin has it already; the round waits until the show on the screen is over (prize_over()).
var prize: Dictionary = {}
var chests := 0
var hugs := 0
var coins := 0
var powers: Dictionary[String, int] = {"own": 1}
var boosts: Dictionary[String, int] = {}
var foes: Array[HugsFoe] = []
var shots: Array[HugsShot] = []
## {at, worth, pull}
var lying: Array[Dictionary] = []
## {kind, at, life, time}: pots, barrels, chests, gifts that run away, and what comes out of them.
var goods: Array[Dictionary] = []
## Red circles of the giant: {at, r, time, last}
var marks: Array[Dictionary] = []
var giant: HugsFoe
var giants := 0
var next_giant := HugsBook.GIANT_AT
var frozen := 0.0
var species := "kaniek"
var friend := ""
var friend_at := Vector2(-1.2, 0.6)
var friend_way := Vector2(0, 1)
var pet_at := Vector2(1.5, 0)
var pet_goal := Vector2(1.5, 0)
var orbit := 0.0
var parts: Dictionary[String, int] = {}
## The giant is beaten: everybody is happy, nothing new comes until go_on().
var calm := false
var random := RandomNumberGenerator.new()

var _style := "line"
var _friend_style := "line"
var _wait: Dictionary[String, float] = {}
var _grid: Dictionary[int, Array] = {}
var _next_spawn := 0.3
var _next_crowd := 24.0
var _next_goods := 6.0
var _next_chest := 38.0
var _next_shield := 0.0
var _number := 0
var _coin_part := 0.0
var _poor := 0
var _throws := 0


func _init(who: String, where: String, ground: HugsField, level_of_land := 0, ready_parts: Dictionary = {}, with_friend := "", seed_ := 1) -> void:
	species = who
	land = where
	field = ground
	friend = with_friend
	random.seed = seed_
	for id: String in ready_parts:
		parts[id] = int(ready_parts[id])
	hard = (0.88 + 0.13 * level_of_land) * (1.0 + 0.06 * HugsBook.LANDS.find(where))
	most_hearts = HEARTS + part("heart")
	hearts = most_hearts
	_style = HugsBook.THROWN.get(Catalog.THROWS.get(who, "ball"), "line")
	_friend_style = HugsBook.THROWN.get(Catalog.THROWS.get(friend, "ball"), "line")


func part(id: String) -> int:
	return parts.get(id, 0)


func boost(id: String) -> int:
	return boosts.get(id, 0)


func pace_now() -> float:
	return PACE * (1.0 + 0.08 * boost("speed") + 0.04 * part("speed"))


func reach() -> float:
	return REACH * (1.0 + 0.35 * boost("magnet") + 0.15 * part("magnet"))


func hurts(id: String, at_level := 0) -> float:
	var l := at_level if at_level > 0 else level_of(id)
	return HugsBook.POWERS[id].hurt * (1.0 + 0.22 * (l - 1) + (0.6 if l > HugsBook.MOST else 0.0)) * (1.0 + 0.15 * boost("strong") + 0.08 * part("strong"))


func size_of(id: String) -> float:
	var l := level_of(id)
	return HugsBook.POWERS[id].r * (1.0 + 0.08 * (l - 1) + (0.2 if l > HugsBook.MOST else 0.0)) * (1.0 + 0.11 * boost("big"))


func every(id: String) -> float:
	var l := level_of(id)
	return HugsBook.POWERS[id].every * (1.0 - 0.05 * (l - 1)) * pow(0.91, boost("quick")) * (1.0 - 0.03 * part("quick"))


func level_of(id: String) -> int:
	return maxi(1, powers.get(id, 0))


func super_of(id: String) -> bool:
	return powers.get(id, 0) > HugsBook.MOST


# --- every step ---

func step(delta: float) -> void:
	if over or waiting > 0 or not prize.is_empty():
		return
	time += delta
	step_number += 1
	safe = maxf(0.0, safe - delta)
	frozen = maxf(0.0, frozen - delta)
	_walk(delta)
	_sort()
	if not calm:
		_come(delta)
	_go_foes(delta)
	if over:
		return
	if not calm:
		_act(delta)
	_go_shots(delta)
	_go_marks(delta)
	_go_flakes(delta)
	_go_goods(delta)
	foes = foes.filter(func(f: HugsFoe) -> bool: return not f.gone)
	shots = shots.filter(func(s: HugsShot) -> bool: return not s.gone)


func _walk(delta: float) -> void:
	var want := stick.limit_length(1.0)
	speed = lerpf(speed, want.length(), 1.0 - exp(-14.0 * delta))
	if want.length() > 0.08:
		facing = want.normalized()
		at += want * pace_now() * delta
		at = field.push_out(at, BODY)
	if friend != "":
		var side := Vector2(-facing.y, facing.x)
		var goal := at - facing * 0.9 + side * 1.1
		var far := goal - friend_at
		friend_way = far.normalized() if far.length() > 0.25 else friend_way
		friend_at = friend_at.move_toward(goal, delta * minf(pace_now() * 1.15, far.length() * 4.0)) if far.length() < 14.0 else goal


static func _key(x: int, y: int) -> int:
	return (x + 100000) * 200000 + y + 100000


func _sort() -> void:
	_grid.clear()
	for foe in foes:
		if foe.gone:
			continue
		var key := _key(floori(foe.at.x / CELL), floori(foe.at.y / CELL))
		if _grid.has(key):
			_grid[key].append(foe)
		else:
			_grid[key] = [foe]


## Everybody touched by a circle.
func near(where: Vector2, r: float) -> Array[HugsFoe]:
	var out: Array[HugsFoe] = []
	var wide := r + 0.75
	for x in range(floori((where.x - wide) / CELL), floori((where.x + wide) / CELL) + 1):
		for y in range(floori((where.y - wide) / CELL), floori((where.y + wide) / CELL) + 1):
			for foe: HugsFoe in _grid.get(_key(x, y), []):
				if not foe.gone and foe.giant == "" and foe.at.distance_squared_to(where) < (r + foe.r) * (r + foe.r):
					out.append(foe)
	if giant and not giant.gone and giant.at.distance_squared_to(where) < (r + giant.r) * (r + giant.r):
		out.append(giant)
	return out


func nearest(where: Vector2, within := 9.5, but: Dictionary[HugsFoe, bool] = {}) -> HugsFoe:
	var best: HugsFoe
	var far := within * within
	for foe in foes:
		var d := foe.at.distance_squared_to(where) - foe.r * foe.r
		if d < far and not foe.gone and foe.bubble <= 0.0 and not but.has(foe):
			far = d
			best = foe
	return best


func anybody(within := 8.5) -> HugsFoe:
	var some: Array[HugsFoe] = []
	for foe in foes:
		if not foe.gone and foe.at.distance_squared_to(at) < within * within:
			some.append(foe)
	return some[random.randi() % some.size()] if not some.is_empty() else null


# --- the crowd ---

func _edge(angle := INF) -> Vector2:
	var a := random.randf() * TAU if angle == INF else angle
	return at + Vector2(cos(a) * EDGE.x, sin(a) * EDGE.y)


func strength() -> float:
	return hard * (1.0 + time / 150.0 + pow(time / 180.0, 2.0) * 0.8)


func call_in(kind: String, where: Vector2) -> HugsFoe:
	var foe := HugsFoe.new()
	var look: Dictionary = HugsBook.FOES[kind]
	foe.kind = kind
	foe.at = where
	foe.most = look.life * strength()
	foe.life = foe.most
	foe.pace = look.pace * random.randf_range(0.9, 1.1)
	foe.r = look.r
	foe.worth = look.worth
	foe.move = look.get("way", "")
	foe.awake = kind != "box"
	foe.phase = random.randf() * TAU
	foe.way = (at - where).normalized()
	foe.turn = foe.way.angle()
	_number += 1
	foe.number = _number
	foes.append(foe)
	return foe


func _somebody() -> String:
	var all := 0.0
	for kind in HugsBook.FOES:
		if time >= HugsBook.FOES[kind].from:
			all += HugsBook.FOES[kind].often
	var pick := random.randf() * all
	for kind in HugsBook.FOES:
		if time >= HugsBook.FOES[kind].from:
			pick -= HugsBook.FOES[kind].often
			if pick <= 0.0:
				return kind
	return "plain"


## How many there should be now.
func crowd() -> int:
	var many := 8.0 + time * 0.40 * minf(1.15, 0.8 + 0.2 * hard)
	if giant and not giant.gone:
		many = minf(many, 38.0)
	return mini(int(many), CROWD - 20)


func _come(delta: float) -> void:
	_next_spawn -= delta
	if _next_spawn <= 0.0:
		_next_spawn = 0.35
		var lack := crowd() - foes.size()
		for i in clampi(ceili(lack * 0.16), 0, 7):
			call_in(_somebody(), _edge())
	_next_crowd -= delta
	if _next_crowd <= 0.0 and giant == null and time < next_giant - 8.0:
		_next_crowd = random.randf_range(20.0, 27.0)
		_big_crowd()
	if time >= next_giant and giant == null:
		_bring_giant()


## A special crowd: a ring that closes in, skiers in a row, a class of babies.
func _big_crowd() -> void:
	var how: String = ["babies", "ring", "skiers"][(int(time / 20.0) + random.randi() % 2) % 3]
	if how == "skiers" and time < 45.0:
		how = "babies"
	var a := random.randf() * TAU
	match how:
		"babies":
			for i in mini(10 + int(time / 12.0), CROWD - foes.size()):
				call_in("baby", _edge(a + random.randf_range(-0.35, 0.35)) + Vector2(random.randf(), random.randf()) * 2.0)
		"ring":
			var many := mini(18 + int(time / 12.0), CROWD - foes.size())
			for i in many:
				call_in("plain", at + Vector2.from_angle(TAU * i / many) * 11.5).pace *= 0.8
		"skiers":
			var side := Vector2.from_angle(a)
			for i in mini(9, CROWD - foes.size()):
				var one := call_in("ski", _edge(a) + side.orthogonal() * (i - 4) * 1.5)
				one.way = -side
	crowd_comes.emit(how)


func _go_foes(delta: float) -> void:
	var odd := step_number % 2
	for i in foes.size():
		var foe := foes[i]
		if foe.gone:
			continue
		foe.white = maxf(0.0, foe.white - delta * 5.0)
		if foe.giant != "":
			_go_giant(foe, delta)
			continue
		var to := at - foe.at
		var far := to.length()
		if foe.bubble > 0.0:
			foe.bubble -= delta
			foe.high = minf(1.1, foe.high + delta * 1.6)
			foe.phase += delta * 6.0
			if foe.bubble <= 0.0:
				landed.emit("bubble", foe.at, foe.r + 0.3)
				hurt(foe, hurts("bubble") if powers.has("bubble") else 4.0, foe.at)
			continue
		foe.high = maxf(0.0, foe.high - delta * 4.0)
		if frozen > 0.0:
			continue
		foe.slow = maxf(0.0, foe.slow - delta)
		if foe.held > 0.0:
			foe.held -= delta
			foe.phase += delta * 9.0
		else:
			if far > FAR:  # lost: it comes back from the other side
				foe.at = _edge()
				if foe.move == "ski":
					foe.way = (at - foe.at).normalized().rotated(random.randf_range(-0.2, 0.2))
				continue
			if not foe.awake:
				if far < 3.4:
					foe.awake = true
					landed.emit("box", foe.at, 1.0)
				continue
			var pace := foe.pace * (0.5 if foe.slow > 0.0 else 1.0)
			foe.phase += delta * (5.0 + pace * 2.6)
			match foe.move:
				"ski":
					if far > 11.0:
						foe.way = foe.way.lerp(to / far, minf(1.0, delta * 2.0)).normalized()
				"hop":
					pace *= maxf(0.0, sin(foe.phase)) * 2.2
					foe.way = to / maxf(far, 0.01)
				_:
					foe.way = to / maxf(far, 0.01)
			foe.at += foe.way * pace * delta
			foe.turn = lerp_angle(foe.turn, foe.way.angle(), minf(1.0, delta * 9.0))
			foe.hug = move_toward(foe.hug, clampf((3.2 - far) / 1.6, 0.0, 1.0), delta * 4.0)
		if foe.push != Vector2.ZERO:
			foe.at += foe.push * delta
			foe.push = foe.push.move_toward(Vector2.ZERO, delta * 22.0)
		if i % 2 == odd:  # nobody stands in anybody
			var shove := Vector2.ZERO
			var cx := floori(foe.at.x / CELL)
			var cy := floori(foe.at.y / CELL)
			for x in range(cx - 1, cx + 2):
				for y in range(cy - 1, cy + 2):
					for other: HugsFoe in _grid.get(_key(x, y), []):
						if other == foe or other.gone:
							continue
						var off := foe.at - other.at
						var room := foe.r + other.r
						var d := off.length_squared()
						if d < room * room:
							d = sqrt(d)
							shove += (off / d if d > 0.01 else Vector2.from_angle(foe.phase)) * (room - d) * (0.8 if other.r > foe.r * 1.3 else 0.5)
			foe.at += shove.limit_length(0.25)
			if foe.move != "fly" and i % 6 == step_number % 6 / 2 * 2 + odd:
				foe.at = field.push_out(foe.at, foe.r * 0.8)
		if far < foe.r + BODY - 0.04 and safe <= 0.0 and foe.held <= 0.0 and not calm:
			_hug(foe)
			if over:
				return


## Somebody has got its hug: a heart less, the hugging one goes home happy and the others step back.
func _hug(foe: HugsFoe) -> void:
	safe = SAFE
	hearts -= 1
	hugged.emit(foe)
	if foe.giant == "":
		foe.gone = true
		hugs += 1
	for other in near(at, 4.2):  # room to run away
		if other.giant == "":
			other.push = (other.at - at).normalized() * 10.0
			other.held = maxf(other.held, 1.0)
	if hearts <= 0:
		over = true
		ended.emit()


func hurt(foe: HugsFoe, how: float, from: Vector2, shove := 0.0) -> void:
	if foe.gone or calm:
		return
	if foe.kind == "pot" and foe.giant == "":
		how = maxf(how * 0.35, how - 3.0)
	foe.life -= how
	foe.white = 1.0
	if shove > 0.0 and foe.giant == "":
		foe.push = (foe.at - from).normalized() * shove / (0.6 + foe.r)
	if not foe.awake:
		foe.awake = true
	if foe.life > 0.0:
		struck.emit(foe, how > 5.0)
		return
	if foe.giant != "":
		_beat_giant(foe)
		return
	foe.gone = true
	hugs += 1
	popped.emit(foe)
	drop(foe.at, foe.worth)
	if foe.kind == "ice":
		for k in 3:
			if foes.size() < CROWD:
				var kid := call_in("baby", foe.at + Vector2.from_angle(TAU * k / 3.0) * 0.5)
				kid.push = Vector2.from_angle(TAU * k / 3.0) * 5.0
	elif foe.kind == "flowers" and random.randf() < 0.3:
		goods.append({"kind": "heart", "at": foe.at, "life": 0.0, "time": 0.0})
	elif random.randf() < 0.05:
		goods.append({"kind": "coin", "at": foe.at, "life": 0.0, "time": 0.0})


func drop(where: Vector2, worth: int) -> void:
	if lying.size() >= FLAKES:  # too many: a far one takes it over
		var k := random.randi() % lying.size()
		lying[k].worth += worth
		return
	lying.append({"at": where + Vector2(random.randf_range(-0.2, 0.2), random.randf_range(-0.2, 0.2)), "worth": worth, "pull": 0.0})


func _go_flakes(delta: float) -> void:
	var wide := reach() * reach()
	var left: Array[Dictionary] = []
	var came := 0
	for flake in lying:
		var d := (flake.at as Vector2).distance_squared_to(at)
		if flake.pull > 0.0 or d < wide:
			flake.pull = minf(flake.pull + delta * 2.6, 3.0)
			flake.at = (flake.at as Vector2).move_toward(at, delta * (3.0 + flake.pull * 9.0))
			if (flake.at as Vector2).distance_squared_to(at) < 0.12:
				came += int(flake.worth)
				flake_came.emit(int(flake.worth))
				continue
		elif d > 900.0:  # left far behind: it waits closer
			flake.at = at + ((flake.at as Vector2) - at).normalized() * 14.0
		left.append(flake)
	lying = left
	if came > 0:
		flakes += came
		_check_level()


func _check_level() -> void:
	if flakes >= HugsBook.need(level) and not calm:
		flakes -= HugsBook.need(level)
		level += 1
		waiting += 1
		level_came.emit()


# --- choosing ---

## Three cards: {"id", "level" (what it will be), "super", "with", "boost"}.
func cards(many := 3, but: Dictionary = {}) -> Array[Dictionary]:
	var bag: Array[Dictionary] = []
	var gold: Array[Dictionary] = []
	for id in powers:
		var l := powers[id]
		if l < HugsBook.MOST:
			bag.append({"id": id, "level": l + 1, "often": 3.0})
		elif l == HugsBook.MOST and boosts.has(HugsBook.POWERS[id].with):
			gold.append({"id": id, "level": l + 1, "super": true, "with": HugsBook.POWERS[id].with, "often": 1.0})
	for id in boosts:
		if boosts[id] < HugsBook.MOST:
			bag.append({"id": id, "level": boosts[id] + 1, "boost": true, "often": 1.6})
	if powers.size() < HugsBook.ROOM:
		for id in HugsBook.POWERS:
			if not powers.has(id):
				bag.append({"id": id, "level": 1, "often": 1.3 if powers.size() > 2 else 2.4})
	if boosts.size() < HugsBook.ROOM:
		for id in HugsBook.BOOSTS:
			if not boosts.has(id):
				bag.append({"id": id, "level": 1, "boost": true, "often": 1.8 if _partner(id) else 0.7})
	bag = bag.filter(func(card: Dictionary) -> bool: return not but.has(card.id))
	gold = gold.filter(func(card: Dictionary) -> bool: return not but.has(card.id))
	var out: Array[Dictionary] = gold.slice(0, many)
	while out.size() < many and not bag.is_empty():
		var all := 0.0
		for card in bag:
			all += card.often
		var pick := random.randf() * all
		for i in bag.size():
			pick -= bag[i].often
			if pick <= 0.0 or i == bag.size() - 1:
				out.append(bag[i])
				bag.remove_at(i)
				break
	if out.is_empty():
		out.append({"id": "dinner", "level": 0, "often": 1.0})
	return out


## Does it make a super power out of one the player has?
func _partner(id: String) -> bool:
	for power in powers:
		if HugsBook.POWERS[power].with == id:
			return true
	return false


func take(card: Dictionary) -> void:
	waiting = maxi(0, waiting - 1)
	_gain(card)
	safe = maxf(safe, 0.8)
	_check_level()


func _gain(card: Dictionary) -> void:
	if card.id == "dinner":
		hearts = most_hearts
	elif card.get("boost", false):
		boosts[card.id] = card.level
		if card.id == "heart":
			most_hearts += 1
			hearts = mini(hearts + 2, most_hearts)
	else:
		powers[card.id] = card.level
		_wait[card.id] = 0.25


## How many powers are in a chest: one, two or three. The first chest of a round has at least two, and after two poor ones a better one comes.
func _luck(gold: bool) -> int:
	if gold:
		return 3
	var pick := random.randf()
	var many := 3 if pick < 0.15 else 2 if pick < 0.45 else 1
	if chests == 1 or _poor >= 2:
		many = maxi(many, 2)
	_poor = _poor + 1 if many == 1 else 0
	return many


## Powers out of a chest are drawn and given at once, so that nothing is lost; the show only tells about them.
func _draw_prize(gold: bool, count: int) -> void:
	chests += 1
	var got: Array[Dictionary] = []
	var ids := {}
	for i in _luck(gold):
		var card := cards(1, ids)[0]
		if card.id == "dinner" and i > 0:
			break
		ids[card.id] = true
		_gain(card)
		got.append(card)
	prize = {"cards": got, "coins": count, "gold": gold}
	won.emit(prize)


## The show is over: a gust of joy pushes the crowd away and the round goes on.
func prize_over() -> void:
	if prize.is_empty():
		return
	prize = {}
	safe = maxf(safe, 1.2)
	for foe in near(at, 5.0):
		if foe.giant == "":
			foe.push = (foe.at - at).normalized() * 11.0
			foe.held = maxf(foe.held, 0.5)


# --- powers ---

func _act(delta: float) -> void:
	orbit = fmod(orbit + delta * (3.2 if super_of("orbit") else 2.6), TAU)
	for id in powers:
		_wait[id] = _wait.get(id, 0.3) - delta
		if id == "orbit":
			if step_number % 3 == 0:
				for where in orbits():
					for foe in near(where, size_of("orbit")):
						_brush(foe, "orbit", 0.45, 4.0)
			continue
		if _wait[id] > 0.0:
			continue
		_wait[id] = every(id)
		if id == "drone":
			_wait[id] /= HugsBook.count(id, level_of(id))
		if not _use(id):
			_wait[id] = 0.15
	if friend != "":
		_wait["friend"] = _wait.get("friend", 1.0) - delta
		if _wait["friend"] <= 0.0:
			_wait["friend"] = 1.35 if _own(friend_at, _friend_style, friend, 0.7) else 0.2
	if powers.has("hedgehog"):
		if pet_at.distance_to(pet_goal) < 0.3 or pet_goal.distance_to(at) > 5.0:
			pet_goal = at + Vector2.from_angle(random.randf() * TAU) * random.randf_range(1.6, 3.2)
		pet_at = pet_at.move_toward(pet_goal, delta * (3.2 if pet_at.distance_to(at) < 6.0 else 12.0))


## Touches somebody at most every so often.
func _brush(foe: HugsFoe, id: String, pause: float, shove := 0.0) -> void:
	if foe.spared.get(id, 0.0) > time:
		return
	foe.spared[id] = time + pause
	hurt(foe, hurts(id), at, shove)


func orbits() -> Array[Vector2]:
	var out: Array[Vector2] = []
	var many := HugsBook.count("orbit", level_of("orbit"))
	var far := (1.65 + 0.12 * level_of("orbit")) * (1.0 + 0.08 * boost("big"))
	for i in many:
		out.append(at + Vector2.from_angle(orbit + TAU * i / many) * far)
	return out


func _shot(kind: String, id: String, from: Vector2, way: Vector2, pace: float, last: float) -> HugsShot:
	var shot := HugsShot.new()
	shot.kind = kind
	shot.power = id
	shot.at = from
	shot.from = from
	shot.way = way
	shot.pace = pace
	shot.last = last
	shot.r = size_of(id)
	shot.hurt = hurts(id)
	shot.grand = super_of(id)
	shots.append(shot)
	thrown.emit(shot)
	return shot


func _use(id: String) -> bool:
	var many := HugsBook.count(id, level_of(id))
	match id:
		"own":
			return _own(at, _style, species, 1.0)
		"fire":
			landed.emit("warm", at, size_of("fire"))
			for foe in near(at, size_of("fire")):
				hurt(foe, hurts("fire"), at)
			return true
		"boomerang":
			var foe := nearest(at)
			if foe == null:
				return false
			var way := (foe.at - at).normalized()
			for i in many:
				_shot("back", id, at, way.rotated((i - (many - 1) / 2.0) * TAU / maxf(many, 6.0)), 8.5, 1.5).pierce = 99
		"fish":
			var some := false
			for i in many:
				var foe := anybody()
				if foe:
					some = true
					var shot := _shot("fish", id, foe.at, Vector2.ZERO, 0.0, 0.75)
					shot.goal = foe.at
					shot.time = -0.13 * i
			return some
		"cloud":
			var some := false
			for i in many:
				var foe := anybody()
				if foe:
					some = true
					var shot := _shot("bolt", id, foe.at, Vector2.ZERO, 0.0, 0.3)
					shot.goal = foe.at
					shot.time = -0.09 * i
			return some
		"hedgehog":
			for i in many:
				_shot("spike", id, pet_at, Vector2.from_angle(TAU * i / many + orbit), 8.0, 0.75).pierce = 2
		"bubble":
			var caught: Dictionary[HugsFoe, bool] = {}
			for i in many:
				var foe := nearest(at, 7.5, caught)
				if foe == null:
					break
				caught[foe] = true
				if foe.giant != "":
					hurt(foe, hurts(id), at)
					continue
				foe.bubble = 2.2 + 0.1 * i
				foe.held = 0.0
				landed.emit("caught", foe.at, foe.r)
			return not caught.is_empty()
		"ball":
			for i in many:
				var shot := _shot("roll", id, at, facing.rotated(TAU * i / many), 5.2, 2.4)
				shot.pierce = 999
		"drone":
			var foe := nearest(at, 10.0)
			if foe == null:
				return false
			var from := drones()[random.randi() % many]
			_shot("ball", id, from, (foe.at - from).normalized(), 12.0, 1.1).high = 1.7
		"accordion":
			var shot := _shot("wave", id, at, Vector2.ZERO, 0.0, 0.8)
			shot.pierce = 999
		"cocoa":
			var some := false
			for i in many:
				var foe := anybody(6.5)
				if foe:
					some = true
					_shot("cocoa", id, foe.at, Vector2.ZERO, 0.0, 4.5)
			return some
		"rocket":
			var some := false
			for i in many:
				var foe := anybody(9.0)
				if foe:
					some = true
					var shot := _shot("rocket", id, at, Vector2.ZERO, 0.0, 0.85)
					shot.goal = foe.at
					shot.time = -0.08 * i
			return some
	return true


func drones() -> Array[Vector2]:
	var out: Array[Vector2] = []
	var many := HugsBook.count("drone", level_of("drone"))
	for i in many:
		out.append(at + Vector2.from_angle(-time * 0.9 + TAU * i / many) * 1.25)
	return out


## The attack from the snowball battle.
func _own(from: Vector2, style: String, who: String, weak: float) -> bool:
	var foe := nearest(from, 8.5)
	if foe == null:
		return false
	var way := (foe.at - from).normalized()
	var more := HugsBook.count("own", level_of("own"))
	var many := (3 if style == "fan" else 1) + more
	var spread := 0.22 if style == "fan" else 0.16
	var mighty := false
	if weak >= 1.0:
		_throws += 1
		mighty = _throws % MIGHTY == 0
	for i in many:
		var one := way.rotated((i - (many - 1) / 2.0) * spread)
		var shot := _shot("own", "own", from, one, 13.0, 0.82)
		shot.who = who
		shot.hurt *= weak * (0.72 if style == "fan" else 1.0)
		shot.mighty = mighty and i == many / 2
		match style:
			"pierce":
				shot.pierce = 3
				shot.pace = 11.0
				shot.last = 0.95
			"lob":
				shot.kind = "lob"
				shot.goal = foe.at + (Vector2.from_angle(TAU * i / many) * 0.9 if i > 0 else Vector2.ZERO)
				shot.last = clampf(from.distance_to(foe.at) / 9.0, 0.3, 0.9)
				shot.r = 1.05 * (1.0 + 0.1 * boost("big"))
				shot.hurt *= 0.85
			"frost":
				shot.frost = true
			"chain":
				shot.bounce = 2
			"back":
				shot.kind = "back"
				shot.pace = 9.0
				shot.last = 1.2
				shot.pierce = 99
				shot.hurt *= 0.7
	return true


func _go_shots(delta: float) -> void:
	for shot in shots:
		shot.time += delta
		if shot.time < 0.0:
			continue
		match shot.kind:
			"fish", "bolt", "rocket", "lob":
				if shot.kind in ["rocket", "lob"]:
					shot.at = shot.from.lerp(shot.goal, minf(1.0, shot.time / shot.last))
				if shot.time >= shot.last * (0.55 if shot.kind == "fish" else 1.0) and not shot.met.has(null):
					shot.met[null] = true
					landed.emit(shot.kind if shot.power != "own" else "lob", shot.goal, shot.r)
					for foe in near(shot.goal, shot.r):
						hurt(foe, shot.hurt, shot.goal, 6.5)
					if shot.mighty:
						_burst(shot, shot.goal)
					_knock(shot.goal, shot.r)
			"cocoa":
				shot.beat -= delta
				if shot.beat <= 0.0:
					shot.beat = 0.5
					for foe in near(shot.at, shot.r):
						foe.slow = 0.7
						hurt(foe, shot.hurt, shot.at)
			"wave":
				shot.at = at
				var r := shot.r * shot.time / shot.last
				for foe in near(at, r):
					if not shot.met.has(foe):
						shot.met[foe] = true
						hurt(foe, shot.hurt, at, 7.0)
						if foe.giant == "":
							foe.held = 1.6 if shot.grand else 0.9
			"back":
				var half := shot.last * 0.5
				if shot.time < half:
					shot.at += shot.way * shot.pace * delta * (1.25 - shot.time / half * 0.5)
				else:
					if shot.time - delta < half:
						shot.met.clear()
					shot.at = shot.at.move_toward(at if shot.who != friend or friend == "" else friend_at, shot.pace * 1.15 * delta)
					if shot.at.distance_squared_to(at) < 0.2:
						shot.gone = true
				_meet(shot)
				if shot.time < shot.last * 2.0:
					continue
			_:
				if shot.kind == "roll":
					shot.r = minf(shot.r + delta * 0.18, 1.35)  # never so big that nobody sees the penguin
				shot.at += shot.way * shot.pace * delta
				_meet(shot)
		if shot.time > shot.last:
			shot.gone = true


## Every fifth throw is a mighty one: it bursts where it meets the first snowman.
func _burst(shot: HugsShot, where: Vector2) -> void:
	shot.mighty = false
	landed.emit("mighty", where, SPLASH)
	for foe in near(where, SPLASH):
		hurt(foe, shot.hurt, where - shot.way * 0.4, 9.0)


func _meet(shot: HugsShot) -> void:
	_knock(shot.at, shot.r)
	for foe in near(shot.at, shot.r):
		if shot.gone or shot.met.has(foe) or foe.bubble > 0.0:
			continue
		shot.met[foe] = true
		if shot.frost:
			foe.slow = 1.6
		hurt(foe, shot.hurt, shot.at - shot.way, 10.0 if shot.kind == "roll" else 6.0)
		if shot.mighty:
			_burst(shot, shot.at)
		if shot.bounce > 0:
			shot.bounce -= 1
			var next := nearest(shot.at, 4.5, shot.met)
			if next:
				shot.way = (next.at - shot.at).normalized()
				shot.time = 0.2
				continue
		if shot.pierce <= 0:
			shot.gone = true
			return
		shot.pierce -= 1


# --- the giant ---

func _bring_giant() -> void:
	var ids := HugsBook.GIANTS.values()
	var id: String = ids[(ids.find(HugsBook.GIANTS[land]) + giants) % ids.size()]
	var foe := HugsFoe.new()
	foe.kind = "giant"
	foe.giant = id
	foe.r = HugsBook.WIDE[id]
	foe.at = at + Vector2(0, -EDGE.y - 1.5)
	foe.most = 330.0 * hard * (1.0 + 0.8 * giants) * (0.55 + level / 26.0)
	foe.life = foe.most
	foe.pace = 1.5
	foe.act = "walk"
	foe.act_time = 2.5
	foe.turn = PI / 2.0
	_number += 1
	foe.number = _number
	giant = foe
	foes.append(foe)
	giant_came.emit(foe)


func _go_giant(foe: HugsFoe, delta: float) -> void:
	if frozen > 0.0 and foe.act != "bye":
		return
	foe.act_time -= delta
	var to := at - foe.at
	match foe.act:
		"walk":
			foe.way = to.normalized()
			foe.turn = lerp_angle(foe.turn, foe.way.angle(), minf(1.0, delta * 4.0))
			if to.length() > foe.r + 0.9:
				foe.at += foe.way * foe.pace * (2.4 if to.length() > 9.0 else 1.0) * delta
			if foe.act_time <= 0.0 and to.length() < 8.0:
				foe.acts += 1
				foe.act = ["reach", "throw", "stomp"][foe.acts % 3]
				foe.act_time = {"reach": 1.9, "throw": 1.7, "stomp": 1.35}[foe.act]
				match foe.act:
					"reach":
						marks.append({"at": foe.at + foe.way * (foe.r + 0.9), "r": 1.9, "time": 0.0, "last": 1.15})
					"throw":
						for i in 3 + mini(giants, 3):
							marks.append({"at": at + (Vector2.from_angle(random.randf() * TAU) * random.randf_range(1.8, 3.8) if i > 0 else Vector2.ZERO), "r": 1.05, "time": -0.45 - 0.16 * i, "last": 1.2, "from": foe.at})
					"stomp":
						foe.push = at + stick * 1.2 - foe.at
						foe.push = foe.push.limit_length(5.5)
						marks.append({"at": foe.at + foe.push, "r": 2.5, "time": 0.0, "last": 0.9})
				giant_acts.emit(foe, foe.act)
		"stomp":
			if foe.act_time > 0.45:
				foe.at += foe.push * delta / 0.9
		_:
			pass
	if foe.act != "walk" and foe.act_time <= 0.0:
		foe.push = Vector2.ZERO
		foe.act = "walk"
		foe.act_time = 1.9 if foe.life > foe.most * 0.5 else 1.3
		if foe.acts % 3 == 0:
			for i in 5:
				call_in("baby", foe.at + Vector2.from_angle(TAU * i / 5.0) * (foe.r + 0.4))
	if to.length() < foe.r + BODY - 0.1 and safe <= 0.0 and not calm:
		_hug(foe)
		at = field.push_out(at - to.normalized() * -1.2, BODY)


func _go_marks(delta: float) -> void:
	var left: Array[Dictionary] = []
	for mark in marks:
		mark.time += delta
		if mark.time < mark.last:
			left.append(mark)
			continue
		landed.emit("mark", mark.at, mark.r)
		if at.distance_to(mark.at) < mark.r and safe <= 0.0 and giant and not calm:
			_hug(giant)
	marks = left


func _beat_giant(foe: HugsFoe) -> void:
	foe.life = 0.0
	foe.gone = true
	giants += 1
	hugs += 1
	calm = true
	marks = []
	for other in foes:
		if other.giant == "" and not other.gone:
			other.gone = true
			hugs += 1
			popped.emit(other)
			drop(other.at, other.worth)
	shots = []  # not clear(): somebody may be walking through them right now
	for flake in lying:
		flake.pull = 1.0
	hearts = most_hearts
	giant = null
	goods.append({"kind": "chest_gold", "at": foe.at, "life": 1.0, "time": 0.0})
	next_giant = time + HugsBook.NEXT_GIANT
	giant_gone.emit(foe)


## The round without an end begins.
func go_on() -> void:
	calm = false
	safe = 2.0
	next_giant = time + HugsBook.NEXT_GIANT
	_next_crowd = 12.0
	_check_level()


# --- pots, chests and what is in them ---

const BREAK: Array[String] = ["pot", "barrel", "carrot", "lamp"]


func _go_goods(delta: float) -> void:
	if not calm:
		_next_goods -= delta
		if _next_goods <= 0.0:
			_next_goods = 6.5
			if goods.filter(func(g: Dictionary) -> bool: return g.kind in BREAK).size() < 4:
				_set_out(BREAK[random.randi() % BREAK.size()], 3.0)
		_next_chest -= delta
		if _next_chest <= 0.0:
			_next_chest = random.randf_range(34.0, 44.0)
			_set_out("gift" if random.randf() < 0.4 else "chest", 1.0)
	var left: Array[Dictionary] = []
	for thing in goods.duplicate():  # opening one may bring new ones
		thing.time += delta
		if thing.kind == "gift" and thing.life > 0.0:  # it runs away
			var off: Vector2 = thing.at - at
			if off.length() < 5.0:
				thing.at = field.push_out(thing.at + off.normalized().rotated(sin(thing.time * 2.0) * 0.9) * pace_now() * 0.72 * delta, 0.4)
		elif thing.kind == "chest_gold" and thing.time > 1.2:  # it slides to the penguin by itself: never lost behind a tree
			thing.at = (thing.at as Vector2).move_toward(at, delta * 3.2)
		var d := (thing.at as Vector2).distance_to(at)
		if d < (0.9 if thing.life > 0.0 else 0.75) and thing.time > 0.35:
			_open(thing)
			continue
		if d > 26.0:
			continue
		left.append(thing)
	for thing in goods:
		if thing.time == 0.0:
			left.append(thing)
	goods = left


func _set_out(kind: String, life: float) -> void:
	for i in 8:
		var where := at + Vector2.from_angle(random.randf() * TAU) * random.randf_range(6.0, 10.0)
		if field.is_free(where, 0.8):
			goods.append({"kind": kind, "at": where, "life": life, "time": 0.001})
			return


## A shot breaks pots too.
func _knock(where: Vector2, r: float) -> void:
	for thing in goods:
		if thing.life > 0.0 and thing.kind in BREAK and (thing.at as Vector2).distance_squared_to(where) < (r + 0.45) * (r + 0.45):
			thing.life = 0.0
			_break(thing)
			goods.erase(thing)
			return


func _break(thing: Dictionary) -> void:
	broke.emit(thing.kind, thing.at)
	var pick := random.randf()
	var what := "coin"
	if hearts < most_hearts and pick < 0.34:
		what = "dinner" if hearts <= most_hearts / 2 and pick < 0.12 else "heart"
	elif pick > 0.90:
		what = "hourglass"
	elif pick > 0.78:
		what = "magnet"
	for i in (3 if what == "coin" else 1):
		goods.append({"kind": what, "at": thing.at + (Vector2.from_angle(TAU * i / 3.0) * 0.5 if what == "coin" else Vector2.ZERO), "life": 0.0, "time": 0.0})


func _open(thing: Dictionary) -> void:
	var count := 0
	match thing.kind:
		"pot", "barrel", "carrot", "lamp":
			_break(thing)
			return
		"heart":
			hearts = mini(hearts + 1, most_hearts)
		"dinner":
			hearts = most_hearts
		"magnet":
			for flake in lying:
				flake.pull = 1.0
		"hourglass":
			frozen = 4.0
		"coin":
			count = _pay(1)
		"gift":
			count = _pay(15)
		"chest":
			count = _pay(8)
		"chest_gold":
			count = _pay(25 + 5 * giants)
	found.emit(thing.kind, thing.at, count)
	if thing.kind in ["chest", "chest_gold"]:
		_draw_prize(thing.kind == "chest_gold", count)


## Coins for the box: with the boost and the workshop there are more.
func _pay(count: int) -> int:
	_coin_part += count * (1.0 + 0.2 * boost("coins") + 0.1 * part("coins"))
	var out := int(_coin_part)
	_coin_part -= out
	coins += out
	return out
