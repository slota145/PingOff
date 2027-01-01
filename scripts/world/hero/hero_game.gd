class_name HeroGame
extends RefCounted
## What there is to do in the city of the heroes: golden fish, coins, snowmen to bump over, courses of rings. No nodes and no pictures.

signal coin(number: int)
signal fish_found(name: String)
## how: bump, dash, zip, frost
signal smashed(at: Vector3, how: String)
signal snowman_came(number: int)
signal course_started(course: int)
signal ring_passed(course: int, number: int)
## stars 0 = given up
signal course_over(course: int, stars: int, seconds: float)
signal froze(car: HeroTraffic.Car)

const SNOWMEN := 46
const RING := 7.0


class Snowman:
	var at: Vector3
	var place := 0
	var turn := 0.0
	## Seconds until it stands there again; 0 = it is there.
	var away := 0.0
	var age := 9.0


var city := HeroCity.new()
var traffic := HeroTraffic.new()
var body: HeroBody
var found: Array[String] = []
var fish: Dictionary[String, Vector3] = {}
var coins: Array[Vector3] = []
var coin_away := PackedFloat32Array()
var snowmen: Array[Snowman] = []
## The courses as places and directions of rings.
var rings: Array[Array] = []
var course := -1
var ring := 0
var clock := 0.0
## What the power would hit, or INF; for the rope also a place on a wall.
var aim := Vector3.INF
var aims_at := ""
var _far := 0.0
var _beat := 0
var _luck := RandomNumberGenerator.new()


func _init(found_: Array = [], seed_ := 1) -> void:
	_luck.seed = seed_
	found.assign(found_)
	body = HeroBody.new(city, traffic)
	for name: String in HeroBook.FISH:
		var one: Array = HeroBook.FISH[name]
		fish[name] = Vector3(one[0], float(one[3]) if one.size() > 3 else maxf(HeroCity.SEA, city.ground(one[0], one[1], 400.0)) + float(one[2]), one[1])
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
	body.step(delta)
	traffic.step(delta, body.at, body.rides)
	_beat += 1
	var me := body.at + Vector3(0, 1.0, 0)
	var reach := 3.4 + body.fast() * 0.03
	for k in range(_beat % 3, coins.size(), 3):
		if coin_away[k] > 0.0:
			coin_away[k] -= delta * 3.0
		elif coins[k].distance_squared_to(me) < reach * reach:
			coin_away[k] = HeroBook.AGAIN * 2.0
			coin.emit(k)
	for name in fish:
		if not name in found and fish[name].distance_squared_to(me) < 22.0:
			found.append(name)
			fish_found.emit(name)
	for k in snowmen.size():
		var man := snowmen[k]
		man.age += delta
		if man.away > 0.0:
			man.away -= delta
			if man.away <= 0.0:
				_settle(k)
			continue
		var near := 3.6 if body.state in ["dash", "zip"] else 1.9
		if (man.at + Vector3(0, 1.2, 0)).distance_squared_to(me) < near * near:
			smash(k, body.state if body.state in ["dash", "zip"] else "bump")
	_rings(delta, me)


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
	var eye := body.at + Vector3(0, 1.2, 0)
	var best := 0.0
	for man in snowmen:
		if man.away > 0.0:
			continue
		var to := man.at + Vector3(0, 1.1, 0) - eye
		var far := to.length()
		if far > 60.0 or far < 0.5:
			continue
		var straight := maxf(to.dot(look) / far, to.dot(body.front()) / far if far < 30.0 else -1.0)
		var good := straight * 1.5 - far / 60.0
		if straight > 0.80 and (aim == Vector3.INF or good > best) and city.ray(eye, man.at + Vector3(0, 1.4, 0)).is_empty():
			best = good
			aim = man.at + Vector3(0, 1.1, 0)
			aims_at = "snowman"
	if aim == Vector3.INF and body.way() == "swing":
		var hit := city.ray(eye, eye + look * 95.0)
		if hit and float(hit[0]) > 0.08:
			aim = eye + look * 95.0 * float(hit[0])
			aims_at = "wall"


func power(look: Vector3) -> bool:
	return body.power(aim, look)


func _on_body(what: String, data: Variant) -> void:
	if what != "frost":
		return
	var middle: Vector3 = data
	for k in snowmen.size():
		var man := snowmen[k]
		if man.away <= 0.0 and (man.at.distance_to(middle) < 15.0 or aims_at == "snowman" and man.at.distance_to(aim) < 3.0):
			smash(k, "frost")
	for car in traffic.cars:
		if car.at.distance_to(middle) < 16.0:
			car.frozen = 5.0
			froze.emit(car)


## The nearest golden fish that is still missing, or INF.
func nearest_fish() -> Vector3:
	var out := Vector3.INF
	for name in fish:
		if not name in found and (out == Vector3.INF or fish[name].distance_to(body.at) < out.distance_to(body.at)):
			out = fish[name]
	return out
