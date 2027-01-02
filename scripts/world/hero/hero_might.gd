class_name HeroMight
extends RefCounted
## The power button held down: most heroes charge up and let go of something enormous, three of them pour out their power without end. A short touch does what it always
## did. The thrown things themselves live in hero_game.gd; here is what is special about the mighty ones. No nodes and no pictures.

## The charge begins to grow, is full, is let go (0..1; 0 = nothing comes of it).
signal began
signal filled
signal let_go(charge: float)
## A mighty blow that far round.
signal struck(at: Vector3, r: float)
## Lightning has come down from the sky.
signal bolted(at: Vector3)
signal net_thrown(net: Net)
signal net_down(net: Net)
## Ice grows here while the icy breath lasts.
signal grew(at: Vector3)
## So long the salvo takes, one rocket after another.
signal salvo

const STREAMS: Array[String] = ["ice", "bugs", "wave"]
## Seconds until a touch is no longer a short one, and from then on until the charge is full.
const WAIT := 0.18
const FULL := 1.1
## Less than this is only a slow touch.
const LEAST := 0.3
const COMET := 92.0
const BREATH := 34.0
## How much harder the mighty hit the machines of the great foes: one blow, one of many, a stream.
const ONE := 4.0
const MANY := 1.8
const STREAM := 0.6


class Net:
	var from: Vector3
	var at: Vector3
	var to: Vector3
	var r := 10.0
	var time := 0.0
	var long := 0.45
	var down := false


var pressing := false
var pressed := 0.0
## 0..1
var charge := 0.0
var full := false
## The stream that flows now, from where to where.
var streaming := false
var stream_from := Vector3.ZERO
var stream_to := Vector3.ZERO
var nets: Array[Net] = []
## What is still to come of the last mighty blow: [seconds, what, number].
var _later: Array[Array] = []
var _seen: Array[Vector3] = []
var _tick := 0.0
var _count := 0


func charges(game: HeroGame) -> bool:
	return game.body.robot == "" and not game.body.hero in STREAMS


## The thumb is down.
func press(game: HeroGame, look: Vector3) -> bool:
	drop()
	pressing = true
	if charges(game):
		return false
	return game.power(look)


## The thumb is up: now it happens.
func release(game: HeroGame, look: Vector3) -> bool:
	if not pressing:
		return false
	var strong := charge
	var flowed := streaming
	var mine := charges(game)
	var began_ := charge > 0.0
	drop(began_ and strong < LEAST)
	if flowed:
		game.body.rest = 0.35
	if not mine:
		return false
	if strong < LEAST:
		return game.power(look)
	let_go.emit(strong)
	return game.power(look, strong)


## Nothing comes of it: another suit, a film, a robot.
func drop(tell := true) -> void:
	var before := charge
	pressing = false
	pressed = 0.0
	charge = 0.0
	full = false
	streaming = false
	if tell and before > 0.0:
		let_go.emit(0.0)


func step(delta: float, game: HeroGame) -> void:
	var body := game.body
	if pressing and body.robot != "":
		drop()
	if pressing:
		pressed += delta
		if charges(game):
			if body.rest <= 0.0 and pressed > WAIT and not full:
				if charge == 0.0:
					began.emit()
				charge = minf(1.0, charge + delta / FULL)
				if charge >= 1.0:
					full = true
					filled.emit()
		elif pressed > 0.3:
			_stream(delta, game)
	_comet(delta, game)
	_fly_nets(delta, game)
	for one: Array in _later.duplicate():
		one[0] -= delta
		if one[0] <= 0.0:
			_later.erase(one)
			_happens(one[1], one[2], game)


