class_name HeroGame
extends RefCounted
## What there is to do in the city of the heroes: golden fish, coins, snowmen to bump over, courses of rings. No nodes and no pictures.

signal coin(number: int)
signal fish_found(name: String)
## how: bump, dash, zip, frost, bees, water, rocket, robot, bolt, boulder, flop (a great fish)
signal crystal_found(name: String)
## A robot is on its way, has landed, its rocket bursts.
signal robot_called(id: String)
signal robot_came(id: String)
signal burst(at: Vector3)
## A snowball from the truck falls apart; a car hops.
signal splat(at: Vector3)
## The street breaks up here; last = the end of the wave.
signal cracked(at: Vector3, last: bool)
## The shell of the tank goes off.
signal boomed(at: Vector3)
## A blade of light has found somebody.
signal sliced(at: Vector3)
## The wave of the hovercraft is here now.
## The mech has done it: cut, chop; its fist is off and home again.
signal struck(what: String, at: Vector3, toward: Vector3)
signal fist_home
signal stroke(what: String)
signal rolled(at: Vector3, way: Vector3, last: bool)
signal car_tossed(car: HeroTraffic.Car)
signal smashed(at: Vector3, how: String)
signal snowman_came(number: int)
signal course_started(course: int)
signal ring_passed(course: int, number: int)
## stars 0 = given up
signal course_over(course: int, stars: int, seconds: float)
signal froze(car: HeroTraffic.Car)
## Water from one place to another.
signal poured(from: Vector3, to: Vector3)
## A bee has come where it wanted.
signal stung(at: Vector3, what: String)

const SNOWMEN := 46
const RING := 7.0
const BEES := 6
const BEE_FAST := 46.0
const WATER := 46.0
## Seconds a robot needs to fall from the sky.
const CALL := 0.65


class Snowman:
	var at: Vector3
	var place := 0
	var turn := 0.0
	## Seconds until it stands there again; 0 = it is there.
	var away := 0.0
	var age := 9.0


class Bee:
	var at: Vector3
	var speed: Vector3
	## "snowman", "coin" (number), "rascal", "flame" (as in HeroDeeds.targets()), "" = it only looks round
	var what := ""
	var goal: Variant = null
	var time := 0.0


class Rocket:
	var at: Vector3
	var speed: Vector3
	## As in _foes(), or empty: it flies straight on.
	var goal: Array = []
	var time := 0.0
	## A great snowball instead, or the shell of the tank.
	var snow := false
	var shell := false
	## A firework: its colour, 1..
	var spark := 0
	## The fist of the mech, and whether it is on its way home.
	var fist := false
	## From a charged power: how much harder it hits (0 = it is an ordinary one). Blades, boulders and fish as well.
	var might := 0.0
	var back := false


## A blade of light: the tiger throws three that come back, the motorcycle one wide one that flies through everything.
class Blade:
	var at: Vector3
	var way: Vector3
	var goal: Array = []
	var time := 0.0
	var gone := 0.0
	var wide := false
	## The boomerang: how many it still visits (-1: it is none), and where it has been.
	var tour := -1
	var might := 0.0
	var seen: Array[Vector3] = []
	## From the sword of the mech.
	var huge := false
	var back := false


## A wave of broken street that runs away from the hooves of the rhino.
class Quake:
	var from: Vector3
	var to: Vector3
	var wait := 0.16
	var gone := 0.0
	var time := 0.0
	## A wave of water from the hovercraft.
	var water := false
	## It was sent to somebody: they get it even on a roof.
	var aim := Vector3.INF


## The great snowball of the ball of fur: it flies a little way and rolls on, bigger and bigger.
class Boulder:
	var at: Vector3
	var speed: Vector3
	var size := 0.8
	var time := 0.0
	var rolls := false
	var might := 0.0
	var bounces := 0


## A fish as big as a car that falls out of a portal onto somebody.
class Haul:
	var at: Vector3
	var to: Vector3
	var goal: Array = []
	var time := 0.0
	var fast := 0.0
	var lies := 0.0
	var might := 0.0


## Lightning from one to the next; a firework has burst in one of its colours; the great fish has fallen on something.
signal zapped(points: PackedVector3Array)
signal popped(at: Vector3, color: int)
signal flopped(at: Vector3)

var boulders: Array[Boulder] = []
var hauls: Array[Haul] = []
var might := HeroMight.new()
var city := HeroCity.new()
var traffic := HeroTraffic.new()
var body: HeroBody
var found: Array[String] = []
var fish: Dictionary[String, Vector3] = {}
var gems: Array[String] = []
var crystals: Dictionary[String, Vector3] = {}
## The robot that is falling down now and how long it still takes.
var calling := ""
var call_time := 0.0
var rockets: Array[Rocket] = []
var blades: Array[Blade] = []
var quakes: Array[Quake] = []
var _side := 1.0
## Where the player looks, and the beam of the mech: from, to.
var gaze := Vector3.BACK
var beam_from := Vector3.ZERO
var beam_to := Vector3.ZERO
## What the mech does in a moment: [seconds, what, the way].
var _strokes: Array[Array] = []
var coins: Array[Vector3] = []
var coin_away := PackedFloat32Array()
var snowmen: Array[Snowman] = []
## The courses as places and directions of rings.
var rings: Array[Array] = []
var course := -1
var ring := 0
var clock := 0.0
var deeds: HeroDeeds
var villains: HeroVillains
var bees: Array[Bee] = []
## What the power would hit, or INF; for the rope also a place on a wall.
var aim := Vector3.INF
var aims_at := ""
var _aim: Array = []
var _far := 0.0
var _beat := 0
var _luck := RandomNumberGenerator.new()


