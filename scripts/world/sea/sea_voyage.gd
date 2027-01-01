class_name SeaVoyage
extends RefCounted
## The rules of the open sea without any picture: sailing, battles with snowballs, things in the water, treasures and little jobs. The player can
## sail as long as wanted; nothing can be lost. Nobody attacks first: a battle begins when the player hits somebody.

signal fired(shot: Dictionary)
## what: "ship" (it hit one, who), "water"
signal fell(shot: Dictionary, what: String, who: SeaShip)
signal fight_began(rival: SeaShip)
## The rival sailed away or the player did.
signal fight_over(rival: SeaShip)
signal won(rival: SeaShip)
signal lost(rival: SeaShip)
signal small_won(rival: SeaShip)
## A barrel, bottle or chest is on board: thing {kind, at, coins}
signal picked(thing: Dictionary)
signal marks_changed
## what: take, done; quest {kind, from, to, have}
signal quest_step(quest: Dictionary, what: String)
signal whale_met(at: Vector2)
signal bumped
signal arrived

const STAY := 30.0
const FIGHT_END := 95.0
const BARRELS := 12
const BARREL_COINS := 3
const CHEST_COINS := 35
const BOTTLE_COINS := 90
const QUEST_COINS := 45
const WHALE_COINS := 20
const OPEN_TREASURES := 3
const REST := 150.0
## So many treasures lie buried on islands at once, and after so many seconds an island has something new.
const BURIED := 2
const GROWS := 120.0
const LAND_COINS := 50
const PICK := 4.5
## After hot soup from the galley everybody is strong for so many seconds.
const STRONG := 150.0
## Where the others live: kind and place.
const HOMES: Array[Array] = [["gull", Vector2(-292, -192)], ["gull", Vector2(-40, 96)], ["crab", Vector2(-98, -152)], ["crab", Vector2(-420, 20)], ["walrus", Vector2(200, -290)],
	["bear", Vector2(330, -110)], ["fox", Vector2(-400, 220)], ["octopus", Vector2(250, 262)], ["gull_boat", Vector2(-240, 178)], ["gull_boat", Vector2(-300, -10)],
	["walrus_raft", Vector2(120, -110)], ["crab_barrel", Vector2(-130, 40)], ["crab_barrel", Vector2(-480, -180)], ["walrus_raft", Vector2(420, 90)]]
## Places for treasures: at which island and at which angle round it.
const TREASURES: Array[Array] = [["harbor", 0.4], ["palm_a", 3.0], ["palm_c", 1.0], ["palm_e", 4.0], ["palm_b", 0.3], ["mushroom", 5.0], ["palm_d", 1.4], ["volcano", 5.5], ["igloo", 2.0],
	["rocks_a", 1.0], ["temple", 4.4], ["rocks_b", 5.0], ["volcano", 1.0], ["night_a", 3.4], ["arch", 2.8], ["night_b", 4.0], ["berg_b", 2.0], ["ghost", 3.6], ["rocks_d", 0.0], ["berg_c", 5.0]]
const FLOES: Array[Vector2] = [Vector2(-60, 120), Vector2(-250, -60), Vector2(20, -80), Vector2(130, -40), Vector2(300, 40), Vector2(-420, 60), Vector2(330, -180), Vector2(190, 200), Vector2(-90, -290)]
const WHALES: Array[Vector2] = [Vector2(110, -250), Vector2(-20, 10), Vector2(-330, 180), Vector2(230, 20), Vector2(-280, -290)]

