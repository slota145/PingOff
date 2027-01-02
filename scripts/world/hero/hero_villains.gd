class_name HeroVillains
extends RefCounted
## The great foes of the city and their machines, one at a time: Doctor Mors in a walking robot, Baron Mróz on a snow blower, Queen Mew in a balloon pulled by gulls.
## They walk about the streets, play pranks that a red mark announces, get tired, and lose one part after another to whatever the hero does. Nobody is hurt and nobody can
## lose: a prank only makes the hero hop. No nodes and no pictures.

signal came(who: Villain)
## The machine touches the street for the first time.
signal arrived(who: Villain)
signal trod(at: Vector3)
signal hurt(part: Part, strong: float)
## That part cannot be hit yet.
signal clanged(part: Part)
signal broke(part: Part)
## A prank begins: punch, stomp, balls, men, charge, fish, steam.
signal began(what: String)
signal landed(mark: Mark, on_hero: bool)
signal tired
signal beaten(who: Villain)
signal left(who: Villain)

const ORDER: Array[String] = ["mors", "frost", "gull"]
## parts: [name, health, how wide]; the last one can be hit only when the others are gone. high = how high above the street it flies.
const KINDS: Dictionary[String, Dictionary] = {
	"mors": {"parts": [["glove_l", 23.0, 3.0], ["glove_r", 23.0, 3.0], ["grill", 19.0, 2.8], ["dome", 27.0, 5.5]], "fast": 7.0, "color": Color("#3fb9ae"), "high": 0.0},
	"frost": {"parts": [["cannon", 27.0, 3.4], ["auger", 27.0, 4.6], ["engine", 35.0, 4.0]], "fast": 9.0, "color": Color("#8fd6f2"), "high": 0.0},
	"gull": {"parts": [["birds_l", 24.0, 4.5], ["birds_r", 24.0, 4.5], ["balloon", 35.0, 8.0]], "fast": 6.5, "color": Color("#b36fd0"), "high": 14.0},
}
## Seconds.
const FIRST := 35.0
const AGAIN := 60.0
const COMES := 3.8
const TIRED := 2.8
const LAST := 6.2
## So near the hero must be for pranks.
const NEAR := 85.0
const PUNCH := 0.32


class Part:
	var id := ""
	var health := 1.0
	var full := 1.0
	var size := 3.0
	var at := Vector3.ZERO
	## Seconds in which it cannot be hit again.
	var safe := 0.0
	var gone := false
	## The last one waits behind the others.
	var locked := false


## Something will come down here.
class Mark:
	var kind := ""
	var at := Vector3.ZERO
	var r := 5.0
	var time := 0.0
	var long := 1.4
	## Where what comes down starts from, and when.
	var from := Vector3.ZERO
	var start := 0.0
	## A lane: which way and how far.
	var way := Vector3.ZERO
	var far := 0.0

	func fill() -> float:
		return clampf(time / long, 0.0, 1.0)


class Villain:
	var id := ""
	var at := Vector3.ZERO
	var turn := 0.0
	## come, walk, aim, do, open, beaten, gone
	var state := "come"
	var time := 0.0
	var parts: Array[Part] = []
	var to := Vector3.ZERO
	var from := Vector3.ZERO
	var prank := ""
	var pranks := 0
	## Which glove hits, and where.
	var arm := 0
	var goal := Vector3.ZERO
	## How far it has walked: the legs follow.
	var walked := 0.0
	var fast := 0.0
	var level := 0
	var turned := 0

	func part(name: String) -> Part:
		for one in parts:
			if one.id == name:
				return one
		return null

	func has(name: String) -> bool:
		var one := part(name)
		return one != null and not one.gone

	func left() -> float:
		var out := 0.0
		for one in parts:
			out += one.health
		return out

	func front() -> Vector3:
		return Vector3(sin(turn), 0, cos(turn))

	func place(x: float, up: float, ahead: float) -> Vector3:
		return at + Basis(Vector3.UP, turn) * Vector3(x, up, ahead)

	func flies() -> bool:
		return id == "gull"