func _init(found_: Array = [], seed_ := 1, helps := 0, gems_: Array = []) -> void:
	_luck.seed = seed_
	found.assign(found_)
	gems.assign(gems_)
	body = HeroBody.new(city, traffic)
	for name: String in HeroBook.FISH:
		var one: Array = HeroBook.FISH[name]
		fish[name] = Vector3(one[0], float(one[3]) if one.size() > 3 else maxf(HeroCity.SEA, city.ground(one[0], one[1], 400.0)) + float(one[2]), one[1])
	for name: String in HeroBook.CRYSTALS:
		var one: Array = HeroBook.CRYSTALS[name]
		crystals[name] = Vector3(one[0], maxf(HeroCity.SEA, city.ground(one[0], one[1], 400.0)) + float(one[2]), one[1])
	_lay_coins()
	for k in SNOWMEN:
		var man := Snowman.new()
		man.place = (k * 7) % city.places.size()
		man.at = city.places[man.place]
		man.turn = _luck.randf() * TAU
		snowmen.append(man)
	for one in HeroBook.COURSES:
		var points: Array[Vector3] = []
		for p: Array in one.way:
			points.append(Vector3(p[0], p[1], p[2]))
		var out := []
		for k in points.size():
			out.append([points[k], (points[mini(k + 1, points.size() - 1)] - points[maxi(k - 1, 0)]).normalized()])
		rings.append(out)
	body.happened.connect(_on_body)
	deeds = HeroDeeds.new(city, body, helps, _luck)
	villains = HeroVillains.new(city, body, traffic, _luck)
	villains.landed.connect(_on_landed)


func _lay_coins() -> void:
	for pad in city.trampolines:
		for k in 4:
			coins.append(pad + Vector3(0, 5.0 + 3.0 * k, 0))
	for k in range(0, city.fans.size(), 2):
		for i in 4:
			coins.append(city.fans[k] + Vector3(0, 5.0 + 4.0 * i, 0))
	# bows over the streets, from crossing to crossing
	for k in 44:
		var line := float((k * 3) % 9 - 4) * HeroCity.PITCH
		var cross := (float((k * 5 + k / 9) % 9) - 4.5) * HeroCity.PITCH
		var low := 2.0 + 6.0 * (k % 4)
		for i in 7:
			var along := cross - 21.0 + 7.0 * i
			var up := low + 5.0 * sin(PI * i / 6.0)
			var at := Vector3(line, up, along) if k % 2 == 0 else Vector3(along, up, line)
			if absf(at.x - HeroCity.BRIDGE.x) < 7.0 and at.z > 232.0:
				at.y += 10.0
			if not city.inside(at, 1.0):
				coins.append(at)
	for k in 12:  # and under the red bridge
		coins.append(Vector3(HeroCity.BRIDGE.x, 3.5 + sin(k * 0.8), 305.0 + 16.0 * k))
	coin_away.resize(coins.size())


func step(delta: float) -> void:
	if (deeds.chased or villains.chased) and body.state in ["dash", "zip"] and body.mega <= 0.0:  # it runs, the hero follows
		var to := deeds.chased.middle() if deeds.chased else villains.chased.at
		body.target = to
		if body.state == "dash":
			body.speed = (to - body.at - Vector3(0, 0.8, 0)).normalized() * 78.0
	body.step(delta)
	if calling != "":
		call_time -= delta
		if call_time <= 0.0:
			_arrive()
	var tossed := traffic.tossed.duplicate()
	traffic.step(delta, body.at if not body.rolls() and not body.charging() and not body.giant() else Vector3.INF, body.rides)
	for car: HeroTraffic.Car in tossed:
		car_tossed.emit(car)
	_beat += 1
	var me := body.at + Vector3(0, 1.0, 0)
	if body.giant():
		_mighty(delta)
	var heart := body.heart()
	var big := body.robot != ""
	var reach := (12.0 if body.giant() else 5.0 if big else 3.4) + body.fast() * 0.03
	for k in range(_beat % 3, coins.size(), 3):
		if coin_away[k] > 0.0:
			coin_away[k] -= delta * 3.0
		elif coins[k].distance_squared_to(heart) < reach * reach:
			coin_away[k] = HeroBook.AGAIN * 2.0
			coin.emit(k)
	for name in fish:
		if not name in found and fish[name].distance_squared_to(heart) < (170.0 if body.giant() else 22.0):
			found.append(name)
			fish_found.emit(name)
	for name in crystals:
		if not name in gems and crystals[name].distance_squared_to(heart) < (36.0 if big else 24.0):
			gems.append(name)
			crystal_found.emit(name)
	for k in snowmen.size():
		var man := snowmen[k]
		man.age += delta
		if man.away > 0.0:
			man.away -= delta
			if man.away <= 0.0:
				_settle(k)
			continue
		var near := 6.5 if body.giant() else 5.0 if body.charging() or body.pouncing() else 3.6 if big or body.state in ["dash", "zip"] else 1.9
		if (man.at + Vector3(0, 1.2, 0)).distance_squared_to(me) < near * near:
			smash(k, "robot" if big else body.state if body.state in ["dash", "zip"] else "bump")
	_rings(delta, me)
	deeds.step(delta, me)
	villains.step(delta)
	_buzz(delta)
	_fly_rockets(delta)
	_shake(delta)
	_fly_blades(delta)
	_roll(delta)
	_fall_down(delta)
	might.step(delta, self)
	if body.pouncing():
		_blast(body.at + Vector3(0, 1.0, 0) + body.front() * 1.5, 5.5, "robot")


# --- robots ---

func call_robot(id: String) -> void:
	if calling != "" or body.robot != "" or not id in HeroBook.robots(gems.size()) and (id != HeroBook.MECH or gems.size() < int(HeroBook.ROBOTS[id].crystals)):
		return
	calling = id
	call_time = CALL
	robot_called.emit(id)


func _arrive() -> void:
	var id := calling
	calling = ""
	body.board(id)
	_blast(body.at + Vector3(0, 1, 0), 18.0 if body.giant() else 9.0, "robot")
	traffic.toss(body.at, 14.0 if body.giant() else 6.0)
	robot_came.emit(id)