var me: SeaShip
var crew: Array[String] = []
var rivals: Array[SeaShip] = []
var foe: SeaShip
var shots: Array[Dictionary] = []
var things: Array[Dictionary] = []
var quests: Array[Dictionary] = []
## Numbers in TREASURES of the crosses on the map now.
var crosses: Array[int] = []
## Known from a bottle: a rich one.
var rich := -1
var found := 0
## Buried treasures: [{island, spot}]; somebody on land who needs help: {island, kind} (one at a time).
var buried: Array[Dictionary] = []
var help: Dictionary = {}
## Which stars of which island the player has (SeaLand.TREASURE and so on).
var stars: Dictionary = {}
## When somebody was last on an island.
var visited: Dictionary[String, float] = {}
var jobs := 0
var whale := Vector2.ZERO
var whale_waits := 0.0
var shore: SeaShore
var storm := SeaStorm.new()
var random := RandomNumberGenerator.new()
var time := 0.0
## 0 = gentle opponents .. 1 = good ones.
var level := 0.0
## The mate steers to the goal.
var mate := false
var course := Vector2.INF
## While shaking hands nobody moves.
var paused := false
## Seconds of the soup's strength left.
var strong := 0.0
## What was nice below the deck already (SeaRooms.treat).
var treats: Dictionary = {}
var _barrels := 0.0
var _probe := 0.0
var _way := 0.0
var _next := 1
var _bump := 0.0
var _fishing := 25.0


func _init(ship: String, crew_: Array, state: Dictionary, seed_ := 0, stars_ := {}) -> void:
	stars = stars_
	random.seed = seed_ if seed_ != 0 else randi()
	shore = SeaShore.new()
	me = SeaShip.new(ship, true)
	crew.assign(crew_)
	SeaCrew.man(me, crew)
	var here: Array = state.get("at", [SeaChart.START.x, SeaChart.START.y, SeaChart.START.z])
	me.at = Vector2(here[0], here[1])
	me.yaw = here[2]
	level = state.get("level", 0.0)
	found = state.get("found", 0)
	jobs = state.get("jobs", 0)
	for one: int in state.get("crosses", []):
		if one >= 0 and one < TREASURES.size() and not one in crosses and crosses.size() <= OPEN_TREASURES:
			crosses.append(one)
	rich = state.get("rich", -1)
	for one: Dictionary in state.get("quests", []):
		quests.append(one.duplicate())
	for one: Dictionary in state.get("buried", []):
		buried.append(one.duplicate())
	help = (state.get("help", {}) as Dictionary).duplicate()
	_free_start()
	_refill()
	for one in HOMES:
		_settle(one[0], one[1])
	whale = WHALES[random.randi() % WHALES.size()]
	for i in BARRELS:
		_float_barrel(35.0)


## What has to be kept for the next time.
func memory() -> Dictionary:
	return {"at": [snappedf(me.at.x, 0.1), snappedf(me.at.y, 0.1), snappedf(me.yaw, 0.001)], "level": level, "found": found, "jobs": jobs, "crosses": crosses.duplicate(), "rich": rich,
		"quests": quests.duplicate(true), "buried": buried.duplicate(true), "help": help.duplicate()}


func _free_start() -> void:
	var near := shore.off(me.at)
	if near.far < 8.0 or not SeaChart.EDGE.has_point(me.at):
		me.at = Vector2(SeaChart.START.x, SeaChart.START.y)
		me.yaw = SeaChart.START.z
		for i in 60:
			near = shore.off(me.at)
			if near.far >= 12.0:
				break
			me.at += (near.way as Vector2) * 4.0 + Vector2(0.1, 0.1)


func _settle(kind: String, home: Vector2) -> void:
	var one := SeaShip.new(kind)
	one.id = _next
	_next += 1
	if not one.small():  # with more guns against it a ship stands more
		one.holds = roundf(one.holds * (1.0 + 0.35 * (me.guns - 1)))
	one.home = _open_water(home, 14.0)
	one.at = one.home
	one.yaw = random.randf_range(-PI, PI)
	one.goal = one.home
	one.round_ = 1.0 if random.randf() < 0.5 else -1.0
	one.sail = 0.5
	rivals.append(one)


func _open_water(near: Vector2, room: float) -> Vector2:
	for i in 40:
		var off := shore.off(near, room + 1.0)
		if off.far >= room:
			break
		near += (off.way as Vector2) * 5.0 + Vector2(random.randf_range(-1, 1), random.randf_range(-1, 1))
	return near.clamp(SeaChart.EDGE.position + Vector2(12, 12), SeaChart.EDGE.end - Vector2(12, 12))


# --- treasures, jobs and what floats ---

