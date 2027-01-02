class_name HeroDeeds
extends RefCounted
## Who needs a hero in the city: a kitten on a tree, a lost balloon, a granny going home, a fire, and gangs of rascals. Nobody is ever hurt, nothing runs out, and
## everything waits for as long as it has to. No nodes and no pictures.

signal came(deed: Deed)
signal taken(deed: Deed)
signal done(deed: Deed)
signal flame_out(at: Vector3)
## The first hit only takes away the shield.
signal blocked(who: Rascal)
signal beaten(who: Rascal, how: String)
signal left(who: Rascal)
## It has come down again after a mighty blow.
signal fell(who: Rascal)
signal threw(from: Vector3)
signal splat(at: Vector3, on_hero: bool)

const KINDS: Array[String] = ["kitten", "gang", "balloon", "fire", "granny"]
const GANG: Array[String] = ["r_sack", "r_coon", "r_robot", "r_gull", "r_bucket"]
## A whole crowd runs about together: nobody has to look for them one by one.
const CROWD: Array[String] = ["r_robot", "r_sack", "r_bucket", "r_gull", "r_sack", "r_coon", "r_robot", "r_bucket", "r_gull", "r_sack"]
const AT_ONCE := 4
const REACH := 3.6
const BALL_FALL := 9.0


class Rascal:
	var kind := ""
	var at := Vector3.ZERO
	var turn := 0.0
	## busy, dizzy, bye, gone
	var state := "busy"
	var time := 0.0
	var fast := 0.0
	var guard := 0
	## Seconds in which it cannot be hit again.
	var safe := 0.0
	var block := Vector3.ZERO
	var way := 0.0
	var sign_ := 1.0
	var throws := 2.0
	## A mighty blow has sent it flying.
	var push := Vector3.ZERO
	## It runs with a crowd, and all of a crowd run as fast.
	var crowd := false

	func middle() -> Vector3:
		return at + Vector3(0, 0.2 if kind == "r_gull" else 1.3, 0)


class Deed:
	var kind := ""
	## Who waits, and where it wants to go.
	var at := Vector3.ZERO
	var goal := Vector3.INF
	var turn := 0.0
	## wait, with, done
	var state := "wait"
	var time := 0.0
	var flames: Array[Vector3] = []
	## 1 = burns, falls to 0.
	var heat: Array[float] = []
	var gang: Array[Rascal] = []
	var far := 0.0
	## A whole crowd of rascals.
	var big := false
	var met := false

	func burning() -> int:
		return heat.filter(func(one: float) -> bool: return one >= 1.0).size()

	func busy() -> Array:
		return gang.filter(func(one: Rascal) -> bool: return one.state == "busy")


class Ball:
	var at: Vector3
	var speed: Vector3
	var time := 0.0


var city: HeroCity
var body: HeroBody
var deeds: Array[Deed] = []
## Who sits on the back of the hero.
var with_me: Deed
var balls: Array[Ball] = []
var helps := 0
## The rascal the hero is flying at.
var chased: Rascal
## A mighty blow comes from here (INF: none) and sends them flying, or pulls them together.
var blow := Vector3.INF
var pull := false
var _next := 0
var _wait := 0.0
var _luck: RandomNumberGenerator


func _init(city_: HeroCity, body_: HeroBody, helps_: int, luck: RandomNumberGenerator) -> void:
	city = city_
	body = body_
	helps = helps_
	_luck = luck
	_next = helps_ % KINDS.size()
	for k in AT_ONCE:
		_begin(45.0 if k == 0 else 70.0, 130.0 if k == 0 else 260.0)


# --- where ---

func _free(at: Vector3) -> bool:
	return deeds.all(func(one: Deed) -> bool: return one.at.distance_to(at) > 45.0 and (one.goal == Vector3.INF or one.goal.distance_to(at) > 25.0))