var city: HeroCity
var body: HeroBody
var traffic: HeroTraffic
var now: Villain
var marks: Array[Mark] = []
## How often each has been beaten.
var wins: Dictionary = {}
## Nobody comes while the hero is still being chosen or flies through the rings.
var awake := false
var wait := FIRST
## The part the hero is flying at.
var chased: Part
var _clang := 0.0
var _luck: RandomNumberGenerator


func _init(city_: HeroCity, body_: HeroBody, traffic_: HeroTraffic, luck: RandomNumberGenerator) -> void:
	city = city_
	body = body_
	traffic = traffic_
	_luck = luck


# --- where ---

static func crossing(i: int, j: int) -> Vector3:
	return Vector3(i * HeroCity.PITCH, 0, j * HeroCity.PITCH)


static func _open(i: int, j: int) -> bool:
	return absi(i) <= 3 and absi(j) <= 3 and (i != 0 or j != 0)


## The crossings next to this one that can be reached along a street.
static func around(at: Vector3) -> Array[Vector3]:
	var i := roundi(at.x / HeroCity.PITCH)
	var j := roundi(at.z / HeroCity.PITCH)
	var out: Array[Vector3] = []
	for way: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		if _open(i + way.x, j + way.y):
			out.append(crossing(i + way.x, j + way.y))
	return out


## Whose turn it is: the one beaten least often.
func next() -> String:
	var out := ORDER[0]
	for id in ORDER:
		if int(wins.get(id, 0)) < int(wins.get(out, 0)):
			out = id
	return out


func call_in(id: String, near := Vector3.INF) -> Villain:
	var who := Villain.new()
	who.id = id
	who.level = int(wins.get(id, 0))
	var best := INF
	var want := body.at if near == Vector3.INF else near
	for i in range(-3, 4):
		for j in range(-3, 4):
			if not _open(i, j):
				continue
			var at := crossing(i, j)
			var far := Vector2(at.x - want.x, at.z - want.z).length()
			var bad := absf(far - (80.0 if near == Vector3.INF else 0.0)) + _luck.randf() * (40.0 if near == Vector3.INF else 0.0)
			if bad < best:
				best = bad
				who.at = at
	for one: Array in KINDS[id].parts:
		var part := Part.new()
		part.id = one[0]
		part.full = float(one[1]) * (1.0 + 0.1 * mini(who.level, 6))
		part.health = part.full
		part.size = one[2]
		part.locked = one == KINDS[id].parts[-1]
		who.parts.append(part)
	who.at.y = float(KINDS[id].high)
	who.to = who.at
	who.from = who.at
	_face(who, body.at, 99.0, 1.0)
	now = who
	marks.clear()
	_place_parts()
	came.emit(who)
	return who


# --- every step ---

func step(delta: float) -> void:
	_clang = maxf(0.0, _clang - delta)
	if now == null:
		if awake:
			wait -= delta
			if wait <= 0.0:
				call_in(next())
		return
	var who := now
	var before := who.time
	who.time += delta
	for part in who.parts:
		part.safe = maxf(0.0, part.safe - delta)
	match who.state:
		"come":
			if before < 1.5 and who.time >= 1.5:
				if not who.flies():
					traffic.toss(who.at, 14.0)
				arrived.emit(who)
			if who.time >= COMES:
				_go("walk")
		"walk": _walk(who, delta)
		"aim":
			_face(who, who.goal, 3.0, delta)
			if who.time >= 1.3 and who.prank == "charge" or who.time >= 1.0 and who.prank in ["punch", "stomp"] or who.time >= 0.5 and not who.prank in ["charge", "punch", "stomp"]:
				_go("do")
		"do": _do(who, delta)
		"open":
			if who.flies():
				who.at.y = move_toward(who.at.y, 7.0, delta * 12.0)
			if who.time >= TIRED + (1.0 if who.flies() else 0.0):
				who.pranks += 1
				_go("walk" if who.pranks % 2 == 0 or not _near() else "aim")
		"beaten":
			if who.time >= LAST:
				_go("gone")
				now = null
				wait = AGAIN
				left.emit(who)
				return
	if who.flies() and who.state != "open" and who.state != "beaten" and who.state != "come":
		who.at.y = move_toward(who.at.y, float(KINDS[who.id].high), delta * 7.0)
	_place_parts()
	if who.state not in ["come", "beaten"]:
		_solid(who)
		_touch()
	_fall(delta)