func treasure_at(which: int) -> Vector2:
	var one: Array = TREASURES[which]
	var id: String = one[0]
	return _still_water(SeaChart.at(id) + Vector2.from_angle(one[1]) * (SeaChart.radius(id) + 10.0))


## Always the same place for the same question (no dice).
func _still_water(near: Vector2) -> Vector2:
	for i in 30:
		var off := shore.off(near, 11.0)
		if off.far >= 9.0:
			break
		near += (off.way as Vector2) * 3.0
	return near.clamp(SeaChart.EDGE.position + Vector2(12, 12), SeaChart.EDGE.end - Vector2(12, 12))


func _refill() -> void:
	while crosses.size() < OPEN_TREASURES:
		# the first ones are near the harbour, later anywhere
		var most := mini(TREASURES.size(), 4 + found * 2)
		var one := random.randi_range(0, most - 1)
		if not one in crosses:
			crosses.append(one)
	while quests.size() < 2:
		var other: String = quests[0].kind if not quests.is_empty() else ""
		quests.append(_new_quest("parcel" if other == "rescue" else "rescue"))
	while buried.size() < BURIED:
		buried.append({"island": _island_without(SeaLand.TREASURE), "spot": random.randi() % 5})
	if help.is_empty():
		help = {"island": _island_without(SeaLand.HELP), "kind": SeaLand.LOST[0] if stars.is_empty() else SeaLand.LOST[random.randi() % SeaLand.LOST.size()]}
	marks_changed.emit()


## An island where this star is still missing (any other when there is none), the nearest ones first.
func _island_without(star: int) -> String:
	var all := SeaChart.islands()
	all.assign(all.filter(func(one: String) -> bool: return not buried.any(func(other: Dictionary) -> bool: return other.island == one) and help.get("island", "") != one))
	var new_ := all.filter(func(one: String) -> bool: return int(stars.get(one, 0)) & star == 0)
	if new_.is_empty():
		return all[random.randi() % all.size()]
	new_.sort_custom(func(a: String, b: String) -> bool: return me.at.distance_to(_pier(a)) < me.at.distance_to(_pier(b)))
	return new_[random.randi() % mini(3, new_.size())]


# --- going ashore ---

## The island at whose pier the ship is, or "".
func at_pier() -> String:
	if foe:
		return ""
	for id in SeaChart.islands():
		if me.at.distance_to(_pier(id)) < 34.0:
			return id
	return ""


## The ship lies down at the pier; the rules of the island.
func land(id: String, seed_ := 0) -> SeaLand:
	var pier := SeaChart.pier(id)
	me.at = Vector2(pier.x, pier.y)
	me.yaw = pier.z
	me.speed = 0.0
	me.steer = 0.0
	paused = true
	storm.stop(random)
	me.surf = 0.0
	me.high = NAN
	me.rough = 0.0
	me.air = 0.0
	var dig := -1
	for one in buried:
		if one.island == id:
			dig = int(one.spot)
	var fresh: bool = not visited.has(id) or time - visited[id] > GROWS
	if fresh:
		visited[id] = time
	return SeaLand.new(id, dig, help.kind if help.get("island", "") == id else "", fresh, seed_)


func leave_land() -> void:
	paused = false
	me.sail = 1.0
	# the bow looks at the open sea
	var out := (_pier_now() - SeaChart.at(_last_land())).normalized()
	me.at += out * 5.0
	me.yaw = atan2(out.x, out.y)


func _last_land() -> String:
	var best := SeaChart.HOME
	for id in SeaChart.islands():
		if me.at.distance_to(_pier(id)) < me.at.distance_to(_pier(best)):
			best = id
	return best


func _pier_now() -> Vector2:
	return _pier(_last_land())


func unearthed(id: String) -> void:
	for one in buried.duplicate():
		if one.island == id:
			buried.erase(one)
			found += 1
	_refill()


func thanked() -> void:
	help = {}
	jobs += 1
	_refill()


## True when this was the last of the three stars.
func star(id: String, which: int) -> bool:
	var had: int = int(stars.get(id, 0))
	stars[id] = had | which
	return had != 7 and int(stars[id]) == 7