## A place to stand, near..far from a point; where: street or any.
func _place(from: Vector3, near: float, far: float, street: bool) -> Vector3:
	for tries in 60:
		var at := city.places[_luck.randi() % city.places.size()]
		var away := Vector2(at.x - from.x, at.z - from.z).length()
		if tries > 40:
			far = 900.0
		if away > near and away < far and at.z < 285.0 and absf(at.x) < 285.0 and at.z > -285.0 and (not street or at.y < 0.5) and _free(at) and not city.inside(at + Vector3(0, 1, 0), 0.7):
			return at
	return Vector3.INF


func _begin(near: float, far: float) -> void:
	var deed := Deed.new()
	deed.kind = KINDS[_next % KINDS.size()]
	_next += 1
	var ok := false
	match deed.kind:
		"kitten": ok = _kitten(deed, near, far)
		"balloon": ok = _balloon(deed, near, far)
		"granny": ok = _granny(deed, near, far)
		"fire": ok = _fire(deed, near, far)
		"gang": ok = _gang(deed, near, far)
	if ok:
		deeds.append(deed)
		came.emit(deed)
	else:
		_wait = 1.0


func _kitten(deed: Deed, near: float, far: float) -> bool:
	for tries in 80:
		var tree := city.props[_luck.randi() % city.props.size()]
		var at: Vector3 = tree.at
		var away := Vector2(at.x - body.at.x, at.z - body.at.z).length()
		if not tree.id in ["tree", "fir", "lamp"] or away < near or (away > far and tries < 60) or at.y > 1.0 or absf(at.x) > 280.0 or absf(at.z) > 280.0 or not _free(at):
			continue
		for k in 8:
			var out := Vector3.FORWARD.rotated(Vector3.UP, TAU * k / 8.0) * 5.0
			var stand := Vector3(at.x, 0, at.z) + out
			stand.y = city.ground(stand.x, stand.z, 1.0)
			if stand.y < 0.0 or stand.y > 0.5 or city.inside(stand + Vector3(0, 1, 0), 0.6):
				continue
			deed.at = at + Vector3(0, float(CityKit.numbers(tree.id).size[1]) * float(tree.size) - (0.55 if tree.id == "tree" else 0.35 if tree.id == "fir" else 0.1), 0)
			deed.goal = stand
			deed.turn = atan2(out.x, out.z)
			return true
	return false


func _balloon(deed: Deed, near: float, far: float) -> bool:
	deed.goal = _place(body.at, near, far, true)
	_drift(deed)
	return deed.goal != Vector3.INF


func _granny(deed: Deed, near: float, far: float) -> bool:
	deed.at = _place(body.at, near, far, true)
	if deed.at == Vector3.INF:
		return false
	deed.goal = _place(deed.at, 90.0, 200.0, true)
	return deed.goal != Vector3.INF


func _fire(deed: Deed, near: float, far: float) -> bool:
	deed.at = _place(body.at, near, far, false)
	if deed.at == Vector3.INF:
		return false
	for k in 24:
		var out := Vector3.FORWARD.rotated(Vector3.UP, k * 2.4) * (0.0 if k == 0 else 1.5 + 0.28 * k)
		var at := deed.at + out
		at.y = city.ground(at.x, at.z, deed.at.y + 1.0)
		if absf(at.y - deed.at.y) > 1.0 or city.inside(at + Vector3(0, 0.6, 0), 0.3) or deed.flames.any(func(one: Vector3) -> bool: return one.distance_to(at) < 2.2):
			continue
		deed.flames.append(at)
		deed.heat.append(1.0)
		if deed.flames.size() == 5:
			break
	return deed.flames.size() >= 3