## What body.power() has begun, in its mighty form.
func burst(what: String, data: Variant, strong: float, game: HeroGame) -> void:
	_seen.clear()
	var body := game.body
	match what:
		"net":
			var net := Net.new()
			net.r = lerpf(9.0, 15.0, strong)
			net.from = body.at + Vector3(0, 1.6, 0)
			net.at = net.from
			net.to = _crowd(game, data, net.r)
			net.long = clampf(net.from.distance_to(net.to) / 75.0, 0.25, 0.8)
			nets.append(net)
			net_thrown.emit(net)
		"bolt":
			for k in int(lerpf(7.0, 15.0, strong)):
				_later.append([0.09 * k, "sky", k])
		"boulder":
			game._hurl(data, strong)
		"fireworks":
			_count = int(lerpf(6.0, 12.0, strong))
			for k in _count:
				_later.append([0.045 * k, "rocket", k])
			salvo.emit()
		"boomerang":
			_boomerangs(data, 3 if strong < 0.7 else 5, game)
		"trick":
			_fishes(data, int(lerpf(4.0, 10.0, strong)), game)


func _happens(what: String, k: int, game: HeroGame) -> void:
	match what:
		"sky": _sky(k, game)
		"rocket": _rocket(k, game)


## A blow that sends everybody flying, flat and high: the gulls over the street as well.
func blow(at: Vector3, r: float, how: String, hard: float, game: HeroGame, pull := false) -> void:
	game.deeds.blow = at
	game.deeds.pull = pull
	for one in game.deeds.targets():
		var off: Vector3 = one[0] - at
		if Vector2(off.x, off.z).length() < r and absf(off.y) < 20.0:
			game.deeds.strike_one(one, how)
	game.deeds.pull = false
	game._blast(at, r, how, hard)
	if at.y < 7.0:
		game.traffic.toss(at, r * 0.8, game.body.rides)


# --- the comet ---

## The captain flies through everybody, from one to the next, and ends in a blow.
func _comet(delta: float, game: HeroGame) -> void:
	var body := game.body
	if body.mega <= 0.0:
		return
	if body.state == "dash":
		var goal := game._next_to(body.at, 55.0, _seen)
		if not goal.is_empty():
			var off: Vector3 = goal[0] - body.at - Vector3(0, 0.8, 0)
			if off.length() < 9.0:
				_seen.append(goal[0])
			elif off.normalized().dot(body.speed.normalized()) > -0.2:
				body.speed = body.speed.normalized().slerp(off.normalized(), 1.0 - exp(-11.0 * delta)).normalized() * COMET
		else:  # nobody left: level along
			body.speed = Vector3(body.speed.x, body.speed.y * exp(-4.0 * delta), body.speed.z + 0.01).normalized() * COMET
		game._blast(body.at + Vector3(0, 1.0, 0), 6.5, "dash", ONE)
		if body.at.y < 6.0:
			game.traffic.toss(body.at, 5.0, body.rides)
		return
	var r := lerpf(9.0, 16.0, body.mega)
	body.mega = 0.0
	_seen.clear()
	blow(body.at + Vector3(0, 1.0, 0), r, "dash", MANY, game)
	struck.emit(body.at, r)


# --- the net ---

## Where it catches most of them.
func _crowd(game: HeroGame, look: Vector3, r: float) -> Vector3:
	var from := game.body.at + Vector3(0, 1.6, 0)
	var foes := game._foes()
	var best := 0.0
	var out := Vector3.INF
	for one in foes:
		var to: Vector3 = one[0] - from
		if to.length() > 62.0 or to.normalized().dot(look) < 0.6 and to.length() > 14.0 or to.normalized().dot(look) < 0.0:
			continue
		var worth := 0.0
		for other in foes:
			if Vector2(other[0].x - one[0].x, other[0].z - one[0].z).length() < r * 0.9 and absf(other[0].y - one[0].y) < 20.0:
				worth += 0.5 if other[1] == "snowman" else 1.0
		worth += 1.5 * to.normalized().dot(look) - to.length() / 80.0
		if out == Vector3.INF or worth > best:
			best = worth
			out = one[0]
	if out != Vector3.INF:
		return out
	var end := from + look * 42.0
	var hit := game.city.ray(from, end)
	if hit:
		end = from.lerp(end, maxf(0.0, float(hit[0]) - 0.08))
	end.y = maxf(game.city.ground(end.x, end.z, end.y + 1.0), HeroCity.SEA) + 0.6
	return end