func _new_quest(kind: String) -> Dictionary:
	if kind == "rescue":
		var floe := 0 if jobs == 0 else random.randi() % FLOES.size()
		return {"kind": kind, "from": floe, "to": SeaChart.HOME, "have": false, "who": random.randi() % 1000}
	var ends := SeaChart.islands()
	ends.erase(SeaChart.HOME)
	if jobs < 2:
		ends.assign(["palm_c", "palm_e", "mushroom"])
	return {"kind": kind, "from": SeaChart.HOME, "to": ends[random.randi() % ends.size()], "have": false, "who": 0}


## Where the player has to go next for this job.
func quest_at(quest: Dictionary) -> Vector2:
	if not quest.have:
		if quest.kind == "rescue":
			return _still_water(FLOES[int(quest.from) % FLOES.size()])
		return _pier(quest.from)
	return _pier(quest.to)


func _pier(id: String) -> Vector2:
	var pier := SeaChart.pier(id)
	return Vector2(pier.x, pier.y)


## Everything on the map: [{kind, at}]
func marks() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for one in crosses:
		out.append({"kind": "treasure" if one != rich else "bottle", "at": treasure_at(one)})
	for quest in quests:
		out.append({"kind": ("pier" if quest.have else quest.kind), "at": quest_at(quest), "job": quest.kind})
	for one in buried:
		out.append({"kind": "dig", "at": _pier(one.island), "island": one.island})
	if not help.is_empty():
		out.append({"kind": "help", "at": _pier(help.island), "island": help.island})
	for rival in rivals:
		if not rival.small() and rival.state in ["sail", "fight"]:
			out.append({"kind": "ship", "at": rival.at, "who": rival.kind})
	if whale_waits <= 0.0:
		out.append({"kind": "whale", "at": whale})
	if storm.state == "near":
		out.append({"kind": "storm", "at": storm.at})
	return out


func _float_barrel(least := 60.0) -> void:
	for i in 12:
		var there := me.at + Vector2.from_angle(random.randf() * TAU) * random.randf_range(least, 150.0)
		if SeaChart.EDGE.grow(-10.0).has_point(there) and shore.off(there, 9.0).far >= 8.0:
			var bottle := rich < 0 and random.randf() < 0.05
			things.append({"kind": "bottle" if bottle else "barrel", "at": there, "coins": 0 if bottle else BARREL_COINS, "id": _next})
			_next += 1
			return


## Something more in the water, if there is water.
func drop(kind: String, there: Vector2, coins: int) -> void:
	if SeaChart.EDGE.grow(-10.0).has_point(there) and shore.off(there, 9.0).far >= 8.0:
		things.append({"kind": kind, "at": there, "coins": coins, "id": _next})
		_next += 1


func _pick_up(delta: float) -> void:
	var arm := PICK + 1.6 * SeaCrew.count(crew, "look")
	for thing in things.duplicate():
		var far := me.at.distance_to(thing.at)
		if far > 210.0:
			things.erase(thing)
		elif me.touches(thing.at, arm):
			things.erase(thing)
			if thing.kind == "bottle":
				var free_: Array = range(TREASURES.size()).filter(func(one: int) -> bool: return not one in crosses)
				rich = free_[random.randi() % free_.size()]
				crosses.append(rich)
				marks_changed.emit()
			picked.emit(thing)
	_barrels -= delta
	if _barrels <= 0.0 and things.size() < BARRELS:
		_barrels = 1.5
		_float_barrel()
	for one: int in crosses.duplicate():
		var there := treasure_at(one)
		if me.touches(there, arm):
			crosses.erase(one)
			var big := one == rich
			if big:
				rich = -1
			found += 1
			picked.emit({"kind": "chest", "at": there, "coins": BOTTLE_COINS if big else CHEST_COINS})
			_refill()
	for quest in quests.duplicate():
		if me.at.distance_to(quest_at(quest)) < (13.0 if quest.kind == "rescue" and not quest.have else 24.0):
			if not quest.have:
				quest.have = true
				quest_step.emit(quest, "take")
			else:
				quests.erase(quest)
				jobs += 1
				quest_step.emit(quest, "done")
				_refill()
			marks_changed.emit()
	whale_waits -= delta
	if whale_waits <= 0.0 and me.at.distance_to(whale) < 24.0:
		whale_waits = 100.0
		whale_met.emit(whale)
	elif whale_waits > 0.0 and whale_waits < 80.0 and me.at.distance_to(whale) > 150.0:
		var other := whale
		while other == whale:
			other = WHALES[random.randi() % WHALES.size()]
		whale = other
		whale_waits = minf(whale_waits, 0.0)
		marks_changed.emit()
	var fishers := SeaCrew.count(crew, "fish")
	if fishers > 0 and me.speed > 2.0:
		_fishing -= delta * fishers
		if _fishing <= 0.0:
			_fishing = 25.0
			picked.emit({"kind": "fish", "at": me.at, "coins": 2})