## The sword, the fist and the beam.
func _mighty(delta: float) -> void:
	for one: Array in _strokes.duplicate():
		one[0] -= delta
		if one[0] > 0.0:
			continue
		_strokes.erase(one)
		var way: Vector3 = one[2]
		var flat := Vector3(way.x, 0, way.z).normalized() if Vector2(way.x, way.z).length() > 0.05 else body.front()
		match one[1]:
			"cut":
				_blast(body.at + flat * 11.0 + Vector3(0, 4.0, 0), 13.0, "robot")
				if body.at.y < 6.0:
					traffic.toss(body.at + flat * 9.0, 9.0)
				var blade := Blade.new()
				blade.wide = true
				blade.huge = true
				blade.at = body.at + Vector3(0, 8.0, 0) + flat * 9.0
				blade.way = flat
				if aim != Vector3.INF and not _aim.is_empty():
					blade.way = (aim - blade.at).normalized()
					blade.goal = _aim
				blades.append(blade)
				struck.emit("cut", blade.at, flat)
			"chop":
				var end := body.at + flat * 15.0
				end.y = maxf(city.ground(end.x, end.z, body.at.y + 4.0), HeroCity.SEA)
				_blast(end + Vector3(0, 2.0, 0), 14.0, "rocket")
				if end.y < 6.0:
					traffic.toss(end, 11.0)
				_stamp(way)
				quakes[-1].wait = 0.02
				struck.emit("chop", end, flat)
			"fist":
				var fist := Rocket.new()
				fist.fist = true
				fist.shell = true
				fist.at = body.at + Vector3(0, 17.5, 0) + flat * 7.0 + flat.cross(Vector3.UP) * -5.3
				fist.speed = way * (ROCKET_START + 20.0)
				if aim != Vector3.INF and not _aim.is_empty():
					fist.goal = _aim
					fist.speed = (aim - fist.at).normalized() * (ROCKET_START + 20.0)
				rockets.append(fist)
				struck.emit("fist", fist.at, way)
	if body.beam <= 0.0 or body.beam > HeroBody.BEAM - 0.22:
		return
	beam_from = body.at + Vector3(0, 15.6, 0) + body.front() * 3.2
	var to := aim if aim != Vector3.INF else beam_from + gaze * 150.0
	var hit := city.ray(beam_from, to)
	if hit:
		to = beam_from.lerp(to, float(hit[0]))
	elif to.y < HeroCity.SEA:
		to = beam_from.lerp(to, (beam_from.y - HeroCity.SEA) / maxf(beam_from.y - to.y, 0.1))
	beam_to = to if beam_to == Vector3.ZERO or body.beam > HeroBody.BEAM - 0.28 else beam_to.lerp(to, 1.0 - exp(-14.0 * delta))
	if _beat % 3 == 0:
		var far := beam_from.distance_to(beam_to)
		for k in range(1, int(far / 7.0)):
			_blast(beam_from.lerp(beam_to, k * 7.0 / far), 5.5, "rocket")
		_blast(beam_to, 10.0, "rocket")
		if beam_to.y < 5.0:
			traffic.toss(beam_to, 6.0)


## Is the fist of the mech away?
func fist_out() -> bool:
	return rockets.any(func(rocket: Rocket) -> bool: return rocket.fist)


func _stroke(what: String, way: Vector3) -> void:
	if what == "fist" and fist_out():
		what = "cut"
	_strokes.append([{"cut": 0.36, "chop": 0.45, "fist": 0.27}[what], what, way])
	stroke.emit(what)


## might > 0: everybody flies far away, and machines are hit so many times harder.
func _blast(at: Vector3, r: float, how: String, might_ := 0.0) -> void:
	wash(at, at, r, how, might_, might_ > 0.0)


## Along a line; fling = it sends the rascals flying.
func wash(from: Vector3, to: Vector3, r: float, how: String, hard := 0.0, fling := false) -> void:
	deeds.blow = from if fling else Vector3.INF
	villains.boost = hard if hard > 0.0 else 1.0
	deeds.sweep(from, to, r, how)
	villains.sweep(from, to, r, how)
	deeds.blow = Vector3.INF
	villains.boost = 1.0
	for k in snowmen.size():
		if snowmen[k].away <= 0.0 and Geometry3D.get_closest_point_to_segment(snowmen[k].at, from, to).distance_to(snowmen[k].at) < r:
			smash(k, how)


## Two rockets or three snowballs, each for somebody of its own.
func _launch(way: Vector3, snow := false, sparks := 0) -> void:
	var from := body.at + Vector3(0, 2.0, 0) if not snow else body.at + Vector3(0, 3.2, 0) - body.front() * 1.4
	var goals: Array[Array] = []
	for one in _foes():
		var to: Vector3 = one[0] - from
		if to.length() < 130.0 and to.normalized().dot(way) > 0.55:
			goals.append([to.length() * (2.0 - to.normalized().dot(way)) * (1.5 if one[1] == "snowman" else 1.0), one])
	goals.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var side := way.cross(Vector3.UP).normalized() if absf(way.y) < 0.95 else Vector3.RIGHT
	for k in (sparks if sparks > 0 else 3 if snow else 2):
		var rocket := Rocket.new()
		rocket.snow = snow
		_side = -_side if k < 2 else 0.0
		rocket.at = from + side * _side * 0.7
		rocket.speed = (way + side * _side * 0.22 + Vector3.UP * (0.45 if snow else 0.12)).normalized() * ROCKET_START + body.speed * 0.5
		if sparks > 0:
			rocket.spark = k + 1
			rocket.at = from + Vector3(0, 0.3, 0) + side * (k - (sparks - 1) / 2.0) * 0.5
			rocket.speed = (way + side * (k - (sparks - 1) / 2.0) * 0.3 + Vector3.UP * (0.25 + 0.15 * (k % 2))).normalized() * (ROCKET_START - 14.0) + body.speed * 0.5
		if not goals.is_empty():
			rocket.goal = goals[mini(k, goals.size() - 1)][1] if sparks == 0 else goals[k % goals.size()][1]
		rockets.append(rocket)
	if _side == 0.0:
		_side = 1.0


## One great shell from the tank.
func _fire_shell(way: Vector3) -> void:
	var shell := Rocket.new()
	shell.shell = true
	shell.at = body.at + Vector3(0, 2.4, 0) + way * 2.6
	shell.speed = way * (ROCKET_START + 30.0) + Vector3(body.speed.x, 0, body.speed.z) * 0.4
	var best := 0.0
	for one in _foes():
		var to: Vector3 = one[0] - shell.at
		var fits := to.normalized().dot(way)
		if to.length() < 140.0 and fits > 0.9 and fits - to.length() * 0.0006 > best:
			best = fits - to.length() * 0.0006
			shell.goal = one
	rockets.append(shell)