func _fly_nets(delta: float, game: HeroGame) -> void:
	for net: Net in nets.duplicate():
		net.time += delta
		if net.down:
			if net.time > 2.2:
				nets.erase(net)
			continue
		var t := minf(net.time / net.long, 1.0)
		net.at = net.from.lerp(net.to, t) + Vector3(0, 7.0 * sin(PI * t), 0)
		if t < 1.0:
			continue
		net.down = true
		net.time = 0.0
		net.at.y = maxf(game.city.ground(net.to.x, net.to.z, net.to.y + 1.0), HeroCity.SEA)
		blow(net.to, net.r, "zip", ONE, game, true)
		net_down.emit(net)
		struck.emit(net.at, net.r)


# --- the storm ---

func _sky(k: int, game: HeroGame) -> void:
	var middle := game.body.at
	var at := Vector3.INF
	var goal := game._next_to(middle, 65.0, _seen)
	if not goal.is_empty() and k % 4 != 3:
		at = goal[0]
		_seen.append(at)
	else:
		var a := k * 2.4 + game._luck.randf()
		var far := 9.0 + 24.0 * game._luck.randf()
		at = middle + Vector3(sin(a) * far, 0, cos(a) * far)
		at.y = maxf(game.city.ground(at.x, at.z, 400.0), HeroCity.SEA) + 0.3
	game._blast(at, 6.0, "bolt", MANY)
	if at.y < 7.0:
		game.traffic.toss(at, 4.5, game.body.rides)
	bolted.emit(at)


# --- the salvo, the boomerangs, the fish ---

func _rocket(k: int, game: HeroGame) -> void:
	var body := game.body
	var way := body.ahead() if game.gaze == Vector3.ZERO else game.gaze
	var from := body.at + Vector3(0, 2.3, 0)
	var goals := _near(game, from, way, 95.0, 0.1)
	var side := way.cross(Vector3.UP).normalized() if absf(way.y) < 0.95 else Vector3.RIGHT
	var fan := (float(k) / maxf(1.0, _count - 1.0) - 0.5) * 2.0 * (1.0 if k % 2 == 0 else -1.0)
	var rocket := HeroGame.Rocket.new()
	rocket.spark = k + 1
	rocket.might = MANY
	rocket.at = from + side * fan * 1.6
	rocket.speed = (way + side * fan * 0.9 + Vector3.UP * (0.35 + 0.25 * (k % 3))).normalized() * (HeroGame.ROCKET_START - 10.0) + body.speed * 0.5
	if not goals.is_empty():
		rocket.goal = goals[k % goals.size()]
	game.rockets.append(rocket)


func _boomerangs(way: Vector3, count: int, game: HeroGame) -> void:
	var from := game.body.at + Vector3(0, 1.4, 0)
	var goals := _near(game, from, way, 60.0, 0.0)
	var side := way.cross(Vector3.UP).normalized() if absf(way.y) < 0.95 else Vector3.RIGHT
	var seen: Array[Vector3] = []
	for k in count:
		var fan := float(k) - (count - 1) / 2.0
		var blade := HeroGame.Blade.new()
		blade.tour = 5
		blade.might = MANY * 1.5
		blade.seen = seen  # all of them know where the others have been
		blade.at = from + side * fan * 0.7
		blade.way = (way + side * fan * 0.45 + Vector3.UP * 0.1).normalized()
		if k < goals.size():
			blade.goal = goals[k]
			seen.append(goals[k][0])
		game.blades.append(blade)