# --- a moment ---

func step(delta: float) -> void:
	time += delta
	if paused:
		whale_waits -= delta
		me.speed = move_toward(me.speed, 0.0, delta * 8.0)
		return
	if strong > 0.0:
		strong -= delta
		if strong <= 0.0:
			SeaCrew.man(me, crew)
	if mate:
		_mate_steers(delta)
	storm.step(self, delta)
	me.move(delta)
	_keep_off(me, delta)
	_bump -= delta
	if me.calm > 4.0 and me.snow > 0.0:
		me.snow = maxf(0.0, me.snow - delta * (0.55 + 0.45 * SeaCrew.count(crew, "fix")))
	for rival in rivals:
		_rival(rival, delta)
	_fly(delta)
	_pick_up(delta)


func _keep_off(ship: SeaShip, delta: float) -> void:
	var room := float(ship.numbers.wide) * 0.5 + 1.0
	for end: float in [0.36, -0.30]:
		var point := ship.at + ship.ahead() * float(ship.numbers.long) * end
		var near := shore.off(point, room + 0.1)
		if near.far < room:
			ship.at += (near.way as Vector2) * minf(room - float(near.far), 12.0 * delta + 0.02)
			if end > 0.0:  # the bow slides along the shore
				var way: Vector2 = near.way
				var side := signf(ship.left().dot(way))
				if absf(ship.steer) < 0.3:
					ship.yaw = wrapf(ship.yaw + side * delta * 0.9, -PI, PI)
				if ship.ahead().dot(way) < -0.35:
					ship.speed = move_toward(ship.speed, 1.5, 30.0 * delta)  # it turns nearly on the spot
				if ship.human and _bump <= 0.0:
					_bump = 2.0
					bumped.emit()
	var inside := SeaChart.EDGE.grow(-8.0)
	if not inside.has_point(ship.at):
		ship.at = ship.at.clamp(SeaChart.EDGE.position, SeaChart.EDGE.end)
		var home := (Vector2.ZERO - ship.at).normalized()
		ship.yaw = wrapf(ship.yaw + clampf(wrapf(atan2(home.x, home.y) - ship.yaw, -PI, PI), -1, 1) * delta * 0.9, -PI, PI)


# --- steering without the player ---

func _mate_steers(delta: float) -> void:
	if course == Vector2.INF:
		me.steer = 0.0
		me.sail = move_toward(me.sail, 0.25, delta)
		if shore.off(me.at + me.ahead() * 20.0, 14.0).far < 14.0:
			me.steer = 1.0
		return
	var far := me.at.distance_to(course)
	if far < 13.0:
		course = Vector2.INF
		arrived.emit()
		return
	me.sail = clampf(far / 40.0, 0.35, 1.0)
	steer_to(me, course, delta)