func _gang(deed: Deed, near: float, far: float) -> bool:
	for tries in 60:
		var i := _luck.randi() % HeroCity.SIDE
		var j := _luck.randi() % HeroCity.SIDE
		var block := HeroCity.middle(i, j)
		var away := Vector2(block.x - body.at.x, block.z - body.at.z).length()
		if HeroCity.letter(i, j) == "P" or i in [0, HeroCity.SIDE - 1] or j in [0, HeroCity.SIDE - 1] or away < near or (away > far and tries < 45) or not _free(block):
			continue
		deed.at = block
		var first := _luck.randi() % GANG.size()
		deed.big = (_next / KINDS.size()) % 2 == 1 and helps >= 5  # every other time all of them
		var count := 3 if helps < 5 else 4 if helps < 14 else 5
		if deed.big:
			count = 8 if helps < 20 else 9 if helps < 40 else 10
		for k in count:
			var who := Rascal.new()
			who.kind = GANG[(first + k) % GANG.size()] if not deed.big else CROWD[k % CROWD.size()]
			who.crowd = deed.big
			who.guard = 1 if who.kind == "r_bucket" else 0
			who.block = block
			who.way = 40.0 * k + _luck.randf() * 12.0 if not deed.big else 2.6 * k + _luck.randf() * 0.8
			who.sign_ = 1.0 if who.kind == "r_robot" or k % 2 == 0 or deed.big else -1.0
			who.throws = 1.0 + _luck.randf()
			if who.kind == "r_coon":
				for n in 4:
					var at := block + Vector3(10.0 if n % 2 == 0 else -10.0, 0, 10.0 if n < 2 else -10.0)
					at.y = maxf(0.0, city.ground(at.x, at.z, 24.0))
					who.at = at
					if at.y > 4.0:
						break
			deed.gang.append(who)
			_move(who, 0.0)
		return true
	return false


# --- every step ---

func step(delta: float, me: Vector3) -> void:
	for deed: Deed in deeds.duplicate():
		deed.time += delta
		match deed.kind:
			"gang":
				for who in deed.gang:
					_live(who, delta, me)
				if deed.state == "wait" and deed.busy().is_empty():
					_finish(deed)
			"fire":
				for k in deed.flames.size():
					if deed.heat[k] < 1.0:
						deed.heat[k] = maxf(0.0, deed.heat[k] - delta * 2.5)
					elif deed.flames[k].distance_to(me) < 3.0 and body.fast() > 9.0:
						_blow_out(deed, k)  # the wind of somebody rushing past
				if deed.state == "wait" and deed.burning() == 0:
					_finish(deed)
			"balloon":
				if deed.state == "wait":
					_drift(deed)
		if deed.kind in ["kitten", "balloon", "granny"]:
			_carry(deed, me)
		if deed.state == "done" and deed.time > 5.0 and deed.gang.all(func(one: Rascal) -> bool: return one.state == "gone"):
			deeds.erase(deed)
			_wait = 2.5
		elif deed.state == "wait":  # the hero has gone far away: somebody nearer calls instead
			deed.far = deed.far + delta if deed.at.distance_to(body.at) > 330.0 else 0.0
			if deed.far > 15.0:
				deeds.erase(deed)
				_wait = 0.5
	_fly_balls(delta, me)
	if deeds.size() < AT_ONCE:
		_wait -= delta
		if _wait <= 0.0:
			_begin(50.0, 190.0)
	if chased and chased.state != "busy":
		chased = null


func _drift(deed: Deed) -> void:
	var a := deed.time * 0.35
	deed.at = deed.goal + Vector3(sin(a) * 7.0, 12.0 + 14.0 * smoothstep(0.0, 30.0, deed.time) + 1.2 * sin(deed.time), cos(a) * 7.0)


func _carry(deed: Deed, me: Vector3) -> void:
	if deed.state == "wait" and with_me == null and (deed.at + Vector3(0, 0.6, 0)).distance_to(me) < REACH + body.big():
		deed.state = "with"
		with_me = deed
		taken.emit(deed)
	elif deed.state == "with":
		deed.at = body.at
		if deed.goal.distance_to(me) < (13.0 if body.giant() else 8.0 if body.robot != "" else 5.5):
			with_me = null
			_finish(deed)


func _finish(deed: Deed) -> void:
	deed.state = "done"
	deed.time = 0.0
	helps += 1
	done.emit(deed)


func _blow_out(deed: Deed, k: int) -> void:
	deed.heat[k] = 0.99
	flame_out.emit(deed.flames[k])