func _stamp(toward: Vector3, water := false) -> void:
	var quake := Quake.new()
	quake.from = body.at
	quake.water = water
	if water:
		quake.wait = 0.02
	var flat := Vector3(toward.x, 0, toward.z)
	if aim != Vector3.INF:
		quake.aim = aim
		quake.to = Vector3(aim.x, 0, aim.z)
	else:
		quake.to = body.at + (flat.normalized() if flat.length() > 0.1 else body.front()) * 46.0
	quakes.append(quake)


const BLADE := 60.0
## How far a blade flies.
const FAR_BLADE := 46.0


func _throw_blades(way: Vector3) -> void:
	var from := body.at + Vector3(0, 2.0, 0)
	var goals: Array[Array] = []
	for one in _foes():
		var to: Vector3 = one[0] - from
		if to.length() < 115.0 and to.normalized().dot(way) > 0.45:
			goals.append([to.length() * (2.0 - to.normalized().dot(way)) * (1.5 if one[1] == "snowman" else 1.0), one])
	goals.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	if aim != Vector3.INF and not _aim.is_empty():  # first of all the one with the mark
		goals.push_front([0.0, _aim])
	var side := way.cross(Vector3.UP).normalized() if absf(way.y) < 0.95 else Vector3.RIGHT
	var taken: Array[Vector3] = []
	for k in 3:
		var blade := Blade.new()
		blade.at = from + side * (k - 1) * 0.9
		blade.way = (way + side * (k - 1) * 0.28).normalized()
		for one: Array in goals:
			if not one[1][0] in taken:
				taken.append(one[1][0])
				blade.goal = one[1]
				break
		if blade.goal.is_empty() and not blade.way.is_normalized():
			blade.way = body.front()
		blades.append(blade)


func _slash(way: Vector3) -> void:
	var blade := Blade.new()
	blade.wide = true
	blade.at = body.at + Vector3(0, 1.4, 0) + way * 2.5
	blade.way = way.normalized() if aim != Vector3.INF else Vector3(way.x, maxf(way.y, 0.0), way.z).normalized()
	if aim != Vector3.INF and not _aim.is_empty():
		blade.way = (aim - blade.at).normalized()
		blade.goal = _aim
	blades.append(blade)


func _fly_blades(delta: float) -> void:
	for blade: Blade in blades.duplicate():
		blade.time += delta
		var to := Vector3.INF
		if blade.back:
			to = body.at + Vector3(0, 1.8, 0)
		elif not blade.goal.is_empty():
			if _still_there(blade.goal):
				to = _where(blade.goal)
			else:
				blade.goal = []
		var step_ := (BLADE + body.fast() * (0.6 if blade.back or blade.wide else 0.2)) * delta
		if to != Vector3.INF:
			var off := to - blade.at
			if blade.back or blade.way.dot(off.normalized()) < -0.9:
				blade.way = off.normalized() if off.length() > 0.1 else blade.way
			else:
				blade.way = blade.way.slerp(off.normalized(), 1.0 - exp(-(6.0 + blade.time * 26.0) * delta)).normalized() if off.length() > 0.1 else blade.way
		var next := blade.at + blade.way * step_
		var near := to != Vector3.INF and Geometry3D.get_closest_point_to_segment(to, blade.at, next).distance_to(to) < (6.0 if blade.huge else 3.5 if blade.wide else 2.5)
		blade.at = next
		blade.gone += step_
		if blade.back:
			if near or blade.time > 3.0:
				blades.erase(blade)
			continue
		_blast(blade.at, 10.0 if blade.huge else 6.0 if blade.wide else 4.2 if blade.might > 0.0 else 3.2, "rocket", blade.might)
		if blade.wide and blade.at.y < 4.0:
			traffic.toss(blade.at, 3.0, body.rides)
		if near:
			_blast(to, 7.0 if blade.wide else 5.5 if blade.might > 0.0 else 4.5, "rocket", blade.might)
			sliced.emit(to)
			blade.goal = []
			if blade.tour > 0:  # and on to the next one
				blade.tour -= 1
				blade.seen.append(to)
				blade.goal = _next_to(blade.at, 42.0, blade.seen)
				blade.time = 0.0
				blade.back = blade.goal.is_empty()
				continue
			if not blade.wide:
				blade.back = true
			continue
		var low := maxf(city.ground(blade.at.x, blade.at.z, blade.at.y + 2.0), HeroCity.SEA) + 0.8
		if blade.goal.is_empty():
			blade.at.y = maxf(blade.at.y, low)
			if city.inside(blade.at, -0.3) or blade.gone > (95.0 if blade.wide else FAR_BLADE) or blade.time > 2.5:
				if blade.wide:
					sliced.emit(blade.at)
					blades.erase(blade)
				else:
					blade.back = true
		elif blade.time > 2.5:
			blades.erase(blade)


# --- what the later heroes throw ---

## The nearest one to a place that has not had its turn yet, as in _foes(), or empty.
func _next_to(at: Vector3, far: float, seen: Array[Vector3]) -> Array:
	var out := []
	for one in _foes():
		var off := at.distance_to(one[0])
		if off < far and not seen.any(func(place: Vector3) -> bool: return place.distance_to(one[0]) < 1.5):
			far = off
			out = one
	return out


## Lightning jumps from one to the next, as long as somebody is near.
func _zap(way: Vector3) -> void:
	var points := PackedVector3Array([body.at + Vector3(0, 1.2, 0) + body.front() * 0.6])
	var goal := _aim if aim != Vector3.INF else []
	if goal.is_empty():
		var end := points[0] + way * 48.0
		var hit := city.ray(points[0], end)
		end = points[0].lerp(end, float(hit[0])) if hit else end
		end.y = maxf(end.y, maxf(city.ground(end.x, end.z, end.y + 1.0), HeroCity.SEA) + 0.3)
		points.append(end)
		_blast(end, 6.0, "bolt")
	var seen: Array[Vector3] = []
	while not goal.is_empty() and seen.size() < 7:
		var at := _where(goal)
		seen.append(at)
		points.append(at)
		_blast(at, 2.6, "bolt")
		goal = _next_to(at, 34.0, seen)
	zapped.emit(points)