func _go(to: String) -> void:
	now.state = to
	now.time = 0.0
	if to == "aim":
		_plan(now)
	elif to == "open":
		tired.emit()


func _near() -> bool:
	return Vector2(body.at.x - now.at.x, body.at.z - now.at.z).length() < NEAR


func _face(who: Villain, to: Vector3, rate: float, delta: float) -> void:
	var off := Vector2(to.x - who.at.x, to.z - who.at.z)
	if off.length() > 1.0:
		var by := wrapf(atan2(off.x, off.y) - who.turn, -PI, PI)
		who.turn = wrapf(who.turn + clampf(by, -rate * delta, rate * delta), -PI, PI)


func _walk(who: Villain, delta: float) -> void:
	var off := Vector3(who.to.x - who.at.x, 0, who.to.z - who.at.z)
	if off.length() < 0.5:
		if _near() and who.pranks % 2 == 0 and who.time > 0.3 or _near() and who.time > 1.0:
			_go("aim")
			return
		# on to the next crossing, rather towards the hero
		var best := INF
		var old := who.from
		who.from = who.to
		for at in around(who.to):
			var far := Vector2(at.x - body.at.x, at.z - body.at.z).length()
			var bad := absf(far - 30.0) + _luck.randf() * 30.0 + (60.0 if at.distance_to(Vector3(old.x, 0, old.z)) < 1.0 else 0.0)
			if bad < best:
				best = bad
				who.to = at
		return
	_face(who, who.to, 1.9, delta)
	var right := who.front().dot(off.normalized())
	who.fast = move_toward(who.fast, float(KINDS[who.id].fast) * clampf((right - 0.5) * 2.5, 0.0, 1.0), delta * 9.0)
	var by := minf(who.fast * delta, off.length())
	who.at += off.normalized() * by
	_tread(who, by)


func _tread(who: Villain, by: float) -> void:
	var before := who.walked
	who.walked += by
	if who.flies():
		return
	traffic.toss(who.at, 6.0)
	var long := 5.2 if who.id == "mors" else 9.0
	if floorf(before / long) != floorf(who.walked / long):
		trod.emit(who.place((2.4 if int(who.walked / long) % 2 == 0 else -2.4), 0.0, 1.5))


# --- pranks ---

func _plan(who: Villain) -> void:
	var me := body.at
	var floor_ := maxf(0.0, city.ground(me.x, me.z, me.y + 1.0))
	who.goal = me
	who.turned += 1
	match who.id:
		"mors":
			who.prank = "punch" if who.has("glove_l") or who.has("glove_r") else "stomp"
			if who.prank == "punch":
				who.arm = 0 if who.has("glove_l") and (who.turned % 2 == 0 or not who.has("glove_r")) else 1
				var off := Vector3(me.x - who.at.x, 0, me.z - who.at.z)
				off = off.normalized() * clampf(off.length(), 13.0, 46.0) if off.length() > 1.0 else who.front() * 13.0
				var mark := _mark("punch", who.at + off, 6.0, 1.0 + PUNCH)
				mark.at.y = maxf(0.0, city.ground(mark.at.x, mark.at.z, me.y + 1.0)) if me.y < 20.0 else 0.0
				who.goal = mark.at
			else:
				_mark("stomp", who.at, 16.0, 1.9)
		"frost":
			var can: Array[String] = []
			if who.has("cannon"):
				can.append_array(["balls", "men"])
			if who.has("auger"):
				can.append("charge")
			who.prank = can[who.turned % can.size()] if not can.is_empty() else "steam"
			match who.prank:
				"balls": _rain("ball", 5, me, floor_, who.place(0, 13.0, 7.5))
				"men":
					for k in 3:
						var a := TAU * k / 3.0 + _luck.randf()
						var mark := _mark("man", Vector3(me.x + sin(a) * 9.0, 0, me.z + cos(a) * 9.0), 1.5, 1.5 + 0.3 * k)
						mark.at.y = maxf(HeroCity.SEA, city.ground(mark.at.x, mark.at.z, 40.0))
						mark.from = who.place(0, 13.0, 7.5)
						mark.start = mark.long - 0.9
				"charge":
					var best := -2.0
					for at in around(Vector3(who.to.x, 0, who.to.z)):
						var fits := (at - who.at).normalized().dot((me - who.at).normalized())
						if fits > best:
							best = fits
							who.goal = at
					var mark := _mark("charge", who.at, 5.0, 1.3)
					mark.way = Vector3(who.goal.x - who.at.x, 0, who.goal.z - who.at.z).normalized()
					mark.far = HeroCity.PITCH + 8.0
				"steam": _mark("stomp", who.at, 15.0, 1.9)
		"gull":
			who.prank = "fish"
			_rain("fish", 3 + int(who.has("birds_l")) + int(who.has("birds_r")), me, floor_, Vector3.INF)
	began.emit(who.prank)