## Finds a way round the islands.
func steer_to(ship: SeaShip, goal: Vector2, delta: float) -> void:
	ship.tries += delta
	if ship.tries > 4.0:
		if ship.was.distance_to(ship.at) < ship.top * ship.sail * 1.0 and ship.sail > 0.2:
			ship.backs = 4.0  # stuck: straight away from the shore, then once more, round the other side
			ship.round_ = -ship.round_
		ship.was = ship.at
		ship.tries = 0.0
	if ship.backs > 0.0:
		ship.backs -= delta
		var near := shore.off(ship.at, 40.0)
		if near.id != "":
			ship.head_for(ship.at + (near.way as Vector2) * 30.0)
			return
	var to := goal - ship.at
	var straight := atan2(to.x, to.y)
	var look := minf(to.length(), 75.0)
	# close to a shore already: at least not closer
	var wide := maxf(0.6, minf(float(ship.numbers.wide) * 0.5 + 3.0, float(shore.off(ship.at, 12.0).far) - 0.4))
	var best := straight
	for turn: float in [0.0, 0.25, -0.25, 0.5, -0.5, 0.8, -0.8, 1.1, -1.1, 1.5, -1.5, 2.0, -2.0]:
		# once it has begun to go round on one side it stays there
		var way := straight + turn * (1.0 if ship.round_ >= 0.0 else -1.0)
		if shore.open(ship.at, ship.at + Vector2(sin(way), cos(way)) * look, wide):
			best = way
			if absf(turn) > 0.6:
				ship.round_ = signf(turn) * (1.0 if ship.round_ >= 0.0 else -1.0)
			break
	ship.head_for(ship.at + Vector2(sin(best), cos(best)) * 30.0)


func _rival(ship: SeaShip, delta: float) -> void:
	ship.waits -= delta
	match ship.state:
		"sail":
			if ship.at.distance_to(me.at) > 330.0:
				return  # nobody sees it
			ship.sail = 0.45
			if ship.at.distance_to(ship.goal) < 12.0 or ship.waits < -40.0:
				ship.waits = 0.0
				ship.goal = _open_water(ship.home + Vector2.from_angle(random.randf() * TAU) * random.randf_range(12.0, STAY), 12.0)
			steer_to(ship, ship.goal, delta)
		"fight":
			_fight(ship, delta)
		"beaten", "proud":
			ship.sail = 0.0
			ship.steer = 0.0
		"away":
			ship.sail = 0.8
			ship.snow = maxf(0.0, ship.snow - delta * ship.holds * 0.12)
			steer_to(ship, ship.home if ship.at.distance_to(ship.home) > 20.0 else ship.goal, delta)
			if ship.waits <= 0.0 and me.at.distance_to(ship.at) > 60.0:
				ship.state = "sail"
				ship.waits = 0.0
				ship.snow = 0.0
				marks_changed.emit()
	ship.move(delta)
	_keep_off(ship, delta)
	# ships never go through each other: the other one gives way, the player is not pushed
	var room := (float(ship.numbers.long) + float(me.numbers.long)) * 0.36
	var off := ship.at - me.at
	if off.length() < room:
		ship.at += off.normalized() * minf(room - off.length(), 9.0 * delta)


func _fight(ship: SeaShip, delta: float) -> void:
	var off := me.at - ship.at
	var far := off.length()
	if far > FIGHT_END:
		ship.state = "sail"
		ship.snow = maxf(0.0, ship.snow - 1.0)
		if foe == ship:
			foe = null
		fight_over.emit(ship)
		return
	ship.sail = 1.0 if far > 45.0 else 0.6
	# round the player at some distance, the side towards the player
	var ring := off.normalized().rotated(PI / 2.0 * ship.round_)
	var goal := ship.at + ring * 25.0 + off.normalized() * (far - 27.0) * 1.2
	steer_to(ship, goal, delta)
	if ship.loaded >= 1.0 and far < 50.0 and not me.full():
		_shoot(ship, me, lerpf(1.25, 0.6, level) * float(ship.numbers.miss))
		ship.loaded = random.randf_range(-0.25, 0.0) - 0.35 * (1.0 - level)


# --- snowballs ---

## Whom the player's guns look at.
func target() -> SeaShip:
	var best: SeaShip = null
	var least := SeaShip.RANGE
	for one in rivals:
		if one.state in ["sail", "fight"]:
			var far := one.at.distance_to(me.at) - (18.0 if one == foe else 0.0)
			if far < least:
				least = far
				best = one
	return best