const HEAVY := 32.0


func _hurl(way: Vector3, strong := 0.0) -> void:
	var ball := Boulder.new()
	ball.at = body.at + Vector3(0, 2.4, 0) + body.front() * 0.8
	if strong > 0.0:  # it has grown over the head
		ball.might = strong
		ball.size = held(strong)
		ball.at = body.at + Vector3(0, 2.0 + ball.size, 0)
	if aim != Vector3.INF:  # in a bow right onto it
		var off := aim - ball.at
		var flat := Vector3(off.x, 0, off.z)
		var long := clampf(flat.length() / 50.0, 0.25, 1.5)
		ball.speed = flat / long + Vector3.UP * (off.y / long + HEAVY * long / 2.0)
	else:
		var flat := Vector3(way.x, 0, way.z)
		ball.speed = (flat.normalized() if flat.length() > 0.1 else body.front()) * 46.0 + Vector3.UP * clampf(way.y * 50.0, -14.0, 30.0)
	boulders.append(ball)


## How big the snowball over the head is while it grows.
static func held(strong: float) -> float:
	return 0.5 + 3.0 * strong


func _roll(delta: float) -> void:
	for ball: Boulder in boulders.duplicate():
		ball.time += delta
		if ball.might > 0.0:
			ball.size = minf(ball.size + 1.6 * delta, 4.0 + 2.2 * ball.might)
		else:
			ball.size = minf(0.8 + ball.time * (2.4 if ball.rolls else 1.0), 3.3)
		ball.speed.y -= HEAVY * delta
		var next := ball.at + ball.speed * delta
		var wall := city.ray(ball.at, next)
		var low := maxf(city.ground(next.x, next.z, maxf(next.y, ball.at.y) + 0.6), HeroCity.SEA)
		if next.y < low + ball.size:
			if not ball.rolls:
				ball.rolls = true
				splat.emit(Vector3(next.x, low + 0.5, next.z))
			if ball.speed.y < 0.0:
				ball.speed.y = 0.0
			next.y = low + ball.size
			var flat := Vector3(ball.speed.x, 0, ball.speed.z)
			ball.speed = (flat.normalized() if flat.length() > 1.0 else body.front()) * maxf(flat.length(), 34.0) + Vector3.UP * ball.speed.y
			wall = city.ray(ball.at, Vector3(next.x, ball.at.y, next.z) + flat.normalized() * ball.size * 0.5)
		if wall and ball.might > 0.0 and ball.bounces < 3 and ball.time < 3.0:  # off the house and on down the street
			ball.bounces += 1
			next = ball.at
			var out := Vector3(wall[1].x, 0, wall[1].z).normalized()
			if out.length() > 0.5:
				ball.speed = ball.speed.bounce(out) if absf(ball.speed.normalized().dot(out)) > 0.5 else ball.speed.slide(out)
				splat.emit(ball.at - out * ball.size * 0.7)
				wall = []
		ball.at = next
		_blast(ball.at, ball.size + 2.0, "boulder", 2.5 if ball.might > 0.0 else 0.0)
		if ball.at.y < 5.0:
			traffic.toss(ball.at, ball.size + 1.0, body.rides)
		if wall or ball.time > (3.6 if ball.might > 0.0 else 2.8):
			if ball.might > 0.0:
				might.blow(ball.at, ball.size + 7.0, "boulder", HeroMight.ONE, self)
				might.struck.emit(Vector3(ball.at.x, maxf(0.0, ball.at.y - ball.size), ball.at.z), ball.size + 7.0)
			else:
				_blast(ball.at, ball.size + 4.0, "boulder")
			splat.emit(ball.at)
			boulders.erase(ball)


## A portal opens high over somebody, and out of it falls a fish.
func _conjure(look: Vector3) -> void:
	var haul := Haul.new()
	if aim != Vector3.INF and not _aim.is_empty():
		haul.goal = _aim
		haul.to = aim
	else:
		var from := body.at + Vector3(0, 1.2, 0)
		var to := from + look * 30.0
		var hit := city.ray(from, to)
		to = from.lerp(to, maxf(float(hit[0]) - 0.05, 0.0)) if hit else to
		to.y = maxf(city.ground(to.x, to.z, to.y + 1.0), HeroCity.SEA) + 0.6
		haul.to = to
	haul.at = haul.to + Vector3(0, 13.0, 0)
	hauls.append(haul)


func _fall_down(delta: float) -> void:
	for haul: Haul in hauls.duplicate():
		haul.time += delta
		if haul.lies > 0.0:  # a few flaps of its tail, and it is gone through the floor
			haul.lies -= delta
			if haul.lies <= 0.0:
				hauls.erase(haul)
			continue
		if not haul.goal.is_empty():
			if _still_there(haul.goal):
				haul.to = _where(haul.goal)
			else:
				haul.goal = []
		if haul.time < 0.22:
			haul.at = haul.to + Vector3(0, 13.0, 0)
			continue
		haul.fast += 110.0 * delta
		haul.at = Vector3(haul.to.x, maxf(haul.at.y - haul.fast * delta, haul.to.y), haul.to.z)
		if haul.at.y <= haul.to.y + 0.1:
			haul.lies = 0.9
			_blast(haul.at, 7.5, "flop", haul.might)
			if haul.at.y < 4.0:
				traffic.toss(haul.at, 4.0, body.rides)
			flopped.emit(haul.at)


const QUAKE := 75.0