func _live(who: Rascal, delta: float, me: Vector3) -> void:
	who.time += delta
	who.safe = maxf(0.0, who.safe - delta)
	match who.state:
		"busy":
			if who.safe <= 0.0:
				_move(who, delta)
				if who.kind == "r_coon":
					_aim_ball(who, delta, me)
			var near := 7.5 if body.giant() else 4.4 if body.robot != "" or body.state in ["dash", "zip"] else 2.6
			if who.middle().distance_to(me) < near:
				hit(who, "robot" if body.robot != "" else body.state if body.state in ["dash", "zip"] else "bump")
		"dizzy":
			var floor_ := maxf(city.ground(who.at.x, who.at.z, who.at.y + 0.5), HeroCity.SEA) + (0.55 if who.kind == "r_gull" else 0.0)
			if who.push != Vector3.ZERO:
				_sail(who, delta, floor_)
				return
			who.at.y = maxf(floor_, who.at.y - 9.0 * delta)
			if who.time > 2.2:
				who.state = "bye"
				who.time = 0.0
		"bye":
			if who.time > 1.5:
				who.state = "gone"
				left.emit(who)


## Through the air in a great bow, never into a house; down it sits and sees stars.
func _sail(who: Rascal, delta: float, floor_: float) -> void:
	who.time = 0.0
	who.push.y -= 32.0 * delta
	var next := who.at + who.push * delta
	var hit := city.ray(who.at + Vector3(0, 0.8, 0), next + Vector3(0, 0.8, 0) + Vector3(who.push.x, 0, who.push.z).normalized() * 0.8)
	if hit:
		who.push = Vector3(0, who.push.y, 0)
		next = Vector3(who.at.x, next.y, who.at.z)
	who.at = next
	if who.push.y < 0.0 and who.at.y <= floor_ + 0.05:
		who.at.y = floor_
		who.push = Vector3.ZERO
		fell.emit(who)


func _move(who: Rascal, delta: float) -> void:
	var far := who.at.distance_to(body.at)
	var close := 1.0 - smoothstep(18.0, 34.0, far)
	var middle := Vector2(who.block.x, who.block.z)
	match who.kind:
		"r_sack":
			who.fast = lerpf(3.5, 10.5, close)
			_go_along(who, middle, 20.6, HeroCity.KERB, delta)
		"r_bucket":
			who.fast = lerpf(1.6, 3.0, close)
			_go_along(who, middle, 19.9, HeroCity.KERB, delta)
		"r_robot":
			who.fast = lerpf(9.0, 15.0, close)
			_go_along(who, middle, 22.9, 0.0, delta)
		"r_gull":
			who.fast = lerpf(9.0, 13.0, close)
			_go_along(who, middle, 24.5, 13.0 + 3.5 * sin(who.time * 0.7), delta)
		"r_coon":
			who.fast = 0.0
			var to := body.at - who.at
			if far < 70.0:
				who.turn = lerp_angle(who.turn, atan2(to.x, to.z), minf(1.0, delta * 6.0))


func _go_along(who: Rascal, middle: Vector2, half: float, high: float, delta: float) -> void:
	if who.crowd:
		who.fast = lerpf(4.0, 8.0, 1.0 - smoothstep(18.0, 34.0, who.at.distance_to(body.at))) * (20.6 / half if who.kind == "r_gull" else 1.0)
	who.way += who.fast * who.sign_ * delta
	var p := HeroTraffic.along(middle, Vector2.ONE * half, 4.0 if who.kind != "r_gull" else 16.0, who.way)
	who.at = Vector3(p.x, high, p.y)
	who.turn = p.z + (0.0 if who.sign_ > 0.0 else PI)


# --- snowballs of the raccoon: they only make one white ---

func _aim_ball(who: Rascal, delta: float, me: Vector3) -> void:
	who.throws -= delta
	var from := who.at + Vector3(0, 1.3, 0)
	var far := from.distance_to(me)
	if who.throws > 0.0 or far > 50.0 or far < 4.0 or not city.ray(from, me).is_empty():
		return
	who.throws = 1.8
	var time := clampf(far / 26.0, 0.25, 2.0)
	var ball := Ball.new()
	ball.at = from
	ball.speed = (me + body.speed * time * 0.6 - from) / time + Vector3(0, 0.5 * BALL_FALL * time, 0)
	balls.append(ball)
	threw.emit(from)