## Hot soup for everybody: quicker sails, quicker hands, no snow left.
func feast() -> void:
	SeaCrew.man(me, crew)
	me.top *= 1.25
	me.load_time *= 0.75
	me.snow = 0.0
	strong = STRONG


## The globe stops: somewhere nice to sail to, or INF.
func surprise() -> Vector2:
	var all := marks().filter(func(mark: Dictionary) -> bool: return not mark.kind in ["ship", "storm"] and me.at.distance_to(mark.at) > 30.0)
	return all[random.randi() % all.size()].at if not all.is_empty() else Vector2.INF


## The player's button. Always does something nice.
func fire() -> bool:
	if me.loaded < 1.0 or paused:
		return false
	me.loaded = 0.0
	var who := target()
	if who == null:
		var side := me.left() if random.randf() < 0.5 else -me.left()
		for i in me.guns:
			_throw(me, me.at + side * 34.0 + me.ahead() * (i - (me.guns - 1) * 0.5) * 4.0 + me.ahead() * me.speed * 1.2, i, side.dot(me.left()) > 0.0)
		return true
	_shoot(me, who, 1.1 + maxf(0.0, who.at.distance_to(me.at) - 20.0) * 0.045)
	return true


func _shoot(from: SeaShip, to: SeaShip, miss: float) -> void:
	var side := (to.at - from.at).dot(from.left()) > 0.0
	for i in maxi(1, from.guns):
		var time_ := _flight(from.at.distance_to(to.at))
		var there := to.at + to.ahead() * to.speed * time_ + to.ahead() * (i - (from.guns - 1) * 0.5) * 2.0
		_throw(from, there + Vector2.from_angle(random.randf() * TAU) * miss * sqrt(random.randf()), i, side)


static func _flight(far: float) -> float:
	return 0.45 + far / 38.0


func _throw(from: SeaShip, there: Vector2, gun: int, side: bool) -> void:
	var start := from.at + from.left() * (float(from.numbers.wide) * 0.5 * (1.0 if side else -1.0)) + from.ahead() * (gun - (from.guns - 1) * 0.5) * 2.4
	var shot := {"from": start, "to": there, "time": -0.09 * gun, "long": _flight(start.distance_to(there)), "who": from, "gun": gun, "left": side, "id": _next}
	_next += 1
	shots.append(shot)
	fired.emit(shot)


func _fly(delta: float) -> void:
	for shot in shots.duplicate():
		shot.time += delta
		if shot.time < shot.long:
			continue
		shots.erase(shot)
		var from: SeaShip = shot.who
		var hit: SeaShip = null
		if from.human:
			for rival in rivals:
				if rival.state in ["sail", "fight"] and rival.touches(shot.to, 1.6):
					hit = rival
		elif me.touches(shot.to, 0.4) and not me.full():
			hit = me
		fell.emit(shot, "ship" if hit else "water", hit)
		if hit:
			_snowed(hit, from)


func _snowed(ship: SeaShip, by: SeaShip) -> void:
	ship.snow = minf(ship.holds, ship.snow + 1.0)
	ship.calm = 0.0
	if ship == me:
		if me.full() and by.state == "fight":
			by.state = "proud"
			level = clampf(level - 0.12, 0.0, 1.0)
			foe = null
			lost.emit(by)
		return
	if ship.small():
		if ship.full():
			ship.state = "away"
			ship.waits = REST
			small_won.emit(ship)
		return
	if ship.state == "sail":
		ship.state = "fight"
		ship.loaded = 0.0
		foe = ship
		fight_began.emit(ship)
	foe = ship
	if ship.full():
		ship.state = "beaten"
		level = clampf(level + 0.07, 0.0, 1.0)
		foe = null
		for other in rivals:  # one battle is enough
			if other != ship and other.state == "fight":
				other.state = "sail"
				fight_over.emit(other)
		won.emit(ship)


## After the handshake everybody goes on.
func peace(rival: SeaShip) -> void:
	paused = false
	me.snow = 0.0
	rival.state = "away"
	rival.waits = REST
	for other in rivals:
		if other.state == "fight":
			other.state = "sail"
	shots.clear()
	marks_changed.emit()