func _shake(delta: float) -> void:
	for quake: Quake in quakes.duplicate():
		quake.time += delta
		if quake.time < quake.wait:
			continue
		if quake.gone == 0.0:
			_blast(body.at + Vector3(0, 1.2, 0), 7.0, "water" if quake.water else "robot")
			quake.gone = 2.5
		var way := Vector3(quake.to.x - quake.from.x, 0, quake.to.z - quake.from.z)
		var far := way.length()
		way = way.normalized()
		var before := quake.gone
		quake.gone = minf(quake.gone + QUAKE * delta, maxf(far, 2.6))
		for k in range(ceili(before / 2.6), floori(quake.gone / 2.6) + 1):
			var at := quake.from + way * k * 2.6
			at.y = city.ground(at.x, at.z, maxf(quake.from.y, 0.0) + 2.5)
			if at.y < HeroCity.SEA:
				at.y = HeroCity.SEA
			_blast(at + Vector3(0, 1.2, 0), 5.5 if quake.water else 4.6, "water" if quake.water else "rocket")
			if at.y < 3.0:
				traffic.toss(at, 3.4 if quake.water else 2.6)
			if quake.water:
				rolled.emit(at, way, false)
			else:
				cracked.emit(at, false)
		if quake.gone >= far:
			var end := quake.to
			end.y = city.ground(end.x, end.z, (quake.aim.y if quake.aim != Vector3.INF else quake.from.y) + 2.0)
			end.y = maxf(end.y, HeroCity.SEA)
			_blast(quake.aim if quake.aim != Vector3.INF else end + Vector3(0, 1.2, 0), 7.5, "rocket")
			if quake.water:
				rolled.emit(end, way, true)
			else:
				cracked.emit(end, true)
			quakes.erase(quake)


const ROCKET_START := 55.0
## How far round its fists the gorilla shakes the ground.
const POUND := 12.0
const SHELL := 12.0


## Some run on meanwhile.
func _where(goal: Array) -> Vector3:
	return (goal[2] as HeroDeeds.Rascal).middle() if goal[1] == "rascal" else (goal[2] as HeroVillains.Part).at if goal[1] == "villain" else goal[0]


func _still_there(goal: Array) -> bool:
	match goal[1]:
		"snowman": return snowmen[goal[2]].away <= 0.0
		"rascal": return (goal[2] as HeroDeeds.Rascal).state == "busy"
		"villain": return not (goal[2] as HeroVillains.Part).gone and villains.now != null and goal[2] in villains.now.parts
		"flame": return (goal[2][0] as HeroDeeds.Deed).heat[goal[2][1]] >= 1.0
	return false


func _fly_rockets(delta: float) -> void:
	for rocket: Rocket in rockets.duplicate():
		rocket.time += delta
		if rocket.back:
			var home := body.at + (Vector3(0, 12.0, 0) if body.giant() else Vector3(0, 40.0, 0)) + body.front().cross(Vector3.UP) * -5.3
			var off := home - rocket.at
			rocket.speed = off.normalized() * (120.0 + body.fast())
			rocket.at += rocket.speed * minf(delta, off.length() / rocket.speed.length())
			if off.length() < 5.0 or rocket.time > 4.0:
				rockets.erase(rocket)
				fist_home.emit()
			continue
		var to := Vector3.INF
		if not rocket.goal.is_empty():
			if _still_there(rocket.goal):
				to = _where(rocket.goal)
			else:
				rocket.goal = []
		var fast := minf(rocket.speed.length() + 160.0 * delta, HeroBook.ROCKET + body.fast() * 0.3)
		var way := rocket.speed.normalized()
		if to != Vector3.INF:
			way = way.slerp((to - rocket.at).normalized(), 1.0 - exp(-(4.0 + rocket.time * 22.0) * delta)) if way.dot(to - rocket.at) > -0.9 * rocket.at.distance_to(to) else (to - rocket.at).normalized()
		rocket.speed = way * fast
		var next := rocket.at + rocket.speed * delta
		var hit := to != Vector3.INF and Geometry3D.get_closest_point_to_segment(to, rocket.at, next).distance_to(to) < 2.5
		if not hit:
			var wall := city.ray(rocket.at, next)
			if wall and rocket.time > 0.1:
				next = rocket.at.lerp(next, float(wall[0]))
				hit = true
			elif next.y < maxf(city.ground(next.x, next.z, next.y + 2.0), HeroCity.SEA) + 0.2:
				hit = true
		rocket.at = to if hit and to != Vector3.INF and next.distance_to(to) < 6.0 else next
		if hit or rocket.time > (1.1 if to == Vector3.INF else 3.0):
			if rocket.fist:
				rocket.back = true
				rocket.goal = []
				rocket.time = 0.0
			else:
				rockets.erase(rocket)
			_blast(rocket.at, HeroBook.BLAST + (2.0 if rocket.might > 0.0 else 0.0) if not rocket.shell else SHELL, "rocket", rocket.might)
			if rocket.shell:
				if rocket.at.y < 6.0:
					traffic.toss(rocket.at, 7.0, body.rides)
				boomed.emit(rocket.at)
			elif rocket.snow:
				splat.emit(rocket.at)
			elif rocket.spark > 0:
				popped.emit(rocket.at, rocket.spark)
			else:
				burst.emit(rocket.at)


## The Baron shoots snowmen into the streets.
func _on_landed(mark: HeroVillains.Mark, _on_hero: bool) -> void:
	if mark.kind != "man":
		return
	var pick := 0
	for k in snowmen.size():
		if snowmen[k].away > 0.0 or snowmen[k].at.distance_to(body.at) > snowmen[pick].at.distance_to(body.at) and snowmen[pick].away <= 0.0:
			pick = k
	var man := snowmen[pick]
	man.place = -1
	man.at = mark.at
	man.turn = _luck.randf() * TAU
	man.age = 0.0
	man.away = 0.0
	snowman_came.emit(pick)


func _settle(k: int) -> void:
	var man := snowmen[k]
	for tries in 12:
		var place := _luck.randi() % city.places.size()
		if city.places[place].distance_to(body.at) < 30.0 or snowmen.any(func(one: Snowman) -> bool: return one != man and one.place == place):
			continue
		man.place = place
		man.at = city.places[place]
		man.turn = _luck.randf() * TAU
		man.age = 0.0
		man.away = 0.0
		snowman_came.emit(k)
		return
	man.away = 3.0