func _fishes(look: Vector3, count: int, game: HeroGame) -> void:
	var from := game.body.at + Vector3(0, 1.2, 0)
	var goals := _near(game, from, look, 65.0, 0.35)
	var middle := from + look * 24.0
	var hit := game.city.ray(from, middle)
	if hit:
		middle = from.lerp(middle, maxf(0.0, float(hit[0]) - 0.1))
	if not goals.is_empty():
		middle = goals[0][0]
	for k in count:
		var haul := HeroGame.Haul.new()
		haul.might = MANY
		haul.time = -0.12 * k
		if k < goals.size():
			haul.goal = goals[k]
			haul.to = goals[k][0]
		else:
			var a := k * 2.4
			haul.to = middle + Vector3(sin(a), 0, cos(a)) * (4.0 + 1.3 * k)
			haul.to.y = maxf(game.city.ground(haul.to.x, haul.to.z, middle.y + 3.0), HeroCity.SEA) + 0.6
		haul.at = haul.to + Vector3(0, 13.0, 0)
		game.hauls.append(haul)


## Those in front, the nearest first, as in HeroGame._foes().
func _near(game: HeroGame, from: Vector3, way: Vector3, far: float, straight: float) -> Array[Array]:
	var goals: Array[Array] = []
	for one in game._foes():
		var to: Vector3 = one[0] - from
		if to.length() < far and (to.normalized().dot(way) > straight or to.length() < 14.0):
			goals.append([to.length() * (1.5 if one[1] == "snowman" else 1.0), one])
	goals.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var out: Array[Array] = []
	for one in goals:
		out.append(one[1])
	return out


# --- without end ---

func _stream(delta: float, game: HeroGame) -> void:
	var body := game.body
	var way := game.gaze.normalized() if game.gaze.length() > 0.1 else body.front()
	var from := body.at + Vector3(0, 1.3, 0)
	var far := HeroGame.WATER if body.hero == "wave" else BREATH
	var to := from + way * far
	if game.aim != Vector3.INF and from.distance_to(game.aim) < far + 8.0:
		to = from + (game.aim - from).normalized() * minf(far, from.distance_to(game.aim) + 6.0)
	var hit := game.city.ray(from, to)
	if hit:
		to = from.lerp(to, float(hit[0]))
	var low := maxf(game.city.ground(to.x, to.z, maxf(to.y, from.y) + 1.0), HeroCity.SEA) + 0.3
	if to.y < low:
		to.y = low
	if not streaming:
		stream_to = from + (to - from) * 0.25
		_tick = 0.0
		_count = 0
	streaming = true
	stream_from = from
	stream_to = stream_to.lerp(to, 1.0 - exp(-13.0 * delta))
	body.rest = 0.0
	if body.state == "ground" and body.wish.length() < 0.1:
		body._face(stream_to - from)
	_tick -= delta
	if _tick > 0.0:
		return
	_tick = 0.1
	_count += 1
	match body.hero:
		"bugs":
			for k in 2:
				if game.bees.size() < 23:
					game.one_bee(way, _count * 2 + k)
			return
		"ice":
			game.wash(from.lerp(stream_to, 0.35), stream_to, 7.0, "frost", STREAM)
			game.wash(from, from.lerp(stream_to, 0.35), 3.0, "frost", STREAM)
			for car in game.traffic.cars:
				if car.frozen < 4.0 and Geometry3D.get_closest_point_to_segment(car.at, from, stream_to).distance_to(car.at) < 7.0:
					if car.frozen <= 0.0:
						game.froze.emit(car)
					car.frozen = 5.0
			grew.emit(from.lerp(stream_to, 0.45 + 0.55 * game._luck.randf()))
		"wave":
			game.wash(from, stream_to, 5.0, "water", STREAM, true)  # washed away
			if stream_to.y < 4.0 and _count % 3 == 0:
				game.traffic.toss(stream_to, 2.5, body.rides)