func _mark(kind: String, at: Vector3, r: float, long: float) -> Mark:
	var mark := Mark.new()
	mark.kind = kind
	mark.at = Vector3(at.x, at.y if at.y > 0.5 and kind != "stomp" else 0.0, at.z)
	mark.r = r
	mark.long = long
	marks.append(mark)
	return mark


func _rain(kind: String, count: int, me: Vector3, floor_: float, from: Vector3) -> void:
	for k in count:
		var a := TAU * k / (count - 1.0) + 0.6
		var off := Vector3(sin(a), 0, cos(a)) * (0.0 if k == 0 else 8.5)
		var mark := _mark(kind, Vector3(me.x, floor_, me.z) + off, 4.2, 1.5 + 0.2 * k)
		if k > 0:
			mark.at.y = maxf(HeroCity.SEA, city.ground(mark.at.x, mark.at.z, floor_ + 1.0))
		mark.from = from if from != Vector3.INF else mark.at + Vector3(0, 46.0, 0)
		mark.start = mark.long - (0.95 if kind == "ball" else 0.85)


func _do(who: Villain, delta: float) -> void:
	match who.prank:
		"punch":
			if who.time >= PUNCH:
				_go("open")
		"stomp", "steam":
			if who.time >= 0.9:
				_go("open")
		"charge":
			_face(who, who.goal, 8.0, delta)
			var off := Vector3(who.goal.x - who.at.x, 0, who.goal.z - who.at.z)
			var by := minf(40.0 * delta, off.length())
			who.at += off.normalized() * by
			_tread(who, by)
			traffic.toss(who.place(0, 0, 8.0), 6.0)
			var me := body.at - who.at
			if absf(me.y) < 6.0 and Vector2(me.x, me.z).length() < 11.0 and me.dot(who.front()) > -2.0:
				var mark := Mark.new()
				mark.kind = "push"
				mark.at = who.at
				_knock(who.at, mark)
			if off.length() <= by + 0.1:
				who.from = who.to
				who.to = Vector3(who.goal.x, who.to.y, who.goal.z)
				_go("open")
		_:
			if marks.is_empty():
				_go("open")


func _fall(delta: float) -> void:
	for mark: Mark in marks.duplicate():
		mark.time += delta
		if mark.time < mark.long:
			continue
		marks.erase(mark)
		var on_hero := false
		if mark.kind != "charge" and mark.kind != "man":
			var off := body.at - mark.at
			if Vector2(off.x, off.z).length() < mark.r + body.wide() * 0.5 and off.y < 5.0 and off.y > -3.0:
				on_hero = true
				body.knocked(mark.at)
			if mark.at.y < 3.0:
				traffic.toss(mark.at, mark.r)
		landed.emit(mark, on_hero)


func _knock(from: Vector3, mark: Mark) -> void:
	if body.time < 0.5 and body.state == "air":
		return
	body.knocked(from)
	landed.emit(mark, true)


# --- its parts ---

## Where the glove is now: on its arm, on the way, or stuck in the street.
func glove(who: Villain, k: int) -> Vector3:
	var home := who.place(-7.6 if k == 0 else 7.6, 4.2, 1.2)
	if who.prank != "punch" or who.arm != k:
		return home
	var to := who.goal + Vector3(0, 1.4, 0)
	match who.state:
		"aim": return home - who.front() * 3.0 * smoothstep(0.3, 0.9, who.time)
		"do": return home.lerp(to, clampf(who.time / PUNCH, 0.0, 1.0) ** 2.0)
		"open": return to.lerp(home, smoothstep(TIRED - 0.5, TIRED, who.time))
	return home