func smash(k: int, how: String) -> void:
	var man := snowmen[k]
	if man.away > 0.0:
		return
	man.away = HeroBook.AGAIN
	smashed.emit(man.at, how)


func _rings(delta: float, me: Vector3) -> void:
	if course < 0:
		for k in rings.size():
			var start: Array = rings[k][0]
			if (start[0] as Vector3).distance_squared_to(me) < RING * RING * 0.6:
				course = k
				ring = 1
				clock = 0.0
				_far = 0.0
				course_started.emit(k)
				return
		return
	clock += delta
	var next: Vector3 = rings[course][ring][0]
	var far := next.distance_to(me)
	if far < RING:
		ring_passed.emit(course, ring)
		ring += 1
		_far = 0.0
		if ring >= rings[course].size():
			var which := course
			course = -1
			course_over.emit(which, stars(which, clock), clock)
		return
	_far = _far + delta if far > 110.0 or body.state in ["ground", "swim"] and far > 30.0 else maxf(0.0, _far - delta)
	if _far > 9.0:
		var which := course
		course = -1
		course_over.emit(which, 0, clock)


static func stars(which: int, seconds: float) -> int:
	var par: float = HeroBook.COURSES[which].par
	return 3 if seconds <= par else 2 if seconds <= par * 1.7 else 1


## What the power would hit if the player looks that way.
func look_for(look: Vector3) -> void:
	aim = Vector3.INF
	aims_at = ""
	_aim = []
	var eye := body.at + Vector3(0, 17.0 if body.giant() else 1.2, 0)
	var best := 0.0
	for one in _foes():
		var to: Vector3 = one[0] - eye
		var far := to.length()
		if far > (140.0 if body.giant() else 110.0 if body.robot != "" else 60.0) or far < 0.5:
			continue
		var straight := maxf(to.dot(look) / far, to.dot(body.front()) / far if far < 30.0 else -1.0)
		if body.giant():  # from high above: only the way round counts
			straight = maxf(straight, Vector2(to.x, to.z).normalized().dot(Vector2(look.x, look.z).normalized()) - 0.05)
		var good := straight * 1.5 - far / (110.0 if body.robot != "" else 60.0) + (0.0 if one[1] == "snowman" else 0.7 if one[1] == "villain" else 0.35)
		if straight > 0.80 and (aim == Vector3.INF or good > best) and city.ray(eye, one[0] + Vector3(0, 0.3, 0)).is_empty():
			best = good
			aim = one[0]
			aims_at = one[1]
			_aim = one
	if aim == Vector3.INF and body.way() == "swing":
		var hit := city.ray(eye, eye + look * 95.0)
		if hit and float(hit[0]) > 0.08:
			aim = eye + look * 95.0 * float(hit[0])
			aims_at = "wall"


## Snowmen that stand about, rascals and flames.
func _foes() -> Array[Array]:
	var out := deeds.targets()
	out.append_array(villains.targets())
	for k in snowmen.size():
		if snowmen[k].away <= 0.0:
			out.append([snowmen[k].at + Vector3(0, 1.1, 0), "snowman", k])
	return out


## strong: how far the power has been charged, 0..1.
func power(look: Vector3, strong := 0.0) -> bool:
	deeds.chased = _aim[2] if aims_at == "rascal" and not _aim.is_empty() else null
	villains.chased = _aim[2] if aims_at == "villain" and not _aim.is_empty() else null
	return body.power(aim, look, strong)


# --- bees ---

## Every bee takes somebody of its own, the nearest first; those left over fetch coins.
func _swarm(way: Vector3) -> void:
	var from := body.at + Vector3(0, 1.8, 0)
	var goals: Array[Array] = []
	for one in _foes():
		var to: Vector3 = one[0] - from
		if to.length() < 70.0 and (to.normalized().dot(way) > -0.2 or to.length() < 18.0):
			goals.append([to.length() * (1.0 if one[1] != "snowman" else 1.6), one[1], one[2]])
	goals.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	goals = goals.slice(0, BEES - 2)
	var near: Array[Array] = []
	for k in coins.size():
		if coin_away[k] <= 0.0 and coins[k].distance_squared_to(from) < 2000.0:
			near.append([coins[k].distance_to(from), "coin", k])
	near.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	goals.append_array(near)
	for k in BEES:
		var bee := Bee.new()
		bee.at = from
		var side := way.cross(Vector3.UP).normalized() if absf(way.y) < 0.95 else Vector3.RIGHT
		bee.speed = (way + side * sin(k * 2.1) * 0.9 + Vector3.UP * (0.25 + 0.5 * absf(cos(k * 1.7)))).normalized() * BEE_FAST
		if k < goals.size():
			bee.what = goals[k][1]
			bee.goal = goals[k][2]
		bees.append(bee)


## One more bee out of the endless swarm, for somebody no other bee is after.
func one_bee(way: Vector3, number: int) -> void:
	var from := body.at + Vector3(0, 1.8, 0)
	var bee := Bee.new()
	bee.at = from
	var side := way.cross(Vector3.UP).normalized() if absf(way.y) < 0.95 else Vector3.RIGHT
	bee.speed = (way + side * sin(number * 2.1) * 0.9 + Vector3.UP * (0.25 + 0.5 * absf(cos(number * 1.7)))).normalized() * BEE_FAST
	var far := INF
	for one in _foes():
		var to: Vector3 = one[0] - from
		var off := to.length() * (1.6 if one[1] == "snowman" else 1.0)
		if off < far and to.length() < 75.0 and (to.normalized().dot(way) > -0.2 or to.length() < 18.0) and (one[1] == "villain" or not bees.any(func(other: Bee) -> bool: return other.what == one[1] and other.goal == one[2])):
			far = off
			bee.what = one[1]
			bee.goal = one[2]
	if bee.what == "":
		for k in coins.size():
			var off := coins[k].distance_to(from)
			if coin_away[k] <= 0.0 and off < minf(far, 45.0) and not bees.any(func(other: Bee) -> bool: return other.what == "coin" and other.goal == k):
				far = off
				bee.what = "coin"
				bee.goal = k
	bees.append(bee)