func _fly_balls(delta: float, me: Vector3) -> void:
	for ball: Ball in balls.duplicate():
		ball.time += delta
		ball.speed.y -= BALL_FALL * delta
		ball.at += ball.speed * delta
		if ball.at.distance_to(me) < 1.5:
			splat.emit(ball.at, true)
		elif ball.time > 4.0 or ball.time > 0.15 and city.inside(ball.at):
			splat.emit(ball.at, false)
		else:
			continue
		balls.erase(ball)


# --- what the heroes do ---

func hit(who: Rascal, how: String) -> void:
	if who.state != "busy" or who.safe > 0.0:
		return
	if who.guard > 0 and blow == Vector3.INF and not how in ["robot", "rocket", "boulder", "flop"]:  # no shield stops these
		who.guard -= 1
		who.safe = 0.9
		blocked.emit(who)
		return
	who.state = "dizzy"
	who.time = 0.0
	if blow != Vector3.INF:
		var off := Vector3(who.at.x - blow.x, 0, who.at.z - blow.z)
		if pull:
			who.push = -off * 1.5 + Vector3.UP * 7.0
		else:
			who.push = (off.normalized() if off.length() > 0.5 else Vector3(sin(who.turn), 0, cos(who.turn))) * (15.0 + 6.0 * absf(sin(who.way))) + Vector3.UP * (15.0 + 5.0 * absf(cos(who.way)))
	beaten.emit(who, how)


## Everything that can be hit by a power: [place, what, the thing itself (Rascal, or [Deed, number of the flame])].
func targets() -> Array[Array]:
	var out: Array[Array] = []
	for deed in deeds:
		if deed.state != "wait":
			continue
		for who in deed.gang:
			if who.state == "busy":
				out.append([who.middle(), "rascal", who])
		for k in deed.flames.size():
			if deed.heat[k] >= 1.0:
				out.append([deed.flames[k] + Vector3(0, 0.9, 0), "flame", [deed, k]])
	return out


## Something strikes a round place; flames go out a little further away.
func strike(at: Vector3, r: float, how: String) -> int:
	return sweep(at, at, r, how)


## All along a line.
func sweep(from: Vector3, to: Vector3, r: float, how: String) -> int:
	var count := 0
	for one in targets():
		var near := Geometry3D.get_closest_point_to_segment(one[0], from, to)
		if near.distance_to(one[0]) < r + (2.5 if one[1] == "flame" else 0.0):
			strike_one(one, how)
			count += 1
	return count


func strike_one(one: Array, how: String) -> void:
	if one[1] == "rascal":
		hit(one[2], how)
	elif (one[2][0] as Deed).heat[one[2][1]] >= 1.0:
		_blow_out(one[2][0], one[2][1])


## Where a deed calls from now, a little over the heads.
func spot(deed: Deed) -> Vector3:
	if deed.state == "with":
		return deed.goal + Vector3(0, 2.6, 0)
	match deed.kind:
		"fire":
			for k in deed.flames.size():
				if deed.heat[k] >= 1.0:
					return deed.flames[k] + Vector3(0, 2.8, 0)
		"gang":
			var out := Vector3.INF
			for who: Rascal in deed.busy():
				if out == Vector3.INF or who.at.distance_to(body.at) < out.distance_to(body.at):
					out = who.middle() + Vector3(0, 3.4, 0)
			return out
		"balloon":
			return deed.at + Vector3(0, 2.2, 0)
	return deed.at + Vector3(0, 2.4, 0)


## The one to go to now: with somebody on the back it is the way home.
func nearest() -> Deed:
	if with_me:
		return with_me
	var out: Deed = null
	for deed in deeds:
		if deed.state == "wait" and (out == null or deed.at.distance_to(body.at) < out.at.distance_to(body.at)):
			out = deed
	return out