func _place_parts() -> void:
	var who := now
	for part in who.parts:
		match part.id:
			"glove_l": part.at = glove(who, 0)
			"glove_r": part.at = glove(who, 1)
			"grill": part.at = who.place(0, 10.8, 4.9)
			"dome": part.at = who.place(0, 16.0, 0)
			"cannon": part.at = who.place(0, 12.4, 5.0)
			"auger": part.at = who.place(0, 3.4, 7.6)
			"engine": part.at = who.place(0, 6.4, -9.8)
			"birds_l": part.at = who.place(-9.5, 5.0, 3.0)
			"birds_r": part.at = who.place(9.5, 5.0, 3.0)
			"balloon": part.at = who.place(0, 18.0, 0)


## Nobody walks through the machine.
func _solid(who: Villain) -> void:
	if who.flies() or body.state in ["dash", "zip", "dig"]:
		return
	var tall := 13.0 if who.id == "mors" else 8.5
	if body.at.y > tall:
		return
	for z: float in ([0.0] if who.id == "mors" else [-5.0, 4.0]):
		var middle := who.place(0, 0, z)
		var off := Vector2(body.at.x - middle.x, body.at.z - middle.z)
		var room := (4.6 if who.id == "mors" else 5.4) + body.wide()
		if off.length() < room:
			off = off.normalized() * room if off.length() > 0.1 else Vector2(0, room)
			body.at.x = middle.x + off.x
			body.at.z = middle.z + off.y


## Heroes that fly right at it, and robots that leap, run or bite.
func _touch() -> void:
	var fierce := body.state in ["dash", "zip"] or body.charging() or body.pouncing() or body.biting() or body.pound
	if not fierce:
		return
	for part in now.parts:
		if not part.gone and not (part.locked and _others()) and part.at.distance_to(body.heart()) < part.size + 1.6 + body.wide():
			if part.safe <= 0.0:
				boost = HeroMight.ONE if body.mega > 0.0 else 1.0
				hit(part, "dash")
				boost = 1.0
			if body.state in ["dash", "zip"]:
				chased = null
				body.bounce(part.at)
			return


func _others() -> bool:
	return now.parts.any(func(one: Part) -> bool: return not one.gone and not one.locked)


# --- what the heroes do ---

## How much harder a charged power hits.
var boost := 1.0


func strength(how: String) -> float:
	var out := 3.4 if body.giant() else 2.4 if body.robot != "" else 1.6
	if how == "dash":
		out *= 1.7
	elif how in ["water", "frost", "bolt", "boulder", "flop"]:
		out *= 1.5
	if now and now.state == "open":
		out *= 1.6
	return out


func hit(part: Part, how: String) -> void:
	if now == null or part.gone or part.safe > 0.0 or now.state in ["come", "beaten"]:
		return
	if part.locked and _others():
		if _clang <= 0.0:
			_clang = 0.8
			clanged.emit(part)
		return
	part.safe = 0.3
	var strong := strength(how) * boost
	part.health = maxf(0.0, part.health - strong)
	hurt.emit(part, strong)
	if part.health > 0.0:
		return
	part.gone = true
	if chased == part:
		chased = null
	broke.emit(part)
	if now.prank == "punch" and now.state in ["aim", "do"] and part.id.begins_with("glove"):
		marks.clear()
		_go("open")
	if now.parts.all(func(one: Part) -> bool: return one.gone):
		marks.clear()
		wins[now.id] = int(wins.get(now.id, 0)) + 1
		_go("beaten")
		beaten.emit(now)


## [place, "villain", part], as HeroDeeds.targets().
func targets() -> Array[Array]:
	var out: Array[Array] = []
	if now and now.state not in ["come", "beaten"]:
		for part in now.parts:
			if not part.gone and not (part.locked and _others()):
				out.append([part.at, "villain", part])
	return out


func sweep(from: Vector3, to: Vector3, r: float, how: String) -> void:
	if now == null or now.state in ["come", "beaten"]:
		return
	for part in now.parts:
		if not part.gone and Geometry3D.get_closest_point_to_segment(part.at, from, to).distance_to(part.at) < r + part.size * 0.8:
			hit(part, how)