func _buzz(delta: float) -> void:
	for bee: Bee in bees.duplicate():
		bee.time += delta
		var to := Vector3.INF
		match bee.what:
			"snowman":
				if snowmen[bee.goal].away <= 0.0:
					to = snowmen[bee.goal].at + Vector3(0, 1.5, 0)
			"coin":
				if coin_away[bee.goal] <= 0.0:
					to = coins[bee.goal]
			"rascal":
				if (bee.goal as HeroDeeds.Rascal).state == "busy":
					to = (bee.goal as HeroDeeds.Rascal).middle()
			"villain":
				if not (bee.goal as HeroVillains.Part).gone:
					to = (bee.goal as HeroVillains.Part).at
			"flame":
				if (bee.goal[0] as HeroDeeds.Deed).heat[bee.goal[1]] >= 1.0:
					to = (bee.goal[0] as HeroDeeds.Deed).flames[bee.goal[1]] + Vector3(0, 0.9, 0)
		if to == Vector3.INF:  # home again, round the hero
			to = body.at + Vector3(sin(bee.time * 7.0) * 3.0, 2.2, cos(bee.time * 7.0) * 3.0)
			if bee.time > 1.4 and bee.at.distance_to(to) < 6.0 or bee.time > 4.0:
				bees.erase(bee)
				continue
			bee.what = ""
		var way := to - bee.at
		var far := way.length()
		bee.speed = bee.speed.lerp(way / maxf(far, 0.01) * BEE_FAST, 1.0 - exp(-(5.0 + bee.time * 9.0) * delta))
		bee.at += bee.speed * delta
		if bee.what == "" or far > maxf(2.0, BEE_FAST * delta * 1.2):
			continue
		stung.emit(to, bee.what)
		match bee.what:
			"snowman": smash(bee.goal, "bees")
			"coin":
				coin_away[bee.goal] = HeroBook.AGAIN * 2.0
				coin.emit(bee.goal)
			"villain": villains.hit(bee.goal, "bees")
			_: deeds.strike_one([to, bee.what, bee.goal], "bees")
		bee.what = ""


## A strong stream: whoever stands in it is washed away, and flames near it go out.
func _pour(way: Vector3) -> void:
	var from := body.at + Vector3(0, 1.3, 0)
	var to := aim if aim != Vector3.INF else from + way * WATER
	var hit := city.ray(from + way, to)
	if aim == Vector3.INF and hit:
		to = (from + way).lerp(to, float(hit[0]))
	for k in snowmen.size():
		var man := snowmen[k]
		if man.away <= 0.0 and Geometry3D.get_closest_point_to_segment(man.at + Vector3(0, 1.1, 0), from, to).distance_to(man.at + Vector3(0, 1.1, 0)) < 3.4:
			smash(k, "water")
	deeds.sweep(from, to, 3.4, "water")
	villains.sweep(from, to, 3.4, "water")
	poured.emit(from, to)


func _on_body(what: String, data: Variant) -> void:
	if body.might > 0.0 and what in ["net", "bolt", "boulder", "fireworks", "boomerang", "trick"]:
		might.burst(what, data, body.might, self)
		return
	match what:
		"bees": _swarm(data)
		"cut", "chop", "fist": _stroke(what, data)
		"water": _pour(data)
		"rockets": _launch(data)
		"snowballs": _launch(data, true)
		"cannon": _fire_shell(data)
		"stamp": _stamp(data)
		"tide": _stamp(data, true)
		"blades": _throw_blades(data)
		"bolt": _zap(data)
		"boulder": _hurl(data)
		"fireworks": _launch(data, false, 5)
		"boomerang":
			var blade := Blade.new()
			blade.tour = 6
			blade.at = body.at + Vector3(0, 1.4, 0)
			blade.way = data
			blade.goal = _aim if aim != Vector3.INF else []
			blades.append(blade)
		"trick": _conjure(data)
		"zoom": _blast(body.at + Vector3(0, 1.0, 0), 4.0, "bolt")
		"slash": _slash(data)
		"bite": _blast(body.at + Vector3(0, 0.8, 0) + body.front() * 1.5, 7.5, "robot")
		"cushion":
			_blast(body.at + Vector3(0, 1.0, 0), 9.0, "robot")
			if body.at.y < 6.0:
				traffic.toss(body.at, 7.0, body.rides)
		"charge": traffic.toss(body.at + body.front() * 2.0, 4.0)
		"ram", "erupt":
			_blast(body.at + Vector3(0, 1.5, 0), 9.0, "robot")
			if body.at.y < 6.0:
				traffic.toss(body.at, 8.0, body.rides)
		"pound":
			_blast(body.at + Vector3(0, 1.5, 0), POUND * (1.6 if body.giant() else 1.0), "robot")
			if body.at.y < 6.0:
				traffic.toss(body.at, (POUND - 2.0) * (1.6 if body.giant() else 1.0), body.rides)
	if what != "frost":
		return
	var middle: Vector3 = data
	deeds.strike(middle, 13.0, "frost")
	villains.sweep(middle, aim if aims_at == "villain" else middle, 9.0, "frost")
	if aims_at in ["rascal", "flame"] and aim.distance_to(middle) < 60.0:
		deeds.strike(aim, 4.0, "frost")
	for k in snowmen.size():
		var man := snowmen[k]
		if man.away <= 0.0 and (man.at.distance_to(middle) < 15.0 or aims_at == "snowman" and man.at.distance_to(aim) < 3.0):
			smash(k, "frost")
	for car in traffic.cars:
		if car.at.distance_to(middle) < 16.0:
			car.frozen = 5.0
			froze.emit(car)


## The nearest crystal that is still missing, or INF.
func nearest_crystal() -> Vector3:
	var out := Vector3.INF
	for name in crystals:
		if not name in gems and (out == Vector3.INF or crystals[name].distance_to(body.at) < out.distance_to(body.at)):
			out = crystals[name]
	return out


## The nearest golden fish that is still missing, or INF.
func nearest_fish() -> Vector3:
	var out := Vector3.INF
	for name in fish:
		if not name in found and (out == Vector3.INF or fish[name].distance_to(body.at) < out.distance_to(body.at)):
			out = fish[name]
	return out
